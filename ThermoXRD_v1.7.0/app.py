"""ThermoXRD 1.7.0 desktop interface."""
import tkinter as tk
from tkinter import ttk, filedialog as fd, messagebox as mb, colorchooser, simpledialog
from tkinter import font as tkfont
from pathlib import Path
import copy, json, sys, traceback
import numpy as np
from matplotlib.figure import Figure
from matplotlib.widgets import RectangleSelector, SpanSelector
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg, NavigationToolbar2Tk
from core import *

BASE=Path(getattr(sys,"_MEIPASS",Path(__file__).parent))
class App(tk.Tk):
    def __init__(self):
        super().__init__(); self.title("ThermoXRD 1.7.0  |  Diffraction workspace")
        try:
            if sys.platform=="win32":self.iconbitmap(str(BASE/"assets"/"thermoxrd.ico"))
            else:self.iconphoto(True,tk.PhotoImage(file=str(BASE/"assets"/"thermoxrd.png")))
        except tk.TclError:pass
        self.geometry("1320x850"); self.minsize(1000,660)
        self.s=defaults(); self.patterns=[]; self.m=None; self.cache=None; self.job=None; self.selected=0; self.syncing=False
        self.wave_prompt_key=None; self.wave_dialog_open=False; self.temp_prompt_key=None; self.temp_dialog_open=False; self.roi_selector=None;self.render_key=None;self.render_colors=None;self.render_selection=None;self.gradient_key=None; self.vars={}; self.widgets={}; self.color_buttons={}; self.mode=tk.StringVar(value="Heatmap + pattern"); self.err=tk.BooleanVar(value=True)
        style=ttk.Style(self); style.theme_use("clam"); style.configure("TButton",padding=5); style.configure("TNotebook.Tab",padding=(10,7)); style.configure("Treeview",rowheight=25)
        style.configure("Header.TLabel",font=("Segoe UI",15,"bold")); style.configure("Hint.TLabel",foreground="#536579")
        self.configure(background="#f3f5f8")
        self.make_menu()
        header=ttk.Frame(self,padding=(14,9)); header.pack(fill="x")
        ttk.Label(header,text="ThermoXRD",style="Header.TLabel").pack(side="left")
        ttk.Label(header,text="  •  Powder diffraction visualization",style="Hint.TLabel").pack(side="left")
        for label,cb in [("Import files",self.import_files),("Import folder",self.import_folder),("Open project",self.open_project),("Save project",self.save_project),("Export figure",self.export)]:
            ttk.Button(header,text=label,command=cb).pack(side="left",padx=4)
        pane=ttk.Panedwindow(self,orient="horizontal"); pane.pack(fill="both",expand=True,padx=12,pady=(0,8))
        left=ttk.Frame(pane,width=440); right=ttk.Frame(pane); pane.add(left,weight=0); pane.add(right,weight=1)
        self.nb=ttk.Notebook(left); self.nb.pack(fill="both",expand=True)
        self.data_tab(); self.axes_tab(); self.palette_tab(); self.grid_tab(); self.text_tab(); self.annotation_tab(); self.export_tab()
        bar=ttk.Frame(right,padding=6); bar.pack(fill="x")
        ttk.Label(bar,text="View").pack(side="left")
        ttk.Combobox(bar,textvariable=self.mode,values=["Heatmap","Heatmap + pattern","Overview + ROI detail","Overview + ROI pattern","Overview + ROI cascade","Overview + ROI waterfall","Pattern"],state="readonly",width=26).pack(side="left",padx=5)
        ttk.Checkbutton(bar,text="Uncertainty band",variable=self.err,command=self.queue).pack(side="left")
        self.mode.trace_add("write",lambda *a:self.queue())
        ttk.Button(bar,text="Refresh / reset zoom",command=self.reset_view).pack(side="right")
        roi_bar=ttk.Frame(right,padding=(6,0,6,6));roi_bar.pack(fill="x")
        ttk.Label(roi_bar,text="Region of interest").pack(side="left")
        ttk.Button(roi_bar,text="Draw box",command=lambda:self.start_roi("box")).pack(side="left",padx=3)
        ttk.Button(roi_bar,text="Select X range",command=lambda:self.start_roi("x")).pack(side="left",padx=3)
        ttk.Button(roi_bar,text="Clear range",command=self.clear_roi).pack(side="left",padx=3)
        ttk.Button(roi_bar,text="Cancel selection",command=self.cancel_roi).pack(side="left",padx=3)
        ttk.Button(roi_bar,text="Reset panel size",command=self.reset_panel_size).pack(side="left",padx=3)
        self.fig=Figure(figsize=(8,6),dpi=100); self.canvas=FigureCanvasTkAgg(self.fig,master=right)
        self.canvas.get_tk_widget().pack(fill="both",expand=True)
        self.toolbar=NavigationToolbar2Tk(self.canvas,right,pack_toolbar=False); self.toolbar.update(); self.toolbar.pack(fill="x")
        self.canvas.mpl_connect("scroll_event",self.resize_panel_wheel); self.canvas.mpl_connect("button_press_event",self.pick_plot); self.canvas.mpl_connect("motion_notify_event",self.hover);self.canvas.mpl_connect("button_release_event",self.remember_camera);self.canvas.mpl_connect("key_press_event",lambda e:self.cancel_roi() if e.key=="escape" else None)
        self.status=tk.StringVar(value="Ready • Import files or load the example series.")
        ttk.Label(self,textvariable=self.status,style="Hint.TLabel",padding=(14,5)).pack(fill="x")
        self.refresh()
        self.protocol("WM_DELETE_WINDOW",self.destroy)
    def make_menu(self):
        menu=tk.Menu(self); self.config(menu=menu); f=tk.Menu(menu,tearoff=0); menu.add_cascade(label="File",menu=f)
        for label,cb in [("Import files",self.import_files),("Import folder",self.import_folder),("Load synthetic example",self.example),("Load synthetic lab example",self.lab_example),("Open project",self.open_project),("Save project",self.save_project),("Export figure",self.export),("Export matrix CSV",self.matrix_export),("Export selected XY(E)",self.pattern_export),("Save style preset",self.save_style),("Load style preset",self.load_style),("Exit",self.destroy)]: f.add_command(label=label,command=cb)
        h=tk.Menu(menu,tearoff=0); menu.add_cascade(label="Help",menu=h); h.add_command(label="About",command=lambda:mb.showinfo("ThermoXRD","ThermoXRD 1.7.0\nOffline diffraction visualization.\nOriginal files are never modified."))
    def tab(self,name,scroll=True):
        outer=ttk.Frame(self.nb); self.nb.add(outer,text=name)
        if not scroll:return outer
        c=tk.Canvas(outer,highlightthickness=0,width=410); sb=ttk.Scrollbar(outer,orient="vertical",command=c.yview); c.configure(yscrollcommand=sb.set)
        sb.pack(side="right",fill="y"); c.pack(side="left",fill="both",expand=True)
        fr=ttk.Frame(c,padding=10); wid=c.create_window((0,0),window=fr,anchor="nw")
        fr.bind("<Configure>",lambda e:c.configure(scrollregion=c.bbox("all"))); c.bind("<Configure>",lambda e:c.itemconfigure(wid,width=e.width))
        c.bind("<Enter>",lambda e:c.bind_all("<MouseWheel>",lambda e:c.yview_scroll(int(-e.delta/120),"units")))
        c.bind("<Leave>",lambda e:c.unbind_all("<MouseWheel>"))
        return fr
    def get(self,key):
        if isinstance(key,tuple):return self.s["grid"][key[0]][key[1]]
        return self.s[key]
    def put(self,key,v):
        if isinstance(key,tuple):self.s["grid"][key[0]][key[1]]=v
        else:self.s[key]=v
    def section(self,p,name):
        f=ttk.LabelFrame(p,text=name,padding=8); f.pack(fill="x",pady=6); return f
    def field(self,p,label,key,kind="str",options=None):
        row=ttk.Frame(p); row.pack(fill="x",pady=3); ttk.Label(row,text=label,width=19).pack(side="left")
        val=self.get(key)
        if kind=="bool":
            v=tk.BooleanVar(value=val); w=ttk.Checkbutton(row,variable=v)
        else:
            v=tk.StringVar(value="" if val is None else str(val))
            w=ttk.Combobox(row,textvariable=v,values=options,state="readonly",width=18) if options else ttk.Entry(row,textvariable=v,width=20)
        w.pack(side="right",expand=True,fill="x"); self.vars[key]=(v,kind); self.widgets[key]=w
        def change(*a):
            if self.syncing:return
            try:
                raw=v.get(); value=(None if raw=="" else float(raw)) if kind=="optional" else float(raw) if kind=="float" else int(raw) if kind=="int" else raw
                if isinstance(value,float) and not np.isfinite(value):return
                self.put(key,value); self.queue()
            except (ValueError,tk.TclError):pass
        v.trace_add("write",change); return w
    def color(self,p,label,key,allow_blank=False):
        row=ttk.Frame(p); row.pack(fill="x",pady=3); ttk.Label(row,text=label,width=19).pack(side="left")
        b=tk.Button(row,text=self.get(key) or "Default / transparent",background=self.get(key) or "#eeeeee",command=lambda:self.choose_color(key)); b.pack(side="left",fill="x",expand=True)
        self.color_buttons[key]=b
        if allow_blank: ttk.Button(row,text="Clear",width=5,command=lambda:self.set_color(key,"")).pack(side="left")
    def set_color(self,key,c):
        self.put(key,c); self.color_buttons[key].configure(text=c or "Default / transparent",background=c or "#eeeeee",foreground="white" if c and sum(int(c[i:i+2],16) for i in [1,3,5])<350 else "black"); self.queue()
    def choose_color(self,key):
        c=colorchooser.askcolor(self.get(key) or "#ffffff",parent=self)[1]
        if c:self.set_color(key,c)
    def buttons(self,p,items):
        f=ttk.Frame(p); f.pack(fill="x",pady=4)
        for title,cb in items:ttk.Button(f,text=title,command=cb).pack(side="left",padx=2)
    def data_tab(self):
        p=self.tab("Data",False); ttk.Label(p,text="Measurements",font=("Segoe UI",11,"bold"),padding=8).pack(anchor="w")
        self.tree=ttk.Treeview(p,columns=("name","temp","unit","wave","use"),show="headings",selectmode="extended",height=14)
        for k,title,w in [("name","File",155),("temp","Temp.",60),("unit","Unit",40),("wave","λ (Å)",74),("use","Use",45)]:self.tree.heading(k,text=title); self.tree.column(k,width=w,anchor="w")
        self.tree.pack(fill="both",expand=True,padx=6); self.tree.bind("<Double-1>",lambda e:self.edit_metadata()); self.tree.bind("<<TreeviewSelect>>",self.select_pattern); self.tree.bind("<Control-a>",self.select_all_patterns); self.tree.bind("<Control-A>",self.select_all_patterns)
        self.buttons(p,[("Edit selected",self.edit_metadata),("Remove",self.remove),("Load demo",self.example)])
        self.buttons(p,[("Move up",lambda:self.move(-1)),("Move down",lambda:self.move(1)),("Toggle use",self.toggle)])
        self.buttons(p,[("Select all",self.select_all_patterns),("Resolve wavelengths",self.resolve_wavelengths)])
        self.buttons(p,[("Resolve temperatures",self.resolve_temperatures)])
        ttk.Label(p,text="Select multiple rows to assign metadata in bulk.\nDouble-click a row to edit it. Unknown wavelength\nis intentionally left blank; assign laboratory\ntemperature and wavelength before combining.",style="Hint.TLabel",padding=8).pack(anchor="w")
    def axes_tab(self):
        p=self.tab("Axes"); f=self.section(p,"Coordinate conversion")
        for a in [("X coordinate","axis","str",list(AXES)),("Reference λ (Å)","ref","float"),("Temperature display","temp_unit","str",["K","C"]),("Y coordinate","rows","str",["Temperature","Measurement rows"]),("Normalization","normalization","str",["Raw","Maximum","Integrated area"]),("X grid points (0 auto)","resolution","int"),("Interpolate T","interpolate","bool"),("Temperature points","temp_points","int"),("Max T gap (0 off)","max_gap","float")]:self.field(f,*a)
        f=self.section(p,"Panel layout")
        self.field(f,"Bottom height (%)","bottom_panel_percent","float")
        ttk.Label(f,text="0 = automatic. 25–75% for a custom split.\nScroll over a lower plot to resize it.",style="Hint.TLabel").pack(anchor="w")
        f=self.section(p,"Visible axis range (blank = auto)")
        for key in ["xmin","xmax","ymin","ymax"]:self.field(f,key,key,"optional")
        ttk.Label(p,text="Use Q or d-spacing for different instruments.\nTemperature rows use measured bands unless\ninterpolation is explicitly enabled.",style="Hint.TLabel").pack(anchor="w")
    def palette_tab(self):
        p=self.tab("Palette"); f=self.section(p,"Intensity contrast")
        self.field(f,"Scale","scale",options=["Linear","Logarithmic","Square root"])
        self.field(f,"Minimum intensity","low","optional"); self.field(f,"Maximum intensity","high","optional")
        self.sliders=[]
        for key in ["low","high"]:
            v=tk.DoubleVar(value=0 if key=="low" else 1000)
            ttk.Label(f,text=key.capitalize()+" slider").pack(anchor="w")
            w=ttk.Scale(f,from_=0,to=1000,variable=v,command=lambda x,k=key:self.slider(k,float(x)));w.pack(fill="x");self.sliders.append(v)
        self.buttons(f,[("Full range",lambda:self.auto_limits(False)),("2–99% contrast",lambda:self.auto_limits(True))])
        f=self.section(p,"Color palette")
        self.palette_names=["Custom","inferno","viridis","magma","plasma","turbo","jet","gray","cividis","coolwarm"]
        self.field(f,"Palette","palette",options=self.palette_names)
        gallery=ttk.Frame(f);gallery.pack(fill="x",pady=4)
        for i,name in enumerate(self.palette_names[1:]):
            cell=ttk.Frame(gallery);cell.grid(row=i//3,column=i%3,sticky="ew",padx=2,pady=2);gallery.columnconfigure(i%3,weight=1)
            sw=tk.Canvas(cell,height=20,width=95,highlightthickness=1,highlightbackground="#9ba9b5",cursor="hand2")
            sw.pack(fill="x");cm=colormaps[name]
            def sample(event,canvas=sw,cmap=cm):
                canvas.delete("all")
                for j in range(48):canvas.create_rectangle(j*event.width/48,0,(j+1)*event.width/48+1,20,fill=colors.to_hex(cmap(j/47)),outline="")
            sw.bind("<Configure>",sample);sw.bind("<Button-1>",lambda e,n=name:self.select_palette(n))
            ttk.Button(cell,text=name,command=lambda n=name:self.select_palette(n)).pack(fill="x")
        ttk.Label(f,text="Custom palette: select a stop, then click a color below.").pack(anchor="w",pady=(4,0))
        self.field(f,"Reverse","reverse","bool"); self.field(f,"Discrete colors (0 off)","discrete","int")
        self.grad=tk.Canvas(f,height=28,highlightthickness=0);self.grad.pack(fill="x",pady=5);self.grad.bind("<Configure>",lambda e:self.gradient()); self.grad.bind("<Button-1>",self.gradient_pick); self.grad.bind("<B1-Motion>",self.gradient_drag)
        self.stops=ttk.Treeview(f,columns=("pos","color"),show="headings",height=4);self.stops.heading("pos",text="Position (%)");self.stops.heading("color",text="Stop color");self.stops.column("pos",width=110);self.stops.column("color",width=150); self.stops.pack(fill="x")
        self.stops.bind("<Double-1>",lambda e:self.choose_stop_color())
        self.buttons(f,[("Add stop",lambda:self.edit_stop(True)),("Set position…",self.edit_stop),("Remove",self.remove_stop)])
        self.active_stop_button=tk.Button(f,text="Select a stop and choose a color",command=self.choose_stop_color,relief="solid",bd=1,cursor="hand2")
        self.active_stop_button.pack(fill="x",pady=4)
        swatches=ttk.Frame(f);swatches.pack(fill="x",pady=3)
        palette_colors=["#000000","#303030","#808080","#c0c0c0","#ffffff","#fff9e6",
                        "#000020","#000080","#1749db","#4488ff","#00cfff","#00ffff",
                        "#004422","#008040","#00bb65","#72dd58","#ffff00","#ffcc00",
                        "#ff8800","#ff5722","#e53935","#990000","#8126b8","#ff00ff",
                        "#391a50","#8844aa","#ec88b3","#a67c52","#c9a77d","#f0e2c6"]
        for idx,col in enumerate(palette_colors):
            b=tk.Button(swatches,bg=col,activebackground=col,relief="raised",bd=1,height=1,width=3,cursor="hand2",command=lambda c=col:self.apply_stop_color(c))
            b.grid(row=idx//10,column=idx%10,sticky="ew",padx=1,pady=1)
            swatches.columnconfigure(idx%10,weight=1)
        self.buttons(f,[("More colors…",self.choose_stop_color),("HEX / RGB…",self.precise_stop_color)])
        self.posvar=tk.DoubleVar(value=50); ttk.Label(f,text="Move selected stop").pack(anchor="w");ttk.Scale(f,from_=0,to=100,variable=self.posvar,command=self.move_stop).pack(fill="x")
        self.stops.bind("<<TreeviewSelect>>",self.stop_select)
        for l,k in [("Below minimum","under"),("Above maximum","over"),("Missing data","missing")]:self.color(f,l,k,True)
        self.update_stops()
    def grid_tab(self):
        p=self.tab("Grid")
        for part in ["x major","x minor","y major","y minor"]:
            f=self.section(p,part.upper()+" grid")
            for label,k,kind,opts in [("Show","show","bool",None),("Spacing (0 auto)","spacing","float",None),("Origin","origin","float",None),("Line style","style","str",["-","--",":","-."]),("Width (pt)","width","float",None),("Opacity (0–1)","alpha","float",None)]:self.field(f,label,(part,k),kind,opts)
            self.color(f,"Line color",(part,"color"))
        f=self.section(p,"Frame");self.field(f,"Show frame","frame","bool");self.field(f,"Width","frame_width","float");self.color(f,"Color","frame_color")
    def text_tab(self):
        p=self.tab("Text");f=self.section(p,"Labels (blank = automatic)")
        for l,k in [("Figure title","title"),("X-axis title","xlabel"),("Y-axis title","ylabel"),("Colorbar title","clabel")]:self.field(f,l,k)
        f=self.section(p,"Default typography")
        for a in [("Font","font","str",sorted(set(tkfont.families(self))|{"Arial","DejaVu Sans","Liberation Sans"})),("Axis size (pt)","font_size","float"),("Tick size (pt)","tick_size","float"),("Title size (pt)","title_size","float"),("Bold","bold","bool"),("Italic","italic","bool"),("Tick direction","ticks","str",["in","out","inout","none"]),("Tick length","tick_length","float"),("Decimals (-1 auto)","decimals","int"),("Show color bar","colorbar","bool")]:self.field(f,*a)
        self.field(f,"Intensity numbers","intensity_format",options=INTENSITY_FORMATS)
        self.color(f,"Text color","color");self.color(f,"Background","background")
        self.buttons(f,[("Format individual element…",self.element_style),("Reset overrides",self.reset_elements)])
        ttk.Label(p,text=r"Math notation: $Q$, $\lambda$, $T_c$, La$_{1-x}$Sr$_x$." ,wraplength=390).pack(anchor="w")
    def annotation_tab(self):
        p=self.tab("Marks");f=self.section(p,"ROI outline and tracking lines")
        self.field(f,"Show connectors","roi_connectors","bool")
        self.color(f,"ROI border / lines","roi_color")
        self.field(f,"Line width (pt)","roi_width","float")
        self.field(f,"Connector style","roi_style",options=["-","--",":","-."])
        f=self.section(p,"Cascade / 3-axis waterfall")
        self.field(f,"Offset (% span)","cascade_offset","float")
        self.field(f,"Every Nth scan","cascade_stride","int")
        self.field(f,"Curve colors","cascade_color",options=["viridis","plasma","inferno","cividis","turbo","Single color"])
        self.field(f,"Curve width (pt)","cascade_width","float")
        self.field(f,"3D width factor","cascade_width_factor","float")
        self.field(f,"Waterfall title","waterfall_title")
        self.field(f,"3D elevation (°)","cascade_elev","float")
        self.field(f,"3D azimuth (°)","cascade_azim","float")
        self.field(f,"3D roll (°)","cascade_roll","float")
        self.field(f,"3D projection","cascade_projection",options=["Orthographic","Perspective"])
        self.field(f,"Show 3D plane grids","cascade_grid","bool")
        ttk.Label(f,text="Rotate the waterfall with the mouse or set angles for export.\nLeave the waterfall title blank to hide it.\nUncertainty bands are not drawn in cascade modes.",wraplength=365,style="Hint.TLabel").pack(anchor="w")
        f=self.section(p,"Reference lines and annotations")
        self.ann=ttk.Treeview(f,columns=("type","label"),show="headings",height=9);self.ann.heading("type",text="Type");self.ann.heading("label",text="Label");self.ann.column("type",width=100);self.ann.column("label",width=220);self.ann.pack(fill="x")
        self.buttons(f,[("Add",lambda:self.edit_annotation(True)),("Edit",self.edit_annotation),("Remove",self.remove_annotation)])
        ttk.Label(p,text="Coordinates use the currently displayed axes.\nAnnotations are not converted automatically when\nchanging axes or units.",style="Hint.TLabel").pack(anchor="w")
    def export_tab(self):
        p=self.tab("Export");f=self.section(p,"Figure output")
        for a in [("Width (mm)","width","float"),("Height (mm)","height","float"),("DPI","dpi","int"),("Border (mm)","export_border_mm","float"),("Transparent","transparent","bool"),("Trim margins","tight","bool")]:self.field(f,*a)
        self.buttons(f,[("Save image…",self.export),("Matrix CSV…",self.matrix_export)])
        self.buttons(f,[("Selected XY(E)…",self.pattern_export)])
        f=self.section(p,"Reusable styles");self.buttons(f,[("Save preset…",self.save_style),("Load preset…",self.load_style)])
        self.buttons(f,[("Single column",lambda:self.size(85,65)),("Double column",lambda:self.size(180,120))])
        ttk.Label(p,text="PNG, TIFF, JPEG, SVG, PDF, EPS.\nVector exports use a raster heatmap and vector axes.\nBorder protects plotted labels. Trim margins can\nchange final physical dimensions.",style="Hint.TLabel").pack(anchor="w")
    def dialog(self,title,fields):
        top=tk.Toplevel(self);top.title(title);top.transient(self);top.grab_set();top.resizable(True,False); vals={};out={}
        for i,(name,initial,options) in enumerate(fields):
            ttk.Label(top,text=name).grid(row=i,column=0,padx=10,pady=4,sticky="w");v=tk.StringVar(value=str(initial) if initial is not None else "");vals[name]=v
            w=ttk.Combobox(top,textvariable=v,values=options,state="readonly",width=32) if options else ttk.Entry(top,textvariable=v,width=35)
            w.grid(row=i,column=1,padx=10,pady=4,sticky="ew")
        def ok():
            out.update({k:v.get() for k,v in vals.items()});top.destroy()
        ttk.Button(top,text="Apply",command=ok).grid(row=len(fields),column=1,pady=10,sticky="e");ttk.Button(top,text="Cancel",command=top.destroy).grid(row=len(fields),column=0,pady=10)
        top.bind("<Return>",lambda e:ok());top.bind("<Escape>",lambda e:top.destroy());self.wait_window(top);return out or None
    def import_files(self):
        p=fd.askopenfilenames(filetypes=[("Diffraction","*.xy *.xye *.xyy *.dat *.txt *.csv *.gdf *.pro"),("All files","*.*")]);self.load_files(p)
    def import_folder(self):
        p=fd.askdirectory()
        if p:self.load_files(sorted(f for f in Path(p).iterdir() if f.suffix.lower() in SUPPORTED_EXTENSIONS and f.name.lower() not in ("temperature_mapping.csv","temperatures.dat")))
    def example(self):
        self.load_files(sorted((BASE/"sample_data").glob("*.xy"),key=lambda p:int(p.stem.split("K")[0])))
    def lab_example(self):
        self.load_files(sorted((BASE/"laboratory_examples").glob("*.gdf")))
    def load_files(self,paths):
        failures=[]; duplicates=[]; added=[]
        # Prefer native GDF when equivalent GDF and PRO files are selected together.
        paths=sorted(paths,key=lambda p:0 if Path(p).suffix.lower()==".gdf" else 1)
        for p in paths:
            try:
                pat=Pattern.load(p)
                if any(same_lab_profile(pat,existing) for existing in self.patterns):
                    duplicates.append(pat.name);continue
                self.patterns.append(pat);added.append(pat)
            except Exception as e:failures.append(str(e))
        self.update_tree()
        if len([p for p in self.patterns if p.include])==1 and added and added[0].temperature is None:
            self.mode.set("Pattern")
        self.queue()
        if duplicates:mb.showinfo("Equivalent laboratory profiles","Already represented by an identical GDF/PRO profile (same base filename):\n"+"\n".join(duplicates[:10])+"\nOnly one copy was included.")
        if failures:mb.showwarning("Some files could not be read","\n".join(failures[:10]))
    def update_tree(self):
        self.tree.delete(*self.tree.get_children())
        for i,p in enumerate(self.patterns): self.tree.insert("","end",iid=str(i),values=(p.name,"?" if p.temperature is None else p.temperature,p.unit,"?" if p.wavelength is None else p.wavelength,"Yes" if p.include else "No"))
        self.cache=None
    def select_all_patterns(self,event=None):
        items=self.tree.get_children()
        if items:self.tree.selection_set(*items)
        # Bind only the measurement tree; Ctrl+A continues to work normally in text entries.
        self.tree.focus_set()
        return "break"
    def ids(self):return sorted(int(i) for i in self.tree.selection())
    def edit_metadata(self):
        ids=self.ids()
        if not ids:return
        p=self.patterns[ids[0]];multi=len(ids)>1
        d=self.dialog("Edit metadata"+(" (blank = unchanged)" if multi else ""),[("Temperature",None if multi else p.temperature,None),("Unit","" if multi else p.unit,["","K","C"]),("Wavelength Å",None if multi else p.wavelength,None),("Multiplier",None if multi else p.factor,None),("Instrument","" if multi else p.source,None),("Included","" if multi else "Yes" if p.include else "No",["","Yes","No"])])
        if not d:return
        try:
            updates={}
            for name,key in [("Temperature","temperature"),("Wavelength Å","wavelength"),("Multiplier","factor")]:
                if d[name]:updates[key]=float(d[name])
                elif not multi and key!="factor":updates[key]=None
            if any(not np.isfinite(v) for v in updates.values() if v is not None):raise ValueError("Values must be finite")
            if updates.get("wavelength",1) is not None and updates.get("wavelength",1)<=0 or updates.get("factor",1)<=0:raise ValueError("Wavelength and multiplier must be positive")
            for name,key in [("Unit","unit"),("Instrument","source")]:
                if d[name] or (not multi and key=="source"):updates[key]=d[name]
            if d["Included"]:updates["include"]=d["Included"]=="Yes"
            for i in ids:
                for k,v in updates.items():setattr(self.patterns[i],k,v)
            self.update_tree();self.queue()
        except Exception as e:mb.showerror("Metadata",str(e))
    def remove(self):
        for i in reversed(self.ids()):del self.patterns[i]
        self.update_tree();self.queue()
    def toggle(self):
        for i in self.ids():self.patterns[i].include=not self.patterns[i].include
        self.update_tree();self.queue()
    def move(self,d):
        ids=self.ids()
        if len(ids)!=1:return
        i=ids[0];j=i+d
        if 0<=j<len(self.patterns):self.patterns[i],self.patterns[j]=self.patterns[j],self.patterns[i];self.update_tree();self.tree.selection_set(str(j));self.queue()
    def select_pattern(self,e=None):
        if self.m and self.ids():
            p=self.patterns[self.ids()[0]]
            for i,q in enumerate(self.m["patterns"]):
                if p is q:self.selected=i;self.queue();break
    def select_palette(self,name):
        self.vars["palette"][0].set(name)
        self.gradient()
    def update_stops(self,selection=None):
        previous=self.stops.selection()
        self.stops.delete(*self.stops.get_children())
        for i,(p,c) in enumerate(self.s["stops"]):
            self.stops.insert("","end",iid=str(i),values=(f"{p*100:.2f}",c))
        if self.s["stops"]:
            i=selection if selection is not None else int(previous[0]) if previous else 0
            self.stops.selection_set(str(min(i,len(self.s["stops"])-1)))
        self.gradient();self.update_active_stop()
    def gradient(self):
        if not hasattr(self,"grad"):return
        try:
            w=max(100,self.grad.winfo_width())
            signature=(w,self.s["palette"],self.s["reverse"],self.s["discrete"],tuple(map(tuple,self.s["stops"])),self.stops.selection() if hasattr(self,"stops") else ())
            if signature==self.gradient_key:return
            cmap=make_cmap(self.s);self.grad.delete("all")
            for i in range(96):self.grad.create_rectangle(i*w/96,0,(i+1)*w/96+1,28,outline="",fill=colors.to_hex(cmap(i/95)))
            if self.s["palette"]=="Custom":
                for i,(p,c) in enumerate(self.s["stops"]):
                    position=1-p if self.s["reverse"] else p
                    x=min(w-5,max(5,position*w));self.grad.create_polygon(x,27,x-5,17,x+5,17,fill=c,outline="#444444",width=2 if self.stops.selection()==(str(i),) else 1)
            self.gradient_key=signature
        except Exception:pass
    def gradient_pick(self,event):
        if self.s["palette"]!="Custom":return
        pos=event.x/max(1,self.grad.winfo_width())
        if self.s["reverse"]:pos=1-pos
        i=min(range(len(self.s["stops"])),key=lambda i:abs(self.s["stops"][i][0]-pos))
        self.stops.selection_set(str(i));self.gradient()
    def gradient_drag(self,event):
        value=100*event.x/max(1,self.grad.winfo_width())
        self.move_stop(100-value if self.s["reverse"] else value)
    def active_stop(self):
        ids=self.stops.selection()
        return int(ids[0]) if ids else 0
    def update_active_stop(self):
        if not hasattr(self,"active_stop_button") or not self.s["stops"]:return
        i=self.active_stop();pos,c=self.s["stops"][i]
        rgb=colors.to_rgb(c);fg="white" if sum(rgb)<1.4 else "black"
        self.active_stop_button.configure(text=f"Selected stop {pos*100:g}%  •  Change color",bg=c,fg=fg,activebackground=c,activeforeground=fg)
    def apply_stop_color(self,c):
        if not self.s["stops"]:return
        i=self.active_stop();self.s["stops"][i][1]=colors.to_hex(c)
        self.vars["palette"][0].set("Custom");self.update_stops(i);self.queue()
    def choose_stop_color(self):
        if not self.s["stops"]:return
        c=colorchooser.askcolor(self.s["stops"][self.active_stop()][1],parent=self,title="Choose stop color")[1]
        if c:self.apply_stop_color(c)
    def precise_stop_color(self):
        c=simpledialog.askstring("Color code","HEX or Matplotlib color name",initialvalue=self.s["stops"][self.active_stop()][1],parent=self)
        if c:
            try:self.apply_stop_color(colors.to_hex(c))
            except ValueError as e:mb.showerror("Color",str(e))
    def edit_stop(self,add=False):
        if not self.stops.selection() and not add:return
        i=self.active_stop()
        if not add and self.s["stops"][i][0] in (0,1):
            self.choose_stop_color();return
        if add:
            a=self.s["stops"]; j=max(range(len(a)-1),key=lambda j:a[j+1][0]-a[j][0]);old=(a[j][0]+a[j+1][0])/2
        else:old=self.s["stops"][i][0]
        pos=simpledialog.askfloat("Color stop","Position (%)",initialvalue=old*100,minvalue=0,maxvalue=100,parent=self)
        if pos is None:return
        try:
            pos/=100
            if any(abs(q[0]-pos)<1e-8 for j,q in enumerate(self.s["stops"]) if add or j!=i):raise ValueError("Duplicate position")
            if add:
                c=colors.to_hex(make_cmap(self.s)(pos));self.s["stops"].append([pos,c])
            else:self.s["stops"][i][0]=pos
            self.s["stops"].sort();i=next(j for j,q in enumerate(self.s["stops"]) if q[0]==pos)
            self.vars["palette"][0].set("Custom");self.update_stops(i);self.queue()
        except Exception as e:mb.showerror("Color stop",str(e))
    def remove_stop(self):
        ids=self.stops.selection()
        if ids:
            i=int(ids[0])
            if self.s["stops"][i][0] not in (0,1):del self.s["stops"][i];self.update_stops();self.queue()
    def stop_select(self,e=None):
        if self.stops.selection():self.posvar.set(self.s["stops"][int(self.stops.selection()[0])][0]*100);self.gradient();self.update_active_stop()
    def move_stop(self,v):
        if not self.stops.selection():return
        i=int(self.stops.selection()[0]);a=self.s["stops"]
        if i==0 or i==len(a)-1:return
        p=max(a[i-1][0]+.001,min(a[i+1][0]-.001,float(v)/100));a[i][0]=p
        self.stops.item(str(i),values=(f"{p*100:.2f}",a[i][1]));self.gradient();self.update_active_stop();self.queue()
    def edit_annotation(self,add=False):
        ids=self.ann.selection()
        if not add and not ids:return
        i=None if add else int(ids[0]);a=dict(type="Vertical",x=10.,y=50.,end=20.,label="",color="#ffffff",style="--",width=1.,alpha=.8,size=10.,rotation=0.)
        if i is not None:a.update(self.s["annotations"][i])
        d=self.dialog("Reference or text",[(k,v,["Vertical","Horizontal","X region","Y region","Text"] if k=="type" else ["-","--",":","-."] if k=="style" else None) for k,v in a.items()])
        if not d:return
        try:
            for k in a:a[k]=float(d[k]) if isinstance(a[k],float) else d[k]
            colors.to_rgba(a["color"])
            if not 0<=a["alpha"]<=1 or a["width"]<0 or a["size"]<=0:raise ValueError("Invalid annotation style")
            if add:self.s["annotations"].append(a)
            else:self.s["annotations"][i]=a
            self.update_ann();self.queue()
        except Exception as e:mb.showerror("Annotation",str(e))
    def update_ann(self):
        self.ann.delete(*self.ann.get_children())
        for i,a in enumerate(self.s["annotations"]):self.ann.insert("","end",iid=str(i),values=(a["type"],a["label"]))
    def remove_annotation(self):
        if self.ann.selection():del self.s["annotations"][int(self.ann.selection()[0])];self.update_ann();self.queue()
    def element_style(self):
        d=self.dialog("Element formatting",[("Element","X title",["X title","Y title","Figure title","Tick labels","Colorbar title"]),("Font",self.s["font"],None),("Size",self.s["font_size"],None),("Color",self.s["color"],None),("Weight","normal",["normal","bold"]),("Style","normal",["normal","italic"]),("Rotation","",None)])
        if not d:return
        try:
            v=dict(fontfamily=d["Font"],fontsize=float(d["Size"]),color=colors.to_hex(d["Color"]),fontweight=d["Weight"],fontstyle=d["Style"])
            if d["Rotation"]:v["rotation"]=float(d["Rotation"])
            self.s["element_styles"][d["Element"]]=v;self.queue()
        except Exception as e:mb.showerror("Style",str(e))
    def reset_elements(self):self.s["element_styles"]={};self.queue()
    def size(self,w,h):self.s.update(width=w,height=h);self.sync();self.queue()
    def sync(self):
        self.syncing=True
        try:
            for k,(v,t) in self.vars.items():v.set("" if self.get(k) is None else self.get(k))
            for k in self.color_buttons:self.set_color(k,self.get(k))
            self.update_stops();self.update_ann()
        finally:self.syncing=False
    def range_values(self):
        if self.m is None:return None
        try:a,b=matrix_range(self.m,self.s["scale"])
        except ValueError:return None
        return (a,b if b>a else a+max(abs(a)*.01,1e-12))
    def slider(self,key,x):
        if self.syncing:return
        r=self.range_values()
        if not r:return
        a,b=r; t=x/1000;value=np.exp(np.log(a)+t*(np.log(b)-np.log(a))) if self.s["scale"]=="Logarithmic" else a+t*(b-a)
        if key=="low" and self.s["high"] is not None:value=min(value,self.s["high"]-max(abs(self.s["high"])*1e-8,1e-12))
        if key=="high" and self.s["low"] is not None:value=max(value,self.s["low"]+max(abs(self.s["low"])*1e-8,1e-12))
        self.vars[key][0].set(f"{value:.10g}")
    def auto_limits(self,percentile):
        if self.m is None:return
        if percentile:
            v=self.m["z"];v=v[np.isfinite(v)]
            if self.s["scale"]=="Logarithmic":v=v[v>0]
            elif self.s["scale"]=="Square root":v=v[v>=0]
            if not len(v):return
            self.s["low"],self.s["high"]=map(float,np.percentile(v,[2,99]))
        else:self.s["low"]=self.s["high"]=None
        self.sync();self.queue()
    def queue(self):
        if self.syncing:return
        if self.job:self.after_cancel(self.job)
        self.job=self.after(90,self.refresh)
    def start_roi(self,kind):
        if not self.m or self.mode.get()=="Pattern" or self.render_key is None:
            mb.showinfo("Region of interest","Load a heatmap first.");return
        if self.toolbar.mode:
            mb.showinfo("Region of interest","Turn off toolbar pan or zoom first.");return
        self.cancel_roi()
        ax=self.fig._thermoxrd_view["heat"]
        props=dict(facecolor="#4d9bce",edgecolor="#ffffff",alpha=.32,linewidth=1.5)
        if kind=="box":
            def selected(e0,e1):
                if None not in (e0.xdata,e1.xdata,e0.ydata,e1.ydata):
                    self.finish_roi(e0.xdata,e1.xdata,e0.ydata,e1.ydata)
            self.roi_selector=RectangleSelector(ax,selected,useblit=True,button=[1],minspanx=3,minspany=3,spancoords="pixels",props=props)
        else:
            self.roi_selector=SpanSelector(ax,lambda x0,x1:self.finish_roi(x0,x1),"horizontal",useblit=True,button=[1],props=props)
        self.status.set("Drag on the heatmap to select the "+("X and temperature region" if kind=="box" else "X range")+". Esc cancels.")
    def cancel_roi(self):
        if self.roi_selector is not None:
            sel=self.roi_selector;self.roi_selector=None
            sel.set_active(False);sel.set_visible(False);sel.disconnect_events()
            for artist in sel.artists:
                try:artist.remove()
                except (ValueError,NotImplementedError):pass
            self.canvas.draw_idle()
    def finish_roi(self,x0,x1,y0=None,y1=None):
        try:
            updates=apply_roi_bounds(self.s,self.m,x0,x1,y0,y1)
            if y0 is not None:
                rows=self.m["temps"] if self.s["rows"]=="Temperature" else np.arange(1,len(self.m["patterns"])+1)
                self.selected=int(np.argmin(abs(rows-(updates["ymin"]+updates["ymax"])/2)))
            self.syncing=True
            for key,v in updates.items():self.vars[key][0].set(f"{v:.10g}")
            self.syncing=False
            # Selector releases its drag state before artist removal.
            self.after_idle(self.cancel_roi);self.queue()
        except Exception as e:
            self.syncing=False;self.status.set(str(e));self.after_idle(self.cancel_roi)
    def clear_roi(self):
        self.cancel_roi();self.syncing=True
        for key in ("xmin","xmax","ymin","ymax"):
            self.s[key]=None;self.vars[key][0].set("")
        self.syncing=False;self.reset_view()
    def reset_view(self):
        self.cancel_roi();self.render_key=None
        if self.job:self.after_cancel(self.job);self.job=None
        self.refresh()
    def resolve_wavelengths(self):
        self.wave_prompt_key=None
        issue=wavelength_issue(self.patterns,self.s["axis"])
        if issue is None:
            mb.showinfo("Wavelengths","No blocking wavelength mismatch for the current coordinate. Edit wavelengths in Data if needed.",parent=self)
            return
        self.refresh()

    def wavelength_dialog(self,issue):
        """Show one modal per distinct conflict, with an explicit reopen action."""
        top=tk.Toplevel(self);top.title("ThermoXRD — wavelength compatibility")
        top.transient(self);top.resizable(True,False);top.grab_set()
        body=ttk.Frame(top,padding=16);body.pack(fill="both",expand=True)
        known=issue["known"]
        shown=", ".join(f"{x:.8g} Å" for x in known[:8])
        if len(known)>8:shown+=f" (+{len(known)-8} more)"
        if issue["kind"]=="mixed":
            ttk.Label(body,text="Different X-ray wavelengths detected",font=("Segoe UI",13,"bold")).pack(anchor="w",pady=(0,8))
            ttk.Label(body,text=f"Known wavelengths: {shown}\nOriginal 2θ is not a common diffraction coordinate. Select a conversion.\nOriginal data and temperatures remain unchanged. X limits and custom X title reset;\nreview any coordinate-based annotations.",wraplength=550,justify="left").pack(anchor="w",pady=(0,12))
            ref=tk.StringVar(value=str(self.s["ref"]))
            row=ttk.Frame(body);row.pack(fill="x",pady=4)
            ttk.Label(row,text="Reference wavelength (Å)").pack(side="left")
            ttk.Entry(row,textvariable=ref,width=14).pack(side="left",padx=8)
            def choose(axis):
                try:set_wave_axis(self.s,axis,ref.get())
                except ValueError as exc:mb.showerror("Wavelength",str(exc),parent=top);return
                top.destroy()
                self.sync()
                self.queue()
            for title,axis in [("Convert to Q (Å⁻¹) — recommended","Q"),("Convert to d-spacing (Å)","d-spacing"),("Convert to reference 2θ","Reference 2θ")]:
                ttk.Button(body,text=title,command=lambda a=axis:choose(a)).pack(fill="x",pady=3)
        else:
            ttk.Label(body,text="Wavelength metadata required",font=("Segoe UI",13,"bold")).pack(anchor="w",pady=(0,8))
            ttk.Label(body,text=(f"Known wavelengths: {shown or 'none'}\nEnter calibrated wavelengths in Å. Values are not inferred from filenames.\nEach entry applies to ALL missing patterns in that group. If a group contains\ndifferent wavelengths, cancel and use Data → Edit selected instead."),wraplength=550,justify="left").pack(anchor="w",pady=(0,10))
            groups={}
            for i in issue["missing"]:
                p=self.patterns[i]
                label=p.source or ("Native laboratory" if Path(p.name).suffix.lower() in (".gdf",".pro") else "Unlabelled diffraction")
                groups.setdefault(label,[]).append(i)
            vals=[]
            if len(groups)>8:
                ttk.Label(body,text="Too many instrument groups for bulk entry. Cancel and assign individual or multiple rows in Data.",wraplength=500).pack(anchor="w")
            else:
                for label,indices in groups.items():
                    row=ttk.Frame(body);row.pack(fill="x",pady=5)
                    first=self.patterns[indices[0]].name
                    desc=f"{label} • {len(indices)} pattern(s)\n{first[:54]}"
                    ttk.Label(row,text=desc,wraplength=350).pack(side="left",fill="x",expand=True)
                    v=tk.StringVar();ttk.Entry(row,textvariable=v,width=15).pack(side="right",padx=6)
                    vals.append((indices,v))
                def apply():
                    try:assign_wavelengths(self.patterns,{i:v.get() for ids,v in vals for i in ids})
                    except (ValueError,TypeError) as exc:mb.showerror("Wavelength",str(exc),parent=top);return
                    top.destroy();self.update_tree();self.queue()
                ttk.Button(body,text="Assign wavelengths to these groups",command=apply).pack(fill="x",pady=8)
        ttk.Button(body,text="Cancel — edit metadata manually",command=top.destroy).pack(fill="x",pady=(10,0))
        top.bind("<Escape>",lambda e:top.destroy());top.protocol("WM_DELETE_WINDOW",top.destroy)
        self.wait_window(top)

    def wave_preflight(self):
        issue=wavelength_issue(self.patterns,self.s["axis"])
        if issue is None:
            self.wave_prompt_key=None
            return True
        key=(self.s["axis"],issue["kind"],tuple((id(p),p.wavelength,p.source) for p in self.patterns if p.include))
        self.cancel_roi();self.m=None;self.cache=None;self.render_key=None
        self.fig.clear();a=self.fig.add_subplot();a.axis("off")
        message="Different X-ray wavelengths" if issue["kind"]=="mixed" else "Wavelength metadata required"
        a.text(.5,.55,message,ha="center",fontsize=16,color="#40566c")
        a.text(.5,.47,"Data → Resolve wavelengths to continue",ha="center",fontsize=10,color="#63778a")
        self.canvas.draw_idle();self.status.set(message+" — choose Data → Resolve wavelengths.")
        if self.wave_prompt_key!=key and not self.wave_dialog_open:
            self.wave_prompt_key=key;self.wave_dialog_open=True
            try:self.wavelength_dialog(issue)
            finally:self.wave_dialog_open=False
        return False

    def resolve_temperatures(self):
        self.temp_prompt_key=None
        issue=temperature_issue(self.patterns)
        if issue is None:
            mb.showinfo("Temperatures","All included patterns have valid temperature metadata.",parent=self)
            return
        if self.wave_dialog_open or self.temp_dialog_open:return
        self.temperature_preflight(force=True)
        self.queue()

    def temperature_dialog(self,issue):
        """One scrollable, explicit temperature/unit entry per affected pattern."""
        indices=sorted(issue["missing"]+issue["invalid"])
        top=tk.Toplevel(self);top.title("ThermoXRD — temperature metadata")
        top.transient(self);top.resizable(True,True);top.grab_set()
        body=ttk.Frame(top,padding=16);body.pack(fill="both",expand=True)
        ttk.Label(body,text="Measurement temperature required",font=("Segoe UI",13,"bold")).pack(anchor="w",pady=(0,8))
        ttk.Label(body,text=f"{len(indices)} included pattern(s) have missing or invalid temperature metadata.\nA heatmap needs a valid temperature for each included pattern.\nEnter the actual measurement temperature and select K or °C. Nothing is assumed.",
                  wraplength=560,justify="left").pack(anchor="w",pady=(0,10))
        holder=ttk.Frame(body);holder.pack(fill="both",expand=True)
        canvas=tk.Canvas(holder,highlightthickness=0,width=510,height=min(300,42*len(indices)+38))
        sb=ttk.Scrollbar(holder,orient="vertical",command=canvas.yview)
        canvas.configure(yscrollcommand=sb.set);sb.pack(side="right",fill="y");canvas.pack(side="left",fill="both",expand=True)
        rows=ttk.Frame(canvas);window=canvas.create_window(0,0,anchor="nw",window=rows)
        rows.bind("<Configure>",lambda e:canvas.configure(scrollregion=canvas.bbox("all")))
        canvas.bind("<Configure>",lambda e:canvas.itemconfigure(window,width=e.width))
        # Bind the list container locally, not the whole application.
        def scroll(e):
            step=(-1 if e.num==4 else 1) if getattr(e,"num",0) in (4,5) else -int(e.delta/120)
            canvas.yview_scroll(step,"units");return "break"
        canvas.bind("<MouseWheel>",scroll);canvas.bind("<Button-4>",scroll);canvas.bind("<Button-5>",scroll)
        for column,label in enumerate(("Measurement","Temperature","Unit")):
            ttk.Label(rows,text=label,font=("Segoe UI",10,"bold")).grid(row=0,column=column,padx=4,pady=4,sticky="w")
        rows.columnconfigure(0,weight=1)
        vals={}
        for j,i in enumerate(indices,1):
            p=self.patterns[i]
            name=ttk.Label(rows,text=p.name,wraplength=310,justify="left")
            name.grid(row=j,column=0,padx=4,pady=5,sticky="w")
            v=tk.StringVar(value="" if p.temperature is None else str(p.temperature))
            # Unknown temperature requires an explicit unit choice.
            u=tk.StringVar(value=p.unit if p.temperature is not None and p.unit in ("K","C") else "")
            w=ttk.Entry(rows,textvariable=v,width=13);w.grid(row=j,column=1,padx=4,pady=5,sticky="ew")
            selector=ttk.Combobox(rows,textvariable=u,values=["K","°C"],state="readonly",width=5)
            if u.get()=="C":u.set("°C")
            selector.grid(row=j,column=2,padx=4,pady=5,sticky="w")
            for widget in (name,w,selector):
                widget.bind("<MouseWheel>",scroll);widget.bind("<Button-4>",scroll);widget.bind("<Button-5>",scroll)
            vals[i]=(v,u)
        def apply():
            try:assign_temperatures(self.patterns,{i:(v.get(), "C" if u.get()=="°C" else u.get()) for i,(v,u) in vals.items()})
            except ValueError as exc:mb.showerror("Temperature",str(exc),parent=top);return
            top.destroy();self.update_tree();self.queue()
        def exclude():
            if not mb.askyesno("Exclude affected patterns",f"Temporarily exclude {len(indices)} pattern(s) without usable temperature? They remain in the project and can be re-enabled later.",parent=top):return
            for i in indices:self.patterns[i].include=False
            top.destroy();self.update_tree();self.queue()
        actions=ttk.Frame(body);actions.pack(fill="x",pady=(12,0))
        ttk.Button(actions,text="Assign and plot",command=apply).pack(side="left",padx=(0,6))
        ttk.Button(actions,text="Exclude affected patterns",command=exclude).pack(side="left",padx=(0,6))
        ttk.Button(actions,text="Cancel",command=top.destroy).pack(side="right")
        top.bind("<Escape>",lambda e:top.destroy());top.protocol("WM_DELETE_WINDOW",top.destroy)
        self.wait_window(top)

    def temperature_preflight(self,force=False):
        allow=not force and self.mode.get()=="Pattern"
        issue=temperature_issue(self.patterns,allow_unassigned=allow)
        if issue is None:
            self.temp_prompt_key=None
            return True
        key=tuple((id(p),repr(p.temperature),p.unit) for p in self.patterns if p.include)
        self.cancel_roi();self.m=None;self.cache=None;self.render_key=None
        self.fig.clear();a=self.fig.add_subplot();a.axis("off")
        a.text(.5,.55,"Measurement temperature required",ha="center",fontsize=16,color="#40566c")
        a.text(.5,.47,"Data → Resolve temperatures to continue",ha="center",fontsize=10,color="#63778a")
        self.canvas.draw_idle();self.status.set("Missing or invalid temperature — choose Data → Resolve temperatures.")
        if (force or self.temp_prompt_key!=key) and not self.temp_dialog_open:
            self.temp_prompt_key=key;self.temp_dialog_open=True
            try:self.temperature_dialog(issue)
            finally:self.temp_dialog_open=False
        return False

    def refresh(self):
        self.job=None
        if self.wave_dialog_open or self.temp_dialog_open:return
        if not self.patterns or not any(p.include for p in self.patterns):
            self.cancel_roi();self.m=None;self.render_key=None;self.fig.clear();a=self.fig.add_subplot();a.axis("off");a.text(.5,.55,"Import your diffraction patterns",ha="center",fontsize=16,color="#40566c");a.text(.5,.47,"XY / XYE / XYY / DAT / GDF / PRO · or load the included example",ha="center",fontsize=10,color="#63778a");self.canvas.draw_idle();return
        if not self.wave_preflight():return
        if not self.temperature_preflight():return
        try:
            key=tuple(self.s[k] for k in ["axis","ref","temp_unit","rows","normalization","resolution","interpolate","temp_points","max_gap"])
            key=key+(self.mode.get()=="Pattern",)
            if self.m is None or self.cache!=key:self.m=build_matrix(self.patterns,self.s,allow_unassigned=self.mode.get()=="Pattern");self.cache=key
            render_key=preview_structure_key(self.m,self.s,self.mode.get())
            palette_key=json.dumps({k:self.s[k] for k in PALETTE_UPDATE_KEYS},sort_keys=True)
            selected_key=(self.selected,self.err.get())
            if self.render_key!=render_key:
                self.cancel_roi()
                draw(self.fig,self.m,self.s,self.selected,self.err.get(),self.mode.get()=="Pattern",self.mode.get()=="Heatmap + pattern",preview=True,show_detail=self.mode.get()=="Overview + ROI detail",show_roi_pattern=self.mode.get()=="Overview + ROI pattern",show_cascade=self.mode.get()=="Overview + ROI cascade",show_waterfall=self.mode.get()=="Overview + ROI waterfall")
                self.render_key=render_key;self.toolbar.update()
            else:
                view=self.fig._thermoxrd_view
                if palette_key!=self.render_colors:update_palette(view,self.m,self.s)
                if selected_key!=self.render_selection:update_selected(view,self.m,self.s,self.selected,self.err.get())
            self.render_colors=palette_key;self.render_selection=selected_key
            self.canvas.draw_idle();self.gradient()
            r=self.range_values()
            if r:
                a,b=r;lo,hi=limits(self.m["z"],self.s,matrix_range(self.m,self.s["scale"]))
                self.syncing=True
                for v,x in zip(self.sliders,[lo,hi]):
                    t=(np.log(x)-np.log(a))/(np.log(b)-np.log(a)) if self.s["scale"]=="Logarithmic" else (x-a)/(b-a)
                    v.set(max(0,min(1000,t*1000)))
                self.syncing=False
            font_actual=font_families(self.s["font"])[0]
            font_note=f"  •  {self.s['font']} unavailable → {font_actual}" if font_actual.casefold()!=self.s["font"].casefold() else ""
            self.status.set(f"{len(self.m['patterns'])} patterns  •  {len(self.m['x']):,} x points  •  {'matching input grids' if self.m['aligned'] else 'resampled common grid'}  •  {'interpolated T' if self.s['interpolate'] else 'measured bands'}"+font_note)
        except Exception as e:
            self.syncing=False;self.render_key=None
            self.status.set("Settings need attention: "+str(e))
            if self.m is None:
                self.fig.clear();a=self.fig.add_subplot();a.axis("off")
                a.text(.5,.57,"Settings need attention",ha="center",fontsize=16,color="#40566c")
                a.text(.5,.46,str(e),ha="center",wrap=True,fontsize=10,color="#63778a")
                self.canvas.draw_idle()
    def reset_panel_size(self):
        self.vars["bottom_panel_percent"][0].set("0")
    def resize_panel_wheel(self,e):
        if self.m is None or self.render_key is None or self.toolbar.mode or self.roi_selector is not None:
            return
        if self.job is not None:
            # Do not mark outstanding settings as rendered.
            return
        view=getattr(self.fig,"_thermoxrd_view",{})
        lower=view.get("lower_panel")
        if lower is None or e.inaxes is not lower or view.get("panel_grid") is None:
            return
        try:
            share=resize_lower_panel(self.fig,self.s,e.step)
            if share is None:return
            self.syncing=True
            try:self.vars["bottom_panel_percent"][0].set(f"{self.s['bottom_panel_percent']:g}")
            finally:self.syncing=False
            self.render_key=preview_structure_key(self.m,self.s,self.mode.get())
            self.canvas.draw_idle()
            self.status.set(f"Bottom panel: {share:.1f}% • Wheel up/down to resize • Reset panel size for automatic")
        except Exception as exc:self.status.set(str(exc))
    def remember_camera(self,e):
        if self.mode.get()!="Overview + ROI waterfall" or not self.m:return
        a=getattr(self.fig,"_thermoxrd_view",{}).get("cascade")
        if a is None or e.inaxes is not a:return
        self.syncing=True
        try:
            for k,v in (("cascade_elev",a.elev),("cascade_azim",a.azim),("cascade_roll",a.roll)):
                self.s[k]=float(v);self.vars[k][0].set(f"{v:.6g}")
            self.render_key=preview_structure_key(self.m,self.s,self.mode.get())
        finally:self.syncing=False
    def pick_plot(self,e):
        if (self.roi_selector is not None or not self.m or self.render_key is None
                or self.cache is None or self.mode.get()=="Pattern" or self.toolbar.mode
                or e.button!=1 or e.ydata is None or not np.isfinite(e.ydata)):
            return
        view=getattr(self.fig,"_thermoxrd_view",{})
        if e.inaxes is None or e.inaxes not in (view.get("heat"),view.get("detail")):return
        # The visual row order is the matrix order, not the import/table order.
        # Interpolated rows select the closest original measured scan.
        rows=self.m["temps"] if self.s["rows"]=="Temperature" else np.arange(1,len(self.m["patterns"])+1)
        if not len(rows) or not np.isfinite(rows).all():return
        index=int(np.argmin(abs(rows-e.ydata)))
        pattern=self.m["patterns"][index]
        for table_index,p in enumerate(self.patterns):
            if p is pattern and p.include:
                iid=str(table_index)
                self.selected=index
                self.tree.selection_set(iid)
                self.tree.focus(iid)
                self.tree.see(iid)
                self.queue()
                break
    def hover(self,e):
        if self.roi_selector is not None or not self.m or not self.fig.axes or e.inaxes not in (self.fig.axes[0],getattr(self.fig,"_thermoxrd_view",{}).get("detail")) or e.xdata is None or e.ydata is None or self.mode.get()=="Pattern":return
        m=self.m;i=np.argmin(abs(m["y"]-e.ydata));j=np.argmin(abs(m["x"]-e.xdata));self.status.set(f"x = {m['x'][j]:.6g}   |   row = {m['y'][i]:.6g}   |   intensity = {m['z'][i,j]:.6g}")
    def fresh(self):return build_matrix(self.patterns,self.s,allow_unassigned=self.mode.get()=="Pattern")
    def save_project(self):
        p=fd.asksaveasfilename(defaultextension=".txrd",filetypes=[("ThermoXRD project","*.txrd")])
        if p:self.run(lambda:save_project(p,self.patterns,dict(self.s,view=self.mode.get(),uncertainty=self.err.get(),selected=self.selected)),"Project saved")
    def open_project(self):
        p=fd.askopenfilename(filetypes=[("ThermoXRD project","*.txrd"),("All","*.*")])
        if p:
            try:self.patterns,self.s=load_project(p);self.selected=self.s.pop("selected",0);self.mode.set(self.s.pop("view","Heatmap + pattern"));self.err.set(self.s.pop("uncertainty",True));self.update_tree();self.sync();self.refresh()
            except Exception as e:mb.showerror("Open project",str(e))
    def export(self):
        p=fd.asksaveasfilename(defaultextension=".png",filetypes=[("PNG","*.png"),("TIFF","*.tiff"),("SVG","*.svg"),("PDF","*.pdf"),("EPS","*.eps"),("JPEG","*.jpg")])
        if p:self.run(lambda:export_figure(p,self.fresh(),self.s,self.selected,self.err.get(),self.mode.get()=="Pattern",self.mode.get()=="Heatmap + pattern",show_detail=self.mode.get()=="Overview + ROI detail",show_roi_pattern=self.mode.get()=="Overview + ROI pattern",show_cascade=self.mode.get()=="Overview + ROI cascade",show_waterfall=self.mode.get()=="Overview + ROI waterfall"),"Figure exported")
    def matrix_export(self):
        p=fd.asksaveasfilename(defaultextension=".csv",filetypes=[("CSV","*.csv")])
        if p:self.run(lambda:export_matrix(p,self.fresh()),"Matrix exported")
    def pattern_export(self):
        p=fd.asksaveasfilename(defaultextension=".xye",filetypes=[("XYE","*.xye"),("DAT","*.dat"),("CSV","*.csv")])
        if p:
            def save():
                m=self.fresh();i=min(self.selected,len(m["curves"])-1)
                np.savetxt(p,np.column_stack(m["curves"][i]),fmt="%.12g",delimiter="," if p.lower().endswith(".csv") else " ",header=AXES[self.s["axis"]]+" intensity uncertainty")
            self.run(save,"Pattern exported")
    def save_style(self):
        p=fd.asksaveasfilename(defaultextension=".json",filetypes=[("Style preset","*.json")])
        if p:self.run(lambda:Path(p).write_text(json.dumps({k:v for k,v in self.s.items() if k not in ["annotations","axis","temp_unit","rows","ref","normalization","resolution","interpolate","temp_points","max_gap","xmin","xmax","ymin","ymax"]},indent=2),encoding="utf-8"),"Style saved")
    def load_style(self):
        p=fd.askopenfilename(filetypes=[("Style preset","*.json")])
        if p:
            try:self.s.update(json.loads(Path(p).read_text(encoding="utf-8")));self.sync();self.queue()
            except Exception as e:mb.showerror("Style",str(e))
    def run(self,fn,msg):
        try:fn();self.status.set(msg)
        except Exception as e:mb.showerror("ThermoXRD",str(e))
if __name__=="__main__":
    App().mainloop()
