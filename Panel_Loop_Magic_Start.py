import os, time, threading, subprocess, tkinter as tk
from pathlib import Path
from datetime import datetime
from tkinter import messagebox

APP="PANEL LOOP MAGIC START"
AUTHOR="Ahmad Nazari"
GAMELOOP_PATHS=[
r"C:\Program Files\TxGameAssistant\AppMarket\AppMarket.exe",
r"C:\Program Files\TxGameAssistant\ui\AppMarket.exe",
r"C:\Program Files\TxGameAssistant\AndroidEmulatorEx.exe",
r"C:\Program Files\GameLoop\Launcher.exe",
r"D:\Program Files\TxGameAssistant\AppMarket\AppMarket.exe",
r"D:\TxGameAssistant\AppMarket\AppMarket.exe"]
PROCESSES=["AndroidEmulatorEx","AndroidEmulator","aow_exe","AppMarket","ProjectTitan","AndroidRender","QMEmulatorService"]
SAFE_JUNK=["XboxGameBar","GameBar","Widgets","OneDrive","YourPhone","PhoneExperienceHost"]

def run_ps(cmd, timeout=20):
    try:
        flags=subprocess.CREATE_NO_WINDOW if os.name=="nt" else 0
        r=subprocess.run(["powershell","-NoProfile","-ExecutionPolicy","Bypass","-Command",cmd],
                         capture_output=True,text=True,timeout=timeout,creationflags=flags)
        return (r.stdout or r.stderr or "").strip()
    except Exception as e:
        return str(e)

def get_wmi(prop, cls):
    out=run_ps(f"(Get-CimInstance {cls} | Select-Object -First 1 -ExpandProperty {prop})")
    return out if out else "Unknown"

def logical_cores():
    try: return int(get_wmi("NumberOfLogicalProcessors","Win32_Processor"))
    except: return os.cpu_count() or 4

def make_mask():
    logical=logical_cores()
    if logical>=16: start,end=4,15
    elif logical>=12: start,end=2,9
    elif logical>=8: start,end=1,6
    else: start,end=0,max(0,logical-2)
    mask=0
    for i in range(start,min(end,logical-1)+1): mask|=1<<i
    return mask if mask else 1,start,min(end,logical-1)

def find_gameloop():
    for p in GAMELOOP_PATHS:
        if Path(p).exists(): return p
    return None

class MagicApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title(f"{APP} - {AUTHOR}")
        self.geometry("900x620")
        self.minsize(840,560)
        self.configure(bg="#07090d")
        self.running=False
        self.loop_seconds=1
        self.mask,self.core_start,self.core_end=make_mask()
        self.glow=False
        self.silent_counter=0
        self.build_ui()
        self.update_cards()
        self.log("Magic Start loaded.")
        self.log("Run as administrator, click MAGIC START, keep this tool open.")
        self.animate()

    def build_ui(self):
        header=tk.Frame(self,bg="#07090d",height=130); header.pack(fill="x")
        self.title_label=tk.Label(header,text="PANEL LOOP MAGIC START",fg="#00ffd5",bg="#07090d",font=("Consolas",30,"bold"))
        self.title_label.place(x=24,y=18)
        tk.Label(header,text="ONE CLICK FPS STABILITY FOR GAMELOOP / PUBG",fg="#00ffd5",bg="#07090d",font=("Consolas",14,"bold")).place(x=28,y=72)
        tk.Label(header,text=f"Made by {AUTHOR} © 2026",fg="#a0a0a0",bg="#07090d",font=("Consolas",10)).place(x=28,y=100)
        self.engine_label=tk.Label(header,text="ENGINE: OFF",fg="#ffdf5d",bg="#07090d",font=("Consolas",13,"bold"))
        self.engine_label.place(x=690,y=52)
        tk.Frame(self,bg="#00ffd5",height=2).pack(fill="x")
        body=tk.Frame(self,bg="#07090d"); body.pack(fill="both",expand=True,padx=18,pady=16)
        left=tk.Frame(body,bg="#07090d",width=280); left.pack(side="left",fill="y")
        self.button(left,"🧙 MAGIC START","#00ffd5",self.magic_start,True)
        self.button(left,"🛑 STOP","#ff4d6d",self.stop_engine,True)
        self.button(left,"🧼 FIX / CLEAN","#ffdf5d",self.fix_clean,True)
        tk.Label(left,text="Best use:\n1. Run as admin\n2. Click MAGIC START\n3. Keep tool open",fg="#a0a0a0",bg="#07090d",font=("Consolas",10),justify="left").pack(anchor="w",pady=(30,0))
        right=tk.Frame(body,bg="#07090d"); right.pack(side="left",fill="both",expand=True,padx=(18,0))
        cards=tk.Frame(right,bg="#07090d"); cards.pack(fill="x")
        self.card_cpu=self.card(cards,"CPU LOCK","#4aa3ff",0,0)
        self.card_gpu=self.card(cards,"GPU TARGET","#31ff9f",0,1)
        self.card_engine=self.card(cards,"MAGIC ENGINE","#ffdf5d",1,0)
        self.card_recommend=self.card(cards,"GAMELOOP SETTINGS","#00ffd5",1,1)
        cards.columnconfigure(0,weight=1); cards.columnconfigure(1,weight=1)
        log_frame=tk.Frame(right,bg="#101217",relief="solid",bd=1); log_frame.pack(fill="both",expand=True,pady=(14,0))
        tk.Label(log_frame,text="> MAGIC LOG",fg="white",bg="#101217",font=("Consolas",14,"bold")).pack(anchor="w",padx=12,pady=8)
        self.log_box=tk.Text(log_frame,bg="black",fg="#31ff47",insertbackground="#31ff47",font=("Consolas",10),relief="flat")
        self.log_box.pack(fill="both",expand=True,padx=12,pady=(0,12))
        self.protocol("WM_DELETE_WINDOW",self.on_close)

    def button(self,parent,text,color,command,big=False):
        b=tk.Button(parent,text=text,command=command,bg="#15191f",fg=color,activebackground="#232a33",activeforeground=color,relief="flat",anchor="center",padx=18,pady=18 if big else 11,font=("Consolas",15 if big else 10,"bold"))
        b.pack(fill="x",pady=8 if big else 4)

    def card(self,parent,title,color,row,col):
        frame=tk.Frame(parent,bg="#101217",relief="solid",bd=1,width=300,height=112)
        frame.grid(row=row,column=col,padx=5,pady=5,sticky="nsew"); frame.pack_propagate(False)
        tk.Label(frame,text=title,bg="#101217",fg=color,font=("Consolas",12,"bold")).pack(anchor="w",padx=14,pady=(10,0))
        label=tk.Label(frame,text="",bg="#101217",fg="white",font=("Consolas",10),justify="left"); label.pack(anchor="w",padx=14,pady=8)
        return label

    def update_cards(self):
        cpu=get_wmi("Name","Win32_Processor"); gpu=get_wmi("Name","Win32_VideoController")
        self.card_cpu.config(text=f"{cpu}\nCPU {self.core_start}-{self.core_end}\nAffinity mask: {self.mask}")
        self.card_gpu.config(text=f"{gpu}\nPreference:\nHigh Performance")
        self.card_engine.config(text=f"Status: {'ON' if self.running else 'OFF'}\nLoop: {self.loop_seconds}s\nAOW + Emulator lock")
        self.card_recommend.config(text="1920x1080 | DPI 320\nRAM 8192M | VSync OFF\nAA OFF | FPS 120")

    def animate(self):
        self.glow=not self.glow
        self.title_label.config(fg="#00ffd5" if self.glow else "#00bfa8")
        self.after(700,self.animate)

    def log(self,msg,force=False):
        if self.running and not force:
            self.silent_counter+=1
            if self.silent_counter%15!=0: return
        self.log_box.insert("end",f"[{datetime.now().strftime('%H:%M:%S')}] {msg}\n"); self.log_box.see("end")

    def power_mode(self):
        run_ps("powercfg /S SCHEME_MIN"); self.log("Power plan: High Performance.",True)

    def force_gpu(self):
        for exe in dict.fromkeys(GAMELOOP_PATHS):
            ps=f"""New-Item -Path 'HKCU:\\Software\\Microsoft\\DirectX\\UserGpuPreferences' -Force | Out-Null
New-ItemProperty -Path 'HKCU:\\Software\\Microsoft\\DirectX\\UserGpuPreferences' -Name '{exe}' -Value 'GpuPreference=2;' -PropertyType String -Force | Out-Null"""
            run_ps(ps)
        self.log("GPU preference set to High Performance.",True)

    def input_boost(self):
        ps=r"""Set-ItemProperty -Path 'HKCU:\Control Panel\Keyboard' -Name 'KeyboardDelay' -Value 0
Set-ItemProperty -Path 'HKCU:\Control Panel\Keyboard' -Name 'KeyboardSpeed' -Value 31
Set-ItemProperty -Path 'HKCU:\Control Panel\Mouse' -Name 'MouseSpeed' -Value 0
Set-ItemProperty -Path 'HKCU:\Control Panel\Mouse' -Name 'MouseThreshold1' -Value 0
Set-ItemProperty -Path 'HKCU:\Control Panel\Mouse' -Name 'MouseThreshold2' -Value 0
New-Item -Path 'HKCU:\Software\Microsoft\GameBar' -Force | Out-Null
New-ItemProperty -Path 'HKCU:\Software\Microsoft\GameBar' -Name 'AllowAutoGameMode' -Value 1 -PropertyType DWORD -Force | Out-Null"""
        run_ps(ps); self.log("Input Boost applied.",True)

    def safe_clean(self):
        names=",".join([f"'{p}'" for p in SAFE_JUNK])
        ps=f"""$names=@({names}); foreach($n in $names){{ Get-Process -Name $n -ErrorAction SilentlyContinue | ForEach-Object {{ try {{ Stop-Process -Id $_.Id -Force }} catch {{}} }} }}"""
        run_ps(ps); self.log("Safe spike clean completed.",True)

    def cache_clean(self):
        dirs=[os.path.join(os.getenv("LOCALAPPDATA",""),"D3DSCache"),os.path.join(os.getenv("LOCALAPPDATA",""),"NVIDIA","DXCache"),os.path.join(os.getenv("LOCALAPPDATA",""),"NVIDIA","GLCache"),os.getenv("TEMP","")]
        cleaned=0
        for d in dirs:
            if d and os.path.exists(d):
                for root,_,files in os.walk(d):
                    for f in files:
                        try: os.remove(os.path.join(root,f)); cleaned+=1
                        except: pass
        self.log(f"Cache clean done. Files cleaned: {cleaned}",True)

    def apply_affinity(self,silent=False):
        names=",".join([f"'{p}'" for p in PROCESSES])
        ps=f"""$names=@({names}); foreach($n in $names){{ Get-Process -Name $n -ErrorAction SilentlyContinue | ForEach-Object {{ try {{ if($_.ProcessName -ne 'adb'){{$_.PriorityClass='High'}} }} catch {{}}; try {{ if($_.ProcessName -ne 'QMEmulatorService'){{$_.ProcessorAffinity={self.mask}}} }} catch {{}} }} }}"""
        run_ps(ps)
        if not silent: self.log(f"Affinity + priority applied. Mask={self.mask}",True)

    def engine_loop(self):
        tick=0
        while self.running:
            self.apply_affinity(True); tick+=1
            if tick%45==0: self.safe_clean()
            if tick%30==0: run_ps("powercfg /S SCHEME_MIN")
            self.after(0,self.update_cards)
            time.sleep(self.loop_seconds)

    def start_engine_only(self):
        if self.running: return
        self.running=True; self.engine_label.config(text="ENGINE: ON",fg="#31ff47")
        self.power_mode(); self.force_gpu(); self.input_boost(); self.safe_clean(); self.apply_affinity()
        threading.Thread(target=self.engine_loop,daemon=True).start()
        self.update_cards()

    def start_gameloop(self):
        path=find_gameloop()
        if not path:
            self.log("GameLoop not found in default paths.",True); messagebox.showwarning("GameLoop not found","GameLoop was not found in default paths."); return
        try:
            subprocess.Popen([path]); self.log(f"GameLoop started: {path}",True)
            self.after(5000,self.apply_affinity); self.after(10000,self.apply_affinity); self.after(20000,self.apply_affinity); self.after(30000,self.apply_affinity)
        except Exception as e: self.log(f"Failed to start GameLoop: {e}",True)

    def magic_start(self):
        self.log("MAGIC START running...",True)
        self.start_engine_only(); self.start_gameloop()
        self.log("MAGIC START complete. Keep this tool open while playing.",True)

    def stop_engine(self):
        self.running=False; self.engine_label.config(text="ENGINE: OFF",fg="#ffdf5d"); self.update_cards(); self.log("Engine stopped.",True)

    def fix_clean(self):
        self.log("FIX / CLEAN started...",True); self.safe_clean(); self.cache_clean(); self.apply_affinity(); self.log("FIX / CLEAN complete.",True)

    def on_close(self):
        self.running=False; self.destroy()

if __name__=="__main__":
    MagicApp().mainloop()
