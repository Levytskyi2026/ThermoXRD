"""Generate independent, synthetic examples. No experimental data inputs."""
from pathlib import Path
import numpy as np
ROOT=Path(__file__).parent
def main():
    xy=ROOT/"sample_data";lab=ROOT/"laboratory_examples"
    xy.mkdir(exist_ok=True);lab.mkdir(exist_ok=True)
    x=.5+.01*np.arange(5000)
    for t in (25,50,60,65,70,80,100):
        y=800+250*np.cos(x/8)**2
        for pos,amp,w in [(8.4,19000,.055),(13.2,26000,.085),(16.4,15000,.09),(23.5,16000,.07),(30.0,17000,.12),(38.7,12000,.09),(44.0,9000,.10)]:
            center=pos+(t-25)*(.0016 if pos<25 else -.001)
            y+=amp*np.exp(-.5*((x-center)/w)**2)
        y+=8000*np.clip((t-50)/50,0,1)*np.exp(-.5*((x-14.2)/.08)**2)
        err=np.sqrt(y) # artificial test values, not measured counting errors
        np.savetxt(xy/f"{t}K_synthetic.xy",np.column_stack([x,y,err]),fmt=["%.5f","%.6f","%.6f"],header="SYNTHETIC DEMO / 2theta_deg intensity illustrative_uncertainty")
    a=4+.02*np.arange(5001)
    y=np.rint(1200+100*np.sin(a/9)**2+30000*np.exp(-.5*((a-28)/.18)**2)+16000*np.exp(-.5*((a-48)/.25)**2)).astype(int)
    vals="\n".join(map(str,y))+"\n"
    (lab/"synthetic_lab.gdf").write_text("G670 Synthetic fixture\n4.00000\n104.00000\n0.02000\nS1000L40000B1000\n3\n1\n"+vals)
    (lab/"synthetic_lab.pro").write_text("4.00000 0.02000\n"+vals+"E\n")
    ex=ROOT/"Batch_Renamer"/"examples";ex.mkdir(exist_ok=True)
    for i,t in enumerate((300.25,295.5,289.0),1):
        (ex/f"demo_{i:04d}p.dat").write_text("1 10 1\n2 20 2\n3 15 1\n")
    (ex/"Temperatures.dat").write_text("# Synthetic example: file temperature\n001Demo.cbf 300.25\n002Demo.cbf 295.500\n003Demo.cbf 289.0\n")
if __name__=="__main__":main()
