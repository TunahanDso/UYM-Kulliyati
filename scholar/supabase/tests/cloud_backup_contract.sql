\set ON_ERROR_STOP on
begin;
insert into auth.users(id,email,email_confirmed_at,banned_until) values
 ('10000000-0000-4000-8000-000000000001','a@std.yildiz.edu.tr',now(),null),
 ('10000000-0000-4000-8000-000000000002','b@std.yildiz.edu.tr',now(),null),
 ('10000000-0000-4000-8000-000000000003','c@std.yildiz.edu.tr',null,null);
set local role authenticated;
select set_config('request.jwt.claims','{"sub":"10000000-0000-4000-8000-000000000001"}',true);
do $$
declare p jsonb := '{"format":1,"reading":[],"bookmarks":[],"notes":[{"text":"synthetic A"}],"markup":[],"planner":[],"notebook":[]}';
begin
 if public.scholar_cloud_put(0,p) is distinct from 1 then raise exception 'first write'; end if;
 if public.scholar_cloud_put(0,p) is not null then raise exception 'duplicate creation'; end if;
 if public.scholar_cloud_put(1,p) is distinct from 2 then raise exception 'CAS update'; end if;
 if public.scholar_cloud_put(1,p) is not null then raise exception 'stale write accepted'; end if;
 if (select count(*) from public.scholar_cloud_backup)<>1 then raise exception 'own read'; end if;
 begin
  perform public.scholar_cloud_put(2,'{"format":1}'::jsonb);
  raise exception 'bad payload accepted';
 exception when check_violation then null; end;
 begin
  perform public.scholar_cloud_put(2,jsonb_set(p,'{notes}',jsonb_build_array(repeat('x',2097153))));
  raise exception 'oversize accepted';
 exception when check_violation then null; end;
 begin
  update public.scholar_cloud_backup set revision=99;
  raise exception 'revision tampering accepted';
 exception when insufficient_privilege then null; end;
end $$;
select set_config('request.jwt.claims','{"sub":"10000000-0000-4000-8000-000000000002"}',true);
do $$
declare p jsonb := '{"format":1,"reading":[],"bookmarks":[],"notes":[],"markup":[],"planner":[],"notebook":[]}';
begin
 if exists(select 1 from public.scholar_cloud_backup) then raise exception 'cross-account read'; end if;
 if public.scholar_cloud_put(2,p) is not null then raise exception 'cross-account update'; end if;
 if public.scholar_cloud_put(0,p) is distinct from 1 then raise exception 'independent B creation'; end if;
 if (select count(*) from public.scholar_cloud_backup)<>1 then raise exception 'B own read'; end if;
 begin
  insert into public.scholar_cloud_backup(user_id,payload) values('10000000-0000-4000-8000-000000000001',p);
  raise exception 'ownership tampering';
 exception when insufficient_privilege then null; end;
end $$;
select set_config('request.jwt.claims','{"sub":"10000000-0000-4000-8000-000000000001"}',true);
do $$ begin
 if public.scholar_cloud_put(2,null) is distinct from 3 then raise exception 'clear backup'; end if;
 if public.scholar_cloud_put(2,null) is not null then raise exception 'stale clear'; end if;
 if not exists(select 1 from public.scholar_cloud_backup where revision=3 and payload is null) then raise exception 'tombstone'; end if;
end $$;
select set_config('request.jwt.claims','{"sub":"10000000-0000-4000-8000-000000000003"}',true);
do $$ begin
 if exists(select 1 from public.scholar_cloud_backup) then raise exception 'unverified read'; end if;
 begin
  perform public.scholar_cloud_put(0,null);
  raise exception 'unverified write';
 exception when insufficient_privilege then null; end;
end $$;
reset role;
set local role anon;
do $$ begin
 begin
  perform public.scholar_cloud_put(0,null);
  raise exception 'anonymous execution';
 exception when insufficient_privilege then null; end;
end $$;
reset role;
rollback;
select 'cloud backup isolation and revision contract passed' as result;
