-- Candidate contract only; do not deploy until native client opt-in and restore validation pass.
-- One bounded account-owned backup, with monotonic revision and explicit tombstone.
begin;
create table public.scholar_cloud_backup (
  user_id uuid primary key references auth.users(id) on delete cascade default auth.uid(),
  revision bigint not null default 1 check (revision > 0),
  updated_at timestamptz not null default now(),
  payload jsonb,
  constraint scholar_cloud_payload_v1 check (
    payload is null or (
      octet_length(payload::text) <= 2097152
      and jsonb_typeof(payload) = 'object'
      and payload ?& array['format','reading','bookmarks','notes','markup','planner','notebook']
      and (payload - array['format','reading','bookmarks','notes','markup','planner','notebook']) = '{}'::jsonb
      and payload->'format' = '1'::jsonb
      and jsonb_typeof(payload->'reading') = 'array'
      and jsonb_typeof(payload->'bookmarks') = 'array'
      and jsonb_typeof(payload->'notes') = 'array'
      and jsonb_typeof(payload->'markup') = 'array'
      and jsonb_typeof(payload->'planner') = 'array'
      and jsonb_typeof(payload->'notebook') = 'array'
    )
  )
);
alter table public.scholar_cloud_backup enable row level security;
revoke all on public.scholar_cloud_backup from public, anon, authenticated;
grant select on public.scholar_cloud_backup to authenticated;
grant insert(payload), update(payload) on public.scholar_cloud_backup to authenticated;
create policy scholar_cloud_read on public.scholar_cloud_backup for select to authenticated
  using (user_id=(select auth.uid()) and (select public.scholar_verified_student()));
create policy scholar_cloud_insert on public.scholar_cloud_backup for insert to authenticated
  with check (user_id=(select auth.uid()) and (select public.scholar_verified_student()));
create policy scholar_cloud_update on public.scholar_cloud_backup for update to authenticated
  using (user_id=(select auth.uid()) and (select public.scholar_verified_student()))
  with check (user_id=(select auth.uid()) and (select public.scholar_verified_student()));

-- Server-owned revision and timestamp, even when called directly through the Data API.
create function public.scholar_cloud_backup_revision()
returns trigger language plpgsql security invoker set search_path='' as $$
begin
  if new.user_id <> old.user_id then raise exception 'Backup owner is immutable'; end if;
  new.revision := old.revision + 1;
  new.updated_at := clock_timestamp();
  return new;
end;
$$;
revoke all on function public.scholar_cloud_backup_revision() from public, anon, authenticated;
create trigger scholar_cloud_revision before update on public.scholar_cloud_backup
for each row execute function public.scholar_cloud_backup_revision();

-- Optimistic compare-and-set; returns null on revision conflict. No elevated privileges.
-- Null payload explicitly clears the backup but retains the revision to prevent ABA.
create function public.scholar_cloud_put(p_expected bigint, p_payload jsonb)
returns bigint language plpgsql security invoker set search_path='' as $$
declare result bigint;
begin
  if auth.uid() is null or not public.scholar_verified_student() then
    raise exception 'Verified account required' using errcode='42501';
  end if;
  if p_expected is null or p_expected<0 then raise exception 'Invalid revision' using errcode='22023'; end if;
  if p_expected=0 then
    insert into public.scholar_cloud_backup(payload) values(p_payload)
      on conflict(user_id) do nothing returning revision into result;
  else
    update public.scholar_cloud_backup set payload=p_payload
      where user_id=auth.uid() and revision=p_expected returning revision into result;
  end if;
  return result;
end;
$$;
revoke all on function public.scholar_cloud_put(bigint,jsonb) from public, anon, authenticated;
grant execute on function public.scholar_cloud_put(bigint,jsonb) to authenticated;
commit;
