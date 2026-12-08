//! Local study state; account scope is derived exclusively from native authenticated session.
use rusqlite::{params, Connection, OptionalExtension};
use serde::Serialize;
use std::path::Path;

#[derive(Serialize, Debug, PartialEq)]
pub struct Note { pub page: u32, pub text: String }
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
        text TEXT NOT NULL CHECK(length(text) BETWEEN 1 AND 4000), PRIMARY KEY(account,book,release,page));")?;
    Ok(db)
}
pub fn load(db:&Connection,a:&str,b:&str,r:&str)->rusqlite::Result<Study>{
    let page=db.query_row("SELECT page FROM reading WHERE account=?1 AND book=?2 AND release=?3",params![a,b,r],|row|row.get(0)).optional()?.unwrap_or(1);
    let mut q=db.prepare("SELECT page FROM bookmarks WHERE account=?1 AND book=?2 AND release=?3 ORDER BY page")?;
    let bookmarks=q.query_map(params![a,b,r],|row|row.get(0))?.collect::<rusqlite::Result<Vec<u32>>>()?;
    let mut q=db.prepare("SELECT page,text FROM notes WHERE account=?1 AND book=?2 AND release=?3 ORDER BY page")?;
    let notes=q.query_map(params![a,b,r],|row|Ok(Note{page:row.get(0)?,text:row.get(1)?}))?.collect::<rusqlite::Result<Vec<Note>>>()?;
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
pub fn note(db:&Connection,a:&str,b:&str,r:&str,p:u32,text:&str)->rusqlite::Result<()>{
    if text.trim().is_empty(){db.execute("DELETE FROM notes WHERE account=?1 AND book=?2 AND release=?3 AND page=?4",params![a,b,r,p])?;}
    else {db.execute("INSERT INTO notes VALUES(?1,?2,?3,?4,?5) ON CONFLICT(account,book,release,page) DO UPDATE SET text=excluded.text",params![a,b,r,p,text])?;}
    Ok(())
}
#[cfg(test)]
mod tests{
    use super::*;
    #[test]fn persistent_state_and_isolation(){
        let db=open(Path::new(":memory:")).unwrap();
        position(&db,"a","UYM-003","v1",42).unwrap();
        bookmark(&db,"a","UYM-003","v1",12,true).unwrap();
        bookmark(&db,"a","UYM-003","v1",12,true).unwrap();
        note(&db,"a","UYM-003","v1",12,"özdeğer").unwrap();
        let s=load(&db,"a","UYM-003","v1").unwrap();
        assert_eq!(s.page,42);assert_eq!(s.bookmarks,vec![12]);assert_eq!(s.notes[0].text,"özdeğer");
        for (a,b,r) in [("b","UYM-003","v1"),("a","UYM-004","v1"),("a","UYM-003","v2")]{
            assert_eq!(load(&db,a,b,r).unwrap(),Study{page:1,bookmarks:vec![],notes:vec![]});
        }
        bookmark(&db,"a","UYM-003","v1",12,false).unwrap();
        note(&db,"a","UYM-003","v1",12,"").unwrap();
        let s=load(&db,"a","UYM-003","v1").unwrap();assert!(s.bookmarks.is_empty()&&s.notes.is_empty());
        assert!(position(&db,"a","UYM-003","v1",0).is_err());
    }
}
