"""Offline batch renamer. Python standard library only."""
from dataclasses import dataclass
from decimal import Decimal, InvalidOperation
from pathlib import Path
import csv
import re
import shutil
import sys

LOG_REGEX = r"^(\d+)"
PATTERN_REGEX = r"_(\d+)p$"
EXTENSIONS = {".dat", ".xy", ".xyy", ".xye", ".txt"}

@dataclass(frozen=True)
class Match:
    source: Path
    identifier: int
    log_name: str
    temperature: str
    unit: str
    target: str

def identifier(name, regex):
    m = re.search(regex, name, re.IGNORECASE)
    if not m:
        raise ValueError(f"No identifier matched: {name}")
    try:
        g=m.group(1)
        if not re.fullmatch(r"[0-9]+", g):
            raise ValueError()
        return int(g)
    except (IndexError, ValueError):
        raise ValueError("Identifier regex must provide a numeric first capture group")

def read_log(path, regex=LOG_REGEX):
    result = {}
    for lineno,line in enumerate(Path(path).read_text(encoding="utf-8-sig").splitlines(),1):
        line=line.strip()
        if not line or line.startswith(("#","!",";")):
            continue
        parts=re.split(r"[\s,;]+",line)
        if len(parts)!=2:
            raise ValueError(f"Log line {lineno}: expected filename and temperature")
        name, raw=parts
        num=identifier(name,regex)
        try:
            t=Decimal(raw)
            if not t.is_finite(): raise InvalidOperation()
        except InvalidOperation:
            raise ValueError(f"Log line {lineno}: invalid temperature {raw}")
        if num in result:
            raise ValueError(f"Duplicate measurement ID {num} in temperature log")
        result[num]=(name,t)
    if not result: raise ValueError("Temperature log contains no entries")
    return result

def make_plan(paths, log, unit, pattern_regex=PATTERN_REGEX, precision="Preserve"):
    if unit not in ("K","C"):
        raise ValueError("Confirm the temperature unit (K or °C)")
    if precision not in ("Preserve","0","1","2","3","4","5","6"):
        raise ValueError("Invalid precision")
    matches=[]; warnings=[]; seen={}; targets=set()
    for path in sorted({Path(p).resolve() for p in paths},key=lambda p:p.name.casefold()):
        if not path.is_file():
            raise ValueError(f"Input missing: {path.name}")
        try: num=identifier(path.stem,pattern_regex)
        except ValueError as e:
            warnings.append(str(e)); continue
        if num in seen:
            raise ValueError(f"Duplicate diffraction ID {num}: {seen[num]} and {path.name}")
        seen[num]=path.name
        if num not in log:
            warnings.append(f"No temperature for {path.name} (ID {num})")
            continue
        log_name,t=log[num]
        if (unit=="K" and t<0) or (unit=="C" and t<Decimal("-273.15")):
            raise ValueError(f"Temperature below absolute zero: {t} {unit}, ID {num}")
        text=format(t,"f") if precision=="Preserve" else format(t,f".{int(precision)}f")
        target=f"{path.stem}_{text}{unit}{path.suffix}"
        if target.casefold() in targets: raise ValueError(f"Duplicate target: {target}")
        targets.add(target.casefold())
        matches.append(Match(path,num,log_name,text,unit,target))
    for num in sorted(set(log)-set(seen)):
        warnings.append(f"Log ID {num} has no selected diffraction file ({log[num][0]})")
    return tuple(sorted(matches,key=lambda m:m.identifier)),tuple(warnings)

def copy_plan(plan, output):
    """Create a fresh output directory and byte-preserving copies. No overwrites."""
    output=Path(output).resolve()
    if not plan: raise ValueError("No matching patterns to copy")
    if output.exists(): raise FileExistsError(f"Output directory already exists: {output}")
    if not output.parent.is_dir(): raise ValueError("Output parent directory does not exist")
    seen=set()
    for m in plan:
        if not m.source.is_file(): raise ValueError(f"Missing source: {m.source.name}")
        if m.target != Path(m.target).name or m.target.casefold() in seen:
            raise ValueError(f"Invalid or duplicate output name: {m.target}")
        seen.add(m.target.casefold())
    output.mkdir()
    created=[]
    try:
        for m in plan:
            dest=output/m.target
            with m.source.open("rb") as src, dest.open("xb") as dst:
                created.append(dest)
                shutil.copyfileobj(src,dst)
        manifest=output/"temperature_mapping.csv"
        with manifest.open("x",encoding="utf-8-sig",newline="") as f:
            created.append(manifest)
            w=csv.writer(f)
            w.writerow(["measurement_id","detector_filename","temperature","unit","original_filename","renamed_filename"])
            for m in plan:w.writerow([m.identifier,m.log_name,m.temperature,m.unit,m.source.name,m.target])
        return output
    except Exception:
        for p in created:
            try: p.unlink()
            except OSError: pass
        try: output.rmdir()
        except OSError: pass
        raise

def gui():
    import tkinter as tk
    from tkinter import ttk, filedialog as fd, messagebox as mb
    root=tk.Tk(); root.title("ThermoXRD Batch Renamer")
    assets=Path(getattr(sys,"_MEIPASS",Path(__file__).parent.parent))/"assets"
    try:
        if sys.platform=="win32":root.iconbitmap(str(assets/"renamer.ico"))
        else:root.iconphoto(True,tk.PhotoImage(file=str(assets/"renamer.png")))
    except tk.TclError:pass
    root.geometry("1120x700"); root.minsize(870,580)
    style=ttk.Style(root); style.theme_use("clam")
    style.configure("Heading.TLabel",font=("Segoe UI",18,"bold"),foreground="#20374c")
    style.configure("TButton",padding=6)
    style.configure("Treeview",rowheight=27)
    frame=ttk.Frame(root,padding=16);frame.pack(fill="both",expand=True)
    ttk.Label(frame,text="ThermoXRD Batch Renamer",style="Heading.TLabel").pack(anchor="w")
    ttk.Label(frame,text="Match integrated diffraction files to the detector temperature log. Originals are never changed.").pack(anchor="w",pady=(2,12))
    settings=ttk.LabelFrame(frame,text="Inputs and matching",padding=10);settings.pack(fill="x")
    folder=tk.StringVar(); logpath=tk.StringVar(); unit=tk.StringVar(value=""); precise=tk.StringVar(value="Preserve")
    p_regex=tk.StringVar(value=PATTERN_REGEX);l_regex=tk.StringVar(value=LOG_REGEX)
    file_selection=[]; plan=(); warnings=(); snapshot=None
    status=tk.StringVar(value="Choose a diffraction folder and temperature log.")
    def invalidate(*_):
        nonlocal snapshot
        snapshot=None; proceed.configure(state="disabled")
        status.set("Inputs changed — preview again before copying.")
    def choose_folder():
        d=fd.askdirectory(title="Choose diffraction folder")
        if d:
            file_selection.clear(); folder.set(d)
    def choose_files():
        files=fd.askopenfilenames(title="Choose diffraction patterns",filetypes=[("Diffraction files","*.dat *.xy *.xyy *.xye *.txt"),("All files","*.*")])
        if files:
            file_selection[:]=files;folder.set(f"{len(files)} selected files")
    def choose_log():
        p=fd.askopenfilename(title="Choose temperature log",filetypes=[("Temperature log","*.dat *.txt *.csv"),("All files","*.*")])
        if p:logpath.set(p)
    def pathrow(r,label,var,callback,extra=None):
        ttk.Label(settings,text=label).grid(row=r,column=0,padx=(0,8),pady=4,sticky="w")
        ttk.Entry(settings,textvariable=var,state="readonly").grid(row=r,column=1,sticky="ew",pady=4)
        ttk.Button(settings,text="Browse…",command=callback).grid(row=r,column=2,padx=5)
        if extra:ttk.Button(settings,text="Select files…",command=extra).grid(row=r,column=3)
    pathrow(0,"Diffraction data",folder,choose_folder,choose_files)
    pathrow(1,"Temperature log",logpath,choose_log)
    settings.columnconfigure(1,weight=1)
    ttk.Label(settings,text="Pattern ID regex (stem)").grid(row=2,column=0,sticky="w",pady=4)
    ttk.Entry(settings,textvariable=p_regex).grid(row=2,column=1,sticky="ew")
    ttk.Label(settings,text="Log ID regex").grid(row=3,column=0,sticky="w",pady=4)
    ttk.Entry(settings,textvariable=l_regex).grid(row=3,column=1,sticky="ew")
    ttk.Label(settings,text="Temperature unit (required)").grid(row=4,column=0,sticky="w",pady=4)
    u=ttk.Frame(settings);u.grid(row=4,column=1,sticky="w")
    ttk.Radiobutton(u,text="Kelvin (K)",variable=unit,value="K").pack(side="left",padx=(0,14))
    ttk.Radiobutton(u,text="Celsius (°C)",variable=unit,value="C").pack(side="left")
    ttk.Label(settings,text="Filename decimal places").grid(row=5,column=0,sticky="w",pady=4)
    ttk.Combobox(settings,textvariable=precise,values=["Preserve","0","1","2","3","4","5","6"],state="readonly",width=14).grid(row=5,column=1,sticky="w")
    ttk.Label(settings,text="Both regexes require one numeric capture group. Defaults fit leading-number log names and trailing-number pattern names.").grid(row=6,column=0,columnspan=4,sticky="w",pady=4)
    buttons=ttk.Frame(frame);buttons.pack(fill="x",pady=10)
    tableframe=ttk.Frame(frame);tableframe.pack(fill="both",expand=True)
    cols=("id","log","temp","source","target")
    table=ttk.Treeview(tableframe,columns=cols,show="headings",height=10)
    for k,title,w in [("id","ID",55),("log","Detector image",155),("temp","Temperature",110),("source","Original pattern",310),("target","Renamed copy",365)]:
        table.heading(k,text=title);table.column(k,width=w,minwidth=60,stretch=k in ("source","target"))
    vs=ttk.Scrollbar(tableframe,orient="vertical",command=table.yview);hs=ttk.Scrollbar(tableframe,orient="horizontal",command=table.xview)
    table.configure(yscrollcommand=vs.set,xscrollcommand=hs.set)
    table.grid(row=0,column=0,sticky="nsew");vs.grid(row=0,column=1,sticky="ns");hs.grid(row=1,column=0,sticky="ew")
    tableframe.columnconfigure(0,weight=1);tableframe.rowconfigure(0,weight=1)
    warntext=tk.Text(frame,height=4,wrap="word",state="disabled",background="#f2f4f6");warntext.pack(fill="x",pady=(8,4))
    ttk.Label(frame,textvariable=status).pack(anchor="w")
    def set_warnings(items):
        warntext.configure(state="normal");warntext.delete("1.0","end");warntext.insert("end","\n".join(items) if items else "No unmatched identifiers.");warntext.configure(state="disabled")
    def preview():
        nonlocal plan,warnings,snapshot
        invalidate();table.delete(*table.get_children())
        try:
            if not folder.get() or not logpath.get():raise ValueError("Choose diffraction files and a temperature log")
            if unit.get() not in ("K","C"):raise ValueError("Select the recorded temperature unit before previewing")
            p=Path(logpath.get()).resolve()
            inputs=[Path(f) for f in file_selection] if file_selection else [f for f in Path(folder.get()).iterdir() if f.is_file() and f.suffix.lower() in EXTENSIONS]
            inputs=[f for f in inputs if f.resolve()!=p]
            log=read_log(p,l_regex.get())
            plan,warnings=make_plan(inputs,log,unit.get(),p_regex.get(),precise.get())
            for m in plan:table.insert("","end",values=(m.identifier,m.log_name,f"{m.temperature} {m.unit}",m.source.name,m.target))
            set_warnings(warnings);status.set(f"{len(plan)} matched • {len(warnings)} unmatched / warning entries • Unit: {unit.get()}")
            if plan:
                snapshot=tuple((f,f.stat().st_size,f.stat().st_mtime_ns) for f in [*(m.source for m in plan),p])
                proceed.configure(state="normal")
        except Exception as e:
            plan=();warnings=();set_warnings([str(e)]);status.set("Preview blocked — correct the settings.")
    def process():
        if snapshot is None or not plan:return
        try:
            if any(not p.is_file() or p.stat().st_size!=n or p.stat().st_mtime_ns!=t for p,n,t in snapshot):
                invalidate();raise ValueError("Input files changed after preview; preview again")
            parent=fd.askdirectory(title="Choose parent folder for renamed copies")
            if not parent:return
            output=Path(parent)/"ThermoXRD_renamed"
            if output.exists():raise FileExistsError("ThermoXRD_renamed already exists there. Choose another parent folder to avoid overwriting.")
            if not mb.askyesno("Confirm before processing",f"Recorded temperature unit: {unit.get()}\nMatched diffraction files: {len(plan)}\nWarnings / unmatched entries: {len(warnings)}\n\nCreate renamed copies plus mapping CSV in:\n{output}\n\nUnmatched inputs will be skipped. Original files will remain unchanged.\n\nProceed?"):
                status.set("Cancelled — no files copied.");return
            result=copy_plan(plan,output)
            status.set(f"Done — created {len(plan)} copies and mapping CSV.")
            mb.showinfo("Completed",f"Created {len(plan)} renamed copies in:\n{result}")
        except Exception as e:mb.showerror("Copy blocked",str(e))
    ttk.Button(buttons,text="Preview matches",command=preview).pack(side="left")
    proceed=ttk.Button(buttons,text="Confirm and create copies…",command=process,state="disabled");proceed.pack(side="left",padx=8)
    for var in (folder,logpath,unit,precise,p_regex,l_regex):var.trace_add("write",invalidate)
    root.mainloop()

if __name__=="__main__":
    gui()
