"""Regression tests for fixed-size publication exports and measurement selection."""
import unittest,tempfile,re
from pathlib import Path
from types import SimpleNamespace
import numpy as np
from matplotlib.figure import Figure
from core import *

class ExportLayoutTests(unittest.TestCase):
    def setUp(self):
        x=np.linspace(1,8,351)
        self.p=[]
        for t in (103,150,180,185,190,195,245,295):
            y=.01+np.exp(-((x-3.18-(t-180)*.0004)/.04)**2)
            raw="\n".join(f"{a:.8f} {b:.8f} .001" for a,b in zip(x,y)).encode()
            self.p.append(Pattern(f"{t}K.xy",raw,t))
        self.s=defaults()
        self.s.update(width=180,height=100,dpi=120,font_size=12,tick_size=10,
                      title_size=13,palette="jet",normalization="Maximum",
                      xmin=3.12,xmax=3.30,ymin=180,ymax=196,bottom_panel_percent=65,
                      xlabel=r"Q ($\mathrm{\AA}^{-1}$)",export_border_mm=1.5)
        self.m=build_matrix(self.p,self.s)
    def test_exact_page_and_labels(self):
        s=dict(self.s)
        f=Figure(figsize=(s["width"]/25.4,s["height"]/25.4),dpi=144)
        draw(f,self.m,s,show_waterfall=True)
        self.assertIsNone(prepare_export_layout(f,s))
        b=export_content_bbox(f,f.canvas.get_renderer())
        pad=s["export_border_mm"]/25.4*f.dpi
        self.assertGreaterEqual(b.x0,pad-.75);self.assertGreaterEqual(b.y0,pad-.75)
        self.assertLessEqual(b.x1,f.bbox.width-pad+.75);self.assertLessEqual(b.y1,f.bbox.height-pad+.75)
        self.assertEqual(s["bottom_panel_percent"],65)
        with tempfile.TemporaryDirectory() as d:
            out=Path(d)/"fixed.pdf"
            export_figure(out,self.m,s,show_waterfall=True)
            match=re.search(rb"/MediaBox\s*\[\s*0\s+0\s+([0-9.]+)\s+([0-9.]+)\s*\]",out.read_bytes())
            self.assertIsNotNone(match)
            self.assertAlmostEqual(float(match[1]),180/25.4*72,places=4)
            self.assertAlmostEqual(float(match[2]),100/25.4*72,places=4)
    def test_trim_bounds_and_border(self):
        s=dict(self.s,tight=True,export_border_mm=3.)
        f=Figure(figsize=(180/25.4,100/25.4),dpi=144)
        draw(f,self.m,s,show_waterfall=True)
        crop=prepare_export_layout(f,s);b=export_content_bbox(f,f.canvas.get_renderer())
        self.assertGreaterEqual(b.x0/f.dpi-crop.x0,3/25.4)
        self.assertGreaterEqual(b.y0/f.dpi-crop.y0,3/25.4)
        self.assertGreaterEqual(crop.x1-b.x1/f.dpi,3/25.4)
        self.assertGreaterEqual(crop.y1-b.y1/f.dpi,3/25.4)
        with self.assertRaisesRegex(ValueError,"border"):
            prepare_export_layout(f,dict(s,export_border_mm=-1))
    def test_impossible_size_reports_error(self):
        s=dict(self.s,width=30,height=20,font_size=20,tick_size=18)
        f=Figure(figsize=(30/25.4,20/25.4),dpi=144);draw(f,self.m,s,show_waterfall=True)
        with self.assertRaisesRegex(ValueError,"too small"):
            prepare_export_layout(f,s)
    def test_select_all(self):
        from app import App
        states=[]
        a=SimpleNamespace(tree=SimpleNamespace(get_children=lambda:("0","1","2"),
                 selection_set=lambda *args:states.append(args),focus_set=lambda:states.append("focus")))
        self.assertEqual(App.select_all_patterns(a),"break")
        self.assertEqual(states,[("0","1","2"),"focus"])

if __name__=="__main__":unittest.main()
