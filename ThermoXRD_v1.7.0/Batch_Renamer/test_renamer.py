import os
import tempfile
import unittest
from pathlib import Path
from renamer import read_log, make_plan, copy_plan
class RenamerTests(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory()
        self.root=Path(self.temp.name)
        self.log=self.root/"Temperatures.dat"
        self.log.write_text("#!File_name Temperature\n001Demo.cbf 300.25\n002Demo.cbf 295.500\n")
        self.paths=[self.root/f"sample_{i:04d}p.dat" for i in [1,2]]
        for i,p in enumerate(self.paths):p.write_bytes(f"{i} 3 4\r\n".encode())
    def tearDown(self):self.temp.cleanup()
    def test_confirm_unit(self):
        with self.assertRaises(ValueError):make_plan(self.paths,read_log(self.log),"")
    def test_exact_match_and_copy(self):
        m,w=make_plan(self.paths,read_log(self.log),"K")
        self.assertFalse(w);self.assertEqual(m[0].target,"sample_0001p_300.25K.dat")
        self.assertEqual(m[1].target,"sample_0002p_295.500K.dat")
        out=copy_plan(m,self.root/"renamed")
        for a in m:self.assertEqual(a.source.read_bytes(),(out/a.target).read_bytes())
        self.assertTrue((out/"temperature_mapping.csv").is_file())
        with self.assertRaises(FileExistsError):copy_plan(m,out)
    def test_duplicate_log(self):
        with self.log.open("a") as f:f.write("0001again.cbf 12\n")
        with self.assertRaises(ValueError):read_log(self.log)
    def test_duplicate_pattern(self):
        duplicate=self.root/"different_0001p.dat";duplicate.write_bytes(b"test")
        with self.assertRaises(ValueError):make_plan([*self.paths,duplicate],read_log(self.log),"K")
    def test_unmatched(self):
        m,w=make_plan(self.paths[:1],read_log(self.log),"K")
        self.assertEqual(len(m),1);self.assertEqual(len(w),1)
    def test_unit_and_precision(self):
        m,w=make_plan(self.paths,read_log(self.log),"C",precision="1")
        self.assertEqual(m[0].target,"sample_0001p_300.2C.dat")
    def test_numeric_only(self):
        p=self.root/"0001.xyy";p.write_bytes(b"test")
        m,w=make_plan([p],read_log(self.log),"K",r"^(\d+)$")
        self.assertEqual(m[0].target,"0001_300.25K.xyy")
    def test_synthetic_batch(self):
        p=Path(__file__).parent/"examples"
        m,w=make_plan(p.glob("*p.dat"),read_log(p/"Temperatures.dat"),"K")
        self.assertEqual(len(m),3);self.assertFalse(w)
        self.assertEqual(m[0].temperature,"300.25");self.assertEqual(m[-1].temperature,"289.0")
        out=copy_plan(m,self.root/"synthetic_copy")
        for a in m:self.assertEqual(a.source.read_bytes(),(out/a.target).read_bytes())
if __name__=="__main__":unittest.main(verbosity=2)
