from pathlib import Path
import re
root=Path(__file__).resolve().parents[1]
manifest=(root/"chapters/manifest.yml").read_text(encoding="utf-8")
entries=re.findall(r"number:\s*(\d+).*?status:\s*(\w+)",manifest,re.S)
expected=[str(int(n)) for n,s in entries if s in {"draft","done"}]
assert len(entries)==30
assert expected==[str(i) for i in range(1,len(expected)+1)]
toc=(root/"main.toc").read_text(encoding="utf-8",errors="replace")
found=re.findall(r"\\contentsline\s*\{chapter\}\s*\{\\numberline\s*\{(\d+)\}",toc)
assert found==expected,(found,expected)
log=(root/"main.log").read_text(encoding="utf-8",errors="replace")
assert not re.search(r"(There were undefined references|Citation .* undefined|Reference .* undefined|multiply defined labels|Please \(re\)run Biber)",log)
print("UYM-004: chapter and reference gate passed",expected)
