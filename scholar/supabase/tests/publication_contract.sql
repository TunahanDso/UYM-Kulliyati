-- Run in the staging SQL editor AFTER the publication migration.
-- Rolls back every mutation; choose unused fixture version.
begin;
do $$
begin
  if has_function_privilege('authenticated','public.scholar_publish_release(text,text,text,text,text,bigint,boolean)','EXECUTE')
     or has_function_privilege('anon','public.scholar_publish_release(text,text,text,text,text,bigint,boolean)','EXECUTE') then
    raise exception 'publisher callable by clients';
  end if;
  if not has_function_privilege('service_role','public.scholar_publish_release(text,text,text,text,text,bigint,boolean)','EXECUTE') then
    raise exception 'publisher permission absent';
  end if;
  if exists(select 1 from public.scholar_books where book_id='UYM-050') then
    raise exception 'fixture book already exists; aborting safely';
  end if;
end $$;
set local role service_role;
select public.scholar_publish_release('UYM-050','Fixture','999.0.0',repeat('a',64),repeat('b',40),100,false);
do $$
begin
 if exists(select 1 from public.scholar_books where book_id='UYM-050' and visible) then
  raise exception 'staged book visible';
 end if;
end $$;
select public.scholar_publish_release('UYM-050','Fixture','999.0.0',repeat('a',64),repeat('b',40),100,true);
select public.scholar_publish_release('UYM-050','Fixture','999.0.1',repeat('c',64),repeat('b',40),200,true);
do $$
begin
 if (select count(*) from public.scholar_releases where book_id='UYM-050' and active)<>1
    or not exists(select 1 from public.scholar_releases where book_id='UYM-050' and version='999.0.1' and active) then
  raise exception 'activation failed';
 end if;
 begin
  perform public.scholar_publish_release('UYM-050','Fixture','999.0.1',repeat('d',64),repeat('b',40),200,true);
  raise exception 'conflicting release accepted';
 exception when raise_exception then
  if sqlerrm <> 'release identity conflict: choose a new version' then raise; end if;
 end;
end $$;
select public.scholar_publish_release('UYM-050','Fixture','999.0.0',repeat('a',64),repeat('b',40),100,true);
do $$
begin
 if not exists(select 1 from public.scholar_releases where book_id='UYM-050' and version='999.0.0' and active) then
  raise exception 'rollback failed';
 end if;
end $$;
rollback;
