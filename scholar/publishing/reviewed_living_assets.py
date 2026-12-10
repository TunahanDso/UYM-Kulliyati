"""Read selected, independently bound build artifacts without extracting a ZIP.

An approved editorial mapping must explicitly identify the review archive digest.
The original CI verification is rerun against a clean source checkout and receipt.
This does not authenticate a reviewer; staging must run in a trusted workflow.
"""
import json
import io
from pathlib import Path
import zipfile
from build_living_package import digest,require,relative,MAX_BLOB

class ReviewedAssets:
    def __init__(self,archive,archive_digest,records):
        self.archive=archive;self.archive_digest=archive_digest;self.records=records

    @classmethod
    def load(cls,repo,book,source,receipt,mapping,directory):
        from verify_living_review import verify,json_member,LIMIT
        require(directory is not None,"verified build archive directory required")
        directory=Path(directory)
        selected_path=directory/"selected.json"
        require(selected_path.is_file() and selected_path.stat().st_size<=8192,"missing review selection")
        selected=json.loads(selected_path.read_bytes())
        result=verify(repo,book,source,selected,directory)
        require(result["state"]=="verified_review_only","review archive not verified")
        require(result["pdf_sha256"]==receipt["artifact"]["sha256"] and result["source"]==source,"review belongs to another release")
        require(mapping.get("review_archive_digest")==result["living_archive_digest"],"approved map does not identify this review archive")
        with zipfile.ZipFile(directory/"verification.zip") as z:
            prior=json_member(z,"verification.json",65536)
        require(prior==receipt,"PDF receipt differs from independent verification")
        records={}
        archive=directory/"living.zip"
        require(archive.stat().st_size<=LIMIT,"review archive exceeds limit")
        archive_bytes=archive.read_bytes()
        require("sha256:"+digest(archive_bytes)==result["living_archive_digest"],"review archive changed")
        with zipfile.ZipFile(io.BytesIO(archive_bytes)) as z:
            report=json_member(z,"living-review.json")
            visuals=json_member(z,"visuals/visual-review.json")
            for a in report.get("generated_data",[]):
                key=("data",a["path"])
                require(key not in records,"duplicate generated path")
                records[key]={"member":"generated-data/"+a["sha256"]+".csv","sha256":a["sha256"],"bytes":a["bytes"],"media_type":"text/csv","provenance":{"kind":"generated_data","source_sha256":a["source_sha256"]}}
            for v in visuals["items"]:
                for a in v["assets"]:
                    path="visuals/"+a["file"];key=("visual",path)
                    require(key not in records,"duplicate visual path")
                    records[key]={"member":path,"sha256":a["sha256"],"bytes":a["bytes"],"media_type":a["media_type"],"provenance":{"kind":"visual","source":v["source"],"material_kind":v["kind"],"visual_id":v["id"]}}
        return cls(archive_bytes,result["living_archive_digest"],records)

    def read(self,asset,media):
        path=relative(asset["path"])
        category=asset.get("build_kind")
        require(category in ("data","visual"),"invalid build asset kind")
        require((category=="data" and asset["role"]=="data") or (category=="visual" and asset["role"] in ("figure","graph")),"invalid generated asset role")
        r=self.records.get((category,path))
        require(r is not None and media==r["media_type"] and asset["sha256"]==r["sha256"],"asset not in verified build review")
        # Use the bounded, hash-verified immutable in-memory archive, never extracted paths.
        with zipfile.ZipFile(io.BytesIO(self.archive)) as z:
            info=z.getinfo(r["member"])
            require(0<info.file_size==r["bytes"]<=MAX_BLOB,"review asset size mismatch")
            data=z.read(info)
        require(digest(data)==r["sha256"],"review asset hash mismatch")
        return data,{**r["provenance"],"archive_digest":self.archive_digest,"member":r["member"]}
