"""Validate generated HML artifact and relative links."""
import argparse,json
from pathlib import Path
from html.parser import HTMLParser
from urllib.parse import urlsplit,unquote
class Page(HTMLParser):
    def __init__(self): super().__init__(); self.ids=set(); self.links=[]
    def handle_starttag(self,tag,attrs):
        a=dict(attrs)
        if a.get("id"): self.ids.add(a["id"])
        for key in ("href","src"):
            if a.get(key): self.links.append(a[key])
def validate(root):
    root=Path(root).resolve()
    required=["index.html","curriculo/index.html","assets/css/style.css","assets/images/home-office.webp"]+[f"projetos/{x}/index.html" for x in ("automacao-linux","cloud-gcp","devops","inteligencia-artificial","itsm","middleware","observabilidade")]
    for f in required:
        if not (root/f).is_file(): raise ValueError(f"Missing {f}")
    meta=json.loads((root/"version.json").read_text())
    if meta["environment"]!="HML": raise ValueError("Wrong environment")
    pages={}
    for path in root.rglob("*.html"):
        s=path.read_text(encoding="utf-8")
        if 'name="robots" content="noindex' not in s or "AMBIENTE DE HOMOLOGAÇÃO" not in s: raise ValueError(f"Missing HML markers: {path}")
        p=Page(); p.feed(s); pages[path]=p
    for path,p in pages.items():
        for link in p.links:
            u=urlsplit(link)
            if u.scheme or u.netloc: continue
            target=(path.parent/unquote(u.path)).resolve() if u.path else path
            if not target.is_relative_to(root): raise ValueError(f"Link escapes artifact: {link}")
            if target.is_dir(): target=target/"index.html"
            if not target.is_file(): raise ValueError(f"Broken link {link} in {path}")
            if u.fragment and target in pages and unquote(u.fragment) not in pages[target].ids: raise ValueError(f"Missing anchor {link}")
    print(f"Validated {len(pages)} HTML pages")
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("root");validate(p.parse_args().root)
