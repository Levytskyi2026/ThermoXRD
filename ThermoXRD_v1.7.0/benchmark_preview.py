"""Informational offscreen rendering benchmark; laptop results vary."""
from pathlib import Path
import statistics,time
from core import *
from matplotlib.backends.backend_agg import FigureCanvasAgg

def main():
    p=[Pattern.load(x) for x in Path(__file__).parent.joinpath("sample_data").glob("*.xy")]
    s=defaults();m=build_matrix(p,s)
    f=Figure(figsize=(8,6),dpi=100);c=FigureCanvasAgg(f)
    # Full rebuild and draw versus retained-artist color/selection update.
    full=[];fast=[];pick=[]
    for j in range(5):
        s["high"]=30000+j*1000
        t=time.perf_counter();draw(f,m,s,j,True,show_pattern=True);c.draw();full.append(time.perf_counter()-t)
    draw(f,m,s,0,True,show_pattern=True,preview=True);c.draw()
    view=f._thermoxrd_view
    for j in range(5):
        s["high"]=15000+j*1000
        t=time.perf_counter();update_palette(view,m,s);c.draw();fast.append(time.perf_counter()-t)
        t=time.perf_counter();update_selected(view,m,s,j,True);c.draw();pick.append(time.perf_counter()-t)
    print("Synthetic seven-pattern sample, 5,000 x points per pattern; Agg backend, 800×600 px.")
    print("Median full rebuild:",round(statistics.median(full)*1000,1),"ms")
    print("Median retained preview contrast update:",round(statistics.median(fast)*1000,1),"ms")
    print("Median retained preview selection update:",round(statistics.median(pick)*1000,1),"ms")
    print("Contrast speedup:",round(statistics.median(full)/statistics.median(fast),2),"x (offscreen, same machine)")
if __name__=="__main__":main()
