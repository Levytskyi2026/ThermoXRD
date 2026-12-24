"""Offscreen regression tests for lower-panel resizing."""
import tempfile, unittest
from pathlib import Path
from types import SimpleNamespace
import numpy as np
from matplotlib.figure import Figure
from matplotlib.backends.backend_agg import FigureCanvasAgg
from matplotlib.backend_bases import MouseEvent
from core import (Pattern, defaults, build_matrix, apply_roi_bounds, draw,
                  resize_lower_panel, bottom_panel_percent, save_project,
                  load_project, export_figure, preview_structure_key)

class PanelSizeTests(unittest.TestCase):
    def setUp(self):
        self.p=[Pattern(f"{t}K.xy",b"1 5 1\n2 20 2\n3 5 1\n4 30 3",t,"K",.6)
                for t in (100,110,120)]
        self.s=defaults()
        self.m=build_matrix(self.p,self.s)
        apply_roi_bounds(self.s,self.m,1.3,3.8,100,120)
    def test_all_dual_modes_retained(self):
        for mode in ("show_pattern","show_detail","show_roi_pattern","show_cascade","show_waterfall"):
            with self.subTest(mode=mode):
                s=dict(self.s);f=Figure(figsize=(8,8));c=FigureCanvasAgg(f)
                draw(f,self.m,s,preview=True,**{mode:True});c.draw()
                v=f._thermoxrd_view;g=v["panel_grid"];lo=v["lower_panel"];hi=v["heat"]
                old=lo.get_position(original=True).height
                before=(lo.get_xlim(),lo.get_ylim(),hi.get_xlim(),hi.get_ylim())
                roi=tuple(v["roi_connectors"]); mesh=v["mesh"]
                camera=tuple((lo.elev,lo.azim,lo.roll)) if mode=="show_waterfall" else None
                if camera:lo.view_init(elev=31,azim=-72,roll=5);camera=(31,-72,5)
                pct=resize_lower_panel(f,s,2);c.draw()
                self.assertGreater(lo.get_position(original=True).height,old)
                self.assertAlmostEqual(g.get_height_ratios()[1],pct)
                self.assertEqual(before,(lo.get_xlim(),lo.get_ylim(),hi.get_xlim(),hi.get_ylim()))
                self.assertIs(v["mesh"],mesh);self.assertEqual(tuple(v["roi_connectors"]),roi)
                if camera:self.assertEqual((lo.elev,lo.azim,lo.roll),camera)
                if mode=="show_pattern":
                    np.testing.assert_allclose(hi.get_position().bounds[::2],lo.get_position().bounds[::2])
                self.assertEqual(resize_lower_panel(f,s,100),75)
                self.assertEqual(resize_lower_panel(f,s,-100),25)
    def test_persistence_and_export(self):
        s=dict(self.s,bottom_panel_percent=66.,dpi=90,width=160.,height=190.)
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/"layout.txrd";save_project(p,self.p,s)
            patterns,settings=load_project(p)
            self.assertEqual(settings["bottom_panel_percent"],66.)
            f=Figure();draw(f,build_matrix(patterns,settings),settings,show_waterfall=True)
            self.assertEqual(f._thermoxrd_view["panel_grid"].get_height_ratios(),[34.,66.])
            out=Path(d)/"layout.png";export_figure(out,self.m,settings,show_waterfall=True)
            self.assertGreater(out.stat().st_size,1000)
    def test_presets_and_single_view(self):
        s=dict(self.s)
        self.assertAlmostEqual(bottom_panel_percent(s,"pattern"),100*1.3/3.8)
        self.assertEqual(bottom_panel_percent(s,"detail"),50.)
        self.assertAlmostEqual(bottom_panel_percent(s,"cascade"),100*1.4/2.4)
        with self.assertRaises(ValueError):bottom_panel_percent(dict(s,bottom_panel_percent=95),"detail")
        f=Figure();draw(f,self.m,s)
        self.assertIsNone(resize_lower_panel(f,s,1))
        self.assertEqual(s["bottom_panel_percent"],0.)
    def test_wheel_handler_offscreen(self):
        from app import App
        f=Figure(figsize=(8,8));c=FigureCanvasAgg(f);s=dict(self.s)
        draw(f,self.m,s,preview=True,show_waterfall=True);c.draw()
        v=f._thermoxrd_view
        class Var:
            def __init__(self):self.value=None
            def set(self,v):self.value=v
        val=Var();status=Var()
        a=SimpleNamespace(m=self.m,s=s,fig=f,canvas=c,toolbar=SimpleNamespace(mode=""),
            roi_selector=None,job=None,render_key="ready",syncing=False,
            vars={"bottom_panel_percent":(val,"float")},status=status,
            mode=SimpleNamespace(get=lambda:"Overview + ROI waterfall"))
        c.mpl_connect("scroll_event",lambda e:App.resize_panel_wheel(a,e))
        def scroll(ax,step):
            x,y=ax.transAxes.transform((.5,.5))
            c.callbacks.process("scroll_event",MouseEvent("scroll_event",c,x,y,
                                button="up" if step>0 else "down",step=step))
        scroll(v["heat"],1);self.assertEqual(s["bottom_panel_percent"],0)
        scroll(v["lower_panel"],1);self.assertGreater(s["bottom_panel_percent"],60)
        self.assertEqual(float(val.value),s["bottom_panel_percent"])
        self.assertEqual(a.render_key,preview_structure_key(self.m,s,a.mode.get()))
        a.toolbar.mode="zoom";prior=s["bottom_panel_percent"]
        scroll(v["lower_panel"],1);self.assertEqual(s["bottom_panel_percent"],prior)
        a.toolbar.mode="";scroll(v["lower_panel"],-1)
        self.assertLess(s["bottom_panel_percent"],prior)

if __name__=="__main__":unittest.main()
