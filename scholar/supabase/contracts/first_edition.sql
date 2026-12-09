-- First-edition promotion is deliberately separate from preview activation.
create table public.scholar_final_acceptance (
 book_id text not null references public.scholar_books(book_id),
 version text not null check(version='1.0.0'),
 source_commit text not null check(source_commit ~ '^[a-f0-9]{40}$'),
 sha256 text not null check(sha256 ~ '^[a-f0-9]{64}$'),
 pages integer not null check(pages>0),
 acceptance_run text not null check(acceptance_run ~ '^[1-9][0-9]{0,19}$'),
 artifact_id text not null check(artifact_id ~ '^[1-9][0-9]{0,19}$'),
 artifact_digest text not null check(artifact_digest ~ '^sha256:[a-f0-9]{64}$'),
 accepted_at timestamptz not null default now(),
 primary key(book_id,version)
);
alter table public.scholar_final_acceptance enable row level security;
revoke all on public.scholar_final_acceptance from public,anon,authenticated;
grant select,insert on public.scholar_final_acceptance to service_role;
create function public.scholar_ci_final(p_book text,p_source text,p_sha text,p_bytes bigint,p_pages integer,p_run text,p_artifact text,p_digest text)
returns jsonb language plpgsql security invoker set search_path='' as $$
declare c public.scholar_editorial_catalog%rowtype; a public.scholar_releases%rowtype; n integer; result jsonb;
begin
 if p_book is null or p_book !~ '^UYM-[0-9]{3}$' or p_book='UYM-000' or p_source is null or p_source !~ '^[a-f0-9]{40}$' or p_sha is null or p_sha !~ '^[a-f0-9]{64}$' or p_bytes is null or p_bytes not between 1 and 33554432 or p_pages is null or p_pages not between 1 and 100000 or p_run is null or p_run !~ '^[1-9][0-9]{0,19}$' or p_artifact is null or p_artifact !~ '^[1-9][0-9]{0,19}$' or p_digest is null or p_digest !~ '^sha256:[a-f0-9]{64}$' then raise exception 'invalid first edition receipt';end if;
 perform pg_catalog.pg_advisory_xact_lock(pg_catalog.hashtextextended(p_book,904));
 if not exists(select 1 from public.scholar_planned_books where book_id=p_book and not retired) then raise exception 'book not registered';end if;
 select * into c from public.scholar_editorial_catalog where book_id=p_book for update;
 if not found or c.source_commit is distinct from p_source then return jsonb_build_object('state','source_advanced');end if;
 n:=jsonb_array_length(c.chapters);
 if n<1 or n>100 or p_pages<n or exists(select 1 from jsonb_array_elements(c.chapters) x where x->'included' is distinct from 'true'::jsonb or x->>'status' is distinct from 'draft') then raise exception 'incomplete source';end if;
 perform 1 from public.scholar_books where book_id=p_book for update;
 if not found then raise exception 'first preview required';end if;
 select * into a from public.scholar_releases where book_id=p_book and active;
 if not found then raise exception 'first preview required';end if;
 if split_part(a.version,'.',1)<>'0' then return jsonb_build_object('state','final_preserved','version',a.version);end if;
 insert into public.scholar_final_acceptance(book_id,version,source_commit,sha256,pages,acceptance_run,artifact_id,artifact_digest) values(p_book,'1.0.0',p_source,p_sha,p_pages,p_run,p_artifact,p_digest);
 result:=public.scholar_publish_release(p_book,c.title,'1.0.0',p_sha,p_source,p_bytes,true);
 return result||jsonb_build_object('state','active_final','version','1.0.0');
end $$;
revoke all on function public.scholar_ci_final(text,text,text,bigint,integer,text,text,text) from public,anon,authenticated;
grant execute on function public.scholar_ci_final(text,text,text,bigint,integer,text,text,text) to service_role;
