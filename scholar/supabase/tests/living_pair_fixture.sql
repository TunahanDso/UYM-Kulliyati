\set ON_ERROR_STOP on
-- Isolated PostgreSQL fixture only, never run against the live project.
create role anon;
create role authenticated;
create role service_role bypassrls;
create table public.scholar_planned_books(book_id text primary key,retired boolean not null default false);
create table public.scholar_books(book_id text primary key,title text,visible boolean);
create table public.scholar_editorial_catalog(book_id text primary key,title text,source_commit text,chapters jsonb,preview_version text,preview_source_commit text,preview_pages int,preview_chapters int);
create table public.scholar_releases(book_id text,version text,source_commit text,sha256 text,bytes bigint,active boolean,primary key(book_id,version));
create unique index single_active on public.scholar_releases(book_id) where active;
-- Minimal stand-in for the production release activation RPC; the tested
-- pair contract itself is real, but this fixture cannot prove production compatibility.
create function public.scholar_publish_release(b text,t text,v text,h text,s text,n bigint,visible_arg boolean) returns jsonb language plpgsql security invoker as $$
begin
 update public.scholar_releases set active=false where book_id=b and active;
 insert into public.scholar_releases values(b,v,s,h,n,true);
 return jsonb_build_object('object_key','books/'||b||'/'||v||'/'||h||'.pdf');
end $$;
revoke all on function public.scholar_publish_release(text,text,text,text,text,bigint,boolean) from public,anon,authenticated;
grant execute on function public.scholar_publish_release(text,text,text,text,text,bigint,boolean) to service_role;
grant select,insert,update on public.scholar_planned_books,public.scholar_books,public.scholar_editorial_catalog,public.scholar_releases to service_role;
insert into public.scholar_planned_books values('UYM-008',false);
insert into public.scholar_editorial_catalog values('UYM-008','Pilot',repeat('a',40),'[{"number":1,"title":"A","status":"draft","included":true}]','0.1.40',repeat('a',40),10,1);
insert into public.scholar_releases values('UYM-008','0.1.40',repeat('a',40),repeat('b',64),1000,true);
