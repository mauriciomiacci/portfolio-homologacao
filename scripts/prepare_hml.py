"""Build a static HML artifact from a trusted checkout; standard library only."""
import argparse, hashlib, json, re, shutil
from pathlib import Path
VERSION = "0.8.0"
BANNER = '<div style="background:#172B40;color:#F4F1E9;text-align:center;padding:8px 12px;font:600 13px system-ui,sans-serif">HML — AMBIENTE DE HOMOLOGAÇÃO · CI/CD v0.8.0</div>'
def prepare(src, out, sha, revision):
    src, out = Path(src).resolve(), Path(out).resolve()
    if out == src or src in out.parents or out in src.parents or out.exists():
        raise ValueError("Output must be a new directory outside source")
    if not all(re.fullmatch(r"[0-9a-f]{40}", x) for x in (sha, revision)):
        raise ValueError("Invalid SHA")
    for root in ("assets", "curriculo", "projetos"):
        for p in (src/root).rglob("*"):
            if p.is_symlink(): raise ValueError("Symlink forbidden")
    if (src/"index.html").is_symlink(): raise ValueError("Symlink forbidden")
    out.mkdir(parents=True)
    shutil.copy2(src/"index.html", out/"index.html")
    for root in ("assets", "curriculo", "projetos"):
        shutil.copytree(src/root, out/root, ignore=shutil.ignore_patterns(".*", "*.sh", "*.yml", "*.yaml"))
    for p in out.rglob("*.html"):
        s=p.read_text(encoding="utf-8")
        s=re.sub(r'<meta\s+name="robots"[^>]*>', "", s, flags=re.I)
        s=re.sub(r'<link\s+rel="canonical"[^>]*>', "", s, flags=re.I)
        s=re.sub(r'<meta\s+(?:property="og:[^"]+"|name="twitter:[^"]+")[^>]*>', "", s, flags=re.I)
        s=re.sub(r'<script\s+type="application/ld\+json">.*?</script>', "", s, flags=re.S|re.I)
        s=s.replace("https://mauriciomiacci.github.io/portfolio-profissional/", "https://mauriciomiacci.github.io/portfolio-homologacao/")
        if "</head>" not in s or "<body>" not in s: raise ValueError(f"Unexpected HTML: {p}")
        s=s.replace("</head>", '<meta name="robots" content="noindex, nofollow, noarchive"></head>',1).replace("<body>", "<body>"+BANNER,1)
        p.write_text(s,encoding="utf-8")
    # Preserve explicit downloadable resources referenced by the site.
    script=src/"projetos/automacao-linux/check-disk.sh"
    if script.is_file(): shutil.copy2(script,out/"projetos/automacao-linux/check-disk.sh")
    (out/".nojekyll").touch()
    content=re.search(r'Portfólio profissional · v([\d.]+)',(src/"index.html").read_text(encoding="utf-8"))
    if not content: raise ValueError("Content version not found")
    (out/"version.json").write_text(json.dumps({"environment":"HML","content_version":content.group(1),"pipeline_version":VERSION,"source_sha":sha,"pipeline_sha":revision},sort_keys=True),encoding="utf-8")
if __name__=="__main__":
    p=argparse.ArgumentParser()
    for name in ("source","output","source-sha","pipeline-sha"): p.add_argument("--"+name,required=True)
    a=p.parse_args(); prepare(a.source,a.output,a.source_sha,a.pipeline_sha)
