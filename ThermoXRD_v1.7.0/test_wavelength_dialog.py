import os, unittest, zipfile
from pathlib import Path
from types import SimpleNamespace
import numpy as np
from matplotlib.figure import Figure
from matplotlib.backends.backend_agg import FigureCanvasAgg
from core import *

def scan(name, t, wavelength, source=""):
    return Pattern(name,b"10 10 1\n20 20 2\n30 15 1",t,"K",wavelength,source=source)

class WavelengthTests(unittest.TestCase):
    def test_conflicts_and_common_axes(self):
        a,b=scan("synch.xy",100,.61996),scan("lab.xy",295,1.54056)
        p=[a,b];raw=[x.raw for x in p];s=defaults()
        issue=wavelength_issue(p,s["axis"])
        self.assertEqual(issue,{"kind":"mixed","missing":[],"known":[.61996,1.54056]})
        with self.assertRaisesRegex(ValueError,"Different wavelengths"):build_matrix(p,s)
        for axis in ("Q","d-spacing","Reference 2θ"):
            s.update(xmin=10,xmax=20,ymin=95,ymax=300,xlabel="old")
            set_wave_axis(s,axis,1.54056)
            self.assertIsNone(s["xmin"]);self.assertIsNone(s["xmax"])
            self.assertEqual(s["xlabel"],"");self.assertEqual((s["ymin"],s["ymax"]),(95,300))
            self.assertIsNone(wavelength_issue(p,axis))
            m=build_matrix(p,s);self.assertEqual(m["z"].shape[0],2)
            self.assertTrue(np.isnan(m["z"]).any())
        self.assertEqual(raw,[x.raw for x in p])
        with self.assertRaises(ValueError):set_wave_axis(s,"Reference 2θ","0")
    def test_missing_and_excluded(self):
        a,b=scan("a.xy",100,None),scan("b.xy",200,None)
        self.assertIsNone(wavelength_issue([a,b],"Original 2θ"))
        self.assertEqual(wavelength_issue([a,b],"Q")["missing"],[0,1])
        a.wavelength=.61996;self.assertEqual(wavelength_issue([a,b],"Original 2θ")["missing"],[1])
        b.include=False;self.assertIsNone(wavelength_issue([a,b],"Original 2θ"))
        b.include=True;b.wavelength=-1;self.assertEqual(wavelength_issue([a,b],"Original 2θ")["missing"],[1])
        a.wavelength=None;b.wavelength=None;b.source="laboratory"
        self.assertEqual(wavelength_issue([a,b],"Original 2θ")["missing"],[0,1])
        with self.assertRaises(ValueError):assign_wavelengths([a,b],{0:.61996,1:"bad"})
        self.assertIsNone(a.wavelength);self.assertIsNone(b.wavelength)
        assign_wavelengths([a,b],{0:.61996,1:1.54056})
        self.assertEqual(wavelength_issue([a,b],"Original 2θ")["kind"],"mixed")
    def test_dialog_preflight_once_and_reopen(self):
        from app import App
        p=[scan("a.xy",100,.61996),scan("b.xy",200,1.54056)]
        f=Figure();c=FigureCanvasAgg(f);calls=[]
        a=SimpleNamespace(patterns=p,s=defaults(),wave_prompt_key=None,wave_dialog_open=False,
            m=1,cache=1,render_key=1,fig=f,canvas=c,cancel_roi=lambda:None,
            status=SimpleNamespace(set=lambda *x:None),wavelength_dialog=lambda issue:calls.append(issue))
        self.assertFalse(App.wave_preflight(a));self.assertEqual(len(calls),1)
        self.assertFalse(App.wave_preflight(a));self.assertEqual(len(calls),1)
        a.wave_prompt_key=None;self.assertFalse(App.wave_preflight(a));self.assertEqual(len(calls),2)
        set_wave_axis(a.s,"Q");self.assertTrue(App.wave_preflight(a))
        self.assertIsNone(a.wave_prompt_key);self.assertIsNone(a.m)
    def test_wider_waterfall(self):
        p=[scan("a.xy",100,.61996),scan("b.xy",200,.61996)]
        s=defaults();m=build_matrix(p,s);f=Figure(figsize=(8,8))
        for factor in (1.,1.4):
            s["cascade_width_factor"]=factor;draw(f,m,s,show_waterfall=True)
            a=f._thermoxrd_view["cascade"]
            self.assertAlmostEqual(a.get_box_aspect()[0]/a.get_box_aspect()[1],2.7*factor/1.5)
            self.assertEqual(a.get_subplotspec().colspan.stop,2)
            ratio=resize_lower_panel(f,s,1);self.assertGreater(ratio,50)
    def test_synthetic_series_and_lab(self):
        a=Pattern.load(Path(__file__).parent/"sample_data"/"100K_synthetic.xy")
        a.wavelength=.61996
        b=Pattern.load(next((Path(__file__).parent/"laboratory_examples").glob("*.gdf")))
        assign_wavelengths([a,b],{1:1.54056});b.temperature=25;b.unit="C"
        s=defaults();self.assertEqual(wavelength_issue([a,b],s["axis"])["kind"],"mixed")
        set_wave_axis(s,"Q");m=build_matrix([a,b],s)
        self.assertEqual(m["z"].shape[0],2)
        self.assertTrue(np.isnan(m["z"]).any())

if __name__=="__main__":unittest.main()
