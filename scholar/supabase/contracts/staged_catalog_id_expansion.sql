-- STAGED ONLY: deploy after desktop and content delivery accept the expanded ID range.
-- Existing IDs and immutable releases remain unchanged.
alter table public.scholar_books drop constraint scholar_books_book_id_check,
 add constraint scholar_books_book_id_check check(book_id ~ '^UYM-[0-9]{3}$' and book_id <> 'UYM-000');
alter table public.scholar_editorial_catalog drop constraint scholar_editorial_catalog_book_id_check,
 add constraint scholar_editorial_catalog_book_id_check check(book_id ~ '^UYM-[0-9]{3}$' and book_id <> 'UYM-000');
