begin;

-- Auth Hook: exact institution domain, case-insensitive, no subdomain/suffix bypass.
create function public.scholar_before_user_created(event jsonb)
returns jsonb language plpgsql stable set search_path = '' as $$
declare
  address text := lower(coalesce(event #>> '{user,email}', ''));
begin
  if address !~ '^[^@[:space:]]+@std[.]yildiz[.]edu[.]tr$' then
    return jsonb_build_object('error', jsonb_build_object(
      'http_code', 403, 'message', 'YTU student email required'));
  end if;
  return '{}'::jsonb;
end;
$$;
revoke all on function public.scholar_before_user_created(jsonb)
  from public, anon, authenticated;
grant execute on function public.scholar_before_user_created(jsonb)
  to supabase_auth_admin;
grant usage on schema public to supabase_auth_admin;

-- Read live auth state, not mutable JWT user_metadata or cached email claims.
create function public.scholar_verified_student()
returns boolean language sql stable security definer set search_path = '' as $$
  select exists (
    select 1 from auth.users u where u.id = auth.uid()
      and u.email_confirmed_at is not null
      and lower(coalesce(u.email,'')) ~ '^[^@[:space:]]+@std[.]yildiz[.]edu[.]tr$'
      and (u.banned_until is null or u.banned_until <= now())
  );
$$;
revoke all on function public.scholar_verified_student() from public, anon, authenticated;
grant execute on function public.scholar_verified_student() to authenticated;

create table public.scholar_profiles (
  user_id uuid primary key references auth.users(id) on delete cascade default auth.uid(),
  username text not null unique check (username ~ '^[a-z0-9_]{3,32}$'),
  display_name text not null check (char_length(btrim(display_name)) between 1 and 100),
  created_at timestamptz not null default now()
);
alter table public.scholar_profiles enable row level security;
revoke all on public.scholar_profiles from public, anon, authenticated;
grant select on public.scholar_profiles to authenticated;
grant insert (username, display_name) on public.scholar_profiles to authenticated;
grant update (username, display_name) on public.scholar_profiles to authenticated;
create policy scholar_profile_read on public.scholar_profiles for select to authenticated
  using (user_id = (select auth.uid()));
create policy scholar_profile_insert on public.scholar_profiles for insert to authenticated
  with check (user_id = (select auth.uid()) and (select public.scholar_verified_student()));
create policy scholar_profile_update on public.scholar_profiles for update to authenticated
  using (user_id = (select auth.uid()) and (select public.scholar_verified_student()))
  with check (user_id = (select auth.uid()) and (select public.scholar_verified_student()));

-- Membership is an independently managed, server-issued entitlement.
create table public.scholar_entitlements (
  id uuid primary key default gen_random_uuid(),
  user_id uuid not null references auth.users(id) on delete cascade,
  scope text not null check (scope = 'library'),
  starts_at timestamptz not null,
  ends_at timestamptz not null check (ends_at > starts_at),
  revoked_at timestamptz,
  issuer text not null check (issuer in ('admin','payment','trial')),
  external_ref text not null unique check (char_length(external_ref) between 1 and 200),
  created_at timestamptz not null default now()
);
create index scholar_entitlements_user_time on public.scholar_entitlements(user_id,ends_at);
alter table public.scholar_entitlements enable row level security;
revoke all on public.scholar_entitlements from public, anon, authenticated;
grant select (id, user_id, scope, starts_at, ends_at, revoked_at) on public.scholar_entitlements to authenticated;
grant select, insert, update on public.scholar_entitlements to service_role;
create policy scholar_entitlement_read on public.scholar_entitlements for select to authenticated
  using (user_id = (select auth.uid()));

create function public.scholar_has_library_access()
returns boolean language sql stable security definer set search_path = '' as $$
  select public.scholar_verified_student() and exists (
    select 1 from public.scholar_entitlements e
      where e.user_id = auth.uid() and e.scope = 'library'
      and e.revoked_at is null and e.starts_at <= now() and e.ends_at > now()
  );
$$;
revoke all on function public.scholar_has_library_access() from public, anon, authenticated;
grant execute on function public.scholar_has_library_access() to authenticated;

create table public.scholar_books (
  book_id text primary key check (book_id ~ '^UYM-(00[1-9]|0[1-4][0-9]|050)$'),
  title text not null check (char_length(btrim(title)) between 1 and 300),
  visible boolean not null default false
);
alter table public.scholar_books enable row level security;
revoke all on public.scholar_books from public, anon, authenticated;
grant select on public.scholar_books to authenticated;
grant select, insert, update on public.scholar_books to service_role;
create policy scholar_book_catalog on public.scholar_books for select to authenticated
  using (visible and (select public.scholar_verified_student()));

create table public.scholar_releases (
  book_id text not null references public.scholar_books(book_id),
  version text not null check (version ~ '^(0|[1-9][0-9]*)[.](0|[1-9][0-9]*)[.](0|[1-9][0-9]*)$' and char_length(version) <= 64),
  sha256 text not null check (sha256 ~ '^[a-f0-9]{64}$'),
  source_commit text not null check (source_commit ~ '^[a-f0-9]{40}$'),
  bytes bigint not null check (bytes > 0),
  object_key text not null check (object_key = 'books/' || book_id || '/' || version || '/' || sha256 || '.pdf'),
  published_at timestamptz not null default now(),
  active boolean not null default false,
  primary key(book_id, version)
);
create unique index scholar_one_active_release on public.scholar_releases(book_id) where active;
alter table public.scholar_releases enable row level security;
revoke all on public.scholar_releases from public, anon, authenticated;
grant select on public.scholar_releases to authenticated;
grant select, insert on public.scholar_releases to service_role;
-- service_role has implicit default privileges on some deployments; explicitly narrow them.
revoke update, delete, truncate on public.scholar_releases from service_role;
grant update (active) on public.scholar_releases to service_role;
create policy scholar_release_access on public.scholar_releases for select to authenticated
  using (active and (select public.scholar_has_library_access())
    and exists (select 1 from public.scholar_books b
      where b.book_id = scholar_releases.book_id and b.visible));

commit;
