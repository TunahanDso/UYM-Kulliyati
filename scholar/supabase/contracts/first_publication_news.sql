-- First publication activates the release before the book becomes visible.
-- Emit the event at visibility transition as well; event keys deduplicate later changes.
create function public.scholar_news_visible_book() returns trigger language plpgsql security invoker set search_path='' as $$
begin
 if not new.visible then return new;end if;
 if tg_op='UPDATE' then if old.visible then return new;end if;end if;
 insert into public.scholar_news(event_key,category,title,body,book_id,created_at)
 select 'release:'||r.book_id||':'||r.version,'publication',r.book_id||' · '||case when r.version like '0.%' then 'Geliştirme baskısı yayında' else 'Yeni baskı yayında' end,
 new.title||' — v'||r.version||' PDF sürümü etkinleştirildi.',r.book_id,r.published_at
 from public.scholar_releases r where r.book_id=new.book_id and r.active
 on conflict(event_key) do nothing;
 return new;
end $$;
revoke all on function public.scholar_news_visible_book() from public,anon,authenticated;
grant execute on function public.scholar_news_visible_book() to service_role;
create trigger scholar_news_visible_book_event after insert or update of visible on public.scholar_books for each row execute function public.scholar_news_visible_book();
-- Reconcile verified current active releases only.
insert into public.scholar_news(event_key,category,title,body,book_id,created_at)
select 'release:'||r.book_id||':'||r.version,'publication',r.book_id||' · '||case when r.version like '0.%' then 'Geliştirme baskısı yayında' else 'Yeni baskı yayında' end,
b.title||' — v'||r.version||' PDF sürümü etkinleştirildi.',r.book_id,r.published_at
from public.scholar_releases r join public.scholar_books b on b.book_id=r.book_id where r.active and b.visible
on conflict(event_key) do nothing;
insert into public.scholar_news(event_key,category,title,body,created_at) values
('app:0.2.7','application','UYM Scholar 0.2.7 yayında','Canlı mühendislik kütüphanesi, bölüm koleksiyonları ve bildirim merkezi. İmzalı Windows dağıtımı doğrulandı.','2026-12-09T15:09:16Z'),
('app:0.2.8','application','UYM Scholar 0.2.8 yayında','Sunucu kitap listesinin esas alınması, kapsam dışı planların gizlenmesi ve 16 mühendislik bölümü. İmzalı Windows dağıtımı doğrulandı.','2026-12-09T15:48:29Z')
on conflict(event_key) do nothing;
