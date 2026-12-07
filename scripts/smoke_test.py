import argparse,json,time
from urllib.request import urlopen,Request
BASE="https://mauriciomiacci.github.io/portfolio-homologacao/"
def get(path,sha):
    with urlopen(Request(BASE+path+"?sha="+sha,headers={"Cache-Control":"no-cache"}),timeout=15) as r:
        if r.status!=200: raise ValueError(r.status)
        return r.read()
def smoke(sha,revision):
    for attempt in range(6):
        try:
            m=json.loads(get("version.json",sha))
            if m["source_sha"]!=sha or m["pipeline_sha"]!=revision or m["environment"]!="HML": raise ValueError("Version mismatch")
            for path in ("","curriculo/","assets/css/style.css","assets/images/home-office.webp"):
                data=get(path,sha)
                if not data: raise ValueError("Empty resource")
                if path in ("","curriculo/") and b"noindex" not in data: raise ValueError("Missing noindex")
            print("HML smoke test OK");return
        except Exception as exc:
            if attempt==5: raise
            print(type(exc).__name__);time.sleep(10)
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("sha");p.add_argument("revision");a=p.parse_args();smoke(a.sha,a.revision)
