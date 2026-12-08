-- Run on a disposable Supabase instance after migration, as postgres.
begin;
do $$
declare
  address text;
begin
  foreach address in array array['a@std.yildiz.edu.tr','ABC@STD.YILDIZ.EDU.TR'] loop
    if public.scholar_before_user_created(jsonb_build_object('user',jsonb_build_object('email',address))) ? 'error' then
      raise exception 'valid domain rejected: %', address;
    end if;
  end loop;
  foreach address in array array['a@yildiz.edu.tr','a@gmail.com','a@std.yildiz.edu.tr.evil.test',
    'a@x.std.yildiz.edu.tr','a@@std.yildiz.edu.tr','a @std.yildiz.edu.tr','@std.yildiz.edu.tr',''] loop
    if not (public.scholar_before_user_created(jsonb_build_object('user',jsonb_build_object('email',address))) ? 'error') then
      raise exception 'invalid domain accepted: %', address;
    end if;
  end loop;
  if has_function_privilege('anon','public.scholar_before_user_created(jsonb)','EXECUTE')
    or has_function_privilege('authenticated','public.scholar_before_user_created(jsonb)','EXECUTE')
    or not has_function_privilege('supabase_auth_admin','public.scholar_before_user_created(jsonb)','EXECUTE') then
    raise exception 'hook grant isolation failed';
  end if;
  if has_table_privilege('authenticated','public.scholar_entitlements','INSERT')
    or has_table_privilege('authenticated','public.scholar_entitlements','UPDATE')
    or has_any_column_privilege('authenticated','public.scholar_entitlements','UPDATE')
    or has_table_privilege('anon','public.scholar_releases','SELECT') then
    raise exception 'client authorization privilege leak';
  end if;
  if exists (select 1 from pg_class c join pg_namespace n on n.oid=c.relnamespace
    where n.nspname='public' and c.relname in ('scholar_profiles','scholar_entitlements','scholar_books','scholar_releases')
    and not c.relrowsecurity) then
    raise exception 'RLS missing';
  end if;
end;
$$;
rollback;
