-- Retain retired IDs as tombstones so an older upsert cannot resurrect them.
alter table public.scholar_planned_books add column retired boolean not null default false;
drop policy scholar_plan_read on public.scholar_planned_books;
create policy scholar_plan_read on public.scholar_planned_books for select to authenticated using (not retired and (select auth.uid()) is not null);
do $$
declare n integer;
begin
 if exists(select 1 from public.scholar_editorial_catalog where book_id between 'UYM-145' and 'UYM-168' or book_id between 'UYM-193' and 'UYM-200') or exists(select 1 from public.scholar_releases where book_id between 'UYM-145' and 'UYM-168' or book_id between 'UYM-193' and 'UYM-200') then raise exception 'authored or released book cannot be retired by this migration';end if;
 update public.scholar_planned_books set retired=true,observed_at=now() where department in ('food','environment','geomatics','civil-eng') and (book_id between 'UYM-145' and 'UYM-168' or book_id between 'UYM-193' and 'UYM-200');
 get diagnostics n=row_count;
 if n<>32 then raise exception 'unexpected retired count';end if;
 insert into public.scholar_news(event_key,category,title,body) values('plan:52ba650ac752ab6467488487567d9ffeb9e3fee4:retirement','planning','UYM mühendislik kapsamı güncellendi','İnşaat, Harita, Çevre ve Gıda Mühendisliği kapsam dışına alındı. 32 henüz yazılmamış kitap planı arşivlendi; 168 aktif kitap planı korunuyor.') on conflict(event_key) do nothing;
end $$;
