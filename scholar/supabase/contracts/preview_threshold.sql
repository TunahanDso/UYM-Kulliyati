-- Retain existing locking, version and integrity checks; require a real 20% compiled chapter prefix.
CREATE OR REPLACE FUNCTION public.scholar_activate_preview(p_book text, p_source text, p_expected_version text, p_version text, p_sha text, p_bytes bigint, p_pages integer)
 RETURNS jsonb
 LANGUAGE plpgsql
 SET search_path TO ''
AS $function$
declare c public.scholar_editorial_catalog%rowtype; old_version text; included integer; result jsonb;
begin
  if p_version is null or p_version !~ '^0[.](0|[1-9][0-9]*)[.](0|[1-9][0-9]*)$' or char_length(p_version)>32 or p_pages is null or p_pages not between 1 and 100000 then raise exception 'invalid preview identity';end if;
  perform pg_catalog.pg_advisory_xact_lock(pg_catalog.hashtextextended(p_book,904));
  select * into c from public.scholar_editorial_catalog where book_id=p_book for update;
  if not found or c.source_commit is distinct from p_source then raise exception 'editorial snapshot changed';end if;
  select count(*) into included from jsonb_array_elements(c.chapters) j where j->'included'='true'::jsonb;
  if included<1 or p_pages<included then raise exception 'invalid page count';end if;
  if included*5<jsonb_array_length(c.chapters) then raise exception 'preview requires at least 20 percent included chapters';end if;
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
$function$;
