-- Shared, non-personal news; read-only for authenticated Scholar accounts.
create table public.scholar_news (
 event_key text primary key check (char_length(event_key) between 1 and 200),
 category text not null check (category in ('planning','writing','publication','application','announcement')),
 title text not null check (char_length(title) between 1 and 360),
 body text not null check (char_length(body) between 1 and 4000),
 book_id text check (book_id is null or (book_id ~ '^UYM-[0-9]{3}$' and book_id <> 'UYM-000')),
 created_at timestamptz not null default now()
);
create index scholar_news_recent_idx on public.scholar_news(created_at desc,event_key desc);
alter table public.scholar_news enable row level security;
revoke all on public.scholar_news from public,anon,authenticated;
grant select on public.scholar_news to authenticated;
grant select,insert,update,delete on public.scholar_news to service_role;
create policy scholar_news_authenticated_read on public.scholar_news for select to authenticated using ((select auth.uid()) is not null);
-- Invoker functions use the same privileged transaction as the catalog/release write.
create function public.scholar_news_editorial() returns trigger language plpgsql security invoker set search_path = '' as $$
declare n integer; total integer; previous integer := 0; cat text; headline text;
begin
 if tg_op='UPDATE' then
  if new.source_commit=old.source_commit then return new; end if;
  select count(*) into previous from pg_catalog.jsonb_array_elements(old.chapters) j where j->>'status'='draft';
 end if;
 select count(*) into n from pg_catalog.jsonb_array_elements(new.chapters) j where j->>'status'='draft';
 total:=pg_catalog.jsonb_array_length(new.chapters);
 cat:=case when n=0 then 'planning' else 'writing' end;
 headline:=case when n=0 then 'Bölüm planı güncellendi' when previous=0 then 'Yazım başladı' else 'Kitap kaynakları güncellendi' end;
 insert into public.scholar_news(event_key,category,title,body,book_id,created_at)
 values('editorial:'||new.book_id||':'||new.source_commit,cat,new.book_id||' · '||headline,
   new.title||' — '||n||'/'||total||' bölüm taslak durumda. PDF yayını ayrı doğrulanır.',new.book_id,new.observed_at)
 on conflict(event_key) do nothing;
 return new;
end $$;
create function public.scholar_news_release() returns trigger language plpgsql security invoker set search_path = '' as $$
declare book_title text;
begin
 if not new.active then return new; end if;
 if tg_op='UPDATE' then
  if old.active and old.version=new.version and old.sha256=new.sha256 then return new; end if;
 end if;
 select title into book_title from public.scholar_books where book_id=new.book_id and visible;
 if book_title is null then return new; end if;
 insert into public.scholar_news(event_key,category,title,body,book_id,created_at)
 values('release:'||new.book_id||':'||new.version,'publication',new.book_id||' · '||case when new.version like '0.%' then 'Geliştirme baskısı yayında' else 'Yeni baskı yayında' end,
   book_title||' — v'||new.version||' PDF sürümü etkinleştirildi.',new.book_id,new.published_at)
 on conflict(event_key) do nothing;
 return new;
end $$;
revoke all on function public.scholar_news_editorial() from public,anon,authenticated;
revoke all on function public.scholar_news_release() from public,anon,authenticated;
grant execute on function public.scholar_news_editorial() to service_role;
grant execute on function public.scholar_news_release() to service_role;
create trigger scholar_news_editorial_event after insert or update on public.scholar_editorial_catalog for each row execute function public.scholar_news_editorial();
create trigger scholar_news_release_event after insert or update on public.scholar_releases for each row execute function public.scholar_news_release();
-- Seed current facts, not fabricated historic activity.
insert into public.scholar_news(event_key,category,title,body,book_id,created_at)
select 'editorial:'||c.book_id||':'||c.source_commit,case when n.drafts=0 then 'planning' else 'writing' end,
 c.book_id||' · Güncel bölüm durumu',c.title||' — '||n.drafts||'/'||jsonb_array_length(c.chapters)||' bölüm taslak durumda. PDF yayını ayrı doğrulanır.',c.book_id,c.observed_at
from public.scholar_editorial_catalog c cross join lateral (select count(*) drafts from jsonb_array_elements(c.chapters) j where j->>'status'='draft') n
on conflict(event_key) do nothing;
insert into public.scholar_news(event_key,category,title,body,book_id,created_at)
select 'release:'||r.book_id||':'||r.version,'publication',r.book_id||' · '||case when r.version like '0.%' then 'Geliştirme baskısı yayında' else 'Baskı yayında' end,
 b.title||' — v'||r.version||' PDF sürümü etkinleştirildi.',r.book_id,r.published_at
from public.scholar_releases r join public.scholar_books b on b.book_id=r.book_id where r.active and b.visible
on conflict(event_key) do nothing;
insert into public.scholar_news(event_key,category,title,body,created_at)
values('app:0.2.6','application','UYM Scholar 0.2.6 yayında','Annotation Editor: sayfa üzerinde metin kutuları, sağ tuşla çoklu seçim, grup taşıma, düzenleme ve silme. İmzalı Windows güncellemesi doğrulandı.','2026-12-09T13:57:06Z')
on conflict(event_key) do nothing;
