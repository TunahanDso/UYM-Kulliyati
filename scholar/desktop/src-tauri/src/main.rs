#![cfg_attr(not(debug_assertions), windows_subsystem = "windows")]
use reqwest::{Client, Method, Response};
use sha2::{Digest, Sha256};
use serde::{Deserialize, Serialize};
use serde_json::json;
use tauri::{State, Manager};
mod workspace;
mod cloud_backup;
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
    let mut payload=Vec::with_capacity(64+bytes.len());
    payload.extend_from_slice(release.sha256.as_bytes());
    payload.extend_from_slice(&bytes);
    Ok(tauri::ipc::Response::new(payload))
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
// Explicit Cloud backup actions. Payload and bearer tokens stay in native Rust.
#[derive(Deserialize)]
struct CloudRow { revision:u64, updated_at:String, payload:Option<cloud_backup::Backup> }
#[derive(Serialize)]
struct CloudPreview { summary:cloud_backup::Summary, digest:String }
#[derive(Serialize)]
struct CloudRemote { revision:u64, updated_at:String, backup:Option<CloudPreview> }
#[derive(Serialize)]
struct CloudOverview { local:CloudPreview, remote:Option<CloudRemote> }
fn cloud_preview(b:&cloud_backup::Backup)->Result<CloudPreview,String>{
    let summary=b.validate()?;
    let raw=serde_json::to_vec(b).map_err(|_|"Yedek kodlanamadı.")?;
    Ok(CloudPreview{summary,digest:format!("{:x}",Sha256::digest(raw))})
}
fn cloud_session<'a>(slot:&'a Option<Session>,email:&str)->Result<&'a Session,String>{
    let s=slot.as_ref().ok_or(EXPIRED)?;
    if s.email!=email{return Err("Hesap değişti. İşlemi yeniden başlat.".into())}
    Ok(s)
}
async fn cloud_body<T:serde::de::DeserializeOwned>(mut r:Response,limit:usize)->Result<T,String>{
    if r.content_length().is_some_and(|n|n>limit as u64){return Err("Bulut yanıtı boyut sınırını aştı.".into())}
    let mut raw=Vec::new();
    while let Some(chunk)=r.chunk().await.map_err(|_|"Bulut yanıtı okunamadı.")?{
        if chunk.len()>limit.saturating_sub(raw.len()){return Err("Bulut yanıtı boyut sınırını aştı.".into())}
        raw.extend_from_slice(&chunk);
    }
    serde_json::from_slice(&raw).map_err(|_|"Bulut yanıtı geçersiz.".into())
}
async fn cloud_get(app:&App,s:&Session)->Result<Option<CloudRow>,String>{
    let r=app.http.get(format!("{AUTH}/rest/v1/scholar_cloud_backup"))
        .query(&[("select","revision,updated_at,payload"),("user_id",&format!("eq.{}",s.account)),("limit","1")])
        .header("apikey",&app.key).bearer_auth(&s.access).send().await.map_err(|_|"Bulut sunucusuna ulaşılamadı.")?;
    if r.status().as_u16()==404{return Err("Scholar Cloud sunucu kurulumu henüz etkin değil.".into())}
    let mut rows:Vec<CloudRow>=cloud_body(status(r)?,2_200_000).await?;
    if rows.len()>1||rows.iter().any(|r|r.revision==0||r.revision>=9_007_199_254_740_991||r.updated_at.len()>64){return Err("Bulut sürüm bilgisi geçersiz.".into())}
    Ok(rows.pop())
}
async fn cloud_put(app:&App,s:&Session,expected:u64,payload:Option<&cloud_backup::Backup>)->Result<u64,String>{
    if expected>=9_007_199_254_740_990{return Err("Bulut sürümü geçersiz.".into())}
    let r=app.http.post(format!("{AUTH}/rest/v1/rpc/scholar_cloud_put"))
        .header("apikey",&app.key).bearer_auth(&s.access).json(&json!({"p_expected":expected,"p_payload":payload}))
        .send().await.map_err(|_|"Bulut sonucu doğrulanamadı; tekrar işlem yapmadan önce yenile.")?;
    let rev:Option<u64>=cloud_body(status(r)?,128).await?;
    match rev{Some(n) if n==expected+1=>Ok(n),None=>Err("Başka bir cihaz yedeği değiştirdi. Yenile ve tekrar incele.".into()),_=>Err("Bulut sonucu doğrulanamadı; yeniden kontrol et.".into())}
}
#[tauri::command]
async fn cloud_overview(handle:tauri::AppHandle,app:State<'_,App>,email:String)->Result<CloudOverview,String>{
    let mut guard=app.session.lock().await;renew(&app,&mut guard).await?;
    let s=cloud_session(&guard,&email)?;
    let local={let db=workspace_db(&handle)?;cloud_preview(&cloud_backup::export(&db,&s.account)?)?};
    let remote=match cloud_get(&app,s).await?{
        Some(r)=>Some(CloudRemote{revision:r.revision,updated_at:r.updated_at,backup:r.payload.as_ref().map(cloud_preview).transpose()?}),
        None=>None
    };
    Ok(CloudOverview{local,remote})
}
#[tauri::command]
async fn cloud_upload(handle:tauri::AppHandle,app:State<'_,App>,email:String,expected:u64,digest:String)->Result<u64,String>{
    let mut guard=app.session.lock().await;renew(&app,&mut guard).await?;
    let s=cloud_session(&guard,&email)?;
    let backup={let db=workspace_db(&handle)?;cloud_backup::export(&db,&s.account)?};
    if cloud_preview(&backup)?.digest!=digest{return Err("Yerel çalışma alanı değişti. Yedeği yeniden incele.".into())}
    cloud_put(&app,s,expected,Some(&backup)).await
}
#[tauri::command]
async fn cloud_restore(handle:tauri::AppHandle,app:State<'_,App>,email:String,expected:u64,digest:String)->Result<cloud_backup::Summary,String>{
    let mut guard=app.session.lock().await;renew(&app,&mut guard).await?;
    let s=cloud_session(&guard,&email)?;
    let remote=cloud_get(&app,s).await?.ok_or("Bulut yedeği bulunamadı.")?;
    if remote.revision!=expected{return Err("Bulut yedeği değişti. Yeniden incele.".into())}
    let b=remote.payload.ok_or("Bulut yedeği silinmiş.")?;
    if cloud_preview(&b)?.digest!=digest{return Err("Bulut içeriği değişti. Yeniden incele.".into())}
    let db=workspace_db(&handle)?;
    cloud_backup::restore_empty(&db,&s.account,&b)
}
#[tauri::command]
async fn cloud_clear(app:State<'_,App>,email:String,expected:u64)->Result<u64,String>{
    if expected==0{return Err("Silinecek yedek yok.".into())}
    let mut guard=app.session.lock().await;renew(&app,&mut guard).await?;
    let s=cloud_session(&guard,&email)?;
    cloud_put(&app,s,expected,None).await
}
#[derive(Serialize)]
struct AdminStatus{configured:bool,eligible:bool,ready:bool}
#[derive(Serialize,Deserialize)]
struct AdminEntitlement{id:String,issuer:String,starts_at:String,ends_at:String,revoked_at:Option<String>}
#[derive(Serialize,Deserialize)]
struct AdminLookup{user_id:String,active:bool,entitlements:Vec<AdminEntitlement>}
async fn admin_rpc<T:serde::de::DeserializeOwned>(app:&App,s:&Session,name:&str,payload:serde_json::Value)->Result<T,String>{
    let r=app.http.post(format!("{AUTH}/rest/v1/rpc/{name}")).header("apikey",&app.key).bearer_auth(&s.access).json(&payload).send().await.map_err(|_|"Yönetim sunucusuna ulaşılamadı; işlem sonucunu yeniden denetle.")?;
    cloud_body(status(r)?,128_000).await
}
#[tauri::command]
async fn admin_status(app:State<'_,App>,email:String)->Result<AdminStatus,String>{
    let mut guard=app.session.lock().await;renew(&app,&mut guard).await?;
    let s=cloud_session(&guard,&email)?;
    let r=app.http.post(format!("{AUTH}/rest/v1/rpc/scholar_admin_eligible")).header("apikey",&app.key).bearer_auth(&s.access).json(&json!({})).send().await.map_err(|_|"Yönetim sunucusuna ulaşılamadı.")?;
    if r.status().as_u16()==404{return Ok(AdminStatus{configured:false,eligible:false,ready:false})}
    let eligible:bool=cloud_body(status(r)?,128).await?;
    let ready=if eligible{admin_rpc::<bool>(&app,s,"scholar_admin_ready",json!({})).await?}else{false};
    Ok(AdminStatus{configured:true,eligible,ready})
}
async fn admin_require(app:&App,s:&Session)->Result<(),String>{
    if !admin_rpc::<bool>(app,s,"scholar_admin_ready",json!({})).await?{return Err("Yönetici yetkisi ve AAL2 doğrulaması gerekli.".into())}Ok(())
}
#[tauri::command]
async fn admin_lookup(app:State<'_,App>,email:String,target_email:String)->Result<Option<AdminLookup>,String>{
    let target_email=target_email.trim().to_lowercase();
    if target_email.len()>254||!student(&target_email){return Err("Tam öğrenci e-posta adresi gerekli.".into())}
    let mut guard=app.session.lock().await;renew(&app,&mut guard).await?;
    let s=cloud_session(&guard,&email)?;admin_require(&app,s).await?;
    admin_rpc(&app,s,"scholar_admin_lookup",json!({"p_email":target_email})).await
}
#[tauri::command]
async fn admin_grant(app:State<'_,App>,email:String,target:String,days:u32,reason:String,request:String)->Result<String,String>{
    let reason=reason.trim();
    if !valid_account(&target)||!valid_account(&request)||!(1..=366).contains(&days)||!(3..=300).contains(&reason.chars().count()){return Err("Geçersiz üyelik talebi.".into())}
    let mut guard=app.session.lock().await;renew(&app,&mut guard).await?;
    let s=cloud_session(&guard,&email)?;admin_require(&app,s).await?;
    if target==s.account{return Err("Kendi hesabına yetki veremezsin.".into())}
    admin_rpc(&app,s,"scholar_admin_grant",json!({"p_target":target,"p_days":days,"p_reason":reason,"p_request":request})).await
}
#[tauri::command]
async fn admin_revoke(app:State<'_,App>,email:String,entitlement:String,reason:String,request:String)->Result<String,String>{
    let reason=reason.trim();
    if !valid_account(&entitlement)||!valid_account(&request)||!(3..=300).contains(&reason.chars().count()){return Err("Geçersiz üyelik iptal talebi.".into())}
    let mut guard=app.session.lock().await;renew(&app,&mut guard).await?;
    let s=cloud_session(&guard,&email)?;admin_require(&app,s).await?;
    admin_rpc(&app,s,"scholar_admin_revoke",json!({"p_entitlement":entitlement,"p_reason":reason,"p_request":request})).await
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
        .invoke_handler(tauri::generate_handler![login,signup,confirm_signup,request_recovery,complete_recovery,save_profile,refresh_library,read_book,load_study,save_study,load_plans,change_plan,load_notebook,load_page_notes,save_notebook,delete_notebook,check_update,install_update,load_markup,save_markup,cloud_overview,cloud_upload,cloud_restore,cloud_clear,admin_status,admin_lookup,admin_grant,admin_revoke,logout])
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
