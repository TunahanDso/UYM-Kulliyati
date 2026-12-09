\set ON_ERROR_STOP on
begin;
set local role service_role;
do $$
declare p jsonb:='[{"number":1,"title":"A","status":"draft","included":true},{"number":2,"title":"B","status":"planned","included":false}]'; r jsonb;
begin
 r:=public.scholar_ci_preview('UYM-004','Test',repeat('a',40),'0.1.100',repeat('b',64),1000,10,p);
 if r->>'state' is distinct from 'active_preview' then raise exception 'initial publish failed';end if;
 r:=public.scholar_ci_preview('UYM-004','Test',repeat('a',40),'0.1.101',repeat('b',64),1000,10,p);
 if r->>'state' is distinct from 'unchanged' then raise exception 'duplicate publish';end if;
 begin
   perform public.scholar_ci_preview('UYM-004','Test',repeat('c',40),'0.1.99',repeat('d',64),1000,10,p);
   raise exception 'old run accepted' using errcode='XX000';
 exception when raise_exception then null;end;
 begin
   perform public.scholar_ci_preview('UYM-004','Test',repeat('c',40),'0.1.102',repeat('d',64),1000,10,'[{"number":1,"title":"A","status":"planned","included":true}]');
   raise exception 'invalid catalog accepted' using errcode='XX000';
 exception when raise_exception then null;end;
 if not exists(select 1 from public.scholar_editorial_catalog where book_id='UYM-004' and source_commit=repeat('a',40) and preview_version='0.1.100') then raise exception 'failed publish changed catalog';end if;
 r:=public.scholar_ci_preview('UYM-004','Test',repeat('c',40),'0.1.102',repeat('d',64),1000,10,p);
 if r->>'state' is distinct from 'active_preview' then raise exception 'new publish failed';end if;
 perform public.scholar_publish_release('UYM-004','Final','1.0.0',repeat('e',64),repeat('f',40),1000,true);
 r:=public.scholar_ci_preview('UYM-004','Test',repeat('c',40),'0.1.103',repeat('d',64),1000,10,p);
 if r->>'state' is distinct from 'final_preserved' then raise exception 'final downgrade';end if;
 begin
   perform public.scholar_ci_preview('UYM-001','Test',repeat('c',40),'0.1.103',repeat('d',64),1000,10,p);
   raise exception 'wrong book accepted' using errcode='XX000';
 exception when raise_exception then null;end;
end $$;
reset role;
set local role authenticated;
do $$ begin
 begin
 perform public.scholar_ci_preview('UYM-004','Test',repeat('a',40),'0.1.105',repeat('b',64),1000,10,'[]');
 raise exception 'student publication allowed';
 exception when insufficient_privilege then null;end;
end $$;
reset role;
rollback;
select 'atomic CI publication contract passed' as result;
