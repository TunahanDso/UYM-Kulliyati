-- Candidate schema expansion: keep canonical three-digit IDs, remove collection-size cap.
-- Existing IDs, releases, and permissions are unchanged.
begin;
alter table public.scholar_books drop constraint scholar_books_book_id_check,
 add constraint scholar_books_book_id_check check(book_id ~ '^UYM-(00[1-9]|0[1-9][0-9]|[1-9][0-9]{2})$');
alter table public.scholar_editorial_catalog drop constraint scholar_editorial_catalog_book_id_check,
 add constraint scholar_editorial_catalog_book_id_check check(book_id ~ '^UYM-(00[1-9]|0[1-9][0-9]|[1-9][0-9]{2})$');
commit;
