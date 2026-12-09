//! Local study state; account scope is derived exclusively from native authenticated session.
use rusqlite::{params, Connection, OptionalExtension};
use serde::{Serialize,Deserialize};
use std::path::Path;

#[derive(Serialize, Debug, PartialEq)]
pub struct Note { pub page: u32, pub text: String, pub x: Option<f64>, pub y: Option<f64> }
#[derive(Serialize, Debug, PartialEq)]
pub struct Study { pub page: u32, pub bookmarks: Vec<u32>, pub notes: Vec<Note> }
pub fn open(path: &Path) -> rusqlite::Result<Connection> {
    let db=Connection::open(path)?;
    db.busy_timeout(std::time::Duration::from_secs(3))?;
    db.execute_batch("CREATE TABLE IF NOT EXISTS reading (
        account TEXT NOT NULL, book TEXT NOT NULL, release TEXT NOT NULL, page INTEGER NOT NULL CHECK(page BETWEEN 1 AND 100000),
        PRIMARY KEY(account,book,release));
    CREATE TABLE IF NOT EXISTS bookmarks (
        account TEXT NOT NULL, book TEXT NOT NULL, release TEXT NOT NULL, page INTEGER NOT NULL CHECK(page BETWEEN 1 AND 100000),
        PRIMARY KEY(account,book,release,page));
    CREATE TABLE IF NOT EXISTS notes (
        account TEXT NOT NULL, book TEXT NOT NULL, release TEXT NOT NULL, page INTEGER NOT NULL CHECK(page BETWEEN 1 AND 100000),
        text TEXT NOT NULL CHECK(length(text) BETWEEN 1 AND 4000), PRIMARY KEY(account,book,release,page));
    CREATE TABLE IF NOT EXISTS note_pins (
        account TEXT NOT NULL, book TEXT NOT NULL, release TEXT NOT NULL, page INTEGER NOT NULL,
        x REAL NOT NULL CHECK(x BETWEEN 0 AND 1), y REAL NOT NULL CHECK(y BETWEEN 0 AND 1), PRIMARY KEY(account,book,release,page));
    CREATE TABLE IF NOT EXISTS planner (
        id INTEGER PRIMARY KEY, account TEXT NOT NULL, title TEXT NOT NULL CHECK(length(title) BETWEEN 1 AND 200),
        due_ms INTEGER NOT NULL CHECK(due_ms>0), reminder INTEGER NOT NULL CHECK(reminder IN(0,1)), done INTEGER NOT NULL DEFAULT 0 CHECK(done IN(0,1)),
        notified INTEGER NOT NULL DEFAULT 0 CHECK(notified IN(0,1)));
    CREATE INDEX IF NOT EXISTS planner_account_due ON planner(account,due_ms);
    CREATE TABLE IF NOT EXISTS notebook (id INTEGER PRIMARY KEY AUTOINCREMENT, account TEXT NOT NULL, title TEXT NOT NULL CHECK(length(title) BETWEEN 1 AND 160), body TEXT NOT NULL CHECK(length(body)<=24000), formula TEXT NOT NULL CHECK(length(formula)<=2000), updated_ms INTEGER NOT NULL);
    CREATE INDEX IF NOT EXISTS notebook_account_updated ON notebook(account,updated_ms DESC);
    CREATE TABLE IF NOT EXISTS page_markup (account TEXT NOT NULL, book TEXT NOT NULL, release TEXT NOT NULL, page INTEGER NOT NULL CHECK(page BETWEEN 1 AND 100000), payload TEXT NOT NULL CHECK(length(payload)<=500000), PRIMARY KEY(account,book,release,page));")?;
    Ok(db)
}
pub fn load(db:&Connection,a:&str,b:&str,r:&str)->rusqlite::Result<Study>{
    let page=db.query_row("SELECT page FROM reading WHERE account=?1 AND book=?2 AND release=?3",params![a,b,r],|row|row.get(0)).optional()?.unwrap_or(1);
    let mut q=db.prepare("SELECT page FROM bookmarks WHERE account=?1 AND book=?2 AND release=?3 ORDER BY page")?;
    let bookmarks=q.query_map(params![a,b,r],|row|row.get(0))?.collect::<rusqlite::Result<Vec<u32>>>()?;
    let mut q=db.prepare("SELECT n.page,n.text,p.x,p.y FROM notes n LEFT JOIN note_pins p ON p.account=n.account AND p.book=n.book AND p.release=n.release AND p.page=n.page WHERE n.account=?1 AND n.book=?2 AND n.release=?3 ORDER BY n.page")?;
    let notes=q.query_map(params![a,b,r],|row|Ok(Note{page:row.get(0)?,text:row.get(1)?,x:row.get(2)?,y:row.get(3)?}))?.collect::<rusqlite::Result<Vec<Note>>>()?;
    Ok(Study{page,bookmarks,notes})
}
pub fn position(db:&Connection,a:&str,b:&str,r:&str,p:u32)->rusqlite::Result<()>{
    db.execute("INSERT INTO reading(account,book,release,page) VALUES(?1,?2,?3,?4)
    ON CONFLICT(account,book,release) DO UPDATE SET page=excluded.page",params![a,b,r,p])?;
    Ok(())
}
pub fn bookmark(db:&Connection,a:&str,b:&str,r:&str,p:u32,enabled:bool)->rusqlite::Result<()>{
    if enabled {db.execute("INSERT OR IGNORE INTO bookmarks VALUES(?1,?2,?3,?4)",params![a,b,r,p])?;}
    else {db.execute("DELETE FROM bookmarks WHERE account=?1 AND book=?2 AND release=?3 AND page=?4",params![a,b,r,p])?;}
    Ok(())
}
pub fn note(db:&Connection,a:&str,b:&str,r:&str,p:u32,text:&str,anchor:Option<(f64,f64)>)->rusqlite::Result<()>{
    let tx=db.unchecked_transaction()?;
    if text.trim().is_empty(){tx.execute("DELETE FROM note_pins WHERE account=?1 AND book=?2 AND release=?3 AND page=?4",params![a,b,r,p])?;tx.execute("DELETE FROM notes WHERE account=?1 AND book=?2 AND release=?3 AND page=?4",params![a,b,r,p])?;}
    else {tx.execute("INSERT INTO notes VALUES(?1,?2,?3,?4,?5) ON CONFLICT(account,book,release,page) DO UPDATE SET text=excluded.text",params![a,b,r,p,text])?;if let Some((x,y))=anchor{tx.execute("INSERT INTO note_pins VALUES(?1,?2,?3,?4,?5,?6) ON CONFLICT(account,book,release,page) DO UPDATE SET x=excluded.x,y=excluded.y",params![a,b,r,p,x,y])?;}}
    tx.commit()
}

#[derive(Serialize, Debug, PartialEq)]
pub struct Plan { pub id:i64,pub title:String,pub due_ms:i64,pub reminder:bool,pub done:bool,pub notified:bool }
pub fn plans(db:&Connection,a:&str)->rusqlite::Result<Vec<Plan>>{
    let mut q=db.prepare("SELECT id,title,due_ms,reminder,done,notified FROM planner WHERE account=?1 ORDER BY due_ms,id LIMIT 1000")?;
    let rows=q.query_map([a],|row|Ok(Plan{id:row.get(0)?,title:row.get(1)?,due_ms:row.get(2)?,reminder:row.get(3)?,done:row.get(4)?,notified:row.get(5)?}))?;
    rows.collect()
}
pub fn plan_add(db:&Connection,a:&str,title:&str,due:i64,reminder:bool)->rusqlite::Result<()>{
    db.execute("INSERT INTO planner(account,title,due_ms,reminder) SELECT ?1,?2,?3,?4 WHERE (SELECT count(*) FROM planner WHERE account=?1)<1000",params![a,title,due,reminder])?;
    Ok(())
}
pub fn plan_action(db:&Connection,a:&str,id:i64,kind:&str)->rusqlite::Result<()>{
    let sql=match kind{
        "complete"=>"UPDATE planner SET done=1 WHERE account=?1 AND id=?2",
        "reopen"=>"UPDATE planner SET done=0 WHERE account=?1 AND id=?2",
        "dismiss"=>"UPDATE planner SET notified=1 WHERE account=?1 AND id=?2",
        "delete"=>"DELETE FROM planner WHERE account=?1 AND id=?2",
        _=>return Err(rusqlite::Error::InvalidQuery)
    };
    db.execute(sql,params![a,id])?;Ok(())
}

#[derive(Serialize,Debug,PartialEq)]
pub struct Notebook {pub id:i64,pub title:String,pub body:String,pub formula:String,pub updated_ms:i64}
#[derive(Serialize,Debug,PartialEq)]
pub struct PageNote {pub book_id:String,pub release:String,pub page:u32,pub text:String}
pub fn notebooks(db:&Connection,a:&str)->rusqlite::Result<Vec<Notebook>>{
    let mut q=db.prepare("SELECT id,title,body,formula,updated_ms FROM notebook WHERE account=?1 ORDER BY updated_ms DESC,id DESC LIMIT 200")?;
    let rows=q.query_map([a],|r|Ok(Notebook{id:r.get(0)?,title:r.get(1)?,body:r.get(2)?,formula:r.get(3)?,updated_ms:r.get(4)?}))?;
    rows.collect()
}
pub fn page_notes(db:&Connection,a:&str)->rusqlite::Result<Vec<PageNote>>{
    let mut q=db.prepare("SELECT book,release,page,text FROM notes WHERE account=?1 ORDER BY book,release,page LIMIT 1000")?;
    let rows=q.query_map([a],|r|Ok(PageNote{book_id:r.get(0)?,release:r.get(1)?,page:r.get(2)?,text:r.get(3)?}))?;
    rows.collect()
}
pub fn notebook_save(db:&Connection,a:&str,id:Option<i64>,title:&str,body:&str,formula:&str,now:i64)->rusqlite::Result<i64>{
    if let Some(id)=id{
        if db.execute("UPDATE notebook SET title=?3,body=?4,formula=?5,updated_ms=?6 WHERE account=?1 AND id=?2",params![a,id,title,body,formula,now])?!=1{return Err(rusqlite::Error::QueryReturnedNoRows);}
        Ok(id)
    }else{
        if db.execute("INSERT INTO notebook(account,title,body,formula,updated_ms) SELECT ?1,?2,?3,?4,?5 WHERE (SELECT count(*) FROM notebook WHERE account=?1)<200",params![a,title,body,formula,now])?!=1{return Err(rusqlite::Error::InvalidQuery);}
        Ok(db.last_insert_rowid())
    }
}
pub fn notebook_delete(db:&Connection,a:&str,id:i64)->rusqlite::Result<()>{
    if db.execute("DELETE FROM notebook WHERE account=?1 AND id=?2",params![a,id])?!=1{return Err(rusqlite::Error::QueryReturnedNoRows);}
    Ok(())
}

#[derive(Serialize,Deserialize,Debug,Clone,PartialEq)]
#[serde(deny_unknown_fields)]
pub struct Point { pub x:f64,pub y:f64 }
#[derive(Serialize,Deserialize,Debug,Clone,PartialEq)]
#[serde(deny_unknown_fields)]
pub struct TextRect { pub x:f64,pub y:f64,pub w:f64,pub h:f64 }
#[derive(Serialize,Deserialize,Debug,Clone,PartialEq)]
#[serde(tag="kind",rename_all="lowercase",deny_unknown_fields)]
pub enum Mark {
    Ink { color:String,width:f64,points:Vec<Point>,highlight:bool },
    Text { color:String,at:Point,text:String,size:f64 },
    Textbox { color:String,#[serde(rename="box")] area:TextRect,text:String,size:f64 }
}
fn good_point(p:&Point)->bool{(0.0..=1.0).contains(&p.x)&&(0.0..=1.0).contains(&p.y)}
fn good_color(s:&str)->bool{matches!(s,"#172033"|"#2463eb"|"#c52b38"|"#16834b"|"#e6aa00")}
pub fn valid_marks(m:&[Mark])->bool{
    m.len()<=300 && m.iter().all(|m|match m{
        Mark::Ink{color,width,points,highlight:_}=>good_color(color)&&(1.0..=24.0).contains(width)&&!points.is_empty()&&points.len()<=1000&&points.iter().all(good_point),
        Mark::Text{color,at,text,size}=>good_color(color)&&good_point(at)&&!text.trim().is_empty()&&text.chars().count()<=240&&(10.0..=36.0).contains(size),
        Mark::Textbox{color,area,text,size}=>good_color(color)&&(0.0..=1.0).contains(&area.x)&&(0.0..=1.0).contains(&area.y)&&(0.035..=1.0).contains(&area.w)&&(0.035..=1.0).contains(&area.h)&&area.x+area.w<=1.000000001&&area.y+area.h<=1.000000001&&!text.trim().is_empty()&&text.chars().count()<=1000&&(10.0..=36.0).contains(size)
    })
}
pub fn markup_load(db:&Connection,a:&str,b:&str,r:&str,p:u32)->rusqlite::Result<Vec<Mark>>{
    let raw:Option<String>=db.query_row("SELECT payload FROM page_markup WHERE account=?1 AND book=?2 AND release=?3 AND page=?4",params![a,b,r,p],|row|row.get(0)).optional()?;
    match raw {None=>Ok(vec![]),Some(s)=>serde_json::from_str(&s).map_err(|e|rusqlite::Error::FromSqlConversionFailure(0,rusqlite::types::Type::Text,Box::new(e)))}
}
pub fn markup_save(db:&Connection,a:&str,b:&str,r:&str,p:u32,marks:&[Mark])->rusqlite::Result<()>{
    if !valid_marks(marks){return Err(rusqlite::Error::InvalidQuery);}
    let payload=serde_json::to_string(marks).map_err(|_|rusqlite::Error::InvalidQuery)?;
    if payload.len()>500000{return Err(rusqlite::Error::InvalidQuery);}
    if marks.is_empty(){db.execute("DELETE FROM page_markup WHERE account=?1 AND book=?2 AND release=?3 AND page=?4",params![a,b,r,p])?;}
    else{db.execute("INSERT INTO page_markup VALUES(?1,?2,?3,?4,?5) ON CONFLICT(account,book,release,page) DO UPDATE SET payload=excluded.payload",params![a,b,r,p,payload])?;}
    Ok(())
}
#[cfg(test)]
mod tests{
    use super::*;
    #[test]fn markup_scope_and_validation(){
        let db=open(Path::new(":memory:")).unwrap();
        let marks=vec![Mark::Ink{color:"#2463eb".into(),width:3.0,points:vec![Point{x:0.2,y:0.5}],highlight:false}];
        markup_save(&db,"a","UYM-003","v1",1,&marks).unwrap();
        assert_eq!(markup_load(&db,"a","UYM-003","v1",1).unwrap(),marks);
        for (a,b,r,p) in [("b","UYM-003","v1",1),("a","UYM-004","v1",1),("a","UYM-003","v2",1),("a","UYM-003","v1",2)]{assert!(markup_load(&db,a,b,r,p).unwrap().is_empty());}
        assert!(!valid_marks(&[Mark::Text{color:"#badbad".into(),at:Point{x:2.0,y:0.5},text:"x".into(),size:16.0}]));
        markup_save(&db,"a","UYM-003","v1",1,&[]).unwrap();
        assert!(markup_load(&db,"a","UYM-003","v1",1).unwrap().is_empty());
    }
    #[test]fn textbox_roundtrip_and_legacy_compatibility(){
        let db=open(Path::new(":memory:")).unwrap();
        let legacy=r##"{"kind":"text","color":"#2463eb","at":{"x":0.1,"y":0.2},"text":"Eski","size":16}"##;
        let boxed=r##"{"kind":"textbox","color":"#2463eb","box":{"x":0.1,"y":0.2,"w":0.4,"h":0.3},"text":"Satır 1\nSatır 2","size":16}"##;
        let marks:Vec<Mark>=vec![serde_json::from_str(legacy).unwrap(),serde_json::from_str(boxed).unwrap()];
        assert!(valid_marks(&marks));
        markup_save(&db,"a","UYM-004","v1",1,&marks).unwrap();
        assert_eq!(markup_load(&db,"a","UYM-004","v1",1).unwrap(),marks);
        let invalid=Mark::Textbox{color:"#2463eb".into(),area:TextRect{x:0.9,y:0.2,w:0.4,h:0.3},text:"bad".into(),size:16.0};
        assert!(!valid_marks(&[invalid]));
    }
    #[test]fn notebook_scope(){
        let db=open(Path::new(":memory:")).unwrap();
        let id=notebook_save(&db,"a",None,"Kontrol","Türkçe not","x^2",1).unwrap();
        assert!(notebook_save(&db,"b",Some(id),"bad","","",2).is_err());
        assert!(notebook_delete(&db,"b",id).is_err());
        assert!(notebooks(&db,"b").unwrap().is_empty());
        assert_eq!(notebook_save(&db,"a",Some(id),"Kontrol 2","not","x^3",2).unwrap(),id);
        assert_eq!(notebooks(&db,"a").unwrap()[0].formula,"x^3");
        note(&db,"a","UYM-003","v1",8,"sayfa",None).unwrap();
        assert_eq!(page_notes(&db,"a").unwrap()[0].page,8);
        assert!(page_notes(&db,"b").unwrap().is_empty());
        notebook_delete(&db,"a",id).unwrap();
        assert!(notebooks(&db,"a").unwrap().is_empty());
    }
    #[test]fn planner_scope(){
        let db=open(Path::new(":memory:")).unwrap();
        plan_add(&db,"a","Sınav",12345,true).unwrap();
        let id=plans(&db,"a").unwrap()[0].id;
        plan_action(&db,"b",id,"delete").unwrap();
        assert_eq!(plans(&db,"a").unwrap().len(),1);
        assert!(plans(&db,"b").unwrap().is_empty());
        plan_action(&db,"a",id,"complete").unwrap();
        assert!(plans(&db,"a").unwrap()[0].done);
    }
    #[test]fn persistent_state_and_isolation(){
        let db=open(Path::new(":memory:")).unwrap();
        position(&db,"a","UYM-003","v1",42).unwrap();
        bookmark(&db,"a","UYM-003","v1",12,true).unwrap();
        bookmark(&db,"a","UYM-003","v1",12,true).unwrap();
        note(&db,"a","UYM-003","v1",12,"özdeğer",Some((0.3,0.7))).unwrap();
        let s=load(&db,"a","UYM-003","v1").unwrap();
        assert_eq!(s.page,42);assert_eq!(s.bookmarks,vec![12]);assert_eq!(s.notes[0].text,"özdeğer");assert_eq!(s.notes[0].x,Some(0.3));
        for (a,b,r) in [("b","UYM-003","v1"),("a","UYM-004","v1"),("a","UYM-003","v2")]{
            assert_eq!(load(&db,a,b,r).unwrap(),Study{page:1,bookmarks:vec![],notes:vec![]});
        }
        bookmark(&db,"a","UYM-003","v1",12,false).unwrap();
        note(&db,"a","UYM-003","v1",12,"",None).unwrap();
        let s=load(&db,"a","UYM-003","v1").unwrap();assert!(s.bookmarks.is_empty()&&s.notes.is_empty());
        assert!(position(&db,"a","UYM-003","v1",0).is_err());
    }
}
