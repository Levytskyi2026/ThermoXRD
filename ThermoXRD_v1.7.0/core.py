"""Numerical and plotting engine. No GUI dependencies."""
from dataclasses import dataclass, field
from pathlib import Path
from functools import lru_cache
import io, json, re, zipfile, math, copy
import numpy as np
from matplotlib import colors, colormaps, ticker
from matplotlib.figure import Figure
from matplotlib.image import PcolorImage
from matplotlib.patches import Rectangle, ConnectionPatch
from matplotlib import patheffects, font_manager

AXES = {"Original 2θ":"2θ (°)", "Reference 2θ":"2θ (°)", "Q":"Q (Å⁻¹)", "d-spacing":"d (Å)"}
PLOT_AXES={**AXES,"Q":r"Q ($\mathrm{\AA}^{-1}$)","d-spacing":r"d ($\mathrm{\AA}$)"}

@lru_cache(maxsize=1)
def _font_lookup():
    return {f.name.casefold():f.name for f in font_manager.fontManager.ttflist}

def font_families(family):
    """Use installed font, or metric-compatible Liberation Sans for absent Arial."""
    if isinstance(family,(list,tuple)): family=family[0] if family else "DejaVu Sans"
    installed=_font_lookup()
    chosen=installed.get(str(family).casefold())
    if not chosen and str(family).casefold()=="arial": chosen=installed.get("liberation sans")
    if not chosen:chosen="DejaVu Sans"
    return list(dict.fromkeys([chosen,"DejaVu Sans"]))

SUPPORTED_EXTENSIONS = {".xy", ".xye", ".xyy", ".dat", ".txt", ".csv", ".gdf", ".pro"}

def _profile_grid(start, step, values, name, end=None):
    if not np.isfinite([start, step]).all() or step <= 0 or start < 0:
        raise ValueError(f"{name}: invalid angular start or step")
    y=np.asarray(values,dtype=float)
    if len(y)<2 or not np.isfinite(y).all():
        raise ValueError(f"{name}: need at least two finite intensity values")
    x=start+step*np.arange(len(y),dtype=float)
    if x[-1]>180+1e-8:
        raise ValueError(f"{name}: angular range exceeds 180 degrees")
    if end is not None and (not np.isfinite(end) or not np.isclose(x[-1],end,rtol=0,atol=max(1e-8,step*1e-5))):
        raise ValueError(f"{name}: intensity count does not match declared end angle")
    return np.column_stack((x,y,np.full(len(y),np.nan)))

def parse_pro(raw,name):
    """WinCSD profile layout: start / step, intensities, E terminator."""
    lines=[x.strip() for x in raw.decode("ascii").splitlines() if x.strip()]
    if len(lines)<3 or lines[-1].upper()!="E":
        raise ValueError(f"{name}: expected WinCSD PRO end marker E")
    try:
        start,step=map(float,lines[0].split())
        values=[float(w) for line in lines[1:-1] for w in line.split()]
    except ValueError as exc:
        raise ValueError(f"{name}: unsupported or invalid WinCSD PRO structure") from exc
    return _profile_grid(start,step,values,name)

def parse_gdf(raw,name):
    """Text G670 format, verified against the example; refuse unsupported layouts."""
    lines=raw.decode("latin-1").splitlines()
    if not lines or not re.match(r"^G670(?:\s|$)",lines[0].strip(),re.I):
        raise ValueError(f"{name}: unsupported GDF variant (expected G670 text header)")
    markers=[i for i,line in enumerate(lines) if re.match(r"^S\d+L\d+B\d+(?:\s|$)",line.strip())]
    if len(markers)!=1 or markers[0]<3:
        raise ValueError(f"{name}: missing or ambiguous G670 scan header")
    i=markers[0]
    try:
        start,end,step=(float(lines[j].strip()) for j in (i-3,i-2,i-1))
        if [lines[j].strip() for j in (i+1,i+2)]!=["3","1"]:
            raise ValueError("unrecognized profile control fields")
        values=[float(line.strip()) for line in lines[i+3:] if line.strip()]
    except (ValueError,IndexError) as exc:
        raise ValueError(f"{name}: unsupported or invalid G670 profile layout") from exc
    return _profile_grid(start,step,values,name,end)

def same_lab_profile(a,b):
    """Detect exact equivalent GDF/PRO imports with the same base filename."""
    pa,pb=Path(a.name),Path(b.name)
    return (pa.stem.casefold()==pb.stem.casefold() and
            {pa.suffix.lower(),pb.suffix.lower()}=={".gdf",".pro"} and
            a.data.shape==b.data.shape and np.array_equal(a.data[:,:2],b.data[:,:2]))

@dataclass
class Pattern:
    name: str
    raw: bytes
    temperature: float | None = None
    unit: str = "K"
    wavelength: float | None = None
    include: bool = True
    factor: float = 1.
    source: str = ""
    data: np.ndarray = field(init=False, repr=False)
    def __post_init__(self):
        ext=Path(self.name).suffix.lower()
        if ext in (".gdf",".pro"):
            a=(parse_gdf if ext==".gdf" else parse_pro)(self.raw,self.name)
            a.setflags(write=False); self.data=a
            return
        rows=[]; started=False
        for line in self.raw.decode("utf-8-sig",errors="replace").splitlines():
            line=line.split("#",1)[0].strip()
            if not line or line.startswith(("!",";","%")): continue
            try: row=[float(x.replace("D","E").replace("d","e")) for x in re.split(r"[\s,;]+",line)]
            except ValueError:
                if started: raise ValueError(f"{self.name}: nonnumeric row after data began: {line[:60]}")
                continue
            if len(row) not in (2,3):
                if started: raise ValueError(f"{self.name}: expected 2 or 3 columns")
                continue
            started=True
            rows.append(row if len(row)==3 else row+[np.nan])
        a=np.array(rows,dtype=float)
        if len(a)<2 or not np.isfinite(a[:,0]).all(): raise ValueError(f"{self.name}: need at least two finite x coordinates")
        a.setflags(write=False); self.data=a
    @classmethod
    def load(cls,path):
        p=Path(path); m=re.search(r"(?<![A-Za-z0-9.])([+-]?\d+(?:\.\d+)?)\s*°?\s*([KC])(?=$|[^A-Za-z0-9.])",p.stem,re.I)
        return cls(p.name,p.read_bytes(),float(m[1]) if m else None,m[2].upper() if m else "K",
                   source="Guinier camera (G670)" if p.suffix.lower()==".gdf" else "WinCSD profile" if p.suffix.lower()==".pro" else "")
    def kelvin(self):
        if self.temperature is None or self.unit not in ("K","C"): raise ValueError(f"{self.name}: assign temperature and unit")
        t=float(self.temperature)+(273.15 if self.unit=="C" else 0)
        if not np.isfinite(t) or t<0: raise ValueError(f"{self.name}: invalid absolute temperature")
        return t
    def metadata(self):
        return {k:getattr(self,k) for k in ("name","temperature","unit","wavelength","include","factor","source")}

def transformed(p,mode,ref,normalization):
    x,y,e=p.data.T.copy()
    if mode!="Original 2θ":
        if p.wavelength is None or not np.isfinite(p.wavelength) or p.wavelength<=0:
            raise ValueError(f"{p.name}: enter a positive wavelength (Å)")
        q=4*np.pi*np.sin(np.deg2rad(x/2))/p.wavelength
        q[(x<0)|(x>180)]=np.nan
        if mode=="Q": x=q
        elif mode=="d-spacing":
            x=np.divide(2*np.pi,q,out=np.full_like(q,np.nan),where=q>0)
        else:
            if not np.isfinite(ref) or ref<=0: raise ValueError("Reference wavelength must be positive")
            a=q*ref/(4*np.pi); x=np.full_like(q,np.nan); valid=(a>=0)&(a<=1)
            x[valid]=np.rad2deg(2*np.arcsin(a[valid]))
    good=np.isfinite(x); x,y,e=x[good],y[good],e[good]
    ix=np.argsort(x); x,y,e=x[ix],y[ix],e[ix]
    if len(x)<2 or np.any(np.diff(x)<=0): raise ValueError(f"{p.name}: insufficient or duplicate x coordinates")
    if np.isfinite(y).sum()<2: raise ValueError(f"{p.name}: insufficient finite intensities")
    if not np.isfinite(p.factor) or p.factor<=0: raise ValueError(f"{p.name}: factor must be positive")
    den=1.
    if normalization=="Maximum": den=np.nanmax(y)
    elif normalization=="Integrated area":
        good=np.isfinite(y[:-1])&np.isfinite(y[1:])
        den=np.sum((y[:-1][good]+y[1:][good])*np.diff(x)[good]/2)
    if not np.isfinite(den) or den<=0: raise ValueError(f"{p.name}: normalization denominator must be positive")
    fac=p.factor/den
    return x,y*fac,np.where(e>=0,e,np.nan)*fac

def defaults():
    grid=lambda:dict(show=False,spacing=0.,origin=0.,color="#ffffff",style="--",width=.7,alpha=.6)
    return dict(axis="Original 2θ",ref=1.5406,temp_unit="K",rows="Temperature",normalization="Raw",
        resolution=0,interpolate=False,temp_points=200,max_gap=0.,scale="Logarithmic",low=None,high=None,
        palette="Custom",stops=[[0,"#ffff00"],[.5,"#00bb65"],[1,"#1749db"]],reverse=False,discrete=0,
        under="",over="",missing="#dddddd",grid={k:grid() for k in ("x major","x minor","y major","y minor")},
        frame=True,frame_color="#222222",frame_width=.8,title="",xlabel="",ylabel="",clabel="",
        font="DejaVu Sans",font_size=11,tick_size=9,title_size=13,color="#20252c",bold=False,italic=False,
        background="#ffffff",ticks="out",tick_length=4.,decimals=-1,colorbar=True,xmin=None,xmax=None,ymin=None,ymax=None,
        bottom_panel_percent=0.,cascade_offset=70.,cascade_stride=1,cascade_color="viridis",cascade_width=.8,cascade_elev=24.,cascade_azim=-65.,cascade_roll=0.,cascade_grid=True,cascade_projection="Orthographic",cascade_width_factor=1.2,waterfall_title="",intensity_format="Automatic",roi_connectors=True,roi_color="#25303b",roi_width=1.1,roi_style="--",width=180.,height=120.,dpi=600,transparent=False,tight=False,export_border_mm=1.5,annotations=[],element_styles={})

def edges(a):
    a=np.asarray(a)
    if len(a)==1: return np.array([a[0]-.5,a[0]+.5])
    return np.r_[a[0]-(a[1]-a[0])/2,(a[:-1]+a[1:])/2,a[-1]+(a[-1]-a[-2])/2]

def wavelength_issue(patterns, axis):
    """Metadata preflight shared by the GUI and numerical engine.

    Unknown wavelengths are allowed only on original 2theta for a series
    with no known wavelengths and no evident instrument mix.
    """
    enabled=[(i,p) for i,p in enumerate(patterns) if p.include]
    known=[]; missing=[]
    for i,p in enabled:
        if p.wavelength is None or not np.isfinite(p.wavelength) or p.wavelength<=0:
            missing.append(i)
        else:
            known.append(float(p.wavelength))
    groups={}
    for i,p in enabled:
        # Distinguish native laboratory files even if instrument labels are blank.
        native=Path(p.name).suffix.lower() in (".gdf",".pro")
        source=p.source.strip().casefold() if isinstance(p.source,str) else ""
        kind=("laboratory" if native else "other",source)
        groups.setdefault(kind,[]).append(i)
    invalid=any(patterns[i].wavelength is not None for i in missing)
    if missing and (axis!="Original 2θ" or known or len(groups)>1 or invalid):
        return {"kind":"missing","missing":missing,"known":sorted(set(known))}
    if axis=="Original 2θ" and known and not np.allclose(known,known[0],rtol=1e-6,atol=0):
        return {"kind":"mixed","missing":[],"known":sorted(set(known))}
    return None

def set_wave_axis(settings, axis, reference=None):
    """Switch coordinate without carrying old horizontal limits or label."""
    if axis not in ("Q","d-spacing","Reference 2θ"):
        raise ValueError("Choose a common diffraction coordinate")
    if axis=="Reference 2θ":
        reference=float(reference)
        if not np.isfinite(reference) or reference<=0:
            raise ValueError("Reference wavelength must be positive and finite")
        settings["ref"]=reference
    settings.update(axis=axis,xmin=None,xmax=None,xlabel="")

def assign_wavelengths(patterns, assignments):
    """Validate all explicit user entries before applying any metadata changes."""
    checked={}
    for index,value in assignments.items():
        value=float(value)
        if not np.isfinite(value) or value<=0:
            raise ValueError("All wavelengths must be positive and finite (Å)")
        if not isinstance(index,int) or not 0<=index<len(patterns):
            raise ValueError("Invalid pattern index")
        checked[index]=value
    for index,value in checked.items():
        patterns[index].wavelength=value


def temperature_issue(patterns, allow_unassigned=False):
    """Report included patterns without a usable absolute temperature.

    A single unassigned profile may still be inspected in Pattern view.
    Unknown temperatures are never inferred from filenames, ambient conditions
    or neighbouring measurements at this stage.
    """
    enabled=[(i,p) for i,p in enumerate(patterns) if p.include]
    if allow_unassigned and len(enabled)==1 and enabled[0][1].temperature is None:
        return None
    missing=[]; invalid=[]
    for i,p in enabled:
        if p.temperature is None:missing.append(i);continue
        try:p.kelvin()
        except (ValueError,TypeError,OverflowError):invalid.append(i)
    return {"missing":missing,"invalid":invalid} if missing or invalid else None


def assign_temperatures(patterns, assignments):
    """Atomically set explicit (temperature, unit) metadata after validation."""
    checked={}
    for i,(value,unit) in assignments.items():
        if not isinstance(i,int) or not 0<=i<len(patterns):raise ValueError("Invalid pattern index")
        if unit not in ("K","C"):raise ValueError("Select K or °C for every temperature")
        try:value=float(value)
        except (TypeError,ValueError,OverflowError) as e:
            raise ValueError("Enter a numeric temperature for every pattern") from e
        absolute=value+(273.15 if unit=="C" else 0.)
        if not np.isfinite(absolute) or absolute<0:
            raise ValueError("Temperature must be finite and at or above absolute zero")
        checked[i]=(value,unit)
    for i,(value,unit) in checked.items():
        patterns[i].temperature=value;patterns[i].unit=unit


def build_matrix(patterns,s,allow_unassigned=False):
    p=[p for p in patterns if p.include]
    if not p: raise ValueError("Import and include at least one pattern")
    issue=wavelength_issue(patterns,s["axis"])
    if issue:
        if issue["kind"]=="missing":raise ValueError("Missing or invalid wavelength metadata: enter positive wavelengths in Å")
        raise ValueError("Different wavelengths: select Q, d-spacing or reference 2θ")
    temp_problem=temperature_issue(patterns,allow_unassigned=allow_unassigned)
    if temp_problem:
        affected=temp_problem["missing"]+temp_problem["invalid"]
        names=", ".join(patterns[i].name for i in affected[:3])
        if len(affected)>3:names+=f" (+{len(affected)-3} more)"
        raise ValueError("Missing or invalid temperature metadata; assign temperature and K/°C: "+names)
    t=np.array([np.nan if allow_unassigned and len(p)==1 and p1.temperature is None else p1.kelvin() for p1 in p])
    if s["rows"]=="Temperature":
        order=np.argsort(t,kind="stable"); t=t[order]; p=[p[i] for i in order]
        if len(t)>1 and np.any(np.diff(t)==0): raise ValueError("Repeated temperatures: use Measurement rows to preserve heating/cooling scans")
    curves=[transformed(p1,s["axis"],float(s["ref"]),s["normalization"]) for p1 in p]
    xs=[z[0] for z in curves]
    aligned=all(np.array_equal(xs[0],x) for x in xs[1:])
    n=int(s["resolution"])
    if aligned and n==0: x=xs[0]; z=np.stack([r[1] for r in curves])
    else:
        n=n or max(map(len,xs))
        if not 2<=n<=100000: raise ValueError("Grid points must be 0 (auto) or 2–100000")
        x=np.linspace(min(a[0] for a in xs),max(a[-1] for a in xs),n)
        z=np.stack([np.interp(x,a,b,left=np.nan,right=np.nan) for a,b,_ in curves])
    temps=t-(273.15 if s["temp_unit"]=="C" else 0)
    y=temps if s["rows"]=="Temperature" and np.isfinite(temps).all() else np.arange(1,len(p)+1,dtype=float)
    if s["interpolate"]:
        if s["rows"]!="Temperature": raise ValueError("Temperature interpolation requires Temperature rows")
        if len(y)>1:
            n=int(s["temp_points"])
            if not 2<=n<=5000 or n*len(x)>30_000_000: raise ValueError("Interpolation grid too large; lower point counts")
            yy=np.unique(np.r_[np.linspace(y[0],y[-1],n),y])
            j=np.clip(np.searchsorted(y,yy,side="right")-1,0,len(y)-2)
            weight=(yy-y[j])/(y[j+1]-y[j]); zz=z[j]*(1-weight[:,None])+z[j+1]*weight[:,None]
            if s["max_gap"]>0: zz[(y[j+1]-y[j])>s["max_gap"]]=np.nan
            for i,ti in enumerate(y): zz[yy==ti]=z[i]
            y,z=yy,zz
    return dict(x=x,y=y,z=z,patterns=p,temps=temps,curves=curves,aligned=aligned)

def apply_roi_bounds(s,m,x0,x1,y0=None,y1=None):
    """Store an ROI in displayed-coordinate units; leave numerical arrays intact."""
    def clipped(a,b,base):
        a,b=float(a),float(b)
        if not np.isfinite([a,b]).all():raise ValueError("ROI coordinates must be finite")
        lo,hi=sorted((a,b));lo=max(lo,base[0]);hi=min(hi,base[-1])
        if hi<=lo:raise ValueError("Select a nonzero region within the heatmap")
        return lo,hi
    xlo,xhi=clipped(x0,x1,edges(m["x"]))
    updates={"xmin":xlo,"xmax":xhi}
    if y0 is not None and y1 is not None:
        yy=m["y"]
        domain=yy if s["rows"]=="Temperature" and len(yy)>1 else edges(yy)
        ylo,yhi=clipped(y0,y1,domain)
        updates.update(ymin=ylo,ymax=yhi)
    s.update(updates)
    return updates

def intensity_range(z,scale):
    valid=z[np.isfinite(z)]
    if scale=="Logarithmic": valid=valid[valid>0]
    elif scale=="Square root": valid=valid[valid>=0]
    if not len(valid): raise ValueError("No intensity values valid for this scale")
    return float(np.min(valid)),float(np.max(valid))

def matrix_range(m,scale):
    cache=m.setdefault("_range_cache",{})
    if scale not in cache:cache[scale]=intensity_range(m["z"],scale)
    return cache[scale]

def limits(z,s,bounds=None):
    if bounds is None:
        bounds=intensity_range(z,s["scale"])
    lo=bounds[0] if s["low"] is None else float(s["low"])
    hi=bounds[1] if s["high"] is None else float(s["high"])
    if lo==hi: hi=lo+max(abs(lo)*.01,1e-12)
    if not np.isfinite([lo,hi]).all() or lo>=hi or (s["scale"]=="Logarithmic" and lo<=0) or (s["scale"]=="Square root" and lo<0): raise ValueError("Invalid color limits for selected scale")
    return lo,hi

INTENSITY_FORMATS=["Automatic","Decimal","Scientific (e)","Scientific (×10ⁿ)"]

def intensity_tick(value,mode):
    if not np.isfinite(value):return ""
    if mode=="Decimal":
        return np.format_float_positional(float(value),precision=6,unique=False,fractional=False,trim="-")
    if value==0:return "0"
    mant,exponent=f"{value:.3e}".split("e")
    mant=mant.rstrip("0").rstrip("."); exponent=int(exponent)
    if mode=="Scientific (e)": return f"{mant}e{exponent}"
    if mode=="Scientific (×10ⁿ)": return rf"${mant}\times10^{{{exponent}}}$"
    return f"{value:g}"

def format_intensity_axis(axis,mode):
    if mode!="Automatic": axis.set_major_formatter(ticker.FuncFormatter(lambda v,pos:intensity_tick(v,mode)))

def normalize_for(m,s):
    lo,hi=limits(m["z"],s,matrix_range(m,s["scale"]))
    return {"Linear":colors.Normalize,"Logarithmic":colors.LogNorm,"Square root":lambda **k:colors.PowerNorm(.5,**k)}[s["scale"]](vmin=lo,vmax=hi,clip=False)

def masked_intensity(m,s):
    z=np.ma.masked_invalid(m["z"])
    if s["scale"]=="Logarithmic": z=np.ma.masked_less_equal(z,0)
    elif s["scale"]=="Square root": z=np.ma.masked_less(z,0)
    return z

def make_cmap(s):
    if s["palette"]=="Custom":
        stops=sorted((float(x),c) for x,c in s["stops"])
        if len(stops)<2 or stops[0][0]!=0 or stops[-1][0]!=1 or any(b[0]<=a[0] for a,b in zip(stops,stops[1:])): raise ValueError("Color stops must be unique, include 0% and 100%")
        cmap=colors.LinearSegmentedColormap.from_list("custom",stops,N=256)
    else: cmap=colormaps[s["palette"]].copy()
    if s["reverse"]: cmap=cmap.reversed()
    if int(s["discrete"])>=2: cmap=colors.ListedColormap(cmap(np.linspace(0,1,int(s["discrete"]))))
    cmap.set_bad(s["missing"] or (0,0,0,0))
    if s["under"]: cmap.set_under(s["under"])
    if s["over"]: cmap.set_over(s["over"])
    return cmap

def roi_curves(m,s,dx,dy):
    """Native converted patterns within the ROI, not interpolated temperature rows."""
    coords=m["temps"] if s["rows"]=="Temperature" else np.arange(1,len(m["patterns"])+1)
    stride=int(s["cascade_stride"])
    if stride<1:raise ValueError("Cascade stride must be at least one")
    ids=np.flatnonzero((coords>=dy[0])&(coords<=dy[1]))[::stride]
    curves=[]
    for i in ids:
        x,y,e=m["curves"][i]
        inside=(x>=dx[0])&(x<=dx[1])
        if np.any(inside & np.isfinite(y)):
            curves.append((int(i),float(coords[i]),x[inside],y[inside]))
    return curves


def draw_cascade(a,m,s,dx,dy,style,xlabel,waterfall):
    curves=roi_curves(m,s,dx,dy)
    a.set_facecolor(s["background"])
    a.set_xlabel(xlabel,**style("X title",s["font_size"]))
    temp_label="Temperature ("+("K" if s["temp_unit"]=="K" else "°C")+")" if s["rows"]=="Temperature" else "Measurement index"
    int_label="Intensity (a.u.)" if s["normalization"]=="Raw" else "Normalized intensity"
    a.set_title(s.get("waterfall_title","") if waterfall else "Offset cascade",**style("Figure title",s["title_size"]))
    a.set_xlim(*dx)
    a.tick_params(labelsize=s["tick_size"],colors=s["color"])
    if not curves:
        a.text2D(.5,.5,"No measured patterns in this ROI",transform=a.transAxes,ha="center") if waterfall else a.text(.5,.5,"No measured patterns in this ROI",transform=a.transAxes,ha="center")
        return curves,[]
    low=min(np.nanmin(y) for _,_,_,y in curves);high=max(np.nanmax(y) for _,_,_,y in curves)
    span=max(high-low,abs(high)*1e-8,1e-12)
    offset=float(s["cascade_offset"])*span/100
    width=float(s["cascade_width"])
    if not np.isfinite(offset) or offset<0 or not np.isfinite(width) or width<=0:raise ValueError("Cascade offset must be non-negative and line width positive")
    cm=s["cascade_color"]
    from matplotlib import colormaps
    color=lambda j: "#253b57" if cm=="Single color" else colormaps[cm](.12+.68*j/max(1,len(curves)-1))
    lines=[]
    unit="K" if s["temp_unit"]=="K" else "°C"
    for j,(i,t,x,y) in enumerate(curves):
        if waterfall:
            lines.extend(a.plot(x,np.full_like(x,t),y,color=color(j),lw=width))
        else:
            lines.extend(a.plot(x,y+j*offset,color=color(j),lw=width))
    if waterfall:
        a.set_ylabel(temp_label,**style("Y title",s["font_size"]))
        a.set_zlabel(int_label,**style("Y title",s["font_size"]))
        a.set_ylim(*dy)
        a.set_zlim(low-.045*span,high+.07*span)
        a.set_proj_type("ortho" if s.get("cascade_projection")=="Orthographic" else "persp")
        a.view_init(elev=float(s["cascade_elev"]),azim=float(s["cascade_azim"]),roll=float(s.get("cascade_roll",0.)))
        a.yaxis.set_major_locator(ticker.MaxNLocator(5))
        a.zaxis.set_major_locator(ticker.MaxNLocator(5))
        width=float(s.get("cascade_width_factor",1.2))
        if not np.isfinite(width) or not .8<=width<=1.6:raise ValueError("3D width factor must be 0.8–1.6")
        a.set_box_aspect((2.7*width,1.5,1.2),zoom=1.18)
        format_intensity_axis(a.zaxis,s.get("intensity_format","Automatic"))
        # Uniform unobtrusive plane grids; user can hide via cascade control.
        a.grid(bool(s.get("cascade_grid",True)))
        for axis in (a.xaxis,a.yaxis,a.zaxis):
            axis.pane.set_facecolor(s["background"]);axis.pane.set_alpha(.08)
    else:
        a.set_ylabel(int_label+" + offset",**style("Y title",s["font_size"]))
        format_intensity_axis(a.yaxis,s.get("intensity_format","Automatic"))
        a.set_ylim(low-.08*span,high+(len(curves)-1)*offset+.12*span)
        # Temperature labels are anchored to each curve near its rightmost observed x.
        label_every=max(1,int(np.ceil(len(curves)/12)))
        if offset>0 or len(curves)==1:
            for j,(i,t,x,y) in enumerate(curves):
                if j%label_every and j!=len(curves)-1:continue
                label=f"{m['temps'][i]:g} {unit}" if s["rows"]=="Temperature" else f"{i+1}: {m['temps'][i]:g} {unit}"
                good=np.flatnonzero(np.isfinite(y))
                a.annotate(label,(x[good[-1]],y[good[-1]]+j*offset),xytext=(-3,4),textcoords="offset points",ha="right",va="bottom",fontsize=s["tick_size"],color=color(j),clip_on=True)
        for sp in a.spines.values():sp.set_visible(s["frame"]);sp.set_color(s["frame_color"]);sp.set_linewidth(s["frame_width"])
    for axis in ([a.xaxis,a.yaxis,a.zaxis] if waterfall else [a.xaxis,a.yaxis]):
        for label in axis.get_ticklabels():label.update(style("Tick labels",s["tick_size"]))
    return curves,lines


def bottom_panel_percent(s, mode):
    """Zero means the historical per-mode default; explicit shares are bounded."""
    value=float(s.get("bottom_panel_percent",0))
    if not np.isfinite(value):
        raise ValueError("Bottom panel height must be finite")
    if value==0:
        return {"cascade":100*1.4/2.4,"detail":50.,"pattern":100*1.3/3.8}[mode]
    if not 25<=value<=75:
        raise ValueError("Bottom panel height must be 0 (automatic) or 25–75%")
    return value


def resize_lower_panel(fig,s,steps):
    """Resize the existing grid without recreating artists or changing limits."""
    view=getattr(fig,"_thermoxrd_view",{})
    gs=view.get("panel_grid")
    if gs is None or not np.isfinite(steps) or not steps:
        return None
    current=bottom_panel_percent(s,view["panel_mode"])
    share=round(max(25.,min(75.,current+float(steps)*5.)),2)
    if abs(share-current)<1e-8:
        return share
    s["bottom_panel_percent"]=share
    gs.set_height_ratios([100-share,share])
    # Matplotlib stores the original subplot rectangle separately from the
    # active rectangle used by 3D aspect handling. Update both via set_position.
    for a in fig.axes:
        spec=a.get_subplotspec()
        if spec is not None and spec.get_gridspec() is gs:
            a.set_position(spec.get_position(fig))
    return share


def draw(fig,m,s,selected=0,errors=False,pattern_only=False,show_pattern=False,preview=False,show_detail=False,show_roi_pattern=False,show_cascade=False,show_waterfall=False):
    fig.clear(); fig.set_facecolor(s["background"])
    combined=show_pattern and not pattern_only
    detail=show_detail and not pattern_only and not combined
    roi_pattern=show_roi_pattern and not pattern_only and not combined and not detail
    cascade=(show_cascade or show_waterfall) and not (pattern_only or combined or detail or roi_pattern)
    waterfall=cascade and show_waterfall
    overview=detail or roi_pattern or cascade
    pa=None; da=None; cax=None; mesh=None; cb=None; guide=None
    gs=None; panel_mode=None
    if combined or overview:
        panel_mode="cascade" if cascade else "detail" if detail else "pattern"
        share=bottom_panel_percent(s,panel_mode)
        # A dedicated colorbar column prevents it shrinking only the upper axes.
        gs=fig.add_gridspec(2,2 if s["colorbar"] else 1,
                            width_ratios=[1,.035] if s["colorbar"] else [1],
                            height_ratios=[100-share,share])
        ax=fig.add_subplot(gs[0,0])
        if detail:da=fig.add_subplot(gs[1,0])
        elif cascade:pa=fig.add_subplot(gs[1,:] if waterfall else gs[1,0],projection="3d" if waterfall else None)
        else:pa=fig.add_subplot(gs[1,0],sharex=ax if combined else None)
        if s["colorbar"]:cax=fig.add_subplot(gs[:,1] if detail else gs[0,1])
    else: ax=fig.add_subplot(111)
    view={"heat":None,"pattern":None,"mesh":None,"colorbar":None,"line":None,"band":None,"guide":None,"combined":combined or roi_pattern,"detail":da,"detail_mesh":None,"roi_box":None,"roi_connectors":[],"panel_grid":gs,"panel_mode":panel_mode,"lower_panel":da if detail else pa}

    def style(element,size):
        base=dict(fontfamily=s["font"],fontsize=size,color=s["color"],fontweight="bold" if s["bold"] else "normal",fontstyle="italic" if s["italic"] else "normal")
        base.update(s.get("element_styles",{}).get(element,{}));base["fontfamily"]=font_families(base["fontfamily"]);return base
    def decorate(a,xlabel,ylabel):
        a.set_facecolor(s["background"]); a.set_xlabel(xlabel,**style("X title",s["font_size"])); a.set_ylabel(ylabel,**style("Y title",s["font_size"]))
        a.tick_params(direction=s["ticks"] if s["ticks"]!="none" else "out",length=0 if s["ticks"]=="none" else s["tick_length"],colors=s["color"],labelsize=s["tick_size"])
        for l in a.get_xticklabels()+a.get_yticklabels(): l.update(style("Tick labels",s["tick_size"]))
        for spine in a.spines.values(): spine.set_visible(s["frame"]); spine.set_color(s["frame_color"]); spine.set_linewidth(s["frame_width"])
    xlabel=s["xlabel"] or PLOT_AXES[s["axis"]]
    if not pattern_only:
        norm=normalize_for(m,s); z=masked_intensity(m,s)
        xe,ye=edges(m["x"]),edges(m["y"])
        cmap=make_cmap(s)
        def render_heat(target,xx,yy,zz):
            if preview:
                # Fast image renderer; use exact cell edges for irregular coordinates.
                uniform=lambda a: np.allclose(np.diff(a),np.diff(a)[0],rtol=1e-10,atol=1e-12)
                if uniform(xx) and uniform(yy):
                    image=target.imshow(zz,extent=[xx[0],xx[-1],yy[0],yy[-1]],origin="lower",aspect="auto",interpolation="nearest",cmap=cmap,norm=norm)
                else:
                    image=PcolorImage(target,x=xx,y=yy,A=zz,cmap=cmap,norm=norm)
                    target.add_image(image);image.set_extent([xx[0],xx[-1],yy[0],yy[-1]])
                    image.set_in_layout(False);target.set_aspect("auto")
                target.set_xlim(xx[0],xx[-1]);target.set_ylim(yy[0],yy[-1])
                return image
            return target.pcolormesh(xx,yy,zz,cmap=cmap,norm=norm,shading="flat",rasterized=True)
        mesh=render_heat(ax,xe,ye,z)
        view.update(heat=ax,mesh=mesh,palette_signature=palette_signature(s))
        ylabel=s["ylabel"] or ("Temperature ("+("K" if s["temp_unit"]=="K" else "°C")+")" if s["rows"]=="Temperature" else "Measurement index")
        def decorate_heat(target):
            decorate(target,xlabel,ylabel)
            if s["rows"]=="Temperature" and len(m["y"])>1: target.set_ylim(m["y"][0],m["y"][-1])
            if s["rows"]=="Measurement rows" and len(m["temps"])<=30:
                target.set_yticks(m["y"],[f"{i}: {t:g} {s['temp_unit']}" for i,t in zip(m["y"],m["temps"])])
            for key,g in s["grid"].items():
                axis,which=key.split();obj=target.xaxis if axis=="x" else target.yaxis
                if g["spacing"]>0:
                    loc=ticker.MultipleLocator(g["spacing"],offset=g["origin"])
                    (obj.set_major_locator if which=="major" else obj.set_minor_locator)(loc)
                elif which=="minor":obj.set_minor_locator(ticker.AutoMinorLocator())
                if g["show"]:target.grid(True,axis=axis,which=which,color=g["color"],linestyle=g["style"],linewidth=g["width"],alpha=g["alpha"],zorder=4)
            target.set_axisbelow(False)
            if s["decimals"]>=0:
                target.xaxis.set_major_formatter(ticker.FormatStrFormatter(f"%.{s['decimals']}f"))
                if s["rows"]=="Temperature":target.yaxis.set_major_formatter(ticker.FormatStrFormatter(f"%.{s['decimals']}f"))
        decorate_heat(ax)
        if overview:
            full_x=(xe[0],xe[-1]);full_y=(m["y"][0],m["y"][-1]) if s["rows"]=="Temperature" and len(m["y"])>1 else (ye[0],ye[-1])
            ax.set_xlim(*full_x);ax.set_ylim(*full_y)
            def visible(lo,hi,full):
                lo=full[0] if lo is None else float(lo);hi=full[1] if hi is None else float(hi)
                lo,hi=sorted((lo,hi));lo=max(lo,full[0]);hi=min(hi,full[1])
                if hi<=lo:raise ValueError("ROI is outside the heatmap; clear range and select again")
                return lo,hi
            dx=visible(s["xmin"],s["xmax"],full_x);dy=visible(s["ymin"],s["ymax"],full_y)
            # Render only the bins intersecting the requested detail; exact edges and values retained.
            def region_indices(e,b):
                return max(0,np.searchsorted(e,b[0],side="right")-1),min(len(e)-1,np.searchsorted(e,b[1],side="left"))
            x0,x1=region_indices(xe,dx);y0,y1=region_indices(ye,dy)
            has_roi=any(s[k] is not None for k in ("xmin","xmax","ymin","ymax"))
            if detail:
                view["detail_mesh"]=render_heat(da,xe[x0:x1+1],ye[y0:y1+1],z[y0:y1,x0:x1])
                decorate_heat(da);da.set_xlim(*dx);da.set_ylim(*dy)
                da.set_title("Magnified region" if has_roi else "Detail — select a region above",**style("Figure title",s["title_size"]))
            ax.set_title(s["title"] or "Overview",**style("Figure title",s["title_size"]))
            if cascade:
                cc,ll=draw_cascade(pa,m,s,dx,dy,style,xlabel,waterfall)
                view.update(cascade=pa,cascade_curves=cc,cascade_lines=ll)
            if has_roi:
                col=s.get("roi_color","#25303b");lw=float(s.get("roi_width",1.1));dash=s.get("roi_style","--")
                if not np.isfinite(lw) or lw<=0:raise ValueError("ROI border width must be positive")
                box=Rectangle((dx[0],dy[0]),dx[1]-dx[0],dy[1]-dy[0],fill=False,edgecolor=col,linewidth=lw,linestyle="-",zorder=8)
                box.set_path_effects([patheffects.withStroke(linewidth=lw+1.6,foreground="white")]);ax.add_patch(box);view["roi_box"]=box
                if s.get("roi_connectors",True):
                    lower=da if detail else pa
                    for xv,corner in ((dx[0],0),(dx[1],1)):
                        connector=ConnectionPatch(xyA=(xv,dy[0]),coordsA=ax.transData,xyB=(corner,1),coordsB=lower.transAxes,
                                                  color=col,linewidth=lw,linestyle=dash,alpha=.85,clip_on=False,zorder=10,
                                                  shrinkA=0,shrinkB=0)
                        connector.set_in_layout(False)
                        connector.set_path_effects([patheffects.withStroke(linewidth=lw+1,foreground="white",alpha=.85)])
                        fig.add_artist(connector);view["roi_connectors"].append(connector)
                # Same x units on both panels; retain upper numeric labels but avoid a duplicate axis title.
                ax.set_xlabel("")
        else:
            for key,fn in [("xmin",ax.set_xlim),("ymin",ax.set_ylim)]:
                maxkey=key.replace("min","max")
                if s[key] is not None or s[maxkey] is not None:fn(s[key],s[maxkey])
            if s["title"]:ax.set_title(s["title"],**style("Figure title",s["title_size"]))
        if s["colorbar"]:
            cb=fig.colorbar(mesh,cax=cax,ax=None if cax is not None else ax,pad=.025,extend="both" if s["under"] and s["over"] else "min" if s["under"] else "max" if s["over"] else "neither")
            view["colorbar"]=cb
            cb.set_label(s["clabel"] or ("Intensity (a.u.)" if s["normalization"]=="Raw" else "Normalized intensity"),**style("Colorbar title",s["font_size"]))
            cb.ax.tick_params(labelsize=s["tick_size"],colors=s["color"])
            if s.get("intensity_format","Automatic")!="Automatic":
                cb.formatter=ticker.FuncFormatter(lambda v,pos:intensity_tick(v,s["intensity_format"]))
                cb.update_ticks()
            for label in cb.ax.get_yticklabels(): label.update(style("Tick labels",s["tick_size"]))
        for target in ([ax,da] if detail else [ax]):
            for a in s["annotations"]:
                kw=dict(color=a["color"],linestyle=a["style"],linewidth=a["width"],alpha=a["alpha"])
                if a["type"]=="Vertical": target.axvline(a["x"],**kw)
                elif a["type"]=="Horizontal": target.axhline(a["y"],**kw)
                elif a["type"]=="X region": target.axvspan(a["x"],a["end"],facecolor=a["color"],alpha=a["alpha"])
                elif a["type"]=="Y region": target.axhspan(a["y"],a["end"],facecolor=a["color"],alpha=a["alpha"])
                if a["label"]: target.text(a["x"],a["y"],a["label"],color=a["color"],fontsize=a["size"],rotation=a["rotation"],clip_on=True)
    if show_pattern or pattern_only or roi_pattern:
        pa=ax if pattern_only else pa
        view["pattern"]=pa
        view["line"],=pa.plot([],[],color="#2468a2",lw=.8)
        decorate(pa,xlabel,"Intensity" if s["normalization"]=="Raw" else "Normalized intensity")
        format_intensity_axis(pa.yaxis,s.get("intensity_format","Automatic"))
        pa.set_title("",**style("Figure title",s["title_size"]))
        if combined or roi_pattern:
            if combined:ax.set_xlabel("");ax.tick_params(axis="x",labelbottom=False)
            i=min(max(selected,0),len(m["patterns"])-1)
            selected_row=m["temps"][i] if s["rows"]=="Temperature" else i+1
            view["guide"]=ax.axhline(selected_row,color="white",linestyle="--",linewidth=.9,zorder=6)
            view["guide"].set_path_effects([patheffects.withStroke(linewidth=2,foreground="#28313b")])
            # Vertical grid lines continue through the lower plot at identical x coordinates.
            for which in ("major","minor"):
                g=s["grid"]["x "+which]
                if g["show"]:pa.grid(True,axis="x",which=which,color=g["color"],linestyle=g["style"],linewidth=g["width"],alpha=g["alpha"])
        update_selected(view,m,s,selected,errors)
        if combined:
            xe=edges(m["x"]);ax.set_xlim(s["xmin"] if s["xmin"] is not None else xe[0],s["xmax"] if s["xmax"] is not None else xe[-1])
        elif roi_pattern:
            pa.set_xlim(*dx)
        else:
            pa.autoscale_view(scalex=True,scaley=False)
            if s["xmin"] is not None or s["xmax"] is not None: pa.set_xlim(s["xmin"],s["xmax"])
    fig._thermoxrd_view=view
    if waterfall:
        # 3D projected label bounding boxes can confuse tight_layout before the first draw.
        # Reserve explicit margins and a tall lower panel to avoid unstable clipping.
        fig.subplots_adjust(left=.12,right=.86,bottom=.075,top=.94,hspace=.26,wspace=.10)
    else:fig.tight_layout(pad=1.2,h_pad=1.0,w_pad=1.2)
    return ax

def update_selected(view,m,s,selected,errors):
    pa=view["pattern"]
    if pa is None:return
    i=min(max(selected,0),len(m["patterns"])-1); x,y,e=m["curves"][i]
    view["line"].set_data(x,y)
    if view["band"] is not None:
        view["band"].remove();view["band"]=None
    if errors and np.isfinite(e).any():
        view["band"]=pa.fill_between(x,y-e,y+e,alpha=.22,color="#2468a2",label="± reported uncertainty")
    pa.relim()
    if view["band"] is not None:
        valid=np.isfinite(y)&np.isfinite(e)
        if valid.any():
            pa.update_datalim(np.array([[x[valid][0],np.min(y[valid]-e[valid])],[x[valid][-1],np.max(y[valid]+e[valid])]]))
    pa.set_autoscaley_on(True);pa.autoscale_view(scalex=False,scaley=True)
    t=m["temps"][i]
    label=f"{t:g} {'K' if s['temp_unit']=='K' else '°C'}" if np.isfinite(t) else "Temperature unassigned"
    name=m["patterns"][i].name
    # Keep a compact label in the linked view so long filenames cannot force layout changes.
    pa.title.set_text(label if view["combined"] else f"{name}  ·  {label}")
    if view["guide"] is not None:
        row=t if s["rows"]=="Temperature" else i+1
        view["guide"].set_ydata([row,row])

def palette_signature(s):
    return json.dumps({k:s[k] for k in ("palette","stops","reverse","discrete","under","over","missing")},sort_keys=True)

def update_palette(view,m,s):
    mesh=view["mesh"]
    if mesh is None:return
    lo,hi=limits(m["z"],s,matrix_range(m,s["scale"]))
    signature=palette_signature(s)
    if view.get("palette_signature")!=signature:
        cmap=make_cmap(s);mesh.set_cmap(cmap)
        if view.get("detail_mesh") is not None:view["detail_mesh"].set_cmap(cmap)
        view["palette_signature"]=signature
    if mesh.get_clim()!=(lo,hi):mesh.set_clim(lo,hi)

PALETTE_UPDATE_KEYS={"palette","stops","reverse","discrete","low","high","under","over","missing"}
def preview_structure_key(m,s,mode):
    # All geometry, axes, norms and layout fields require a full redraw;
    # contrast, colormap and selection can update existing artists instead.
    static={k:v for k,v in s.items() if k not in PALETTE_UPDATE_KEYS and k not in {"width","height","dpi","transparent","tight","export_border_mm"}}
    return (id(m),mode,bool(s["under"]),bool(s["over"]),json.dumps(static,sort_keys=True))


def save_project(path,patterns,s):
    with zipfile.ZipFile(path,"w",zipfile.ZIP_DEFLATED) as z:
        z.writestr("project.json",json.dumps(dict(version=1,settings=s,patterns=[p.metadata() for p in patterns]),allow_nan=False))
        for i,p in enumerate(patterns): z.writestr(f"raw/{i}.xy",p.raw)
def load_project(path):
    with zipfile.ZipFile(path) as z:
        j=json.loads(z.read("project.json"))
        if j["version"]!=1: raise ValueError("Unsupported project version")
        p=[Pattern(raw=z.read(f"raw/{i}.xy"),**m) for i,m in enumerate(j["patterns"])]
        s=defaults(); s.update(j["settings"])
        return p,s

def export_content_bbox(fig,renderer):
    """Bounds in display pixels, including 3D labels omitted by tightbbox."""
    from matplotlib.transforms import Bbox
    boxes=[]
    def add(b):
        if b is not None and np.isfinite(b.extents).all() and b.width>0 and b.height>0:
            boxes.append(b)
    def text(t):
        if t.get_visible() and t.get_text():add(t.get_window_extent(renderer))
    for a in fig.axes:
        if not a.get_visible():continue
        add(a.get_tightbbox(renderer))
        for title in (a.title,a.xaxis.label,a.yaxis.label):text(title)
        if hasattr(a,"zaxis"):
            for axis,limits in ((a.xaxis,a.get_xlim()),(a.yaxis,a.get_ylim()),(a.zaxis,a.get_zlim())):
                text(axis.label)
                text(axis.get_offset_text())
                lo,hi=sorted(limits)
                for loc,tick in zip(axis.get_majorticklocs(),axis.get_major_ticks()):
                    if lo-1e-10<=loc<=hi+1e-10:
                        text(tick.label1);text(tick.label2)
    for t in fig.texts:text(t)
    return Bbox.union(boxes) if boxes else fig.bbox


def prepare_export_layout(fig,s):
    """Fit visible plot and label extents inside an exact-size publication page.

    Agg is used at moderate DPI for measuring. The final backend may have
    slightly different text metrics, so reserve an extra 1.5 pt safety space.
    Trim mode uses the explicitly measured bounding box rather than backend
    tightbbox, which can miss projected 3D labels.
    """
    from matplotlib.backends.backend_agg import FigureCanvasAgg
    from matplotlib.transforms import Bbox
    border=float(s.get("export_border_mm",1.5))
    if not np.isfinite(border) or not 0<=border<=20:
        raise ValueError("Export border must be 0–20 mm")
    if min(fig.get_size_inches())*25.4<=2*border+2:
        raise ValueError("Export border is too large for this figure size")
    canvas=FigureCanvasAgg(fig)
    v=getattr(fig,"_thermoxrd_view",{})
    a=v.get("cascade")
    waterfall=a is not None and hasattr(a,"zaxis")
    if waterfall:
        # Compact, legible 3D axes at the physical size of the exported figure.
        # Fewer ticks avoid overlapping depth labels in a shallow projection.
        if fig.get_figheight()*25.4<160:
            a.xaxis.set_major_locator(ticker.MaxNLocator(4))
            a.yaxis.set_major_locator(ticker.MaxNLocator(3))
            a.zaxis.set_major_locator(ticker.MaxNLocator(4))
        a.xaxis.labelpad=10
        a.yaxis.labelpad=1
        a.zaxis.labelpad=23
        a.xaxis.set_rotate_label(False)
        # Keep the waterfall heading below the ROI connector endpoints.
        # This avoids drawing connectors through the title on short pages.
        a.set_title(a.title.get_text(),y=.94,pad=1,
                    fontproperties=a.title.get_fontproperties(),color=a.title.get_color(),
                    rotation=a.title.get_rotation())
    pad=(border/25.4+1.5/72.)*fig.dpi
    w,h=fig.bbox.width,fig.bbox.height
    for _ in range(10):
        canvas.draw()
        r=canvas.get_renderer()
        b=export_content_bbox(fig,r)
        # Keep the upper numeric ticks and the lower title from colliding.
        gap_need=0.
        if waterfall:
            upper=v["heat"]
            upper_ticks=[t.get_window_extent(r) for t in upper.get_xticklabels() if t.get_visible() and t.get_text()]
            if upper_ticks and a.title.get_visible() and a.title.get_text():
                title=a.title.get_window_extent(r)
                relevant=[t for t in upper_ticks if t.x0<title.x1 and t.x1>title.x0]
                if relevant:gap_need=max(0.,title.y1+2*fig.dpi/72.-min(t.y0 for t in relevant))
        overflow=np.maximum([pad-b.x0,b.x1-(w-pad),pad-b.y0,b.y1-(h-pad)],0.)
        if s.get("tight"):
            # Physical dimensions may change by explicit user choice.
            if gap_need>0 and waterfall:
                sp=fig.subplotpars
                fig.subplots_adjust(hspace=sp.hspace+min(.25,gap_need/h*3+.025))
                continue
            return Bbox.from_extents((b.x0-pad)/fig.dpi,(b.y0-pad)/fig.dpi,
                                     (b.x1+pad)/fig.dpi,(b.y1+pad)/fig.dpi)
        if max(overflow)<.75 and gap_need<.75:return None
        sp=fig.subplotpars
        # Expand margins just enough; modest gain compensates for labels
        # attached to the centre of an axis rather than its outer boundary.
        l=sp.left+1.15*overflow[0]/w
        rr=sp.right-1.15*overflow[1]/w
        bot=sp.bottom+1.15*overflow[2]/h
        top=sp.top-1.15*overflow[3]/h
        hs=sp.hspace+(min(.25,gap_need/h*3+.025) if gap_need>.75 else 0)
        if rr-l<.22 or top-bot<.25 or hs>2.5:break
        fig.subplots_adjust(left=l,right=rr,bottom=bot,top=top,hspace=hs)
    raise ValueError("Figure is too small to fit all labels and the export border. Increase width/height, reduce font size or enable Trim margins (changes page dimensions).")


def export_figure(path,m,s,selected=0,errors=False,pattern_only=False,show_pattern=False,show_detail=False,show_roi_pattern=False,show_cascade=False,show_waterfall=False):
    from matplotlib import rc_context
    if not (10<=s["width"]<=1000 and 10<=s["height"]<=1000 and 72<=s["dpi"]<=2400): raise ValueError("Invalid export size or DPI")
    if s["width"]*s["height"]*(s["dpi"]/25.4)**2>100_000_000: raise ValueError("Export exceeds 100 megapixels")
    ext=Path(path).suffix.lower()
    with rc_context({"svg.fonttype":"none","pdf.fonttype":42,"ps.fonttype":42}):
        f=Figure(figsize=(s["width"]/25.4,s["height"]/25.4),dpi=144)
        draw(f,m,s,selected,errors,pattern_only,show_pattern,show_detail=show_detail,show_roi_pattern=show_roi_pattern,show_cascade=show_cascade,show_waterfall=show_waterfall)
        bbox=prepare_export_layout(f,s)
        f.savefig(path,dpi=s["dpi"],transparent=s["transparent"] and ext not in (".jpg",".jpeg",".eps"),bbox_inches=bbox)
def export_matrix(path,m):
    np.savetxt(path,np.column_stack([m["y"],m["z"]]),delimiter=",",header="row_coordinate,"+",".join(f"{x:.12g}" for x in m["x"]),comments="",fmt="%.12g")
