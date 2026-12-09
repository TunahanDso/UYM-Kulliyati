"""Deterministic UYM publication manifest; no credentials or network access."""
import argparse
import hashlib
import json
from pathlib import Path
import re

BOOK = re.compile(r"UYM-(?:00[1-9]|0[1-9][0-9]|[1-9][0-9]{2})")
VERSION = re.compile(r"(?:0|[1-9][0-9]*)\.(?:0|[1-9][0-9]*)\.(?:0|[1-9][0-9]*)")
COMMIT = re.compile(r"[0-9a-f]{40}")


def build_manifest(book, version, title, pdf, source_commit):
    if not BOOK.fullmatch(book):
        raise ValueError("invalid book id")
    if not VERSION.fullmatch(version) or len(version) > 64:
        raise ValueError("invalid release version")
    if not COMMIT.fullmatch(source_commit):
        raise ValueError("invalid source commit")
    title = title.strip()
    if not title or len(title) > 300:
        raise ValueError("invalid title")
    pdf = Path(pdf)
    digest = hashlib.sha256()
    size = 0
    with pdf.open("rb") as stream:
        first = stream.read(8)
        if not re.fullmatch(rb"%PDF-[0-9]\.[0-9]", first):
            raise ValueError("missing PDF header")
        digest.update(first)
        size += len(first)
        tail = first
        while chunk := stream.read(1024 * 1024):
            digest.update(chunk)
            size += len(chunk)
            tail = (tail + chunk)[-4096:]
        if not tail.rstrip().endswith(b"%%EOF"):
            raise ValueError("missing PDF EOF")
    sha = digest.hexdigest()
    return {
        "schema_version": 1, "book_id": book, "version": version,
        "title": title, "source_commit": source_commit,
        "artifact": {"key": f"books/{book}/{version}/{sha}.pdf",
                     "sha256": sha, "bytes": size,
                     "media_type": "application/pdf"},
    }


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for name in ("book", "version", "title", "pdf", "source-commit", "output"):
        p.add_argument("--" + name, required=True)
    a = p.parse_args()
    manifest = build_manifest(a.book, a.version, a.title, a.pdf, a.source_commit)
    output = Path(a.output)
    if output.resolve() == Path(a.pdf).resolve():
        p.error("output must not overwrite PDF")
    output.write_text(json.dumps(manifest, ensure_ascii=False, sort_keys=True,
                                 indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
