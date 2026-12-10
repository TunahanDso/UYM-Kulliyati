-- Candidate contract only. Not deployed; apply via reviewed migration.
-- The trusted publisher must verify both R2 objects and the authorized pair receipt before invoking this RPC.
create table public.scholar_living_release_bindings (
 book_id text not null check (book_id ~ '^UYM-[0-9]{3}$'),
 version text not null check (version ~ '^0[.]1[.][1-9][0-9]{0,19}$'),
 source_commit text not null check (source_commit ~ '^[a-f0-9]{40}$'),
 pdf_sha256 text not null check (pdf_sha256 ~ '^[a-f0-9]{64}$'),
 manifest_sha256 text not null check (manifest_sha256 ~ '^[a-f0-9]{64}$'),
 pair_receipt_sha256 text not null check (pair_receipt_sha256 ~ '^[a-f0-9]{64}$'),
 created_at timestamptz not null default now(),
 primary key(book_id,version)
);
alter table public.scholar_living_release_bindings enable row level security;
revoke all on table public.scholar_living_release_bindings from public,anon,authenticated;
grant select,insert on table public.scholar_living_release_bindings to service_role;

-- Publish a verified ancestor snapshot without moving the live writing catalogue backwards.
create function public.scholar_ci_living_pair_snapshot(p_book text,p_title text,p_source text,p_version text,p_sha text,p_bytes bigint,p_pages integer,p_chapters jsonb,p_expected_source text,p_expected_version text,p_expected_sha text,p_living_manifest_sha text,p_pair_receipt_sha text)
returns jsonb language plpgsql security invoker set search_path='' as $$
declare c public.scholar_editorial_catalog%rowtype; a public.scholar_releases%rowtype; included integer:=0; n integer:=0; item jsonb; closed boolean:=false; result jsonb;
begin
 if p_book is null or p_book !~ '^UYM-[0-9]{3}$' or p_book='UYM-000' or p_source is null or p_source !~ '^[a-f0-9]{40}$'
 or p_expected_source is null or p_expected_source !~ '^[a-f0-9]{40}$'
 or p_version is null or p_version !~ '^0[.]1[.][1-9][0-9]{0,19}$' or p_sha is null or p_sha !~ '^[a-f0-9]{64}$'
 or p_bytes is null or p_bytes not between 1 and 33554432 or p_pages is null or p_pages not between 1 and 100000
 or (p_expected_version is null) is distinct from (p_expected_sha is null)
 or (p_expected_sha is not null and p_expected_sha !~ '^[a-f0-9]{64} or char_length(btrim(p_title)) not between 1 and 270 or jsonb_typeof(p_chapters) is distinct from 'array' then raise exception 'invalid preview snapshot';end if;
 if jsonb_array_length(p_chapters) not between 1 and 100 or octet_length(p_chapters::text)>65536 then raise exception 'invalid chapters';end if;
 for item in select value from jsonb_array_elements(p_chapters) loop
  n:=n+1;
  if jsonb_typeof(item) is distinct from 'object' or not (item ?& array['number','title','status','included']) or (item-array['number','title','status','included'])<>'{}'::jsonb or item->'number' is distinct from to_jsonb(n) or jsonb_typeof(item->'title') is distinct from 'string' or char_length(btrim(item->>'title')) not between 1 and 300 or jsonb_typeof(item->'status') is distinct from 'string' or item->>'status' not in ('draft','planned') or jsonb_typeof(item->'included') is distinct from 'boolean' then raise exception 'invalid chapter';end if;
  if item->'included'='true'::jsonb then
   if closed or item->>'status'<>'draft' then raise exception 'invalid prefix';end if;
   included:=included+1;
  else closed:=true;end if;
 end loop;
 if included*5<n or p_pages<included then raise exception 'preview threshold';end if;
 perform pg_catalog.pg_advisory_xact_lock(pg_catalog.hashtextextended(p_book,904));
 if not exists(select 1 from public.scholar_planned_books where book_id=p_book and not retired) then raise exception 'unregistered or retired book';end if;
 select * into c from public.scholar_editorial_catalog where book_id=p_book for update;
 if not found or c.source_commit is distinct from p_expected_source then return jsonb_build_object('state','source_advanced');end if;
 if c.source_commit=p_source and (c.title is distinct from p_title or c.chapters is distinct from p_chapters) then raise exception 'snapshot metadata mismatch';end if;
 insert into public.scholar_books(book_id,title,visible) values(p_book,c.title,false) on conflict(book_id) do nothing;
 perform 1 from public.scholar_books where book_id=p_book for update;
 select * into a from public.scholar_releases where book_id=p_book and active;
 if a.version is not null and split_part(a.version,'.',1)<>'0' then return jsonb_build_object('state','final_preserved');end if;
 if a.version is distinct from p_expected_version or a.sha256 is distinct from p_expected_sha then return jsonb_build_object('state','active_changed');end if;
 if a.version is not null then
  -- Same source is deliberately allowed for a freshly verified PDF/Living Book pair.
  -- The ordinary preview function retains its unchanged-source fast path.
  if a.sha256=p_sha then return jsonb_build_object('state','same_pdf_requires_manifest_promotion');end if;
  if string_to_array(a.version,'.')::numeric[]>=string_to_array(p_version,'.')::numeric[] then raise exception 'stale CI run';end if;
 end if;
 -- The pinned publisher verifies Git ancestry before calling this CAS operation.
 result:=public.scholar_publish_release(p_book,left(c.title,270)||' — Geliştirme baskısı',p_version,p_sha,p_source,p_bytes,true);
 update public.scholar_editorial_catalog set preview_version=p_version,preview_source_commit=p_source,preview_pages=p_pages,preview_chapters=included where book_id=p_book;
 if not exists(select 1 from public.scholar_releases where book_id=p_book and active and version=p_version and source_commit=p_source and sha256=p_sha and bytes=p_bytes) then raise exception 'pair release readback mismatch';end if;
 insert into public.scholar_living_release_bindings(book_id,version,source_commit,pdf_sha256,manifest_sha256,pair_receipt_sha256) values(p_book,p_version,p_source,p_sha,p_living_manifest_sha,p_pair_receipt_sha);
 return result||jsonb_build_object('state','active_preview_pair','version',p_version,'manifest_sha256',p_living_manifest_sha);
end $$;
revoke all on function public.scholar_ci_living_pair_snapshot(text,text,text,text,text,bigint,integer,jsonb,text,text,text,text,text) from public,anon,authenticated;
grant execute on function public.scholar_ci_living_pair_snapshot(text,text,text,text,text,bigint,integer,jsonb,text,text,text,text,text) to service_role;
)
 or p_living_manifest_sha is null or p_living_manifest_sha !~ '^[a-f0-9]{64} or char_length(btrim(p_title)) not between 1 and 270 or jsonb_typeof(p_chapters) is distinct from 'array' then raise exception 'invalid preview snapshot';end if;
 if jsonb_array_length(p_chapters) not between 1 and 100 or octet_length(p_chapters::text)>65536 then raise exception 'invalid chapters';end if;
 for item in select value from jsonb_array_elements(p_chapters) loop
  n:=n+1;
  if jsonb_typeof(item) is distinct from 'object' or not (item ?& array['number','title','status','included']) or (item-array['number','title','status','included'])<>'{}'::jsonb or item->'number' is distinct from to_jsonb(n) or jsonb_typeof(item->'title') is distinct from 'string' or char_length(btrim(item->>'title')) not between 1 and 300 or jsonb_typeof(item->'status') is distinct from 'string' or item->>'status' not in ('draft','planned') or jsonb_typeof(item->'included') is distinct from 'boolean' then raise exception 'invalid chapter';end if;
  if item->'included'='true'::jsonb then
   if closed or item->>'status'<>'draft' then raise exception 'invalid prefix';end if;
   included:=included+1;
  else closed:=true;end if;
 end loop;
 if included*5<n or p_pages<included then raise exception 'preview threshold';end if;
 perform pg_catalog.pg_advisory_xact_lock(pg_catalog.hashtextextended(p_book,904));
 if not exists(select 1 from public.scholar_planned_books where book_id=p_book and not retired) then raise exception 'unregistered or retired book';end if;
 select * into c from public.scholar_editorial_catalog where book_id=p_book for update;
 if not found or c.source_commit is distinct from p_expected_source then return jsonb_build_object('state','source_advanced');end if;
 if c.source_commit=p_source and (c.title is distinct from p_title or c.chapters is distinct from p_chapters) then raise exception 'snapshot metadata mismatch';end if;
 insert into public.scholar_books(book_id,title,visible) values(p_book,c.title,false) on conflict(book_id) do nothing;
 perform 1 from public.scholar_books where book_id=p_book for update;
 select * into a from public.scholar_releases where book_id=p_book and active;
 if a.version is not null and split_part(a.version,'.',1)<>'0' then return jsonb_build_object('state','final_preserved');end if;
 if a.version is distinct from p_expected_version then return jsonb_build_object('state','active_changed');end if;
 if a.version is not null then
  if a.source_commit=p_source and c.preview_source_commit=p_source and c.preview_version=a.version then return jsonb_build_object('state','unchanged','version',a.version);end if;
  if string_to_array(a.version,'.')::numeric[]>=string_to_array(p_version,'.')::numeric[] then raise exception 'stale CI run';end if;
 end if;
 -- The pinned publisher verifies Git ancestry before calling this CAS operation.
 result:=public.scholar_publish_release(p_book,left(c.title,270)||' — Geliştirme baskısı',p_version,p_sha,p_source,p_bytes,true);
 update public.scholar_editorial_catalog set preview_version=p_version,preview_source_commit=p_source,preview_pages=p_pages,preview_chapters=included where book_id=p_book;
 return result||jsonb_build_object('state','active_preview','version',p_version);
end $$;
revoke all on function public.scholar_ci_living_pair_snapshot(text,text,text,text,text,bigint,integer,jsonb,text,text,text,text,text) from public,anon,authenticated;
grant execute on function public.scholar_ci_living_pair_snapshot(text,text,text,text,text,bigint,integer,jsonb,text,text,text,text,text) to service_role;
 or p_pair_receipt_sha is null or p_pair_receipt_sha !~ '^[a-f0-9]{64} or char_length(btrim(p_title)) not between 1 and 270 or jsonb_typeof(p_chapters) is distinct from 'array' then raise exception 'invalid preview snapshot';end if;
 if jsonb_array_length(p_chapters) not between 1 and 100 or octet_length(p_chapters::text)>65536 then raise exception 'invalid chapters';end if;
 for item in select value from jsonb_array_elements(p_chapters) loop
  n:=n+1;
  if jsonb_typeof(item) is distinct from 'object' or not (item ?& array['number','title','status','included']) or (item-array['number','title','status','included'])<>'{}'::jsonb or item->'number' is distinct from to_jsonb(n) or jsonb_typeof(item->'title') is distinct from 'string' or char_length(btrim(item->>'title')) not between 1 and 300 or jsonb_typeof(item->'status') is distinct from 'string' or item->>'status' not in ('draft','planned') or jsonb_typeof(item->'included') is distinct from 'boolean' then raise exception 'invalid chapter';end if;
  if item->'included'='true'::jsonb then
   if closed or item->>'status'<>'draft' then raise exception 'invalid prefix';end if;
   included:=included+1;
  else closed:=true;end if;
 end loop;
 if included*5<n or p_pages<included then raise exception 'preview threshold';end if;
 perform pg_catalog.pg_advisory_xact_lock(pg_catalog.hashtextextended(p_book,904));
 if not exists(select 1 from public.scholar_planned_books where book_id=p_book and not retired) then raise exception 'unregistered or retired book';end if;
 select * into c from public.scholar_editorial_catalog where book_id=p_book for update;
 if not found or c.source_commit is distinct from p_expected_source then return jsonb_build_object('state','source_advanced');end if;
 if c.source_commit=p_source and (c.title is distinct from p_title or c.chapters is distinct from p_chapters) then raise exception 'snapshot metadata mismatch';end if;
 insert into public.scholar_books(book_id,title,visible) values(p_book,c.title,false) on conflict(book_id) do nothing;
 perform 1 from public.scholar_books where book_id=p_book for update;
 select * into a from public.scholar_releases where book_id=p_book and active;
 if a.version is not null and split_part(a.version,'.',1)<>'0' then return jsonb_build_object('state','final_preserved');end if;
 if a.version is distinct from p_expected_version then return jsonb_build_object('state','active_changed');end if;
 if a.version is not null then
  if a.source_commit=p_source and c.preview_source_commit=p_source and c.preview_version=a.version then return jsonb_build_object('state','unchanged','version',a.version);end if;
  if string_to_array(a.version,'.')::numeric[]>=string_to_array(p_version,'.')::numeric[] then raise exception 'stale CI run';end if;
 end if;
 -- The pinned publisher verifies Git ancestry before calling this CAS operation.
 result:=public.scholar_publish_release(p_book,left(c.title,270)||' — Geliştirme baskısı',p_version,p_sha,p_source,p_bytes,true);
 update public.scholar_editorial_catalog set preview_version=p_version,preview_source_commit=p_source,preview_pages=p_pages,preview_chapters=included where book_id=p_book;
 return result||jsonb_build_object('state','active_preview','version',p_version);
end $$;
revoke all on function public.scholar_ci_living_pair_snapshot(text,text,text,text,text,bigint,integer,jsonb,text,text,text,text,text) from public,anon,authenticated;
grant execute on function public.scholar_ci_living_pair_snapshot(text,text,text,text,text,bigint,integer,jsonb,text,text,text,text,text) to service_role;

 or p_title is null or char_length(btrim(p_title)) not between 1 and 270 or jsonb_typeof(p_chapters) is distinct from 'array' then raise exception 'invalid preview snapshot';end if;
 if jsonb_array_length(p_chapters) not between 1 and 100 or octet_length(p_chapters::text)>65536 then raise exception 'invalid chapters';end if;
 for item in select value from jsonb_array_elements(p_chapters) loop
  n:=n+1;
  if jsonb_typeof(item) is distinct from 'object' or not (item ?& array['number','title','status','included']) or (item-array['number','title','status','included'])<>'{}'::jsonb or item->'number' is distinct from to_jsonb(n) or jsonb_typeof(item->'title') is distinct from 'string' or char_length(btrim(item->>'title')) not between 1 and 300 or jsonb_typeof(item->'status') is distinct from 'string' or item->>'status' not in ('draft','planned') or jsonb_typeof(item->'included') is distinct from 'boolean' then raise exception 'invalid chapter';end if;
  if item->'included'='true'::jsonb then
   if closed or item->>'status'<>'draft' then raise exception 'invalid prefix';end if;
   included:=included+1;
  else closed:=true;end if;
 end loop;
 if included*5<n or p_pages<included then raise exception 'preview threshold';end if;
 perform pg_catalog.pg_advisory_xact_lock(pg_catalog.hashtextextended(p_book,904));
 if not exists(select 1 from public.scholar_planned_books where book_id=p_book and not retired) then raise exception 'unregistered or retired book';end if;
 select * into c from public.scholar_editorial_catalog where book_id=p_book for update;
 if not found or c.source_commit is distinct from p_expected_source then return jsonb_build_object('state','source_advanced');end if;
 if c.source_commit=p_source and (c.title is distinct from p_title or c.chapters is distinct from p_chapters) then raise exception 'snapshot metadata mismatch';end if;
 insert into public.scholar_books(book_id,title,visible) values(p_book,c.title,false) on conflict(book_id) do nothing;
 perform 1 from public.scholar_books where book_id=p_book for update;
 select * into a from public.scholar_releases where book_id=p_book and active;
 if a.version is not null and split_part(a.version,'.',1)<>'0' then return jsonb_build_object('state','final_preserved');end if;
 if a.version is distinct from p_expected_version then return jsonb_build_object('state','active_changed');end if;
 if a.version is not null then
  if a.source_commit=p_source and c.preview_source_commit=p_source and c.preview_version=a.version then return jsonb_build_object('state','unchanged','version',a.version);end if;
  if string_to_array(a.version,'.')::numeric[]>=string_to_array(p_version,'.')::numeric[] then raise exception 'stale CI run';end if;
 end if;
 -- The pinned publisher verifies Git ancestry before calling this CAS operation.
 result:=public.scholar_publish_release(p_book,left(c.title,270)||' — Geliştirme baskısı',p_version,p_sha,p_source,p_bytes,true);
 update public.scholar_editorial_catalog set preview_version=p_version,preview_source_commit=p_source,preview_pages=p_pages,preview_chapters=included where book_id=p_book;
 return result||jsonb_build_object('state','active_preview','version',p_version);
end $$;
revoke all on function public.scholar_ci_living_pair_snapshot(text,text,text,text,text,bigint,integer,jsonb,text,text,text,text,text) from public,anon,authenticated;
grant execute on function public.scholar_ci_living_pair_snapshot(text,text,text,text,text,bigint,integer,jsonb,text,text,text,text,text) to service_role;
