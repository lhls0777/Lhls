"""Desktop interface for webOS Control Center."""
import tkinter as tk
from tkinter import ttk, filedialog
import threading, queue

TITLE = "webOS Control Center"
ACCENT = "#a78bfa"
FIELDS = [["Host","Host",""],["Port","Porta","22"]]

def execute(values):
    import subprocess
    if not values[0] or values[0].startswith('-'): raise ValueError('Invalid host')
    return subprocess.check_output(['ssh','-p',str(int(values[1])),'-o','BatchMode=yes','-o','StrictHostKeyChecking=yes','-o','ConnectTimeout=8','root@'+values[0],'printf "=== KERNEL ===\\n"; uname -a; printf "=== STORAGE ===\\n"; df -h; printf "=== UPTIME ===\\n"; uptime; printf "=== OS ===\\n"; cat /etc/os-release 2>/dev/null || true'],stderr=subprocess.STDOUT,text=True,timeout=30)

def inventory(values):
    import subprocess,json,re
    host=values[0].strip()
    port=int(values[1])
    if not re.fullmatch(r'[A-Za-z0-9][A-Za-z0-9.:-]*',host) or not 1<=port<=65535:
        raise ValueError('Invalid host or port')
    base=['ssh','-p',str(port),'-o','BatchMode=yes','-o','StrictHostKeyChecking=yes','-o','ConnectTimeout=8','root@'+host]
    for service in ('com.webos.applicationManager','com.webos.service.applicationmanager'):
        try:
            raw=subprocess.check_output(base+[f"luna-send -n 1 -w 5000 luna://{service}/listApps '{{}}'"],stderr=subprocess.STDOUT,text=True,timeout=20)
            data=json.loads(raw)
            if data.get('returnValue') is not True or not isinstance(data.get('apps'),list):continue
            apps=[{k:str(a.get(k,'')) for k in ('id','title','version')} for a in data['apps'] if isinstance(a,dict) and a.get('id')]
            return json.dumps({'count':len(apps),'apps':sorted(apps,key=lambda a:a['id'])},ensure_ascii=False,indent=2)
        except (subprocess.CalledProcessError,subprocess.TimeoutExpired,ValueError,AttributeError):
            continue
    raise RuntimeError('Application inventory unavailable / Inventário indisponível')

def backup_inventory(values, path):
    """Save a fresh, allowlisted inventory without overwriting local files."""
    import json
    from datetime import datetime, timezone
    from pathlib import Path
    data=json.loads(inventory(values))
    snapshot={'schema':1,'kind':'webos-app-inventory','created_utc':datetime.now(timezone.utc).isoformat(),'apps':data['apps']}
    payload=json.dumps(snapshot,ensure_ascii=False,indent=2)+'\n'
    target=Path(path)
    with target.open('x',encoding='utf-8') as stream:
        stream.write(payload)
    return 'Inventory backup saved / Inventário salvo'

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
        entry=ttk.Entry(panel,show='*' if en=='Token' else '');entry.insert(0,default);entry.grid(row=i,column=1,sticky='ew',pady=5)
        labels.append(label);inputs.append(entry)
        if en=='Video folder':
            def browse(e=entry):
                path=filedialog.askdirectory()
                if path:e.delete(0,'end');e.insert(0,path)
            ttk.Button(panel,text='…',command=browse).grid(row=i,column=2,padx=6)
    bar=ttk.Frame(root,padding=(24,0));bar.pack(fill='x')
    phase=['ready']; status=tk.StringVar(value='Ready');ttk.Label(bar,textvariable=status).pack(side='right')
    result=queue.Queue()
    def worker(values,mode='diagnostics',path=None):
        try:result.put((True,(backup_inventory(values,path) if mode=='backup' else inventory(values) if mode=='inventory' else execute(values))))
        except Exception as e:result.put((False,str(e)))
    def run(mode='diagnostics',path=None):
        values=[e.get() for e in inputs];button.configure(state='disabled');inventory_button.configure(state='disabled');backup_button.configure(state='disabled');phase[0]='working'; update_status()
        threading.Thread(target=worker,args=(values,mode,path),daemon=True).start()
    button=ttk.Button(bar,text='Run',style='Accent.TButton',command=run);button.pack(side='left')
    inventory_button=ttk.Button(bar,text='Apps / Aplicativos',command=lambda:run('inventory'));inventory_button.pack(side='left',padx=6)
    def backup():
        from tkinter import messagebox
        if not messagebox.askyesno(TITLE,'Save private app inventory locally? / Salvar inventário privado localmente?'):return
        path=filedialog.asksaveasfilename(defaultextension='.json',filetypes=[('JSON','*.json')])
        if path:run('backup',path)
    backup_button=ttk.Button(bar,text='Backup JSON',command=backup);backup_button.pack(side='left',padx=6)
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
            ok,msg=result.get_nowait();output.configure(state='normal');output.delete('1.0','end');output.insert('end',msg);output.configure(state='disabled');phase[0]='done' if ok else 'error';update_status();button.configure(state='normal');inventory_button.configure(state='normal');backup_button.configure(state='normal')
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
