import json,sys,tempfile,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
from prepare_hml import prepare
from validate_hml import validate
class PipelineTest(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root=Path(self.tmp.name)
        self.src=self.root/"src"
        self.out=self.root/"out"
        def put(path,data):
            p=self.src/path;p.parent.mkdir(parents=True,exist_ok=True);p.write_text(data,encoding="utf-8")
        put("index.html",'<html><head><meta name="robots" content="index, follow"></head><body><main id="projetos"><a href="curriculo/">CV</a><img src="assets/images/home-office.webp"><footer>Portfólio profissional · v0.7.1</footer></main></body></html>')
        put("curriculo/index.html",'<html><head></head><body><a href="../">Home</a></body></html>')
        put("assets/css/style.css","body{}")
        put("assets/images/home-office.webp","fixture-image")
        for name in ("automacao-linux","cloud-gcp","devops","inteligencia-artificial","itsm","middleware","observabilidade"):
            put(f"projetos/{name}/index.html",'<html><head></head><body><a href="../../#projetos">Projetos</a></body></html>')
        put("projetos/automacao-linux/check-disk.sh","#!/bin/sh\ntrue\n")
        put("README.md","not for publication")
    def build(self): prepare(self.src,self.out,"a"*40,"b"*40)
    def test_invalid_sha(self):
        with self.assertRaises(ValueError): prepare(self.src,self.out,"bad","b"*40)
    def test_existing_output(self):
        with self.assertRaises(ValueError): prepare(self.src,self.root,"a"*40,"b"*40)
    def test_missing_artifact(self):
        with self.assertRaises(ValueError): validate(self.root)
    def test_build_and_validate(self):
        self.build();validate(self.out)
        m=json.loads((self.out/"version.json").read_text())
        self.assertEqual(m["content_version"],"0.7.1")
        self.assertEqual(m["pipeline_version"],"0.8.0")
        self.assertEqual(m["source_sha"],"a"*40)
        self.assertEqual((self.src/"assets/images/home-office.webp").read_bytes(),(self.out/"assets/images/home-office.webp").read_bytes())
        self.assertEqual((self.src/"assets/css/style.css").read_bytes(),(self.out/"assets/css/style.css").read_bytes())
        self.assertTrue((self.out/"projetos/automacao-linux/check-disk.sh").is_file())
        self.assertFalse((self.out/"README.md").exists())
        self.assertIn('content="index, follow"',(self.src/"index.html").read_text())
    def test_broken_link(self):
        self.build()
        p=self.out/"curriculo/index.html";p.write_text(p.read_text().replace('href="../"','href="missing.html"'))
        with self.assertRaises(ValueError): validate(self.out)
    def test_missing_marker(self):
        self.build()
        p=self.out/"index.html";p.write_text(p.read_text().replace("noindex","index"))
        with self.assertRaises(ValueError): validate(self.out)
    def test_symlink_rejected(self):
        (self.src/"assets/link").symlink_to(self.src/"index.html")
        with self.assertRaises(ValueError): self.build()
if __name__=="__main__": unittest.main()
