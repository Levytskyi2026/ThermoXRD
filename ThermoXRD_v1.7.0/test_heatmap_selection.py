import unittest
from types import SimpleNamespace
import numpy as np
from matplotlib.figure import Figure
from matplotlib.backends.backend_agg import FigureCanvasAgg
from matplotlib.backend_bases import MouseEvent
from core import *

def scan(name,temp,include=True):
    return Pattern(name,b"1 5 1\n2 20 2\n3 15 1",temp,"K",.61996,include=include)

class HeatmapSelectionTests(unittest.TestCase):
    def make_workspace(self,mode="Heatmap",rows="Temperature",interpolate=False):
        # Deliberately unsorted input; excluded scan before all other patterns.
        p=[scan("excluded.xy",160,False),scan("hot.xy",200),scan("cold.xy",100),scan("middle.xy",150)]
        s=defaults();s.update(rows=rows,interpolate=interpolate,temp_points=10)
        m=build_matrix(p,s);f=Figure(figsize=(7,5));c=FigureCanvasAgg(f)
        modes={"Heatmap":{},"Heatmap + pattern":{"show_pattern":True},"Overview + ROI detail":{"show_detail":True},
               "Overview + ROI pattern":{"show_roi_pattern":True},"Overview + ROI cascade":{"show_cascade":True},
               "Overview + ROI waterfall":{"show_waterfall":True}}
        draw(f,m,s,preview=True,**modes[mode]);c.draw()
        actions=[]
        t=SimpleNamespace(selection_set=lambda i:actions.append(("select",i)),
                          focus=lambda i:actions.append(("focus",i)),see=lambda i:actions.append(("see",i)))
        a=SimpleNamespace(patterns=p,s=s,m=m,fig=f,roi_selector=None,toolbar=SimpleNamespace(mode=""),
            mode=SimpleNamespace(get=lambda:mode),render_key="valid",cache="valid",selected=0,
            tree=t,queue=lambda:actions.append(("queue",None)))
        from app import App
        c.mpl_connect("button_press_event",lambda e:App.pick_plot(a,e))
        return a,c,actions
    def click(self,c,ax,y,button=1):
        x=sum(ax.get_xlim())/2
        xp,yp=ax.transData.transform((x,y))
        c.callbacks.process("button_press_event",MouseEvent("button_press_event",c,xp,yp,button=button))
    def test_selects_original_table_row_all_heatmap_modes(self):
        for mode in ("Heatmap","Heatmap + pattern","Overview + ROI detail","Overview + ROI pattern","Overview + ROI cascade","Overview + ROI waterfall"):
            with self.subTest(mode=mode):
                a,c,actions=self.make_workspace(mode)
                self.click(c,a.fig._thermoxrd_view["heat"],151)
                self.assertEqual(a.selected,1)
                self.assertEqual(actions[:3],[("select","3"),("focus","3"),("see","3")])
                self.assertFalse(a.patterns[0].include)
    def test_interpolated_detail_click_and_measurement_rows(self):
        a,c,actions=self.make_workspace("Overview + ROI detail",interpolate=True)
        self.click(c,a.fig._thermoxrd_view["detail"],172)
        self.assertEqual(actions[0],("select","3"))
        a,c,actions=self.make_workspace(rows="Measurement rows")
        self.click(c,a.fig._thermoxrd_view["heat"],1)
        self.assertEqual(actions[0],("select","1"))
        self.assertEqual(a.selected,0)
    def test_optional_waterfall_title(self):
        import tempfile
        from pathlib import Path
        a,c,_=self.make_workspace("Overview + ROI waterfall")
        self.assertEqual(a.fig._thermoxrd_view["cascade"].get_title(),"")
        a.s["waterfall_title"]="Custom temperature evolution"
        draw(a.fig,a.m,a.s,show_waterfall=True);c.draw()
        self.assertEqual(a.fig._thermoxrd_view["cascade"].get_title(),"Custom temperature evolution")
        with tempfile.TemporaryDirectory() as d:
            path=Path(d)/"title.svg"
            export_figure(path,a.m,dict(a.s,dpi=100,width=180,height=140),show_waterfall=True)
            self.assertIn("Custom temperature evolution",path.read_text())
            project=Path(d)/"title.txrd"
            save_project(project,a.patterns,a.s)
            self.assertEqual(load_project(project)[1]["waterfall_title"],"Custom temperature evolution")
    def test_ignores_roi_toolbar_and_nonleft_click(self):
        a,c,actions=self.make_workspace("Heatmap + pattern")
        v=a.fig._thermoxrd_view
        a.roi_selector=object();self.click(c,v["heat"],150)
        a.roi_selector=None;a.toolbar.mode="zoom";self.click(c,v["heat"],150)
        a.toolbar.mode="";self.click(c,v["heat"],150,button=3)
        self.click(c,v["pattern"],float(np.mean(v["pattern"].get_ylim())))
        self.assertEqual(actions,[])

if __name__=="__main__":unittest.main()
