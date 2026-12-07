import sys,tempfile,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
from prepare_hml import prepare
from validate_hml import validate
class PipelineTest(unittest.TestCase):
    def test_invalid_sha(self):
        with tempfile.TemporaryDirectory() as d:
            with self.assertRaises(ValueError): prepare(Path(d)/"src",Path(d)/"out","bad","b"*40)
    def test_existing_output(self):
        with tempfile.TemporaryDirectory() as d:
            with self.assertRaises(ValueError): prepare(Path(d)/"src",Path(d),"a"*40,"b"*40)
    def test_missing_artifact(self):
        with tempfile.TemporaryDirectory() as d:
            with self.assertRaises(ValueError): validate(d)
if __name__=="__main__": unittest.main()
