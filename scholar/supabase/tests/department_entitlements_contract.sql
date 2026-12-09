\set ON_ERROR_STOP on
begin;
insert into auth.users values
 ('10000000-0000-4000-8000-000000000001','a@std.yildiz.edu.tr',now(),null),
 ('10000000-0000-4000-8000-000000000002','b@std.yildiz.edu.tr',now(),null),
 ('10000000-0000-4000-8000-000000000003','c@std.yildiz.edu.tr',null,null),
 ('10000000-0000-4000-8000-000000000004','d@std.yildiz.edu.tr',now(),null);
insert into public.scholar_departments values ('mechatronics','Mekatronik',true),('electrical','Elektrik',true);
insert into public.scholar_department_books values ('mechatronics','UYM-001'),('electrical','UYM-002');
insert into public.scholar_books values ('UYM-001','A',true),('UYM-002','B',true);
insert into public.scholar_releases(book_id,version,sha256,source_commit,bytes,object_key,active)
 select book_id,'1.0.0',repeat('a',64),repeat('b',40),100,'books/'||book_id||'/1.0.0/'||repeat('a',64)||'.pdf',true from public.scholar_books;
insert into public.scholar_entitlements(user_id,scope,department_id,starts_at,ends_at,issuer,external_ref) values
 ('10000000-0000-4000-8000-000000000001','department','mechatronics',now()-interval '1 day',now()+interval '1 day','payment','test1'),
 ('10000000-0000-4000-8000-000000000002','library',null,now()-interval '1 day',now()+interval '1 day','admin','test2'),
 ('10000000-0000-4000-8000-000000000003','library',null,now()-interval '1 day',now()+interval '1 day','admin','test3'),
 ('10000000-0000-4000-8000-000000000004','department','mechatronics',now()-interval '2 day',now()-interval '1 day','payment','test4');
set local role authenticated;
select set_config('request.jwt.claim.sub','10000000-0000-4000-8000-000000000001',true);
do $$ begin
 if not public.scholar_has_book_access('UYM-001') or public.scholar_has_book_access('UYM-002') or public.scholar_has_library_access() then raise exception 'department scope leak'; end if;
 if (select count(*) from public.scholar_releases)<>1 then raise exception 'release RLS failed'; end if;
 if (select count(*) from public.scholar_entitlements)<>1 then raise exception 'entitlement ownership failed'; end if;
 if has_table_privilege('authenticated','public.scholar_department_books','INSERT') or has_table_privilege('authenticated','public.scholar_entitlements','INSERT') then raise exception 'client can grant itself access'; end if;
end $$;
select set_config('request.jwt.claim.sub','10000000-0000-4000-8000-000000000002',true);
do $$ begin
 if not public.scholar_has_library_access() or (select count(*) from public.scholar_releases)<>2 then raise exception 'legacy full access broken'; end if;
end $$;
select set_config('request.jwt.claim.sub','10000000-0000-4000-8000-000000000003',true);
do $$ begin
 if public.scholar_has_book_access('UYM-001') or (select count(*) from public.scholar_releases)<>0 then raise exception 'unverified access'; end if;
end $$;
select set_config('request.jwt.claim.sub','10000000-0000-4000-8000-000000000004',true);
do $$ begin
 if public.scholar_has_book_access('UYM-001') then raise exception 'expired access'; end if;
end $$;
reset role;
update public.scholar_entitlements set revoked_at=now() where external_ref='test1';
set local role authenticated;
select set_config('request.jwt.claim.sub','10000000-0000-4000-8000-000000000001',true);
do $$ begin
 if public.scholar_has_book_access('UYM-001') then raise exception 'revoked access'; end if;
end $$;
rollback;
