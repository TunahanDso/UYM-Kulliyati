-- Staged contract. Apply only together with per-book API/client integration.
-- Existing library entitlements remain valid; a department grant never implies all-library access.
begin;
create table public.scholar_departments (
 department_id text primary key check (department_id ~ '^[a-z][a-z0-9-]{0,63}$'),
 title text not null check (char_length(btrim(title)) between 1 and 200),
 active boolean not null default true
);
create table public.scholar_department_books (
 department_id text not null references public.scholar_departments(department_id),
 book_id text not null check (book_id ~ '^UYM-(?!000)[0-9]{3}$'),
 primary key(department_id,book_id)
);
create index scholar_department_books_by_book on public.scholar_department_books(book_id,department_id);
alter table public.scholar_departments enable row level security;
alter table public.scholar_department_books enable row level security;
revoke all on public.scholar_departments,public.scholar_department_books from public,anon,authenticated;
grant select on public.scholar_departments,public.scholar_department_books to authenticated;
grant select,insert,update,delete on public.scholar_departments,public.scholar_department_books to service_role;
create policy scholar_department_read on public.scholar_departments for select to authenticated
 using (active and (select public.scholar_verified_student()));
create policy scholar_department_books_read on public.scholar_department_books for select to authenticated
 using ((select public.scholar_verified_student()) and exists
 (select 1 from public.scholar_departments d where d.department_id=scholar_department_books.department_id and d.active));
alter table public.scholar_entitlements add column department_id text references public.scholar_departments(department_id);
alter table public.scholar_entitlements drop constraint scholar_entitlements_scope_check;
alter table public.scholar_entitlements add constraint scholar_entitlements_scope_check
 check ((scope='library' and department_id is null) or (scope='department' and department_id is not null));
grant select(department_id) on public.scholar_entitlements to authenticated;
-- Caller identity and RLS are preserved; no SECURITY DEFINER privilege expansion.
create function public.scholar_has_book_access(p_book_id text)
 returns boolean language sql stable security invoker set search_path='' as $$
 select (select public.scholar_verified_student()) and exists (
   select 1 from public.scholar_entitlements e
   where e.user_id=(select auth.uid()) and e.revoked_at is null
     and e.starts_at<=now() and e.ends_at>now()
     and (e.scope='library' or (e.scope='department' and exists (
       select 1 from public.scholar_department_books m
       where m.department_id=e.department_id and m.book_id=p_book_id
     )))
 );
$$;
revoke all on function public.scholar_has_book_access(text) from public,anon,authenticated;
grant execute on function public.scholar_has_book_access(text) to authenticated;
alter policy scholar_release_access on public.scholar_releases
 using (active and public.scholar_has_book_access(book_id)
    and exists(select 1 from public.scholar_books b where b.book_id=scholar_releases.book_id and b.visible));
commit;
