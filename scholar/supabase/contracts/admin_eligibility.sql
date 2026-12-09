-- Candidate addition to the existing admin contract; no role assignment or MFA bypass.
begin;
create function public.scholar_admin_eligible()
returns boolean language sql stable security definer set search_path='' as $$
 select public.scholar_verified_student() and exists (
   select 1 from public.scholar_admins a where a.user_id=auth.uid() and a.enabled
 );
$$;
revoke all on function public.scholar_admin_eligible() from public,anon,authenticated;
grant execute on function public.scholar_admin_eligible() to authenticated;
-- Existing AAL2-required RPCs remain unchanged.
commit;
