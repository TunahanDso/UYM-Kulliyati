-- Trusted service only. All four allowed book IDs, atomic catalog+release update.
begin;
create or replace function public.scholar_ci_preview(p_book text,p_title text,p_source text,p_version text,p_sha text,p_bytes bigint,p_pages integer,p_chapters jsonb)
returns jsonb language plpgsql security invoker set search_path='' as $$
declare c public.scholar_editorial_catalog%rowtype; a public.scholar_releases%rowtype; ok boolean; result jsonb;
begin
 if p_book is null or p_book !~ '^UYM-(00[1-9]|0[1-9][0-9]|[1-9][0-9]{2}) or p_source is null or p_source !~ '^[a-f0-9]{40}$'
 or p_version is null or p_version !~ '^0[.]1[.][1-9][0-9]{0,19}$'
 or p_sha is null or p_sha !~ '^[a-f0-9]{64}$' or p_bytes is null or p_bytes not between 1 and 33554432
 or p_pages is null or p_pages not between 1 and 100000 then raise exception 'invalid CI preview';end if;
 perform pg_catalog.pg_advisory_xact_lock(pg_catalog.hashtextextended(p_book,904));
 select * into c from public.scholar_editorial_catalog where book_id=p_book for update;
 insert into public.scholar_books(book_id,title,visible) values(p_book,p_title,false) on conflict(book_id) do nothing;
 perform 1 from public.scholar_books where book_id=p_book for update;
 select * into a from public.scholar_releases where book_id=p_book and active;
 if a.version is not null then
   if split_part(a.version,'.',1)<>'0' then return jsonb_build_object('state','final_preserved');end if;
   if a.source_commit=p_source and c.preview_source_commit=p_source and c.preview_version=a.version then
     return jsonb_build_object('state','unchanged','version',a.version);
   end if;
   if string_to_array(a.version,'.')::numeric[] >= string_to_array(p_version,'.')::numeric[] then
     raise exception 'stale CI run';
   end if;
 end if;
 ok:=public.scholar_editorial_set(p_book,p_title,p_source,p_chapters,c.source_commit);
 if ok is distinct from true then raise exception 'catalog changed';end if;
 result:=public.scholar_activate_preview(p_book,p_source,a.version,p_version,p_sha,p_bytes,p_pages);
 return result||jsonb_build_object('state','active_preview','version',p_version);
end;
$$;
revoke all on function public.scholar_ci_preview(text,text,text,text,text,bigint,integer,jsonb) from public,anon,authenticated;
grant execute on function public.scholar_ci_preview(text,text,text,text,text,bigint,integer,jsonb) to service_role;
commit;
 or p_source is null or p_source !~ '^[a-f0-9]{40}$'
 or p_version is null or p_version !~ '^0[.]1[.][1-9][0-9]{0,19}$'
 or p_sha is null or p_sha !~ '^[a-f0-9]{64}$' or p_bytes is null or p_bytes not between 1 and 104857600
 or p_pages is null or p_pages not between 1 and 100000 then raise exception 'invalid CI preview';end if;
 perform pg_catalog.pg_advisory_xact_lock(pg_catalog.hashtextextended(p_book,904));
 select * into c from public.scholar_editorial_catalog where book_id=p_book for update;
 insert into public.scholar_books(book_id,title,visible) values(p_book,p_title,false) on conflict(book_id) do nothing;
 perform 1 from public.scholar_books where book_id=p_book for update;
 select * into a from public.scholar_releases where book_id=p_book and active;
 if a.version is not null then
   if split_part(a.version,'.',1)<>'0' then return jsonb_build_object('state','final_preserved');end if;
   if a.source_commit=p_source and c.preview_source_commit=p_source and c.preview_version=a.version then
     return jsonb_build_object('state','unchanged','version',a.version);
   end if;
   if string_to_array(a.version,'.')::numeric[] >= string_to_array(p_version,'.')::numeric[] then
     raise exception 'stale CI run';
   end if;
 end if;
 ok:=public.scholar_editorial_set(p_book,p_title,p_source,p_chapters,c.source_commit);
 if ok is distinct from true then raise exception 'catalog changed';end if;
 result:=public.scholar_activate_preview(p_book,p_source,a.version,p_version,p_sha,p_bytes,p_pages);
 return result||jsonb_build_object('state','active_preview','version',p_version);
end;
$$;
revoke all on function public.scholar_ci_preview(text,text,text,text,text,bigint,integer,jsonb) from public,anon,authenticated;
grant execute on function public.scholar_ci_preview(text,text,text,text,text,bigint,integer,jsonb) to service_role;
commit;
