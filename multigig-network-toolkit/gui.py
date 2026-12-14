"""Desktop interface for MultiGig Network Toolkit."""
import tkinter as tk
from tkinter import ttk, filedialog
import threading, queue

TITLE = "MultiGig Network Toolkit"
ACCENT = "#34d399"
FIELDS = [["Host","Host","example.com"],["Port","Porta","443"],["Attempts","Tentativas","10"]]

def execute(values):
    import socket,time,statistics
    samples=[]; lines=[]
    for i in range(max(1,min(100,int(values[2])))):
        start=time.perf_counter()
        try:
            with socket.create_connection((values[0],int(values[1])),timeout=3): pass
            ms=(time.perf_counter()-start)*1000; samples.append(ms); lines.append(f'{i+1:02} | {ms:.2f} ms')
        except OSError as e: lines.append(f'{i+1:02} | {e}')
    return ('Median / Mediana: %.2f ms\n'%statistics.median(samples) if samples else 'No successful connections\n')+'\n'.join(lines)

def parse_samples(report):
    import re
    return [(int(m.group(1)),float(m.group(2))) for m in re.finditer(r'^\s*(\d+) \| (\d+(?:\.\d+)?) ms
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
    def run():
        values=[e.get() for e in inputs];button.configure(state='disabled');phase[0]='working'; update_status()
        threading.Thread(target=worker,args=(values,),daemon=True).start()
    button=ttk.Button(bar,text='Run',style='Accent.TButton',command=run);button.pack(side='left')
    frame=ttk.Frame(root,padding=24);frame.pack(fill='both',expand=True)
    chart=tk.Canvas(frame,height=155,bg='#172235',highlightthickness=0)
    chart.pack(fill='x',pady=(0,10))
    chart_data=[]
    summary=tk.StringVar(value='TCP latency / Latência TCP')
    ttk.Label(frame,textvariable=summary).pack(anchor='w')
    def draw(*_):
        chart.delete('all')
        w=max(chart.winfo_width(),100); h=max(chart.winfo_height(),100)
        if not chart_data:
            chart.create_text(w/2,h/2,text='No samples / Sem amostras',fill='#94a3b8')
            return
        top=max(max(v for _,v in chart_data),1)
        count=max(i for i,_ in chart_data)
        for k in range(4):
            y=12+(h-36)*k/3
            chart.create_line(55,y,w-12,y,fill='#334155')
            chart.create_text(49,y,text=f'{top*(1-k/3):.1f}',anchor='e',fill='#cbd5e1')
        points=[(55+(w-72)*(i-1)/max(count-1,1),12+(h-36)*(1-v/top)) for i,v in chart_data]
        for (i,_),(x,y) in zip(chart_data,points):
            chart.create_oval(x-3,y-3,x+3,y+3,fill=ACCENT,outline='')
        for j in range(1,len(points)):
            if chart_data[j][0]==chart_data[j-1][0]+1:
                chart.create_line(*points[j-1],*points[j],fill=ACCENT,width=2)
        chart.create_text(w/2,h-8,text='Attempt / Tentativa',fill='#94a3b8')
    chart.bind('<Configure>',draw)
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
            chart_data[:]=parse_samples(msg) if ok else []
            if chart_data:
                import statistics
                vals=[v for _,v in chart_data]
                total=sum(1 for line in msg.splitlines() if ' | ' in line)
                summary.set(f'Median / Mediana: {statistics.median(vals):.2f} ms   |   Min: {min(vals):.2f}   |   Max: {max(vals):.2f}   |   Success / Sucesso: {len(vals)}/{total}')
            else:summary.set('No samples / Sem amostras')
            draw()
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
,report,re.M)]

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
    def run():
        values=[e.get() for e in inputs];button.configure(state='disabled');phase[0]='working'; update_status()
        threading.Thread(target=worker,args=(values,),daemon=True).start()
    button=ttk.Button(bar,text='Run',style='Accent.TButton',command=run);button.pack(side='left')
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
