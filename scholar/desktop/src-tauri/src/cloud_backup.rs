//! Explicit local snapshot contract. Never reads credentials, PDFs, or another account.
use crate::workspace::{self,Mark};
use rusqlite::{params,Connection,Row};
use serde::{Deserialize,Serialize};
use std::collections::HashSet;
const MAX_BYTES:usize=1_500_000;
const MAX_ROWS:usize=5000;
type Result<T>=std::result::Result<T,String>;
fn db_error(_:rusqlite::Error)->String{"Yerel yedek verisi okunamadı veya yazılamadı.".into()}
#[derive(Serialize,Deserialize,Debug,PartialEq)]
#[serde(deny_unknown_fields)]
pub struct Location{book:String,release:String,page:u32}
#[derive(Serialize,Deserialize,Debug,PartialEq)]
#[serde(deny_unknown_fields)]
struct Note{book:String,release:String,page:u32,text:String,x:Option<f64>,y:Option<f64>}
#[derive(Serialize,Deserialize,Debug,PartialEq)]
#[serde(deny_unknown_fields)]
struct Markup{book:String,release:String,page:u32,marks:Vec<Mark>}
#[derive(Serialize,Deserialize,Debug,PartialEq)]
#[serde(deny_unknown_fields)]
struct Plan{title:String,due_ms:i64,reminder:bool,done:bool}
#[derive(Serialize,Deserialize,Debug,PartialEq)]
#[serde(deny_unknown_fields)]
struct Notebook{title:String,body:String,formula:String,updated_ms:i64}
#[derive(Serialize,Deserialize,Debug,PartialEq)]
#[serde(deny_unknown_fields)]
pub struct Backup{format:u32,reading:Vec<Location>,bookmarks:Vec<Location>,notes:Vec<Note>,markup:Vec<Markup>,planner:Vec<Plan>,notebook:Vec<Notebook>}
#[derive(Serialize,Debug,PartialEq)]
pub struct Summary{pub reading:usize,pub bookmarks:usize,pub notes:usize,pub markup:usize,pub planner:usize,pub notebook:usize,pub bytes:usize}
fn valid_location(b:&str,r:&str,p:u32)->bool{
 b.len()==7&&b.starts_with("UYM-")&&b.as_bytes()[4..].iter().all(u8::is_ascii_digit)&&b[4..].parse::<u32>().is_ok_and(|n|(1..=50).contains(&n))
 &&r.len()==64&&r.bytes().all(|x|x.is_ascii_digit()||(b'a'..=b'f').contains(&x))&&(1..=100000).contains(&p)
}
fn text_ok(s:&str,max:usize,nonempty:bool)->bool{(!nonempty||!s.trim().is_empty())&&s.chars().count()<=max}
fn collect<T:Serialize>(db:&Connection,account:&str,sql:&str,map:impl FnMut(&Row<'_>)->rusqlite::Result<T>,budget:&mut usize)->Result<Vec<T>>{
 let mut stmt=db.prepare(sql).map_err(db_error)?;
 let mut rows=stmt.query_map([account],map).map_err(db_error)?;
 let mut out=vec![];
 for row in &mut rows {
   let item=row.map_err(db_error)?;
   let n=serde_json::to_vec(&item).map_err(|_|"Yedek kodlanamadı.")?.len()+1;
   *budget=budget.checked_add(n).ok_or("Yedek boyutu aşıldı.")?;
   if *budget>MAX_BYTES||out.len()>=MAX_ROWS{return Err("Yedek boyutu veya kayıt sınırı aşıldı; hiçbir veri gönderilmedi.".into())}
   out.push(item);
 }
 Ok(out)
}
fn location(r:&Row<'_>)->rusqlite::Result<Location>{Ok(Location{book:r.get(0)?,release:r.get(1)?,page:r.get(2)?})}
pub fn export(db:&Connection,account:&str)->Result<Backup>{
 let tx=db.unchecked_transaction().map_err(db_error)?;
 let mut size=128;
 let reading=collect(&tx,account,"SELECT book,release,page FROM reading WHERE account=?1 ORDER BY book,release LIMIT 5001",location,&mut size)?;
 let bookmarks=collect(&tx,account,"SELECT book,release,page FROM bookmarks WHERE account=?1 ORDER BY book,release,page LIMIT 5001",location,&mut size)?;
 let notes=collect(&tx,account,"SELECT n.book,n.release,n.page,n.text,p.x,p.y FROM notes n LEFT JOIN note_pins p ON p.account=n.account AND p.book=n.book AND p.release=n.release AND p.page=n.page WHERE n.account=?1 ORDER BY n.book,n.release,n.page LIMIT 5001",|r|Ok(Note{book:r.get(0)?,release:r.get(1)?,page:r.get(2)?,text:r.get(3)?,x:r.get(4)?,y:r.get(5)?}),&mut size)?;
 let markup=collect(&tx,account,"SELECT book,release,page,payload FROM page_markup WHERE account=?1 ORDER BY book,release,page LIMIT 5001",|r|{let raw:String=r.get(3)?;let marks=serde_json::from_str(&raw).map_err(|e|rusqlite::Error::FromSqlConversionFailure(3,rusqlite::types::Type::Text,Box::new(e)))?;Ok(Markup{book:r.get(0)?,release:r.get(1)?,page:r.get(2)?,marks})},&mut size)?;
 let planner=collect(&tx,account,"SELECT title,due_ms,reminder,done FROM planner WHERE account=?1 ORDER BY id LIMIT 1001",|r|Ok(Plan{title:r.get(0)?,due_ms:r.get(1)?,reminder:r.get(2)?,done:r.get(3)?}),&mut size)?;
 let notebook=collect(&tx,account,"SELECT title,body,formula,updated_ms FROM notebook WHERE account=?1 ORDER BY id LIMIT 201",|r|Ok(Notebook{title:r.get(0)?,body:r.get(1)?,formula:r.get(2)?,updated_ms:r.get(3)?}),&mut size)?;
 let b=Backup{format:1,reading,bookmarks,notes,markup,planner,notebook};
 b.validate()?;tx.commit().map_err(db_error)?;Ok(b)
}
impl Backup{
 pub fn validate(&self)->Result<Summary>{
  let bad=||"Geçersiz veya desteklenmeyen çalışma yedeği.".to_string();
  if self.format!=1||[self.reading.len(),self.bookmarks.len(),self.notes.len(),self.markup.len()].iter().any(|&n|n>MAX_ROWS)||self.planner.len()>1000||self.notebook.len()>200{return Err(bad())}
  let mut seen=HashSet::new();
  for r in &self.reading{if !valid_location(&r.book,&r.release,r.page)||!seen.insert((&r.book,&r.release,0)){return Err(bad())}}
  seen.clear();for r in &self.bookmarks{if !valid_location(&r.book,&r.release,r.page)||!seen.insert((&r.book,&r.release,r.page)){return Err(bad())}}
  seen.clear();for r in &self.notes{if !valid_location(&r.book,&r.release,r.page)||!seen.insert((&r.book,&r.release,r.page))||!text_ok(&r.text,4000,true)||!match(r.x,r.y){(None,None)=>true,(Some(x),Some(y))=>(0.0..=1.0).contains(&x)&&(0.0..=1.0).contains(&y),_=>false}{return Err(bad())}}
  seen.clear();for r in &self.markup{if !valid_location(&r.book,&r.release,r.page)||!seen.insert((&r.book,&r.release,r.page))||!workspace::valid_marks(&r.marks)||r.marks.is_empty()||serde_json::to_vec(&r.marks).map_err(|_|bad())?.len()>500000{return Err(bad())}}
  if self.planner.iter().any(|r|!text_ok(&r.title,200,true)||r.due_ms<=0||r.due_ms>4102444800000)||self.notebook.iter().any(|r|!text_ok(&r.title,160,true)||!text_ok(&r.body,24000,false)||!text_ok(&r.formula,2000,false)||r.updated_ms<=0||r.updated_ms>4102444800000){return Err(bad())}
  let bytes=serde_json::to_vec(self).map_err(|_|bad())?.len();if bytes>MAX_BYTES{return Err("Yedek boyutu sınırı aşıldı.".into())}
  Ok(Summary{reading:self.reading.len(),bookmarks:self.bookmarks.len(),notes:self.notes.len(),markup:self.markup.len(),planner:self.planner.len(),notebook:self.notebook.len(),bytes})
 }
 pub fn decode(raw:&[u8])->Result<Self>{if raw.len()>MAX_BYTES{return Err("Yedek boyutu sınırı aşıldı.".into())}let b:Self=serde_json::from_slice(raw).map_err(|_|"Yedek biçimi geçersiz.")?;b.validate()?;Ok(b)}
}
// Initial restore deliberately restricted to an empty workspace. No overwrite/delete path.
// Account comes from native session, never from the snapshot.
pub fn restore_empty(db:&Connection,account:&str,b:&Backup)->Result<Summary>{
 let summary=b.validate()?;
 let tx=rusqlite::Transaction::new_unchecked(db,rusqlite::TransactionBehavior::Immediate).map_err(db_error)?;
 for table in ["reading","bookmarks","notes","note_pins","page_markup","planner","notebook"]{
   let has:i64=tx.query_row(&format!("SELECT EXISTS(SELECT 1 FROM {table} WHERE account=?1)"),[account],|r|r.get(0)).map_err(db_error)?;
   if has!=0{return Err("Bu hesapta yerel çalışma kayıtları var. Üzerine yazma engellendi.".into())}
 }
 for r in &b.reading{workspace::position(&tx,account,&r.book,&r.release,r.page).map_err(db_error)?}
 for r in &b.bookmarks{workspace::bookmark(&tx,account,&r.book,&r.release,r.page,true).map_err(db_error)?}
 // Direct writes within the outer transaction avoid nested note transactions.
 for r in &b.notes{tx.execute("INSERT INTO notes(account,book,release,page,text) VALUES(?1,?2,?3,?4,?5)",params![account,r.book,r.release,r.page,r.text]).map_err(db_error)?;if let(Some(x),Some(y))=(r.x,r.y){tx.execute("INSERT INTO note_pins(account,book,release,page,x,y) VALUES(?1,?2,?3,?4,?5,?6)",params![account,r.book,r.release,r.page,x,y]).map_err(db_error)?;}}
 for r in &b.markup{workspace::markup_save(&tx,account,&r.book,&r.release,r.page,&r.marks).map_err(db_error)?}
 for r in &b.planner{tx.execute("INSERT INTO planner(account,title,due_ms,reminder,done,notified) VALUES(?1,?2,?3,?4,?5,0)",params![account,r.title,r.due_ms,r.reminder,r.done]).map_err(db_error)?;}
 for r in &b.notebook{tx.execute("INSERT INTO notebook(account,title,body,formula,updated_ms) VALUES(?1,?2,?3,?4,?5)",params![account,r.title,r.body,r.formula,r.updated_ms]).map_err(db_error)?;}
 tx.commit().map_err(db_error)?;Ok(summary)
}
#[cfg(test)]
mod tests{
 use super::*;use std::path::Path;
 #[test]fn account_scope_roundtrip_and_no_overwrite(){
  let db=workspace::open(Path::new(":memory:")).unwrap();let r="a".repeat(64);
  workspace::position(&db,"a","UYM-001",&r,42).unwrap();
  workspace::bookmark(&db,"a","UYM-001",&r,7,true).unwrap();
  workspace::note(&db,"a","UYM-001",&r,7,"not",Some((0.1,0.9))).unwrap();
  workspace::markup_save(&db,"a","UYM-001",&r,7,&[Mark::Text{color:"#2463eb".into(),at:workspace::Point{x:0.2,y:0.3},text:"işaret".into(),size:16.}]).unwrap();
  workspace::plan_add(&db,"a","Sınav",12345,true).unwrap();
  workspace::notebook_save(&db,"a",None,"Defter","metin","x^2",12345).unwrap();
  workspace::note(&db,"other","UYM-001",&r,9,"SECRET_OTHER_ACCOUNT",None).unwrap();
  let b=export(&db,"a").unwrap();let raw=serde_json::to_vec(&b).unwrap();
  assert!(!String::from_utf8_lossy(&raw).contains("SECRET_OTHER_ACCOUNT"));
  assert!(!String::from_utf8_lossy(&raw).contains("account"));
  assert_eq!(Backup::decode(&raw).unwrap(),b);
  assert!(restore_empty(&db,"a",&b).is_err());
  restore_empty(&db,"new",&b).unwrap();assert_eq!(export(&db,"new").unwrap(),b);
  assert_eq!(export(&db,"other").unwrap().notes.len(),1);
 }
 #[test]fn reject_corrupt_and_duplicate(){
  let db=workspace::open(Path::new(":memory:")).unwrap();let r="a".repeat(64);
  workspace::position(&db,"a","UYM-001",&r,1).unwrap();let mut b=export(&db,"a").unwrap();
  b.reading.push(Location{book:"UYM-001".into(),release:r.clone(),page:2});assert!(b.validate().is_err());
  assert!(restore_empty(&db,"new",&b).is_err());assert_eq!(export(&db,"new").unwrap().reading.len(),0);
  assert!(Backup::decode(br#"{"format":1,"account":"someone"}"#).is_err());
  assert!(Backup::decode(&vec![b'x';MAX_BYTES+1]).is_err());
 }
 #[test]fn rollback_mid_restore(){
  let db=workspace::open(Path::new(":memory:")).unwrap();let r="a".repeat(64);
  workspace::position(&db,"a","UYM-001",&r,3).unwrap();workspace::note(&db,"a","UYM-001",&r,3,"ok",None).unwrap();
  let b=export(&db,"a").unwrap();
  db.execute_batch("CREATE TRIGGER block_test BEFORE INSERT ON notes WHEN NEW.account='new' BEGIN SELECT RAISE(ABORT,'synthetic failure'); END;").unwrap();
  assert!(restore_empty(&db,"new",&b).is_err());assert_eq!(export(&db,"new").unwrap().reading.len(),0);
 }
}
