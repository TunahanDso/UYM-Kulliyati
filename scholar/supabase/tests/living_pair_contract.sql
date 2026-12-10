\set ON_ERROR_STOP on
begin;
set local role service_role;
do $$
declare ch jsonb:='[{"number":1,"title":"A","status":"draft","included":true}]';r jsonb;
begin
 r:=public.scholar_ci_living_pair_snapshot('UYM-008','Pilot',repeat('a',40),'0.1.41',repeat('c',64),1001,10,ch,repeat('a',40),'0.1.40',repeat('f',64),repeat('d',64),repeat('e',64));
 if r->>'state' is distinct from 'active_changed' then raise exception 'wrong active hash accepted';end if;
 r:=public.scholar_ci_living_pair_snapshot('UYM-008','Pilot',repeat('a',40),'0.1.41',repeat('b',64),1000,10,ch,repeat('a',40),'0.1.40',repeat('b',64),repeat('d',64),repeat('e',64));
 if r->>'state' is distinct from 'same_pdf_requires_manifest_promotion' then raise exception 'same hash accepted';end if;
 if exists(select 1 from public.scholar_living_release_bindings) then raise exception 'failed attempt wrote binding';end if;
 r:=public.scholar_ci_living_pair_snapshot('UYM-008','Pilot',repeat('a',40),'0.1.41',repeat('c',64),1001,10,ch,repeat('a',40),'0.1.40',repeat('b',64),repeat('d',64),repeat('e',64));
 if r->>'state' is distinct from 'active_preview_pair' then raise exception 'same source paired upgrade rejected';end if;
 if not exists(select 1 from public.scholar_living_release_bindings where book_id='UYM-008' and version='0.1.41' and pdf_sha256=repeat('c',64) and manifest_sha256=repeat('d',64) and pair_receipt_sha256=repeat('e',64)) then raise exception 'missing binding';end if;
 if not exists(select 1 from public.scholar_releases where book_id='UYM-008' and active and version='0.1.41') then raise exception 'missing activation';end if;
 r:=public.scholar_ci_living_pair_snapshot('UYM-008','Pilot',repeat('a',40),'0.1.42',repeat('f',64),1002,10,ch,repeat('a',40),'0.1.40',repeat('b',64),repeat('d',64),repeat('e',64));
 if r->>'state' is distinct from 'active_changed' then raise exception 'stale snapshot accepted';end if;
 -- A duplicate binding forces the transaction's activation substatement to roll back.
 insert into public.scholar_living_release_bindings(book_id,version,source_commit,pdf_sha256,manifest_sha256,pair_receipt_sha256) values('UYM-008','0.1.42',repeat('a',40),repeat('f',64),repeat('d',64),repeat('e',64));
 begin
  perform public.scholar_ci_living_pair_snapshot('UYM-008','Pilot',repeat('a',40),'0.1.42',repeat('f',64),1002,10,ch,repeat('a',40),'0.1.41',repeat('c',64),repeat('d',64),repeat('e',64));
  raise exception 'duplicate binding accepted';
 exception when unique_violation then null;end;
 if not exists(select 1 from public.scholar_releases where book_id='UYM-008' and active and version='0.1.41') then raise exception 'atomic rollback failed';end if;
 perform public.scholar_publish_release('UYM-008','Final','1.0.0',repeat('e',64),repeat('a',40),1002,true);
 r:=public.scholar_ci_living_pair_snapshot('UYM-008','Pilot',repeat('a',40),'0.1.43',repeat('f',64),1002,10,ch,repeat('a',40),'0.1.41',repeat('c',64),repeat('d',64),repeat('e',64));
 if r->>'state' is distinct from 'final_preserved' then raise exception 'final downgraded';end if;
end $$;
reset role;
set local role authenticated;
do $$ begin
 if has_function_privilege(current_user,'public.scholar_ci_living_pair_snapshot(text,text,text,text,text,bigint,integer,jsonb,text,text,text,text,text)','EXECUTE') then raise exception 'student has activation permission';end if;
 if has_table_privilege(current_user,'public.scholar_living_release_bindings','INSERT') then raise exception 'student has binding write permission';end if;
end $$;
reset role;
rollback;
select 'isolated paired activation contract passed' as result;
