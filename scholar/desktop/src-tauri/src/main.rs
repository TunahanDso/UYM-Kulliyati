#![cfg_attr(not(debug_assertions), windows_subsystem = "windows")]
use reqwest::{Client, Method, Response};
use sha2::{Digest, Sha256};
use serde::{Deserialize, Serialize};
use serde_json::json;
use tauri::State;
use tokio::sync::Mutex;
use std::time::{Duration, Instant};

const AUTH: &str = "https://mdknugxofamcvjbxyhcy.supabase.co";
const API: &str = "https://uym-scholar-api-staging.oyuncunun61.workers.dev";
struct Session { access: String, refresh: String, email: String, renew_at: Instant }
struct App { http: Client, key: String, session: Mutex<Option<Session>> }
#[derive(Deserialize)]
struct Login { access_token: String, refresh_token: String, expires_in: u64 }
impl Session {
    fn from_login(token: Login, email: String) -> Result<Self,String> {
        if token.access_token.is_empty() || token.refresh_token.is_empty() || token.expires_in == 0 || token.expires_in > 86400 {
            return Err("Geçersiz oturum yanıtı.".into());
        }
        Ok(Self { access: token.access_token, refresh: token.refresh_token, email,
            renew_at: Instant::now()+Duration::from_secs(token.expires_in.saturating_sub(60)) })
    }
}
const EXPIRED: &str = "Oturum sona erdi. Yeniden giriş yapın.";
async fn renew(app:&App, slot:&mut Option<Session>) -> Result<(),String> {
    let s=slot.as_ref().ok_or(EXPIRED)?;
    if Instant::now()<s.renew_at {return Ok(());}
    let email=s.email.clone();
    let r=app.http.post(format!("{AUTH}/auth/v1/token?grant_type=refresh_token"))
        .header("apikey",&app.key).json(&json!({"refresh_token":&s.refresh})).send().await
        .map_err(|_|"Bağlantı kesildi. Yeniden deneyin.".to_string())?;
    if matches!(r.status().as_u16(),400|401|403|422) {
        *slot=None;
        return Err(EXPIRED.into());
    }
    let login:Login=body(status(r)?).await?;
    *slot=Some(Session::from_login(login,email)?);
    Ok(())
}
#[derive(Serialize, Deserialize)]
struct Book { book_id: String, title: String }
#[derive(Deserialize)]
struct Catalog { books: Vec<Book> }
#[derive(Serialize, Deserialize, Clone)]
struct Profile { username: String, display_name: String }
#[derive(Serialize)]
struct Library { email: String, books: Vec<Book>, member: bool, profile: Option<Profile> }
fn password_valid(p: &str) -> bool {
    p.chars().count() >= 12 && p.len() <= 128 && p.chars().any(|c| c.is_ascii_uppercase())
    && p.chars().any(|c| c.is_ascii_lowercase()) && p.chars().any(|c| c.is_ascii_digit())
}
fn otp_valid(code: &str) -> bool { code.len()==6 && code.bytes().all(|b| b.is_ascii_digit()) }
fn configured(app: &App) -> Result<(),String> {
    if app.key.starts_with("sb_publishable_") { Ok(()) } else { Err("Staging yapılandırması eksik.".into()) }
}
async fn profile(app: &App, s: &Session) -> Result<Option<Profile>,String> {
    let mut rows:Vec<Profile>=body(send(app.http.get(format!("{AUTH}/rest/v1/scholar_profiles?select=username,display_name&limit=1"))
        .header("apikey",&app.key).bearer_auth(&s.access)).await?).await?;
    Ok(rows.pop())
}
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
    let profile=profile(app,s).await?;
    Ok(Library {email:s.email.clone(),books:catalog.books,member,profile})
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
    let s=Session::from_login(token,email)?;
    let result=library(&app,&s).await?;
    *guard=Some(s);
    Ok(result)
}
#[tauri::command]
async fn signup(app:State<'_,App>, email:String, password:String)->Result<(),String>{
    configured(&app)?;
    let email=email.trim().to_lowercase();
    if !student(&email)||!password_valid(&password){return Err("Geçerli öğrenci e-postası ve en az 12 karakterli güçlü şifre gerekli.".into());}
    send(app.http.post(format!("{AUTH}/auth/v1/signup")).header("apikey",&app.key)
        .json(&json!({"email":email,"password":password}))).await?;
    Ok(())
}
#[tauri::command]
async fn confirm_signup(app:State<'_,App>, email:String, code:String)->Result<Library,String>{
    configured(&app)?;
    let email=email.trim().to_lowercase();
    if !student(&email)||!otp_valid(&code){return Err("Altı haneli doğrulama kodunu girin.".into());}
    let mut guard=app.session.lock().await;
    *guard=None;
    let token:Login=body(send(app.http.post(format!("{AUTH}/auth/v1/verify")).header("apikey",&app.key)
        .json(&json!({"email":email,"token":code,"type":"email"}))).await?).await?;
    let s=Session::from_login(token,email)?;
    let result=library(&app,&s).await?;
    *guard=Some(s);
    Ok(result)
}
#[tauri::command]
async fn request_recovery(app:State<'_,App>, email:String)->Result<(),String>{
    configured(&app)?;
    let email=email.trim().to_lowercase();
    if !student(&email){return Err("YTÜ öğrenci e-postası gerekli.".into());}
    send(app.http.post(format!("{AUTH}/auth/v1/recover")).header("apikey",&app.key)
        .json(&json!({"email":email}))).await?;
    Ok(())
}
#[tauri::command]
async fn complete_recovery(app:State<'_,App>, email:String, code:String, password:String)->Result<(),String>{
    configured(&app)?;
    let email=email.trim().to_lowercase();
    if !student(&email)||!otp_valid(&code)||!password_valid(&password){return Err("Kod ve güçlü yeni şifre gerekli.".into());}
    let mut guard=app.session.lock().await;
    *guard=None;
    let recovery:Login=body(send(app.http.post(format!("{AUTH}/auth/v1/verify")).header("apikey",&app.key)
        .json(&json!({"email":email,"token":code,"type":"recovery"}))).await?).await?;
    let result=send(app.http.put(format!("{AUTH}/auth/v1/user")).header("apikey",&app.key)
        .bearer_auth(&recovery.access_token).json(&json!({"password":password}))).await;
    let _=app.http.post(format!("{AUTH}/auth/v1/logout?scope=local")).header("apikey",&app.key)
        .bearer_auth(&recovery.access_token).send().await;
    result.map(|_|())
}
#[tauri::command]
async fn save_profile(app:State<'_,App>, username:String, display_name:String)->Result<Library,String>{
    let username=username.trim().to_lowercase();
    let display_name=display_name.trim();
    if !(3..=32).contains(&username.len()) || !username.bytes().all(|b| b.is_ascii_lowercase()||b.is_ascii_digit()||b==b'_') ||
        !(1..=100).contains(&display_name.chars().count()){
        return Err("Kullanıcı adı 3–32 küçük harf, rakam veya alt çizgi; görünen ad 1–100 karakter olmalı.".into());
    }
    let mut guard=app.session.lock().await;
    renew(&app,&mut guard).await?;
    let s=guard.as_ref().ok_or(EXPIRED)?;
    let existing=profile(&app,s).await?;
    let request=if existing.is_some() {app.http.patch(format!("{AUTH}/rest/v1/scholar_profiles"))} else {app.http.post(format!("{AUTH}/rest/v1/scholar_profiles"))};
    let r=request.header("apikey",&app.key).bearer_auth(&s.access)
        .header("Prefer","return=minimal").json(&json!({"username":username,"display_name":display_name}))
        .send().await.map_err(|_|"Sunucuya bağlanılamadı.".to_string())?;
    if r.status().as_u16()==409 {return Err("Bu kullanıcı adı kullanılıyor.".into());}
    status(r)?;
    library(&app,s).await
}
#[tauri::command]
async fn refresh_library(app:State<'_,App>)->Result<Library,String>{
    let mut guard=app.session.lock().await;
    renew(&app,&mut guard).await?;
    let s=guard.as_ref().ok_or(EXPIRED)?;
    library(&app,s).await
}
#[derive(Deserialize)]
struct ReleaseIdentity { sha256: String, bytes: u64, version: String }
const MAX_PDF: u64 = 32 * 1024 * 1024;
fn valid_book(id:&str)->bool {
    let Some(digits)=id.strip_prefix("UYM-") else {return false;};
    digits.len()==3 && digits.bytes().all(|b|b.is_ascii_digit()) && digits.parse::<u32>().is_ok_and(|n|(1..=50).contains(&n))
}
#[tauri::command]
async fn read_book(app:State<'_,App>, book_id:String)->Result<tauri::ipc::Response,String>{
    if !valid_book(&book_id){return Err("Geçersiz kitap kimliği.".into());}
    let mut guard=app.session.lock().await;
    renew(&app,&mut guard).await?;
    let s=guard.as_ref().ok_or(EXPIRED)?;
    // RLS returns only currently readable, active releases; Worker independently authorizes GET.
    let rows:Vec<ReleaseIdentity>=body(send(app.http.get(format!("{AUTH}/rest/v1/scholar_releases"))
        .query(&[("select","sha256,bytes,version"),("book_id",&format!("eq.{book_id}")),("active","eq.true")])
        .header("apikey",&app.key).bearer_auth(&s.access)).await?).await?;
    if rows.len()!=1{return Err("Bu kitap için aktif erişim yetkiniz yok.".into());}
    let release=&rows[0];
    if release.bytes==0 || release.bytes>MAX_PDF {return Err("Bu önizleme sürümünün 32 MiB kitap sınırı aşıldı.".into());}
    let mut r=send(app.http.get(format!("{API}/v1/books/{book_id}/pdf")).bearer_auth(&s.access)).await?;
    if r.status().as_u16()!=200 || r.content_length()!=Some(release.bytes) ||
        r.headers().get("x-scholar-release").and_then(|v|v.to_str().ok())!=Some(release.version.as_str()) {
        return Err("Kitap sürümü değişti veya yanıt boyutu geçersiz. Yeniden deneyin.".into());
    }
    let mut bytes=Vec::with_capacity(release.bytes as usize);
    while let Some(chunk)=r.chunk().await.map_err(|_|"Kitap aktarımı kesildi.".to_string())? {
        if (bytes.len() as u64).saturating_add(chunk.len() as u64)>release.bytes {return Err("Kitap boyutu geçersiz.".into());}
        bytes.extend_from_slice(&chunk);
    }
    if bytes.len() as u64 != release.bytes || !bytes.starts_with(b"%PDF-") ||
        format!("{:x}",Sha256::digest(&bytes))!=release.sha256 {
        return Err("Kitap bütünlük denetimi başarısız.".into());
    }
    Ok(tauri::ipc::Response::new(bytes))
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
        .invoke_handler(tauri::generate_handler![login,signup,confirm_signup,request_recovery,complete_recovery,save_profile,refresh_library,read_book,logout])
        .run(tauri::generate_context!()).expect("Scholar desktop");
}
#[cfg(test)]
mod tests{
    use super::*;
    #[test]fn book_validation(){for b in ["UYM-001","UYM-050"]{assert!(valid_book(b));}for b in ["UYM-000","UYM-051","../x","UYM-1","UYM-001?x"]{assert!(!valid_book(b));}}
    #[test]fn session_expiry(){
        let s=Session::from_login(Login{access_token:"a".into(),refresh_token:"b".into(),expires_in:3600},"a@std.yildiz.edu.tr".into()).unwrap();
        assert!(s.renew_at>Instant::now()+Duration::from_secs(3500));
        let s=Session::from_login(Login{access_token:"a".into(),refresh_token:"b".into(),expires_in:10},"a@std.yildiz.edu.tr".into()).unwrap();
        assert!(s.renew_at<=Instant::now());
    }
    #[test]fn credential_validation(){
        assert!(password_valid("ScholarTest123"));
        assert!(!password_valid("short1A"));
        assert!(!password_valid("longlowercase123"));
        assert!(otp_valid("012345"));
        assert!(!otp_valid("12345x"));
    }
    #[test]fn institution_domain(){
        assert!(student("a@STD.YILDIZ.EDU.TR"));
        for e in ["a@example.com","a@std.yildiz.edu.tr.evil","a@x@std.yildiz.edu.tr","@std.yildiz.edu.tr","a b@std.yildiz.edu.tr"]{assert!(!student(e));}
    }
}
