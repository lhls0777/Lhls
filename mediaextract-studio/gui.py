"""Desktop interface for MediaExtract Studio."""
import tkinter as tk
from tkinter import ttk, filedialog
import threading, queue

TITLE = "MediaExtract Studio"
ACCENT = "#f472b6"
FIELDS = [["Video folder","Pasta de vídeos",""],["Format","Formato","mp3"]]

def execute(values, progress=None, cancel=None):
    import subprocess, tempfile, os
    from pathlib import Path
    folder=Path(values[0])
    if not values[0] or not folder.is_dir(): raise ValueError('Select a valid folder')
    fmt=(values[1] if len(values)>1 else 'mp3').lower()
    codecs={'mp3':['-c:a','libmp3lame','-q:a','0'],'flac':['-c:a','flac'],'wav':['-c:a','pcm_s16le'],'m4a':['-c:a','aac','-b:a','256k']}
    if fmt not in codecs:raise ValueError('Unsupported format')
    out=folder/('Audio_'+fmt.upper());out.mkdir(exist_ok=True);lines=[]
    files=[f for f in sorted(folder.iterdir()) if f.is_file() and f.suffix.lower() in {'.mp4','.mkv','.mov','.avi','.webm'}]
    for index,f in enumerate(files,1):
        if cancel and cancel.is_set():return '\n'.join(lines+['Cancelled / Cancelado'])
        if progress:progress(index-1,len(files),f.name)
        dest=out/(f.name+'.'+fmt)
        if dest.exists():lines.append('Skipped: '+f.name);continue
        fd,tmp=tempfile.mkstemp(suffix='.'+fmt,dir=out);os.close(fd)
        try:
            with subprocess.Popen(['ffmpeg','-nostdin','-y','-i',str(f),'-vn',*codecs[fmt],tmp],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL) as proc:
                while proc.poll() is None:
                    if cancel and cancel.wait(.2):
                        proc.terminate()
                        try:proc.wait(timeout=5)
                        except subprocess.TimeoutExpired:proc.kill();proc.wait()
                        return '\n'.join(lines+['Cancelled / Cancelado'])
                    if not cancel:
                        proc.wait()
                if proc.returncode==0:
                    try:os.link(tmp,dest);lines.append('OK: '+f.name)
                    except FileExistsError:lines.append('Skipped: '+f.name)
                else:lines.append('Failed: '+f.name)
        finally:Path(tmp).unlink(missing_ok=True)
    if progress:progress(len(files),len(files),'Done / Concluído')
    return '\n'.join(lines) or 'No supported videos / Nenhum vídeo compatível'

def main():
    root=tk.Tk();root.title(TITLE);root.geometry('940x650');root.minsize(700,480)
    root.configure(bg='#101827')
    style=ttk.Style(root);style.theme_use('clam')
    style.configure('TFrame',background='#101827')
    style.configure('TLabel',background='#101827',foreground='#e2e8f0',font=('Segoe UI',11))
    style.configure('TButton',background='#263449',foreground='#f8fafc',padding=9)
    style.configure('Accent.TButton',background=ACCENT,foreground='#101827',font=('Segoe UI',11,'bold'))
    style.configure('TEntry',fieldbackground='#1e293b',foreground='#f8fafc',insertcolor='white',padding=7)
    header=ttk.Frame(root,padding=24);header.pack(fill='x')
    tk.Label(header,text='LHLS  /  OPEN SOURCE',fg=ACCENT,bg='#101827',font=('Segoe UI',10,'bold')).pack(anchor='w')
    tk.Label(header,text=TITLE,fg='white',bg='#101827',font=('Segoe UI',25,'bold')).pack(anchor='w')
    lang=tk.StringVar(value='EN')
    ttk.Combobox(header,textvariable=lang,values=['EN','PT'],state='readonly',width=5).pack(anchor='e')
    panel=ttk.Frame(root,padding=(24,0,24,12));panel.pack(fill='x');panel.columnconfigure(1,weight=1)
    labels=[];inputs=[]
    for i,(en,pt,default) in enumerate(FIELDS):
        label=ttk.Label(panel,text=en);label.grid(row=i,column=0,sticky='w',padx=(0,12),pady=5)
        entry=ttk.Combobox(panel,values=['mp3','flac','wav','m4a'],state='readonly') if en=='Format' else ttk.Entry(panel)
        if en=='Format':entry.set(default)
        else:entry.insert(0,default)
        entry.grid(row=i,column=1,sticky='ew',pady=5)
        labels.append(label);inputs.append(entry)
        if en=='Video folder':
            def browse(e=entry):
                path=filedialog.askdirectory()
                if path:e.delete(0,'end');e.insert(0,path)
            ttk.Button(panel,text='…',command=browse).grid(row=i,column=2,padx=6)
    bar=ttk.Frame(root,padding=(24,0));bar.pack(fill='x')
    phase=['ready']; status=tk.StringVar(value='Ready');ttk.Label(bar,textvariable=status).pack(side='right')
    result=queue.Queue()
    progress_queue=queue.Queue()
    progress_bar=ttk.Progressbar(bar,length=150,mode='determinate');progress_bar.pack(side='left',padx=8)
    cancel=threading.Event()
    def worker(values):
        try:result.put((True,execute(values,lambda i,n,f:progress_queue.put((i,n,f)),cancel)))
        except Exception as e:result.put((False,str(e)))
    def run():
        cancel.clear();progress_bar.configure(value=0);values=[e.get() for e in inputs];button.configure(state='disabled');phase[0]='working'; update_status()
        threading.Thread(target=worker,args=(values,),daemon=True).start()
    button=ttk.Button(bar,text='Run',style='Accent.TButton',command=run);button.pack(side='left')
    ttk.Button(bar,text='Cancel / Cancelar',command=cancel.set).pack(side='left',padx=5)
    def close():
        if phase[0]=='working':cancel.set();root.after(200,close)
        else:root.destroy()
    root.protocol('WM_DELETE_WINDOW',close)
    frame=ttk.Frame(root,padding=24);frame.pack(fill='both',expand=True)
    output=tk.Text(frame,bg='#172235',fg='#e2e8f0',font=('Consolas',11),relief='flat',padx=14,pady=14,wrap='word',state='disabled')
    scroll=ttk.Scrollbar(frame,command=output.yview);output.configure(yscrollcommand=scroll.set);scroll.pack(side='right',fill='y');output.pack(fill='both',expand=True)
    def export():
        from pathlib import Path
        path=filedialog.asksaveasfilename(defaultextension='.txt',filetypes=[('Text','*.txt')])
        if path:
            try: Path(path).write_text(output.get('1.0','end-1c'),encoding='utf-8')
            except OSError as e:
                from tkinter import messagebox
                messagebox.showerror(TITLE,str(e))
    export_button=ttk.Button(bar,text='Export',command=export);export_button.pack(side='left',padx=8)
    def poll():
        try:
            while True:
                i,n,f=progress_queue.get_nowait();progress_bar.configure(maximum=max(n,1),value=i);status.set(f'{i}/{n} {f}')
        except queue.Empty:pass
        try:
            ok,msg=result.get_nowait();output.configure(state='normal');output.delete('1.0','end');output.insert('end',msg);output.configure(state='disabled');phase[0]='done' if ok else 'error';update_status();button.configure(state='normal')
        except queue.Empty:pass
        root.after(100,poll)
    def update_status():
        words={'ready':('Ready','Pronto'),'working':('Working…','Processando…'),'done':('Done','Concluído'),'error':('Error','Erro')}
        status.set(words[phase[0]][int(lang.get()=='PT')])
    def translate(*_):
        update_status()
        pt=lang.get()=='PT'
        for label,field in zip(labels,FIELDS):label.configure(text=field[int(pt)])
        button.configure(text='Executar' if pt else 'Run')
        export_button.configure(text='Exportar' if pt else 'Export')
    lang.trace_add('write',translate)
    root.after(100,poll)
    import os
    if os.environ.get('LHLS_UI_SMOKE') == '1':
        root.after(1800, root.destroy)
    root.mainloop()

if __name__=='__main__':
    main()
