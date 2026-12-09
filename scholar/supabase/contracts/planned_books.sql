create table public.scholar_planned_books (
book_id text primary key check(book_id ~ '^UYM-[0-9]{3}$' and book_id <> 'UYM-000'),
title text not null check(char_length(btrim(title)) between 1 and 300),
department text check(department is null or department ~ '^[a-z][a-z0-9-]{0,63}$'),
category text check(category is null or category ~ '^[a-z][a-z0-9-]{0,63}$'),
source_commit text not null check(source_commit ~ '^[a-f0-9]{40}$'),
observed_at timestamptz not null default now()
);
alter table public.scholar_planned_books enable row level security;
revoke all on public.scholar_planned_books from public,anon,authenticated;
grant select on public.scholar_planned_books to authenticated;
grant select,insert,update on public.scholar_planned_books to service_role;
create policy scholar_plan_read on public.scholar_planned_books for select to authenticated using ((select auth.uid()) is not null);
create function public.scholar_plan_sync(p_source text,p_books jsonb) returns integer language plpgsql security invoker set search_path='' as $$
declare n integer;
begin
 if p_source !~ '^[a-f0-9]{40}$' or jsonb_typeof(p_books) is distinct from 'array' or jsonb_array_length(p_books) not between 1 and 999 or octet_length(p_books::text)>800000 then raise exception 'invalid plan';end if;
 if exists(select 1 from jsonb_array_elements(p_books) x where jsonb_typeof(x)<>'object' or not (x ?& array['book_id','title','department','category']) or (x-array['book_id','title','department','category'])<>'{}'::jsonb) then raise exception 'invalid plan item';end if;
 perform pg_catalog.pg_advisory_xact_lock(904200);
 insert into public.scholar_planned_books(book_id,title,department,category,source_commit)
 select x.book_id,x.title,x.department,x.category,p_source from jsonb_to_recordset(p_books) x(book_id text,title text,department text,category text)
 on conflict(book_id) do update set title=excluded.title,department=excluded.department,category=excluded.category,source_commit=excluded.source_commit,observed_at=now()
 where (scholar_planned_books.title,scholar_planned_books.department,scholar_planned_books.category) is distinct from (excluded.title,excluded.department,excluded.category);
 get diagnostics n=row_count;
 if n>0 then insert into public.scholar_news(event_key,category,title,body) values('plan:'||p_source,'planning','UYM kitap planı güncellendi',n||' kitap plan kaydı eklendi veya güncellendi. Yayın durumları değişmedi.') on conflict(event_key) do nothing;end if;
 return n;
end $$;
revoke all on function public.scholar_plan_sync(text,jsonb) from public,anon,authenticated;
grant execute on function public.scholar_plan_sync(text,jsonb) to service_role;
