\set ON_ERROR_STOP on
begin;
insert into auth.users(id,email,email_confirmed_at) values
 ('10000000-0000-4000-8000-000000000001','test@std.yildiz.edu.tr',now()),
 ('10000000-0000-4000-8000-000000000002','unverified@std.yildiz.edu.tr',null);
set local role service_role;
do $$
declare p jsonb:='[{"number":1,"title":"A","status":"draft","included":true},{"number":2,"title":"B","status":"planned","included":false}]';
begin
 if not public.scholar_editorial_set('UYM-004','Test',repeat('a',40),p,null) then raise exception 'initial insert failed';end if;
 if public.scholar_editorial_set('UYM-004','Test',repeat('b',40),p,null) then raise exception 'stale writer admitted';end if;
 perform public.scholar_activate_preview('UYM-004',repeat('a',40),null,'0.1.1',repeat('b',64),1000,10);
 if not exists(select 1 from public.scholar_editorial_catalog where book_id='UYM-004' and preview_chapters=1 and preview_pages=10) then raise exception 'preview metadata absent';end if;
 begin perform public.scholar_activate_preview('UYM-004',repeat('c',40),'0.1.1','0.1.2',repeat('d',64),1000,10);raise exception 'wrong source admitted' using errcode='XX000';exception when raise_exception then null;end;
 begin perform public.scholar_editorial_set('UYM-005','Bad',repeat('a',40),'[{"number":1,"title":"A","status":"planned","included":true}]',null);raise exception 'planned content admitted' using errcode='XX000';exception when raise_exception then null;end;
 if not public.scholar_editorial_set('UYM-004','Test',repeat('c',40),p,repeat('a',40)) then raise exception 'progress update failed';end if;
 if not exists(select 1 from public.scholar_editorial_catalog where preview_source_commit=repeat('a',40) and source_commit=repeat('c',40)) then raise exception 'preview source rewritten';end if;
end $$;
reset role;
set local role authenticated;
select set_config('request.jwt.claims','{"sub":"10000000-0000-4000-8000-000000000001"}',true);
do $$ begin
 if (select count(*) from public.scholar_editorial_catalog)<>1 then raise exception 'verified read denied';end if;
 begin update public.scholar_editorial_catalog set title='bad';raise exception 'student write allowed';exception when insufficient_privilege then null;end;
 begin perform public.scholar_activate_preview('UYM-004',repeat('c',40),'0.1.1','0.1.2',repeat('d',64),1000,10);raise exception 'student publication allowed';exception when insufficient_privilege then null;end;
end $$;
select set_config('request.jwt.claims','{"sub":"10000000-0000-4000-8000-000000000002"}',true);
do $$ begin if exists(select 1 from public.scholar_editorial_catalog) then raise exception 'unverified read allowed';end if;end $$;
reset role;
set local role service_role;
do $$ begin
 perform public.scholar_publish_release('UYM-004','Final','1.0.0',repeat('e',64),repeat('c',40),1000,true);
 if exists(select 1 from public.scholar_editorial_catalog where preview_version is not null) then raise exception 'stale preview marker';end if;
 begin perform public.scholar_activate_preview('UYM-004',repeat('c',40),'1.0.0','0.1.2',repeat('d',64),1000,10);raise exception 'final downgraded' using errcode='XX000';exception when raise_exception then null;end;
end $$;
reset role;
rollback;
select 'editorial catalog and preview publication contract passed' as result;
