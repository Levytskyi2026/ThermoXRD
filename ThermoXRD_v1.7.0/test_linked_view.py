import unittest, warnings
from pathlib import Path
import numpy as np
from core import *
from matplotlib.backends.backend_agg import FigureCanvasAgg

ROOT=Path(__file__).parent
class LinkedViewTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.p=[Pattern.load(x) for x in sorted((ROOT/"sample_data").glob("*.xy"))]
    def make_view(self,s,preview):
        m=build_matrix(self.p,s);f=Figure(figsize=(8,6));c=FigureCanvasAgg(f)
        draw(f,m,s,selected=3,errors=True,show_pattern=True,preview=preview)
        c.draw()
        return m,f,c,f._thermoxrd_view
    def test_alignment_with_colorbar(self):
        for preview in (True,False):
            for colorbar in (True,False):
                s=defaults();s.update(colorbar=colorbar,xmin=4.,xmax=22.)
                m,f,c,v=self.make_view(s,preview)
                top,bottom=v["heat"],v["pattern"]
                self.assertEqual(top.get_xlim(),bottom.get_xlim())
                self.assertEqual(top.get_xlim(),(4.,22.))
                np.testing.assert_allclose(top.get_position().bounds[::2],bottom.get_position().bounds[::2],atol=1e-12)
                for x in (4.,12.,22.):
                    self.assertAlmostEqual(top.transData.transform((x,65))[0],bottom.transData.transform((x,0))[0],places=8)
                top.set_xlim(6,10);self.assertEqual(bottom.get_xlim(),(6.,10.))
                bottom.set_xlim(7,11);self.assertEqual(top.get_xlim(),(7.,11.))
    def test_fast_artist_reuse_and_zoom(self):
        s=defaults();m,f,c,v=self.make_view(s,True)
        mesh,line=v["mesh"],v["line"]; before=m["z"].copy();top=v["heat"];top.set_xlim(10,23)
        key=preview_structure_key(m,s,"Heatmap + pattern")
        s.update(low=200.,high=30000.,palette="inferno")
        self.assertEqual(preview_structure_key(m,s,"Heatmap + pattern"),key)
        update_palette(v,m,s);update_selected(v,m,s,5,False);c.draw()
        self.assertIs(v["mesh"],mesh);self.assertIs(v["line"],line)
        self.assertEqual(mesh.get_clim(),(200.,30000.));self.assertEqual(top.get_xlim(),(10.,23.))
        np.testing.assert_array_equal(line.get_ydata(),m["curves"][5][1])
        np.testing.assert_array_equal(before,m["z"]);self.assertEqual(v["guide"].get_ydata(),[80.,80.])
        self.assertIsNone(v["band"])
    def test_irregular_temperature_preview_and_mask(self):
        p=[Pattern("a",b"1 0 1\n2 5 1\n3 15 1",25),Pattern("b",b"1 20 1\n2 30 1\n3 40 1",30),Pattern("c",b"1 20 1\n2 30 1\n3 40 1",50)]
        s=defaults();m=build_matrix(p,s);f=Figure();c=FigureCanvasAgg(f)
        draw(f,m,s,preview=True);c.draw()
        im=f._thermoxrd_view["mesh"]
        self.assertIsInstance(im,PcolorImage)
        self.assertEqual(np.ma.count_masked(im.get_array()),1)
        np.testing.assert_array_equal(im._Ay,edges(m["y"]))
        np.testing.assert_array_equal(im._Ax,edges(m["x"]))
    def test_intensity_formats(self):
        self.assertEqual(intensity_tick(1e5,"Scientific (e)"),"1e5")
        self.assertEqual(intensity_tick(2.5e4,"Scientific (e)"),"2.5e4")
        self.assertEqual(intensity_tick(1e-3,"Scientific (e)"),"1e-3")
        s=defaults();s["intensity_format"]="Scientific (e)"
        m,f,c,v=self.make_view(s,True)
        self.assertEqual(v["pattern"].yaxis.get_major_formatter()(1e5),"1e5")
        self.assertEqual(v["colorbar"].formatter(2e4),"2e4")
        s["high"]=30000.;update_palette(v,m,s);c.draw()
        self.assertEqual(v["colorbar"].formatter(2e4),"2e4")
    def test_roi_bounds_and_export_alignment(self):
        s=defaults();m=build_matrix(self.p,s);original=m["z"].copy()
        apply_roi_bounds(s,m,25.,10.,80.,50.)
        self.assertEqual((s["xmin"],s["xmax"],s["ymin"],s["ymax"]),(10.,25.,50.,80.))
        apply_roi_bounds(s,m,12.,20.)
        self.assertEqual((s["xmin"],s["xmax"],s["ymin"],s["ymax"]),(12.,20.,50.,80.))
        with self.assertRaises(ValueError):apply_roi_bounds(s,m,100.,120.)
        np.testing.assert_array_equal(m["z"],original)
        f=Figure(figsize=(8,6));c=FigureCanvasAgg(f);draw(f,m,s,show_pattern=True);c.draw()
        v=f._thermoxrd_view;self.assertEqual(v["heat"].get_xlim(),(12.,20.))
        self.assertEqual(v["pattern"].get_xlim(),(12.,20.));self.assertEqual(v["heat"].get_ylim(),(50.,80.))
    def test_mouse_drag_selectors_offscreen(self):
        from matplotlib.widgets import RectangleSelector,SpanSelector
        from matplotlib.backend_bases import MouseEvent
        s=defaults();m,f,c,v=self.make_view(s,True);ax=v["heat"]
        def event(name,x,y):
            xp,yp=ax.transData.transform((x,y))
            c.callbacks.process(name,MouseEvent(name,c,xp,yp,button=1))
        results=[]
        r=RectangleSelector(ax,lambda a,b:results.append((a.xdata,b.xdata,a.ydata,b.ydata)),useblit=True,button=[1],minspanx=3,minspany=3,spancoords="pixels")
        event("button_press_event",5,40);event("motion_notify_event",20,80);event("button_release_event",20,80)
        np.testing.assert_allclose(results[0],[5,20,40,80])
        r.set_active(False);r.set_visible(False);r.disconnect_events()
        for artist in r.artists:artist.remove()
        results=[]
        r=SpanSelector(ax,lambda a,b:results.append((a,b)),"horizontal",useblit=True,button=[1])
        event("button_press_event",8,50);event("motion_notify_event",15,50);event("button_release_event",15,50)
        np.testing.assert_allclose(results[0],[8,15])
        r.disconnect_events()
    def test_angstrom_mathtext(self):
        p=Pattern("test",b"1 10 1\n2 20 2\n3 30 3",25,"K",.5)
        for axis in ("Q","d-spacing"):
            s=defaults();s.update(axis=axis,font="Arial")
            m=build_matrix([p],s);f=Figure();c=FigureCanvasAgg(f)
            with warnings.catch_warnings(record=True) as caught:
                warnings.simplefilter("always")
                draw(f,m,s,pattern_only=True,preview=True);c.draw()
            self.assertIn(r"\AA",f.axes[0].get_xlabel())
            self.assertFalse(any("Glyph" in str(w.message) for w in caught))
    def test_overview_roi_modes(self):
        for preview in (True,False):
            s=defaults();m=build_matrix(self.p,s);original=m["z"].copy()
            apply_roi_bounds(s,m,7.,18.,50.,100.)
            f=Figure(figsize=(8,6));c=FigureCanvasAgg(f)
            draw(f,m,s,selected=3,show_detail=True,preview=preview);c.draw()
            v=f._thermoxrd_view
            np.testing.assert_allclose(v["heat"].get_xlim(),[edges(m["x"])[0],edges(m["x"])[-1]])
            self.assertEqual(v["heat"].get_ylim(),(25.,100.))
            self.assertEqual(v["detail"].get_xlim(),(7.,18.))
            self.assertEqual(v["detail"].get_ylim(),(50.,100.))
            self.assertEqual(len(v["roi_connectors"]),2)
            self.assertEqual(v["roi_box"].get_bbox().bounds,(7.,50.,11.,50.))
            self.assertIs(v["mesh"].norm,v["detail_mesh"].norm)
            s.update(low=200.,high=30000.,palette="inferno")
            update_palette(v,m,s);c.draw()
            self.assertEqual(v["detail_mesh"].get_clim(),(200.,30000.))
            np.testing.assert_array_equal(m["z"],original)
            draw(f,m,s,selected=3,show_roi_pattern=True,preview=preview);c.draw()
            v=f._thermoxrd_view
            self.assertEqual(v["pattern"].get_xlim(),(7.,18.))
            self.assertEqual(v["guide"].get_ydata(),[65.,65.])
            np.testing.assert_array_equal(v["line"].get_ydata(),m["curves"][3][1])
            self.assertEqual(len(v["roi_connectors"]),2)
            update_selected(v,m,s,5,True);c.draw()
            self.assertEqual(v["pattern"].get_xlim(),(7.,18.))
            self.assertEqual(v["guide"].get_ydata(),[80.,80.])
            s["roi_connectors"]=False
            draw(f,m,s,show_roi_pattern=True,preview=preview);c.draw()
            self.assertEqual(len(f._thermoxrd_view["roi_connectors"]),0)
    def test_overview_exports(self):
        import tempfile
        s=defaults();s.update(dpi=100,width=160.,height=130.)
        m=build_matrix(self.p,s);apply_roi_bounds(s,m,7.,18.,50.,100.)
        with tempfile.TemporaryDirectory() as d:
            for mode in ("show_detail","show_roi_pattern"):
                for ext in ("png","svg"):
                    p=Path(d)/f"{mode}.{ext}"
                    export_figure(p,m,s,selected=3,**{mode:True})
                    self.assertGreater(p.stat().st_size,1000)
                    if ext=="svg":self.assertIn("<image",p.read_text())
    def test_native_roi_cascade_waterfall(self):
        for unit in ("K","C"):
            s=defaults();s.update(temp_unit=unit,interpolate=True,temp_points=50,cascade_stride=2)
            m=build_matrix(self.p,s);original=m["z"].copy();shift=273.15 if unit=="C" else 0
            apply_roi_bounds(s,m,7.,18.,50.-shift,100.-shift)
            for mode in ("show_cascade","show_waterfall"):
                f=Figure(figsize=(8,8));c=FigureCanvasAgg(f);draw(f,m,s,preview=True,**{mode:True});c.draw()
                v=f._thermoxrd_view
                self.assertEqual(len(v["cascade_curves"]),3)
                np.testing.assert_allclose([r[1] for r in v["cascade_curves"]],np.array([50,65,80])-shift)
                self.assertEqual(len(v["roi_connectors"]),2)
                self.assertEqual(v["cascade"].get_xlim(),(7.,18.))
                for j,(i,t,x,y) in enumerate(v["cascade_curves"]):
                    xx,yy,_=m["curves"][i]; mask=(xx>=7)&(xx<=18)
                    np.testing.assert_array_equal(x,xx[mask]);np.testing.assert_array_equal(y,yy[mask])
                    if mode=="show_waterfall":
                        a,b,d=v["cascade_lines"][j].get_data_3d()
                        np.testing.assert_array_equal(a,x);np.testing.assert_allclose(b,t);np.testing.assert_array_equal(d,y)
                    else:
                        np.testing.assert_array_equal(v["cascade_lines"][j].get_xdata(),x)
                np.testing.assert_array_equal(m["z"],original)
    def test_cascade_empty_and_exports(self):
        import tempfile
        s=defaults();s.update(dpi=90,width=180.,height=180.,cascade_elev=20.,cascade_azim=-72.)
        m=build_matrix(self.p,s);apply_roi_bounds(s,m,7.,18.,51.,59.)
        f=Figure();draw(f,m,s,show_waterfall=True);self.assertEqual(f._thermoxrd_view["cascade_curves"],[])
        apply_roi_bounds(s,m,7.,18.,50.,100.)
        with tempfile.TemporaryDirectory() as d:
            for mode in ("show_cascade","show_waterfall"):
                for ext in ("png","svg","pdf"):
                    p=Path(d)/f"{mode}.{ext}";export_figure(p,m,s,**{mode:True})
                    self.assertGreater(p.stat().st_size,1000)
                    if ext=="svg":self.assertIn("<image",p.read_text())
if __name__=="__main__":unittest.main(verbosity=2)
