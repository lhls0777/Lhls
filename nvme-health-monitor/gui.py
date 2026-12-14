"""Desktop interface for NVMe Health Monitor."""
import tkinter as tk
from tkinter import ttk, filedialog
import threading, queue

TITLE = "NVMe Health Monitor"
ACCENT = "#fb7185"
FIELDS = [["Device","Dispositivo",""]]

def execute(values):
    import subprocess,json
    if not values[0] or values[0].startswith('-'): raise ValueError('Invalid device')
    r=subprocess.run(['smartctl','-a','-j',values[0]],capture_output=True,text=True,timeout=30)
    d=json.loads(r.stdout)
    return json.dumps({'model':d.get('model_name'),'temperature':d.get('temperature'),'smart_status':d.get('smart_status'),'nvme':d.get('nvme_smart_health_information_log'),'exit_status':r.returncode},indent=2)

def health_alerts(data, threshold=70):
    import math
    alerts=[]
    temp=(data.get('temperature') or {}).get('current')
    if type(temp) in (int,float) and math.isfinite(temp) and temp>=threshold:
        alerts.append('Temperature / Temperatura: '+str(temp)+' °C')
    if (data.get('smart_status') or {}).get('passed') is False:
        alerts.append('SMART failure / Falha SMART')
    warning=(data.get('nvme') or {}).get('critical_warning')
    if type(warning) is int and warning>0:
        alerts.append(f'NVMe critical warning / Aviso crítico: 0x{warning:02x}')
    return alerts

def recent_temperatures(lines, device, limit=120):
    import json,math
    from collections import deque
    values=deque(maxlen=limit)
    for line in lines:
        try:
            row=json.loads(line)
            value=row.get('temperature_c')
            if row.get('device')==device and type(value) in (int,float) and math.isfinite(value):
                values.append(value)
        except (ValueError,AttributeError):continue
    return list(values)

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
    def worker(values):
        try:result.put((True,execute(values)))
        except Exception as e:result.put((False,str(e)))
    active_device=['']
    auto=tk.BooleanVar(value=False)
    interval=tk.StringVar(value='60')
    def run():
        values=[e.get() for e in inputs];active_device[0]=values[0];button.configure(state='disabled');phase[0]='working'; update_status()
        threading.Thread(target=worker,args=(values,),daemon=True).start()
    button=ttk.Button(bar,text='Run',style='Accent.TButton',command=run);button.pack(side='left')
    ttk.Checkbutton(bar,text='Auto',variable=auto).pack(side='left',padx=5)
    ttk.Entry(bar,textvariable=interval,width=5).pack(side='left')
    ttk.Label(bar,text='sec').pack(side='left')
    def refresh_tick():
        try:seconds=max(15,min(3600,int(interval.get())))
        except ValueError:seconds=60
        if auto.get() and phase[0]!='working' and all(e.get().strip() for e in inputs):run()
        root.after(seconds*1000,refresh_tick)
    root.after(60000,refresh_tick)
    frame=ttk.Frame(root,padding=24);frame.pack(fill='both',expand=True)
    history=ttk.Label(frame,text='History / Histórico: no readings')
    history.pack(anchor='w')
    alert=ttk.Label(frame,text='No reading / Sem leitura');alert.pack(anchor='w')
    threshold=tk.StringVar(value='70')
    ttk.Label(bar,text='Alert °C').pack(side='left',padx=4)
    ttk.Entry(bar,textvariable=threshold,width=4).pack(side='left')
    chart=tk.Canvas(frame,height=120,bg='#172235',highlightthickness=0)
    chart.pack(fill='x',pady=5)
    readings=[]
    def draw(_=None):
        chart.delete('all')
        if not readings:return
        w=max(chart.winfo_width(),100);h=max(chart.winfo_height(),100)
        lo=min(readings)-2;hi=max(readings)+2
        points=[(12+i*(w-24)/max(1,len(readings)-1),h-12-(v-lo)*(h-24)/(hi-lo)) for i,v in enumerate(readings)]
        if len(points)>1:chart.create_line(*[c for p in points for c in p],fill=ACCENT,width=2)
        else:
            x,y=points[0];chart.create_oval(x-3,y-3,x+3,y+3,fill=ACCENT)
    chart.bind('<Configure>',draw)
    def record(msg):
        import json,datetime
        from pathlib import Path
        data=json.loads(msg)
        try:limit=float(threshold.get())
        except ValueError:limit=70
        if not 0<=limit<=120:limit=70
        warnings=health_alerts(data,limit)
        alert.configure(text=' | '.join(warnings) if warnings else 'No reported alert / Sem alerta informado')
        temp=(data.get('temperature') or {}).get('current')
        import math
        if type(temp) not in (int,float) or not math.isfinite(temp):
            readings.clear();draw();history.configure(text='Temperature unavailable / Temperatura indisponível');return
        item={'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'device':active_device[0],'temperature_c':temp}
        path=Path.home()/'.lhls-nvme-history.jsonl'
        with path.open('a',encoding='utf-8') as f:f.write(json.dumps(item)+'\n')
        with path.open(encoding='utf-8') as f:
            readings[:]=recent_temperatures(f,active_device[0])
        if readings:
            history.configure(text=f'Last / Últimas {len(readings)} | Min {min(readings)} °C | Max {max(readings)} °C')
        draw()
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
            ok,msg=result.get_nowait()
            if ok:
                try:record(msg)
                except (OSError,ValueError,TypeError) as e:history.configure(text=str(e))
            output.configure(state='normal');output.delete('1.0','end');output.insert('end',msg);output.configure(state='disabled');phase[0]='done' if ok else 'error';update_status();button.configure(state='normal')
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
