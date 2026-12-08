#![cfg_attr(not(debug_assertions), windows_subsystem = "windows")]
use reqwest::{Client, Method, Response};
use serde::{Deserialize, Serialize};
use serde_json::json;
use tauri::State;
use tokio::sync::Mutex;
use std::time::Duration;

const AUTH: &str = "https://mdknugxofamcvjbxyhcy.supabase.co";
const API: &str = "https://uym-scholar-api-staging.oyuncunun61.workers.dev";
struct Session { access: String, email: String }
struct App { http: Client, key: String, session: Mutex<Option<Session>> }
#[derive(Deserialize)]
struct Login { access_token: String }
#[derive(Serialize, Deserialize)]
struct Book { book_id: String, title: String }
#[derive(Deserialize)]
struct Catalog { books: Vec<Book> }
#[derive(Serialize)]
struct Library { email: String, books: Vec<Book>, member: bool }
fn student(email: &str) -> bool {
    let (local, domain) = match email.split_once('@') { Some(v)=>v,None=>return false };
    !local.is_empty() && !local.chars().any(char::is_whitespace) && domain.eq_ignore_ascii_case("std.yildiz.edu.tr")
}
fn status(r: Response) -> Result<Response, String> {
    match r.status().as_u16() {
        200..=299 => Ok(r),
        400 | 422 => Err("Bilgiler geçersiz veya e-posta doğrulanmamış.".into()),
        401 => Err("Oturum geçersiz veya süresi dolmuş. Yeniden giriş yapın.".into()),
        403 => Err("Bu işlem için erişim yetkiniz yok.".into()),
        429 => Err("Çok fazla istek. Daha sonra tekrar deneyin.".into()),
        _ => Err("Sunucu işlemi tamamlayamadı.".into()),
    }
}
async fn send(r: reqwest::RequestBuilder) -> Result<Response,String> {
    status(r.send().await.map_err(|_|"Sunucuya bağlanılamadı.".to_string())?)
}
async fn body<T: serde::de::DeserializeOwned>(r: Response)->Result<T,String>{
    r.json().await.map_err(|_|"Sunucu yanıtı okunamadı.".to_string())
}
async fn library(app: &App, s: &Session)->Result<Library,String>{
    let catalog: Catalog=body(send(app.http.get(format!("{API}/v1/books")).bearer_auth(&s.access)).await?).await?;
    let member:bool=body(send(app.http.post(format!("{AUTH}/rest/v1/rpc/scholar_has_library_access"))
        .header("apikey",&app.key).bearer_auth(&s.access).json(&json!({}))).await?).await?;
    Ok(Library {email:s.email.clone(),books:catalog.books,member})
}
#[tauri::command]
async fn login(app:State<'_,App>, email:String, password:String)->Result<Library,String>{
    let email=email.trim().to_lowercase();
    if !student(&email) || password.is_empty() {return Err("YTÜ öğrenci e-postası ve şifrenizi girin.".into());}
    if !app.key.starts_with("sb_publishable_") {return Err("Staging yapılandırması eksik. Geliştirme kılavuzuna bakın.".into());}
    let mut guard=app.session.lock().await;
    *guard=None;
    let response=send(app.http.post(format!("{AUTH}/auth/v1/token?grant_type=password"))
        .header("apikey",&app.key).json(&json!({"email":email,"password":password}))).await?;
    let token:Login=body(response).await?;
    let s=Session{access:token.access_token,email};
    let result=library(&app,&s).await?;
    *guard=Some(s);
    Ok(result)
}
#[tauri::command]
async fn refresh_library(app:State<'_,App>)->Result<Library,String>{
    let guard=app.session.lock().await;
    let s=guard.as_ref().ok_or("Önce giriş yapın.")?;
    library(&app,s).await
}
#[tauri::command]
async fn logout(app:State<'_,App>)->Result<(),String>{
    let mut guard=app.session.lock().await;
    if let Some(s)=guard.take(){
        let _=app.http.request(Method::POST,format!("{AUTH}/auth/v1/logout?scope=local"))
            .header("apikey",&app.key).bearer_auth(s.access).send().await;
    }
    Ok(())
}
fn main(){
    let http=Client::builder().timeout(Duration::from_secs(20)).redirect(reqwest::redirect::Policy::none()).build().expect("HTTP client");
    let key=option_env!("SCHOLAR_SUPABASE_PUBLISHABLE_KEY").unwrap_or("").to_owned();
    tauri::Builder::default().manage(App{http,key,session:Mutex::new(None)})
        .invoke_handler(tauri::generate_handler![login,refresh_library,logout])
        .run(tauri::generate_context!()).expect("Scholar desktop");
}
#[cfg(test)]
mod tests{
    use super::*;
    #[test]fn institution_domain(){
        assert!(student("a@STD.YILDIZ.EDU.TR"));
        for e in ["a@example.com","a@std.yildiz.edu.tr.evil","a@x@std.yildiz.edu.tr","@std.yildiz.edu.tr","a b@std.yildiz.edu.tr"]{assert!(!student(e));}
    }
}
