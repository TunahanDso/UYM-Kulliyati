-- Run only on disposable CI database; synthetic accounts and claims, never live auth.
begin;
insert into auth.users(id,email,email_confirmed_at) values
 ('10000000-0000-4000-8000-000000000001','admin@std.yildiz.edu.tr',now()),
 ('10000000-0000-4000-8000-000000000002','student@std.yildiz.edu.tr',now()),
 ('10000000-0000-4000-8000-000000000003','unverified@std.yildiz.edu.tr',null);
insert into public.scholar_admins(user_id) values ('10000000-0000-4000-8000-000000000001');
insert into public.scholar_entitlements(id,user_id,scope,starts_at,ends_at,issuer,external_ref) values
 ('20000000-0000-4000-8000-000000000001','10000000-0000-4000-8000-000000000002','library',now(),now()+interval '1 day','payment','ci-payment');
set local role authenticated;
select set_config('request.jwt.claims','{"sub":"10000000-0000-4000-8000-000000000002","aal":"aal2"}',true);
do $$
begin
 if public.scholar_admin_eligible() then raise exception 'non-admin eligible'; end if;
 if public.scholar_admin_ready() then raise exception 'non-admin admitted'; end if;
 begin perform public.scholar_admin_lookup('admin@std.yildiz.edu.tr');raise exception 'lookup admitted';exception when insufficient_privilege then null;end;
 begin perform public.scholar_admin_grant('10000000-0000-4000-8000-000000000001',30,'CI attempt','30000000-0000-4000-8000-000000000001');raise exception 'grant admitted';exception when insufficient_privilege then null;end;
 begin insert into public.scholar_admins(user_id) values(auth.uid());raise exception 'self escalation admitted';exception when insufficient_privilege then null;end;
end $$;
select set_config('request.jwt.claims','{"sub":"10000000-0000-4000-8000-000000000001","aal":"aal1"}',true);
do $$ begin
 if not public.scholar_admin_eligible() then raise exception 'AAL1 eligibility absent';end if;
 if public.scholar_admin_ready() then raise exception 'MFA bypass';end if;
 begin perform public.scholar_admin_lookup('student@std.yildiz.edu.tr');raise exception 'AAL1 lookup admitted';exception when insufficient_privilege then null;end;
end $$;
select set_config('request.jwt.claims','{"sub":"10000000-0000-4000-8000-000000000001","aal":"aal2"}',true);
do $$
declare eid uuid; again uuid; result jsonb;
begin
 if not public.scholar_admin_eligible() or not public.scholar_admin_ready() then raise exception 'admin rejected';end if;
 result:=public.scholar_admin_lookup('student@std.yildiz.edu.tr');
 if result->>'user_id' is distinct from '10000000-0000-4000-8000-000000000002' then raise exception 'lookup mismatch';end if;
 if public.scholar_admin_lookup('unverified@std.yildiz.edu.tr') is not null then raise exception 'unverified exposed';end if;
 eid:=public.scholar_admin_grant('10000000-0000-4000-8000-000000000002',30,'CI grant','30000000-0000-4000-8000-000000000002');
 again:=public.scholar_admin_grant('10000000-0000-4000-8000-000000000002',30,'CI grant','30000000-0000-4000-8000-000000000002');
 if eid is distinct from again then raise exception 'grant retry duplicated';end if;
 begin perform public.scholar_admin_grant('10000000-0000-4000-8000-000000000002',31,'CI grant','30000000-0000-4000-8000-000000000002');raise exception 'replay mismatch admitted';exception when invalid_parameter_value then null;end;
 begin perform public.scholar_admin_grant(auth.uid(),30,'CI self','30000000-0000-4000-8000-000000000003');raise exception 'self grant admitted';exception when invalid_parameter_value then null;end;
 begin perform public.scholar_admin_revoke('20000000-0000-4000-8000-000000000001','CI payment','30000000-0000-4000-8000-000000000004');raise exception 'payment revoke admitted';exception when invalid_parameter_value then null;end;
 perform public.scholar_admin_revoke(eid,'CI revoke','30000000-0000-4000-8000-000000000005');
 perform public.scholar_admin_revoke(eid,'CI revoke','30000000-0000-4000-8000-000000000005');
 begin perform * from public.scholar_admin_audit;raise exception 'audit exposed';exception when insufficient_privilege then null;end;
end $$;
reset role;
do $$ begin
 if (select count(*) from public.scholar_admin_audit)<>2 then raise exception 'audit duplication or omission';end if;
 if (select count(*) from public.scholar_entitlements where issuer='admin' and revoked_at is not null)<>1 then raise exception 'revocation missing';end if;
 if not exists(select 1 from public.scholar_entitlements where issuer='payment' and revoked_at is null) then raise exception 'payment changed';end if;
end $$;
update public.scholar_admins set enabled=false;
set local role authenticated;
do $$ begin if public.scholar_admin_eligible() or public.scholar_admin_ready() then raise exception 'disabled admin admitted';end if;end $$;
rollback;
