"""Stage an approved PDF in private R2, verify it, and register its release.
Run only in a trusted publisher environment. No credentials in arguments or logs.
"""
import argparse
import hashlib
import json
import os
from pathlib import Path
import urllib.request

from manifest import build_manifest

ENDPOINT = "https://17f8946d060778e011c633e17f449327.r2.cloudflarestorage.com"
BUCKET = "uym-scholar-books-staging"
SUPABASE = "https://mdknugxofamcvjbxyhcy.supabase.co"


def verify_pdf(path):
    import subprocess
    subprocess.run(["qpdf", "--check", str(path)], check=True, stdout=subprocess.DEVNULL)
    pages = int(subprocess.check_output(["qpdf", "--show-npages", str(path)]))
    if pages < 1:
        raise ValueError("PDF has no pages")
    return pages


def upload_verified(s3, bucket, pdf, manifest):
    from botocore.exceptions import ClientError
    a = manifest["artifact"]
    with Path(pdf).open("rb") as stream:
        try:
            s3.put_object(Bucket=bucket, Key=a["key"], Body=stream,
                          ContentType="application/pdf", ContentLength=a["bytes"],
                          IfNoneMatch="*", Metadata={"sha256": a["sha256"]})
        except ClientError as exc:
            if exc.response.get("ResponseMetadata", {}).get("HTTPStatusCode") != 412:
                raise
    # A retry may find an existing object; verify full bytes rather than trusting metadata.
    obj = s3.get_object(Bucket=bucket, Key=a["key"])
    sha = hashlib.sha256()
    count = 0
    body = obj["Body"]
    try:
        while chunk := body.read(1024 * 1024):
            sha.update(chunk)
            count += len(chunk)
    finally:
        body.close()
    if count != a["bytes"] or sha.hexdigest() != a["sha256"]:
        raise ValueError("R2 integrity check failed; catalog unchanged")


def register(manifest, activate, key):
    a = manifest["artifact"]
    payload = dict(p_book_id=manifest["book_id"], p_title=manifest["title"],
                   p_version=manifest["version"], p_sha256=a["sha256"],
                   p_source_commit=manifest["source_commit"], p_bytes=a["bytes"],
                   p_activate=activate)
    headers = {"apikey": key, "Content-Type": "application/json"}
    req = urllib.request.Request(SUPABASE + "/rest/v1/rpc/scholar_publish_release",
                                 data=json.dumps(payload).encode(), headers=headers,
                                 method="POST")
    with urllib.request.urlopen(req, timeout=30) as response:
        result = json.load(response)
    if result.get("object_key") != a["key"]:
        raise RuntimeError("unexpected publication response")
    return result


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for name in ("book", "version", "title", "pdf", "source-commit"):
        p.add_argument("--" + name, required=True)
    p.add_argument("--activate", action="store_true", help="explicitly switch active release")
    p.add_argument("--dry-run", action="store_true")
    p.add_argument("--stage-only", action="store_true", help="Upload and verify; no database credential or mutation")
    p.add_argument("--receipt", type=Path, help="Write verified manifest after upload")
    a = p.parse_args()
    manifest = build_manifest(a.book, a.version, a.title, a.pdf, a.source_commit)
    pages = verify_pdf(a.pdf)
    if a.dry_run:
        print(json.dumps({**manifest, "pages": pages}, ensure_ascii=False, indent=2))
        return
    if os.environ.get("SCHOLAR_R2_ENDPOINT") != ENDPOINT or os.environ.get("SCHOLAR_R2_BUCKET") != BUCKET:
        raise SystemExit("Refusing non-staging destination")
    if a.stage_only and a.activate:
        p.error("--stage-only cannot activate")
    key = os.environ.get("SCHOLAR_SUPABASE_PUBLISHER_KEY", "")
    if not a.stage_only and not key.startswith("sb_secret_"):
        raise SystemExit("Server publisher key missing")
    import boto3
    from botocore.config import Config
    s3 = boto3.client("s3", endpoint_url=ENDPOINT, region_name="auto",
                      config=Config(s3={"addressing_style": "path"},
                                    request_checksum_calculation="when_required",
                                    response_checksum_validation="when_required"))
    upload_verified(s3, BUCKET, a.pdf, manifest)
    if a.receipt:
        a.receipt.write_text(json.dumps({**manifest, "pages": pages}, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    if a.stage_only:
        print(json.dumps({**manifest, "pages": pages, "state": "uploaded_verified_not_registered"}, ensure_ascii=False))
        return
    result = register(manifest, a.activate, key)
    print(json.dumps({**result, "pages": pages}, ensure_ascii=False))


if __name__ == "__main__":
    main()
