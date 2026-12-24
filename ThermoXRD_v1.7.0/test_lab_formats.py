import unittest,tempfile
from pathlib import Path
import numpy as np
from core import *
from matplotlib.backends.backend_agg import FigureCanvasAgg

ROOT=Path(__file__).parent
class LaboratoryFormats(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.gdf=next((ROOT/"laboratory_examples").glob("*.gdf"))
        cls.pro=next((ROOT/"laboratory_examples").glob("*.pro"))
    def test_exact_profiles(self):
        a,b=Pattern.load(self.gdf),Pattern.load(self.pro)
        self.assertEqual(a.data.shape,(5001,3))
        np.testing.assert_array_equal(a.data[:,:2],b.data[:,:2])
        np.testing.assert_allclose(a.data[[0,-1],0],[4,104],rtol=0,atol=1e-12)
        np.testing.assert_allclose(np.diff(a.data[:,0]),.02,rtol=0,atol=1e-12)
        self.assertEqual(a.data[0,1],1218);self.assertGreater(a.data[:,1].max(),30000)
        self.assertTrue(np.isnan(a.data[:,2]).all());self.assertTrue(np.isnan(b.data[:,2]).all())
        self.assertEqual(a.raw,self.gdf.read_bytes())
        self.assertEqual(b.raw,self.pro.read_bytes())
        self.assertTrue(same_lab_profile(a,b))
        self.assertIsNone(a.temperature);self.assertIsNone(b.temperature)
        self.assertIsNone(a.wavelength);self.assertIsNone(b.wavelength)
    def test_incomplete_gdf(self):
        raw=self.gdf.read_bytes().splitlines()
        with self.assertRaises(ValueError):Pattern(self.gdf.name,b"\r\n".join(raw[:-1]))
        with self.assertRaises(ValueError):Pattern("unknown.gdf",b"unknown\n1 2\n3 4")
    def test_incomplete_pro(self):
        with self.assertRaises(ValueError):Pattern("x.pro",b"3.0 .005\n123 456")
        with self.assertRaises(ValueError):Pattern("x.pro",b"3.0 0\n123 456\nE")
    def test_temperature_recognition(self):
        with tempfile.TemporaryDirectory() as d:
            for name,t,u in [("25K_synthetic.xy",25,"K"),("sample_298.24K.dat",298.24,"K"),("sample_-20C.xyy",-20,"C"),("Compound25A25B50.xy",None,"K")]:
                path=Path(d)/name;path.write_bytes(b"1 5 1\n2 6 1")
                p=Pattern.load(path);self.assertEqual(p.temperature,t);self.assertEqual(p.unit,u)
    def test_mixed_lab_and_synchrotron(self):
        a=Pattern.load(self.gdf);a.temperature=25;a.unit="C";a.wavelength=1.5406
        b=Pattern.load(ROOT/"sample_data"/"25K_synthetic.xy");b.wavelength=.5
        s=defaults()
        with self.assertRaises(ValueError):build_matrix([a,b],s)
        s.update(axis="Q")
        m=build_matrix([a,b],s)
        np.testing.assert_allclose(m["temps"],[25,298.15]);self.assertEqual(m["z"].shape[0],2)
        self.assertTrue(np.isnan(m["z"]).any())
        self.assertTrue(np.isnan(m["curves"][1][2]).all())
    def test_unassigned_single_pattern(self):
        a=Pattern.load(self.pro);s=defaults()
        with self.assertRaises(ValueError):build_matrix([a],s)
        m=build_matrix([a],s,allow_unassigned=True)
        self.assertTrue(np.isnan(m["temps"]).all())
        f=Figure();FigureCanvasAgg(f);draw(f,m,s,pattern_only=True,errors=True)
        self.assertIn("Temperature unassigned",f.axes[0].get_title())
    def test_project_keeps_original_formats(self):
        a,b=Pattern.load(self.gdf),Pattern.load(self.pro)
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/"lab.txrd";save_project(p,[a,b],defaults())
            profiles,_=load_project(p)
            for x,y in zip((a,b),profiles):
                self.assertEqual(x.raw,y.raw);self.assertEqual(x.name,y.name)
                np.testing.assert_array_equal(x.data,y.data)
if __name__=="__main__":unittest.main(verbosity=2)
