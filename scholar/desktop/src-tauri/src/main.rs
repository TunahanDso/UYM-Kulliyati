#![cfg_attr(not(debug_assertions), windows_subsystem = "windows")]
use reqwest::{Client, Method, Response};
use sha2::{Digest, Sha256};
use serde::{Deserialize, Serialize};
use serde_json::json;
use tauri::{State, Manager};
mod workspace;
use tokio::sync::Mutex;
use std::time::{Duration, Instant};

const AUTH: &str = "https://mdknugxofamcvjbxyhcy.supabase.co";
const API: &str = "https://uym-scholar-api-staging.oyuncunun61.workers.dev";
struct Session { access: String, refresh: String, email: String, account: String, renew_at: Instant }
struct App { http: Client, key: String, session: Mutex<Option<Session>> }
#[derive(Deserialize)]
struct Login { access_token: String, refresh_token: String, expires_in: u64, user: AuthUser }
#[derive(Deserialize)]
struct AuthUser { id: String }
impl Session {
    fn from_login(token: Login, email: String) -> Result<Self,String> {
        if token.access_token.is_empty() || token.refresh_token.is_empty() || token.expires_in == 0 || token.expires_in > 86400 || !valid_account(&token.user.id) {
            return Err("Geçersiz oturum yanıtı.".into());
        }
        Ok(Self { access: token.access_token, refresh: token.refresh_token, email, account: token.user.id,
            renew_at: Instant::now()+Duration::from_secs(token.expires_in.saturating_sub(60)) })
    }
}
fn valid_account(s:&str)->bool {
    s.len()==36 && s.bytes().enumerate().all(|(i,b)|if [8,13,18,23].contains(&i){b==b'-'}else{b.is_ascii_hexdigit()})
}
const EXPIRED: &str = "Oturum sona erdi. Yeniden giriş yapın.";
async fn renew(app:&App, slot:&mut Option<Session>) -> Result<(),String> {
    let s=slot.as_ref().ok_or(EXPIRED)?;
    if Instant::now()<s.renew_at {return Ok(());}
    let email=s.email.clone();
    let account=s.account.clone();
    let r=app.http.post(format!("{AUTH}/auth/v1/token?grant_type=refresh_token"))
        .header("apikey",&app.key).json(&json!({"refresh_token":&s.refresh})).send().await
        .map_err(|_|"Bağlantı kesildi. Yeniden deneyin.".to_string())?;
    if matches!(r.status().as_u16(),400|401|403|422) {
        *slot=None;
        return Err(EXPIRED.into());
    }
    let login:Login=body(status(r)?).await?;
    if login.user.id!=account { *slot=None; return Err(EXPIRED.into()); }
    *slot=Some(Session::from_login(login,email)?);
    Ok(())
}
#[derive(Serialize, Deserialize)]
struct Book { book_id: String, title: String }
#[derive(Deserialize)]
struct Catalog { books: Vec<Book> }
#[derive(Serialize, Deserialize, Clone)]
struct Profile { username: String, display_name: String }
#[derive(Serialize,Deserialize)]
struct EditorialChapter { number:u32, title:String, status:String, included:bool }
#[derive(Serialize,Deserialize)]
struct EditorialBook {
    book_id:String,title:String,source_commit:String,chapters:Vec<EditorialChapter>,observed_at:String,
    preview_version:Option<String>,preview_source_commit:Option<String>,preview_pages:Option<u32>,preview_chapters:Option<u32>
}
fn valid_commit(s:&str)->bool{s.len()==40&&s.bytes().all(|b|b.is_ascii_digit()||(b'a'..=b'f').contains(&b))}
fn valid_editorial(b:&EditorialBook)->bool{
    valid_book(&b.book_id)&&valid_commit(&b.source_commit)&&!b.title.trim().is_empty()&&b.title.chars().count()<=300&&
    !b.chapters.is_empty()&&b.chapters.len()<=100&&b.chapters.iter().enumerate().all(|(i,c)|c.number==i as u32+1&&!c.title.trim().is_empty()&&c.title.chars().count()<=300&&matches!(c.status.as_str(),"draft"|"planned")&&(!c.included||c.status=="draft"))&&
    b.chapters.iter().skip_while(|c|c.included).all(|c|!c.included)&&
    match (&b.preview_version,&b.preview_source_commit,b.preview_pages,b.preview_chapters){
      (None,None,None,None)=>true,
      (Some(v),Some(s),Some(p),Some(n))=>v.len()<=32&&v.starts_with("0.")&&v.split('.').count()==3&&v.split('.').all(|x|!x.is_empty()&&x.bytes().all(|b|b.is_ascii_digit()))&&valid_commit(s)&&(1..=100000).contains(&p)&&(1..=100).contains(&n),
      _=>false
    }
}
async fn editorial_catalog(app:&App,s:&Session)->Result<Vec<EditorialBook>,String>{
    let mut response=send(app.http.get(format!("{AUTH}/rest/v1/scholar_editorial_catalog?select=book_id,title,source_commit,chapters,observed_at,preview_version,preview_source_commit,preview_pages,preview_chapters&order=book_id&limit=50"))
       .header("apikey",&app.key).bearer_auth(&s.access)).await?;
    let mut raw=Vec::new();const LIMIT:usize=4_000_000;
    if response.content_length().is_some_and(|n|n>LIMIT as u64){return Err("Katalog boyutu geçersiz.".into())}
    while let Some(chunk)=response.chunk().await.map_err(|_|"Katalog okunamadı.")?{
        if chunk.len()>LIMIT.saturating_sub(raw.len()){return Err("Katalog boyutu geçersiz.".into())}
        raw.extend_from_slice(&chunk);
    }
    let rows:Vec<EditorialBook>=serde_json::from_slice(&raw).map_err(|_|"Katalog biçimi geçersiz.")?;
    if rows.len()>50||!rows.iter().all(valid_editorial)||rows.windows(2).any(|w|w[0].book_id>=w[1].book_id){return Err("Katalog içeriği geçersiz.".into())}
    Ok(rows)
}
#[derive(Serialize,Deserialize)]
struct NewsItem {event_key:String,category:String,title:String,body:String,book_id:Option<String>,created_at:String}
async fn news_feed(app:&App,s:&Session)->Result<Vec<NewsItem>,String>{
    let mut response=send(app.http.get(format!("{AUTH}/rest/v1/scholar_news?select=event_key,category,title,body,book_id,created_at&order=created_at.desc,event_key.desc&limit=200"))
       .header("apikey",&app.key).bearer_auth(&s.access)).await?;
    let mut raw=Vec::new();const LIMIT:usize=2_000_000;
    while let Some(chunk)=response.chunk().await.map_err(|_|"Bildirimler okunamadı.")?{
        if chunk.len()>LIMIT.saturating_sub(raw.len()){return Err("Bildirim boyutu geçersiz.".into())}
        raw.extend_from_slice(&chunk);
    }
    let rows:Vec<NewsItem>=serde_json::from_slice(&raw).map_err(|_|"Bildirim biçimi geçersiz.")?;
    if rows.len()>200||rows.iter().any(|n|n.event_key.is_empty()||n.event_key.len()>800||n.title.chars().count()>360||n.body.chars().count()>4000||!matches!(n.category.as_str(),"planning"|"writing"|"publication"|"application"|"announcement")||n.created_at.len()>64||n.book_id.as_ref().is_some_and(|b|!valid_catalog_id(b))){return Err("Bildirim içeriği geçersiz.".into())}
    Ok(rows)
}
#[derive(Serialize,Deserialize)]
struct PlannedBook {book_id:String,title:String,department:Option<String>,category:Option<String>}
fn valid_catalog_id(id:&str)->bool{id.len()==7&&id.starts_with("UYM-")&&id[4..].bytes().all(|b|b.is_ascii_digit())&&id!="UYM-000"}
async fn planned_books(app:&App,s:&Session)->Result<Vec<PlannedBook>,String>{
 let mut response=send(app.http.get(format!("{AUTH}/rest/v1/scholar_planned_books?select=book_id,title,department,category&order=book_id&limit=999"))
  .header("apikey",&app.key).bearer_auth(&s.access)).await?;
 let mut raw=Vec::new();const LIMIT:usize=2_000_000;
 while let Some(chunk)=response.chunk().await.map_err(|_|"Kitap planı okunamadı.")?{if chunk.len()>LIMIT.saturating_sub(raw.len()){return Err("Plan boyutu geçersiz.".into())}raw.extend_from_slice(&chunk);}
 let rows:Vec<PlannedBook>=serde_json::from_slice(&raw).map_err(|_|"Plan biçimi geçersiz.")?;
 if rows.len()>999||rows.iter().any(|b|!valid_catalog_id(&b.book_id)||b.title.trim().is_empty()||b.title.chars().count()>300||b.department.as_ref().is_some_and(|v|v.len()>64)||b.category.as_ref().is_some_and(|v|v.len()>64))||rows.windows(2).any(|w|w[0].book_id>=w[1].book_id){return Err("Plan içeriği geçersiz.".into())}
 Ok(rows)
}
#[derive(Serialize)]
struct Library { email: String, books: Vec<Book>, member: bool, profile: Option<Profile>, editorial:Vec<EditorialBook>, editorial_online:bool, news:Vec<NewsItem>, news_online:bool, planned:Vec<PlannedBook>, planned_online:bool }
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
    let editorial_result=editorial_catalog(app,s).await;
    let news_result=news_feed(app,s).await;
    let plan_result=planned_books(app,s).await;
    let planned_online=plan_result.is_ok();
    let planned=plan_result.unwrap_or_default();
    let news_online=news_result.is_ok();
    let news=news_result.unwrap_or_default();
    let editorial_online=editorial_result.is_ok();
    let editorial=editorial_result.unwrap_or_default();
    Ok(Library {email:s.email.clone(),books:catalog.books,member,profile,editorial,editorial_online,news,news_online,planned,planned_online})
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
    let mut payload=Vec::with_capacity(64+bytes.len());
    payload.extend_from_slice(release.sha256.as_bytes());
    payload.extend_from_slice(&bytes);
    Ok(tauri::ipc::Response::new(payload))
}
#[tauri::command]
async fn read_living_package(app:State<'_,App>,book_id:String,release:String)->Result<Option<serde_json::Value>,String>{
    if !valid_book(&book_id)||!valid_release(&release){return Err("Geçersiz kitap paketi.".into());}
    let mut guard=app.session.lock().await;
    renew(&app,&mut guard).await?;
    let s=guard.as_ref().ok_or(EXPIRED)?;
    let mut r=app.http.get(format!("{API}/v1/books/{book_id}/living/{release}")).bearer_auth(&s.access).send().await.map_err(|_|"Kitap paketi alınamadı.".to_string())?;
    if r.status().as_u16()==404{return Ok(None);}
    if !r.status().is_success()||r.headers().get("x-scholar-release").and_then(|v|v.to_str().ok())!=Some(release.as_str()){return Err("Kitap paketi erişilemedi.".into());}
    let hash=r.headers().get("x-scholar-sha256").and_then(|v|v.to_str().ok()).filter(|x|valid_release(x)).ok_or("Paket doğrulama bilgisi eksik.")?.to_owned();
    let size=r.content_length().filter(|n|*n>0&&*n<=2*1024*1024).ok_or("Paket boyutu geçersiz.")?;
    let mut data=Vec::with_capacity(size as usize);
    while let Some(chunk)=r.chunk().await.map_err(|_|"Paket aktarımı kesildi.")?{
        if (data.len() as u64).saturating_add(chunk.len() as u64)>size{return Err("Paket boyutu geçersiz.".into());}
        data.extend_from_slice(&chunk);
    }
    if data.len() as u64!=size||format!("{:x}",Sha256::digest(&data))!=hash{return Err("Paket bütünlük denetimi başarısız.".into());}
    let m:serde_json::Value=serde_json::from_slice(&data).map_err(|_|"Paket okunamadı.")?;
    if m.get("book_id").and_then(|x|x.as_str())!=Some(book_id.as_str())||m.get("pdf_sha256").and_then(|x|x.as_str())!=Some(release.as_str())||m.get("schema_version").and_then(|x|x.as_u64())!=Some(1){return Err("Paket sürümü eşleşmiyor.".into());}
    Ok(Some(m))
}
#[tauri::command]
async fn read_living_asset(app:State<'_,App>,book_id:String,release:String,sha:String)->Result<tauri::ipc::Response,String>{
    if !valid_book(&book_id)||!valid_release(&release)||!valid_release(&sha){return Err("Geçersiz kaynak kimliği.".into());}
    let mut guard=app.session.lock().await;
    renew(&app,&mut guard).await?;
    let s=guard.as_ref().ok_or(EXPIRED)?;
    let mut r=send(app.http.get(format!("{API}/v1/books/{book_id}/living/{release}/assets/{sha}")).bearer_auth(&s.access)).await?;
    let size=r.content_length().filter(|n|*n>0&&*n<=MAX_PDF).ok_or("Kaynak boyutu geçersiz.")?;
    if r.headers().get("x-scholar-release").and_then(|v|v.to_str().ok())!=Some(release.as_str())||r.headers().get("x-scholar-sha256").and_then(|v|v.to_str().ok())!=Some(sha.as_str()){return Err("Kaynak sürümü geçersiz.".into());}
    let mut data=Vec::with_capacity(size as usize);
    while let Some(chunk)=r.chunk().await.map_err(|_|"Kaynak aktarımı kesildi.")?{
        if (data.len() as u64).saturating_add(chunk.len() as u64)>size{return Err("Kaynak boyutu geçersiz.".into());}
        data.extend_from_slice(&chunk);
    }
    if data.len() as u64!=size||format!("{:x}",Sha256::digest(&data))!=sha{return Err("Kaynak bütünlük denetimi başarısız.".into());}
    Ok(tauri::ipc::Response::new(data))
}

fn valid_release(r:&str)->bool {r.len()==64&&r.bytes().all(|b|b.is_ascii_digit()||(b'a'..=b'f').contains(&b))}
fn workspace_db(handle:&tauri::AppHandle)->Result<rusqlite::Connection,String>{
    let root=handle.path().app_local_data_dir().map_err(|_|"Yerel veri konumu bulunamadı.".to_string())?;
    std::fs::create_dir_all(&root).map_err(|_|"Yerel veri dizini oluşturulamadı.".to_string())?;
    workspace::open(&root.join("study-v1.sqlite3")).map_err(|_|"Çalışma veritabanı açılamadı.".to_string())
}
#[tauri::command]
async fn load_study(handle:tauri::AppHandle,app:State<'_,App>,book_id:String,release:String)->Result<workspace::Study,String>{
    if !valid_book(&book_id)||!valid_release(&release){return Err("Geçersiz çalışma kimliği.".into());}
    let mut guard=app.session.lock().await;
    renew(&app,&mut guard).await?;
    let s=guard.as_ref().ok_or(EXPIRED)?;
    let db=workspace_db(&handle)?;
    workspace::load(&db,&s.account,&book_id,&release).map_err(|_|"Çalışma alanı okunamadı.".into())
}
#[tauri::command]
async fn save_study(handle:tauri::AppHandle,app:State<'_,App>,book_id:String,release:String,page:u32,kind:String,enabled:Option<bool>,text:Option<String>,x:Option<f64>,y:Option<f64>)->Result<workspace::Study,String>{
    if !valid_book(&book_id)||!valid_release(&release)||!(1..=100000).contains(&page){return Err("Geçersiz çalışma kaydı.".into());}
    let mut guard=app.session.lock().await;
    // Keep local study edits available during transient network failure until session expiry.
    let s=guard.as_mut().ok_or(EXPIRED)?;
    if Instant::now()>=s.renew_at {renew(&app,&mut guard).await?;}
    let s=guard.as_ref().ok_or(EXPIRED)?;
    let db=workspace_db(&handle)?;
    match kind.as_str(){
      "position"=>workspace::position(&db,&s.account,&book_id,&release,page),
      "bookmark"=>workspace::bookmark(&db,&s.account,&book_id,&release,page,enabled.ok_or("Yer imi durumu eksik.")?),
      "note"=>{let text=text.ok_or("Not metni eksik.")?;if text.chars().count()>4000{return Err("Not en fazla 4000 karakter olabilir.".into());}let anchor=match (x,y){(None,None)=>None,(Some(x),Some(y)) if (0.0..=1.0).contains(&x)&&(0.0..=1.0).contains(&y)=>Some((x,y)),_=>return Err("Geçersiz sayfa konumu.".into())};workspace::note(&db,&s.account,&book_id,&release,page,&text,anchor)},
      _=>return Err("Bilinmeyen çalışma işlemi.".into())
    }.map_err(|_|"Çalışma kaydı yazılamadı.".to_string())?;
    workspace::load(&db,&s.account,&book_id,&release).map_err(|_|"Çalışma alanı okunamadı.".into())
}
#[tauri::command]
async fn load_plans(handle:tauri::AppHandle,app:State<'_,App>)->Result<Vec<workspace::Plan>,String>{
    let mut guard=app.session.lock().await;
    renew(&app,&mut guard).await?;
    let s=guard.as_ref().ok_or(EXPIRED)?;
    let db=workspace_db(&handle)?;
    workspace::plans(&db,&s.account).map_err(|_|"Takvim okunamadı.".into())
}
#[tauri::command]
async fn change_plan(handle:tauri::AppHandle,app:State<'_,App>,kind:String,id:Option<i64>,title:Option<String>,due_ms:Option<i64>,reminder:Option<bool>)->Result<Vec<workspace::Plan>,String>{
    let mut guard=app.session.lock().await;
    renew(&app,&mut guard).await?;
    let s=guard.as_ref().ok_or(EXPIRED)?;
    let db=workspace_db(&handle)?;
    if kind=="add" {
        let title=title.unwrap_or_default();let title=title.trim();let due=due_ms.unwrap_or(0);
        if title.is_empty()||title.chars().count()>200||due<=0||due>4102444800000{return Err("Geçersiz plan bilgisi.".into());}
        if workspace::plans(&db,&s.account).map_err(|_|"Takvim okunamadı.".to_string())?.len()>=1000{return Err("Takvim kayıt sınırına ulaşıldı.".into());}
        workspace::plan_add(&db,&s.account,title,due,reminder.unwrap_or(false))
    } else {
        let id=id.filter(|v|*v>0).ok_or("Geçersiz plan kimliği.")?;
        workspace::plan_action(&db,&s.account,id,&kind)
    }.map_err(|_|"Takvim kaydedilemedi.".to_string())?;
    workspace::plans(&db,&s.account).map_err(|_|"Takvim okunamadı.".into())
}
#[tauri::command]
async fn load_notebook(handle:tauri::AppHandle,app:State<'_,App>)->Result<Vec<workspace::Notebook>,String>{
    let mut guard=app.session.lock().await;
    renew(&app,&mut guard).await?;
    let s=guard.as_ref().ok_or(EXPIRED)?;
    let db=workspace_db(&handle)?;
    workspace::notebooks(&db,&s.account).map_err(|_|"Not defteri okunamadı.".into())
}
#[tauri::command]
async fn load_page_notes(handle:tauri::AppHandle,app:State<'_,App>)->Result<Vec<workspace::PageNote>,String>{
    let mut guard=app.session.lock().await;
    renew(&app,&mut guard).await?;
    let s=guard.as_ref().ok_or(EXPIRED)?;
    let db=workspace_db(&handle)?;
    workspace::page_notes(&db,&s.account).map_err(|_|"Sayfa notları okunamadı.".into())
}
#[tauri::command]
async fn save_notebook(handle:tauri::AppHandle,app:State<'_,App>,id:Option<i64>,title:String,body:String,formula:String)->Result<i64,String>{
    let title=title.trim();
    if title.is_empty()||title.chars().count()>160||body.chars().count()>24000||formula.chars().count()>2000||id.is_some_and(|n|n<=0){return Err("Geçersiz not defteri kaydı.".into());}
    let mut guard=app.session.lock().await;
    renew(&app,&mut guard).await?;
    let s=guard.as_ref().ok_or(EXPIRED)?;
    let db=workspace_db(&handle)?;
    let now=std::time::SystemTime::now().duration_since(std::time::UNIX_EPOCH).map_err(|_|"Sistem saati geçersiz.")?.as_millis() as i64;
    workspace::notebook_save(&db,&s.account,id,title,&body,&formula,now).map_err(|_|"Not kaydedilemedi; kayıt sınırını kontrol et.".into())
}
#[tauri::command]
async fn delete_notebook(handle:tauri::AppHandle,app:State<'_,App>,id:i64)->Result<(),String>{
    let mut guard=app.session.lock().await;
    renew(&app,&mut guard).await?;
    let s=guard.as_ref().ok_or(EXPIRED)?;
    let db=workspace_db(&handle)?;
    workspace::notebook_delete(&db,&s.account,id).map_err(|_|"Not silinemedi.".into())
}
#[tauri::command]
async fn load_markup(handle:tauri::AppHandle,app:State<'_,App>,book_id:String,release:String,page:u32)->Result<Vec<workspace::Mark>,String>{
    if !valid_book(&book_id)||!valid_release(&release)||!(1..=100000).contains(&page){return Err("Geçersiz sayfa.".into());}
    let mut guard=app.session.lock().await;
    renew(&app,&mut guard).await?;
    let s=guard.as_ref().ok_or(EXPIRED)?;
    let db=workspace_db(&handle)?;
    workspace::markup_load(&db,&s.account,&book_id,&release,page).map_err(|_|"Sayfa işaretleri okunamadı.".into())
}
#[tauri::command]
async fn save_markup(handle:tauri::AppHandle,app:State<'_,App>,book_id:String,release:String,page:u32,marks:Vec<workspace::Mark>)->Result<(),String>{
    if !valid_book(&book_id)||!valid_release(&release)||!(1..=100000).contains(&page)||!workspace::valid_marks(&marks){return Err("Geçersiz veya fazla sayfa işareti.".into());}
    let mut guard=app.session.lock().await;
    renew(&app,&mut guard).await?;
    let s=guard.as_ref().ok_or(EXPIRED)?;
    let db=workspace_db(&handle)?;
    workspace::markup_save(&db,&s.account,&book_id,&release,page,&marks).map_err(|_|"Sayfa işaretleri kaydedilemedi.".into())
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
// Release endpoint and verification key are embedded only in the signed installer.
fn updater_enabled()->bool {option_env!("SCHOLAR_UPDATER_ENABLED")==Some("1")}
#[derive(serde::Serialize)]
struct UpdateStatus {enabled:bool,current:String,available:Option<String>,notes:Option<String>}
#[tauri::command]
async fn check_update(handle:tauri::AppHandle)->Result<UpdateStatus,String>{
    use tauri_plugin_updater::UpdaterExt;
    let current=handle.package_info().version.to_string();
    if !updater_enabled(){return Ok(UpdateStatus{enabled:false,current,available:None,notes:None});}
    let update=handle.updater().map_err(|_|"Güncelleme yapılandırması geçersiz.")?.check().await.map_err(|_|"Güncelleme sunucusuna ulaşılamadı veya sürüm bilgisi geçersiz.")?;
    Ok(UpdateStatus{enabled:true,current,available:update.as_ref().map(|u|u.version.to_string()),notes:update.and_then(|u|u.body)})
}
static INSTALLING:std::sync::atomic::AtomicBool=std::sync::atomic::AtomicBool::new(false);
#[tauri::command]
async fn install_update(handle:tauri::AppHandle,expected:String,progress:tauri::ipc::Channel<u64>)->Result<(),String>{
    use tauri_plugin_updater::UpdaterExt;
    use std::sync::atomic::Ordering;
    if !updater_enabled(){return Err("Bu iç test sürümünde güncelleme kanalı etkin değil.".into());}
    if INSTALLING.swap(true,Ordering::AcqRel){return Err("Güncelleme zaten sürüyor.".into());}
    struct Reset;
    impl Drop for Reset{fn drop(&mut self){INSTALLING.store(false,std::sync::atomic::Ordering::Release);}}
    let _reset=Reset;
    let update=handle.updater().map_err(|_|"Güncelleme yapılandırması geçersiz.")?.check().await.map_err(|_|"Güncelleme kontrolü başarısız.")?.ok_or("Yeni sürüm bulunamadı.")?;
    if update.version.to_string()!=expected{return Err("Sürüm değişti; tekrar kontrol et.".into());}
    let mut received=0u64;
    update.download_and_install(|chunk,_total|{received=received.saturating_add(chunk as u64);let _=progress.send(received);},||{}).await.map_err(|_|"Güncelleme indirilemedi, imza doğrulanamadı veya kurulum başlatılamadı.".into())
}
fn main(){
    let http=Client::builder().timeout(Duration::from_secs(20)).redirect(reqwest::redirect::Policy::none()).build().expect("HTTP client");
    let key=option_env!("SCHOLAR_SUPABASE_PUBLISHABLE_KEY").unwrap_or("").to_owned();
    let mut builder=tauri::Builder::default();
    if updater_enabled(){builder=builder.plugin(tauri_plugin_updater::Builder::new().build());}
    builder.manage(App{http,key,session:Mutex::new(None)})
        .invoke_handler(tauri::generate_handler![login,signup,confirm_signup,request_recovery,complete_recovery,save_profile,refresh_library,read_book,read_living_package,read_living_asset,load_study,save_study,load_plans,change_plan,load_notebook,load_page_notes,save_notebook,delete_notebook,check_update,install_update,load_markup,save_markup,logout])
        .run(tauri::generate_context!()).expect("Scholar desktop");
}
#[cfg(test)]
mod tests{
    use super::*;
    #[test]fn book_validation(){for b in ["UYM-001","UYM-050"]{assert!(valid_book(b));}for b in ["UYM-000","UYM-051","../x","UYM-1","UYM-001?x"]{assert!(!valid_book(b));}}
    #[test]fn session_expiry(){
        let s=Session::from_login(Login{access_token:"a".into(),refresh_token:"b".into(),expires_in:3600,user:AuthUser{id:"00000000-0000-0000-0000-000000000001".into()}},"a@std.yildiz.edu.tr".into()).unwrap();
        assert!(s.renew_at>Instant::now()+Duration::from_secs(3500));
        let s=Session::from_login(Login{access_token:"a".into(),refresh_token:"b".into(),expires_in:10,user:AuthUser{id:"00000000-0000-0000-0000-000000000001".into()}},"a@std.yildiz.edu.tr".into()).unwrap();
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
