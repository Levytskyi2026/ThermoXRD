import unittest, tempfile, hashlib
from pathlib import Path
import numpy as np
from core import *
from matplotlib.backends.backend_agg import FigureCanvasAgg
class ThermoTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.paths=sorted((Path(__file__).parent/"sample_data").glob("*.xy"))
        cls.p=[Pattern.load(p) for p in cls.paths]
    def test_synthetic_examples(self):
        self.assertEqual(len(self.p),7)
        m=build_matrix(self.p,defaults())
        self.assertEqual(m["z"].shape,(7,5000))
        np.testing.assert_array_equal(m["temps"],[25,50,60,65,70,80,100])
        np.testing.assert_allclose(np.diff(m["x"]),.01,atol=1e-12)
        self.assertTrue(m["aligned"])
        for p,row in zip(m["patterns"],m["z"]):
            np.testing.assert_array_equal(row,p.data[:,1])
            self.assertFalse(p.data.flags.writeable)
            self.assertIsNone(p.wavelength)
    def test_celsius_mixed_and_conversion(self):
        p=Pattern("synch.xy",b"10 10 2\n20 20 3\n30 30 4",100,"K",.5)
        q=Pattern("lab.xy",b"10 20 4\n20 30 6\n30 40 8",25,"C",1.5406)
        s=defaults()
        with self.assertRaises(ValueError):build_matrix([p,q],s)
        s.update(axis="Q",temp_unit="C",resolution=1000)
        m=build_matrix([p,q],s)
        np.testing.assert_allclose(m["temps"],[-173.15,25])
        self.assertTrue(np.isnan(m["z"]).any())
        x,y,e=transformed(p,"Q",1.54,"Maximum")
        np.testing.assert_allclose(x,4*np.pi*np.sin(np.deg2rad([5,10,15]))/.5)
        np.testing.assert_allclose(e,[2/30,3/30,4/30])
        d,_,_=transformed(p,"d-spacing",1.54,"Raw")
        np.testing.assert_allclose(d,2*np.pi/x[::-1])
        x2,_,_=transformed(p,"Reference 2θ",.5,"Raw")
        np.testing.assert_allclose(x2,[10,20,30])
    def test_interpolation(self):
        p=Pattern("a",b"1 10 1\n2 20 2",20)
        q=Pattern("b",b"1 30 3\n2 40 4",40)
        s=defaults();s.update(interpolate=True,temp_points=3)
        m=build_matrix([p,q],s)
        np.testing.assert_array_equal(m["z"],[[10,20],[20,30],[30,40]])
        s["max_gap"]=10
        self.assertTrue(np.isnan(build_matrix([p,q],s)["z"][1]).all())
        q.temperature=20
        with self.assertRaises(ValueError):build_matrix([p,q],s)
        s.update(rows="Measurement rows",interpolate=False)
        self.assertEqual(len(build_matrix([p,q],s)["y"]),2)
    def test_project_bytes(self):
        with tempfile.TemporaryDirectory() as d:
            path=Path(d)/"test.txrd";s=defaults();s["title"]="Test $Q$";save_project(path,self.p,s)
            p,t=load_project(path);self.assertEqual(t,s)
            for original,new in zip(self.p,p):self.assertEqual(original.raw,new.raw)
    def test_export_formats_and_matrix(self):
        m=build_matrix(self.p,defaults());s=defaults();s.update(dpi=120,width=100,height=70,low=100,high=20000)
        s["grid"]["x major"]["show"]=True;s["grid"]["x major"]["spacing"]=5
        s["annotations"]=[dict(type="Horizontal",x=5,y=65,end=0,label="$T_c$",color="#000000",style="--",width=1.,alpha=.7,size=10.,rotation=0.)]
        with tempfile.TemporaryDirectory() as d:
            for ext in ["png","tiff","svg","pdf","eps","jpg"]:
                p=Path(d)/("plot."+ext);export_figure(p,m,s);self.assertGreater(p.stat().st_size,1000)
                if ext=="svg":
                    svg=p.read_text();self.assertIn("<image",svg);self.assertIn("<text",svg)
            path=Path(d)/"matrix.csv";export_matrix(path,m)
            self.assertEqual(np.loadtxt(path,delimiter=",",skiprows=1).shape,(7,5001))
            export_figure(Path(d)/"pattern.png",m,s,0,True,True)
    def test_palettes(self):
        s=defaults();s["stops"]=[[0,"#000000"],[.25,"#ffffff"],[1,"#ff0000"]];s["under"]="#123456";s["over"]="#987654";s["missing"]=""
        cm=make_cmap(s);self.assertEqual(colors.to_hex(cm(0.0)),"#000000")
        self.assertEqual(colors.to_hex(cm(1.0)),"#ff0000");self.assertEqual(colors.to_hex(cm(-1.0)),"#123456")
        self.assertEqual(cm(float("nan"))[-1],0)
    def test_negative_mask(self):
        p=Pattern("test",b"1 -5 1\n2 5 1\n3 15 1",100)
        m=build_matrix([p],defaults());s=defaults();f=Figure();FigureCanvasAgg(f);draw(f,m,s);self.assertEqual(np.ma.count_masked(f.axes[0].collections[0].get_array()),1)
if __name__=="__main__":unittest.main(verbosity=2)
