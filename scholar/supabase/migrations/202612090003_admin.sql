begin;
-- No admin assignment through the client. Only trusted database operators provision this table.
create table public.scholar_admins (
  user_id uuid primary key references auth.users(id) on delete cascade,
  enabled boolean not null default true,
  created_at timestamptz not null default now()
);
alter table public.scholar_admins enable row level security;
revoke all on public.scholar_admins from public, anon, authenticated;
create table public.scholar_admin_audit (
  id bigint generated always as identity primary key,
  actor uuid not null,
  target uuid not null,
  entitlement_id uuid not null,
  action text not null check (action in ('grant','revoke')),
  request_id uuid unique not null,
  reason text not null check (char_length(btrim(reason)) between 3 and 300),
  days integer,
  created_at timestamptz not null default now()
);
alter table public.scholar_admin_audit enable row level security;
revoke all on public.scholar_admin_audit from public, anon, authenticated;
-- AAL2 is checked on every RPC, not trusted from the UI or user_metadata.
create function public.scholar_admin_ready()
returns boolean language sql stable security definer set search_path = '' as $$
  select coalesce(auth.jwt()->>'aal' = 'aal2', false)
    and public.scholar_verified_student()
    and exists (select 1 from public.scholar_admins a where a.user_id=auth.uid() and a.enabled);
$$;
revoke all on function public.scholar_admin_ready() from public, anon, authenticated;
grant execute on function public.scholar_admin_ready() to authenticated;

-- Exact verified address only: no account enumeration or bulk exports.
create function public.scholar_admin_lookup(p_email text)
returns jsonb language plpgsql stable security definer set search_path = '' as $$
declare
  target uuid;
  items jsonb;
begin
  if not public.scholar_admin_ready() then raise exception 'admin MFA required' using errcode='42501'; end if;
  if p_email is null or char_length(p_email)>254 or lower(btrim(p_email)) !~ '^[^@[:space:]]+@std[.]yildiz[.]edu[.]tr$' then raise exception 'invalid student email' using errcode='22023'; end if;
  select u.id into target from auth.users u
    where lower(u.email)=lower(btrim(p_email)) and u.email_confirmed_at is not null
    and (u.banned_until is null or u.banned_until<=now());
  if target is null then return null; end if;
  select coalesce(jsonb_agg(to_jsonb(e)), '[]'::jsonb) into items from (
    select id,issuer,starts_at,ends_at,revoked_at from public.scholar_entitlements
    where user_id=target and scope='library'
    order by created_at desc limit 100
  ) e;
  return jsonb_build_object('user_id',target,'entitlements',items,
    'active',exists(select 1 from public.scholar_entitlements e where e.user_id=target and e.scope='library' and e.revoked_at is null and e.starts_at<=now() and e.ends_at>now()));
end;
$$;
revoke all on function public.scholar_admin_lookup(text) from public,anon,authenticated;
grant execute on function public.scholar_admin_lookup(text) to authenticated;

create function public.scholar_admin_grant(p_target uuid,p_days integer,p_reason text,p_request uuid)
returns uuid language plpgsql security definer set search_path = '' as $$
declare
  actor uuid:=auth.uid();
  eid uuid;
  prior public.scholar_admin_audit%rowtype;
begin
  if not public.scholar_admin_ready() then raise exception 'admin MFA required' using errcode='42501'; end if;
  if p_target is null or p_target=actor or p_request is null or p_days is null or p_days not between 1 and 366 or p_reason is null or char_length(btrim(p_reason)) not between 3 and 300 then raise exception 'invalid grant' using errcode='22023'; end if;
  -- Serialize retry identity and per-target mutations. Never trust a client-supplied issuer.
  perform pg_catalog.pg_advisory_xact_lock(pg_catalog.hashtextextended(p_request::text, 813));
  select * into prior from public.scholar_admin_audit where request_id=p_request;
  if found then
    if prior.actor=actor and prior.target=p_target and prior.action='grant' and prior.days=p_days and prior.reason=btrim(p_reason) then return prior.entitlement_id; end if;
    raise exception 'request identity conflict' using errcode='22023';
  end if;
  perform 1 from auth.users u where u.id=p_target and u.email_confirmed_at is not null
    and lower(coalesce(u.email,'')) ~ '^[^@[:space:]]+@std[.]yildiz[.]edu[.]tr$'
    and (u.banned_until is null or u.banned_until<=now()) for update;
  if not found then raise exception 'verified student required' using errcode='22023'; end if;
  insert into public.scholar_entitlements(user_id,scope,starts_at,ends_at,issuer,external_ref)
    values(p_target,'library',now(),now()+pg_catalog.make_interval(days=>p_days),'admin','admin-grant-'||p_request::text) returning id into eid;
  insert into public.scholar_admin_audit(actor,target,entitlement_id,action,request_id,reason,days)
    values(actor,p_target,eid,'grant',p_request,btrim(p_reason),p_days);
  return eid;
end;
$$;
revoke all on function public.scholar_admin_grant(uuid,integer,text,uuid) from public,anon,authenticated;
grant execute on function public.scholar_admin_grant(uuid,integer,text,uuid) to authenticated;

-- Payment-issued grants are deliberately outside this complimentary membership workflow.
create function public.scholar_admin_revoke(p_entitlement uuid,p_reason text,p_request uuid)
returns uuid language plpgsql security definer set search_path = '' as $$
declare
  actor uuid:=auth.uid();
  item public.scholar_entitlements%rowtype;
  prior public.scholar_admin_audit%rowtype;
begin
  if not public.scholar_admin_ready() then raise exception 'admin MFA required' using errcode='42501'; end if;
  if p_entitlement is null or p_request is null or p_reason is null or char_length(btrim(p_reason)) not between 3 and 300 then raise exception 'invalid revoke' using errcode='22023'; end if;
  perform pg_catalog.pg_advisory_xact_lock(pg_catalog.hashtextextended(p_request::text,813));
  select * into prior from public.scholar_admin_audit where request_id=p_request;
  if found then
    if prior.actor=actor and prior.entitlement_id=p_entitlement and prior.action='revoke' and prior.reason=btrim(p_reason) then return prior.entitlement_id; end if;
    raise exception 'request identity conflict' using errcode='22023';
  end if;
  select * into item from public.scholar_entitlements where id=p_entitlement for update;
  if not found or item.user_id=actor or item.issuer not in ('admin','trial') or item.revoked_at is not null then raise exception 'grant cannot be revoked' using errcode='22023'; end if;
  update public.scholar_entitlements set revoked_at=now() where id=p_entitlement;
  insert into public.scholar_admin_audit(actor,target,entitlement_id,action,request_id,reason)
    values(actor,item.user_id,p_entitlement,'revoke',p_request,btrim(p_reason));
  return p_entitlement;
end;
$$;
revoke all on function public.scholar_admin_revoke(uuid,text,uuid) from public,anon,authenticated;
grant execute on function public.scholar_admin_revoke(uuid,text,uuid) to authenticated;
commit;
