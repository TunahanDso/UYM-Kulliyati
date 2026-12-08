begin;
-- Only the trusted publisher can register or activate an immutable release.
-- All changes for one book are serialized and committed atomically.
create function public.scholar_publish_release(
  p_book_id text, p_title text, p_version text, p_sha256 text,
  p_source_commit text, p_bytes bigint, p_activate boolean default false
) returns jsonb language plpgsql security invoker set search_path = '' as $$
declare
  prior public.scholar_releases%rowtype;
  k text := 'books/' || p_book_id || '/' || p_version || '/' || p_sha256 || '.pdf';
begin
  if p_activate is null then raise exception 'activation flag required'; end if;
  insert into public.scholar_books(book_id,title,visible)
    values(p_book_id,p_title,false) on conflict(book_id) do nothing;
  perform 1 from public.scholar_books where book_id=p_book_id for update;
  select * into prior from public.scholar_releases
    where book_id=p_book_id and version=p_version;
  if found then
    if prior.sha256 is distinct from p_sha256
       or prior.source_commit is distinct from p_source_commit
       or prior.bytes is distinct from p_bytes
       or prior.object_key is distinct from k then
      raise exception 'release identity conflict: choose a new version';
    end if;
  else
    insert into public.scholar_releases(book_id,version,sha256,source_commit,bytes,object_key)
      values(p_book_id,p_version,p_sha256,p_source_commit,p_bytes,k);
  end if;
  if p_activate then
    update public.scholar_releases set active=false
      where book_id=p_book_id and active and version<>p_version;
    update public.scholar_releases set active=true
      where book_id=p_book_id and version=p_version;
    update public.scholar_books set title=p_title,visible=true where book_id=p_book_id;
  end if;
  return jsonb_build_object('book_id',p_book_id,'version',p_version,
    'object_key',k,'activation_requested',p_activate);
end;
$$;
revoke all on function public.scholar_publish_release(text,text,text,text,text,bigint,boolean)
  from public,anon,authenticated;
grant execute on function public.scholar_publish_release(text,text,text,text,text,bigint,boolean)
  to service_role;
commit;
