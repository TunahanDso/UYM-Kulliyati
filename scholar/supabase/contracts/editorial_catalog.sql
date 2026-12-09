-- Candidate: verified student reads, publisher-only writes. Draft progress is not release authorization.
begin;
create table public.scholar_editorial_catalog (
  book_id text primary key check (book_id ~ '^UYM-(00[1-9]|0[1-4][0-9]|050)$'),
  title text not null check(char_length(btrim(title)) between 1 and 300),
  source_commit text not null check(source_commit ~ '^[a-f0-9]{40}$'),
  chapters jsonb not null check(jsonb_typeof(chapters)='array' and jsonb_array_length(chapters) between 1 and 100 and octet_length(chapters::text)<=65536),
  observed_at timestamptz not null default now(),
  preview_version text,
  preview_source_commit text,
  preview_pages integer,
  preview_chapters integer,
  check ((preview_version is null and preview_source_commit is null and preview_pages is null and preview_chapters is null) or
    (preview_version is not null and preview_version ~ '^0[.][0-9]+[.][0-9]+$' and preview_source_commit is not null and preview_source_commit ~ '^[a-f0-9]{40}$' and preview_pages is not null and preview_pages between 1 and 100000 and preview_chapters is not null and preview_chapters between 1 and 100)),
  foreign key(book_id,preview_version) references public.scholar_releases(book_id,version)
);
alter table public.scholar_editorial_catalog enable row level security;
revoke all on public.scholar_editorial_catalog from public,anon,authenticated,service_role;
grant select on public.scholar_editorial_catalog to authenticated;
grant select,insert,update on public.scholar_editorial_catalog to service_role;
create policy scholar_editorial_read on public.scholar_editorial_catalog for select to authenticated using ((select public.scholar_verified_student()));
create function public.scholar_editorial_set(p_book text,p_title text,p_source text,p_chapters jsonb,p_expected text)
returns boolean language plpgsql security invoker set search_path='' as $$
declare old_source text; item jsonb; n integer:=0; finished_prefix boolean:=false;
begin
  if p_chapters is null or jsonb_typeof(p_chapters) <> 'array' then raise exception 'invalid chapters'; end if;
  if jsonb_array_length(p_chapters) not between 1 and 100 or octet_length(p_chapters::text)>65536 then raise exception 'invalid chapters';end if;
  for item in select value from jsonb_array_elements(p_chapters) loop
    n:=n+1;
    if jsonb_typeof(item) is distinct from 'object' or not (item ?& array['number','title','status','included']) or (item-array['number','title','status','included']) <> '{}'::jsonb or
      item->'number' is distinct from to_jsonb(n) or jsonb_typeof(item->'title') is distinct from 'string' or char_length(btrim(item->>'title')) not between 1 and 300 or
      item->>'status' not in ('draft','planned') or jsonb_typeof(item->'status') is distinct from 'string' or
      jsonb_typeof(item->'included') is distinct from 'boolean' then raise exception 'invalid chapter';end if;
    if item->'included'='true'::jsonb then
      if finished_prefix or item->>'status'<>'draft' then raise exception 'invalid included chapter';end if;
    else finished_prefix:=true;end if;
  end loop;
  perform pg_catalog.pg_advisory_xact_lock(pg_catalog.hashtextextended(p_book,904));
  select source_commit into old_source from public.scholar_editorial_catalog where book_id=p_book for update;
  if found then
    if old_source is distinct from p_expected then return false;end if;
    update public.scholar_editorial_catalog set title=p_title,source_commit=p_source,chapters=p_chapters,observed_at=now() where book_id=p_book;
  else
    if p_expected is not null then return false;end if;
    insert into public.scholar_editorial_catalog(book_id,title,source_commit,chapters) values(p_book,p_title,p_source,p_chapters);
  end if;
  return true;
end;
$$;
revoke all on function public.scholar_editorial_set(text,text,text,jsonb,text) from public,anon,authenticated;
grant execute on function public.scholar_editorial_set(text,text,text,jsonb,text) to service_role;
-- Atomically bind a reviewed preview PDF to its exact catalog snapshot and active release.
create function public.scholar_activate_preview(p_book text,p_source text,p_expected_version text,p_version text,p_sha text,p_bytes bigint,p_pages integer)
returns jsonb language plpgsql security invoker set search_path='' as $$
declare c public.scholar_editorial_catalog%rowtype; old_version text; included integer; result jsonb;
begin
  if p_version is null or p_version !~ '^0[.](0|[1-9][0-9]*)[.](0|[1-9][0-9]*)$' or char_length(p_version)>32 or p_pages is null or p_pages not between 1 and 100000 then raise exception 'invalid preview identity';end if;
  perform pg_catalog.pg_advisory_xact_lock(pg_catalog.hashtextextended(p_book,904));
  select * into c from public.scholar_editorial_catalog where book_id=p_book for update;
  if not found or c.source_commit is distinct from p_source then raise exception 'editorial snapshot changed';end if;
  select count(*) into included from jsonb_array_elements(c.chapters) j where j->'included'='true'::jsonb;
  if included<1 or p_pages<included then raise exception 'invalid page count';end if;
  -- Lock book before inspecting active release, same serialization as existing publisher.
  insert into public.scholar_books(book_id,title,visible) values(p_book,c.title,false) on conflict(book_id) do nothing;
  perform 1 from public.scholar_books where book_id=p_book for update;
  select version into old_version from public.scholar_releases where book_id=p_book and active;
  if old_version is distinct from p_expected_version then raise exception 'active release changed';end if;
  if old_version is not null and (split_part(old_version,'.',1)<>'0' or string_to_array(old_version,'.')::numeric[] >= string_to_array(p_version,'.')::numeric[]) then raise exception 'preview must not replace a final or newer release';end if;
  result:=public.scholar_publish_release(p_book,left(c.title,270)||' — Geliştirme baskısı',p_version,p_sha,p_source,p_bytes,true);
  update public.scholar_editorial_catalog set preview_version=p_version,preview_source_commit=p_source,preview_pages=p_pages,preview_chapters=included where book_id=p_book;
  return result;
end;
$$;
revoke all on function public.scholar_activate_preview(text,text,text,text,text,bigint,integer) from public,anon,authenticated;
grant execute on function public.scholar_activate_preview(text,text,text,text,text,bigint,integer) to service_role;
-- A final release published through the original publisher must not retain the preview badge.
create function public.scholar_clear_final_preview()
returns trigger language plpgsql security invoker set search_path='' as $$
begin
  if new.active and split_part(new.version,'.',1)<>'0' then
    update public.scholar_editorial_catalog
      set preview_version=null,preview_source_commit=null,preview_pages=null,preview_chapters=null
      where book_id=new.book_id and preview_version is not null;
  end if;
  return new;
end;
$$;
revoke all on function public.scholar_clear_final_preview() from public,anon,authenticated;
create trigger scholar_clear_final_preview after insert or update of active on public.scholar_releases
for each row when (new.active) execute function public.scholar_clear_final_preview();
commit;
