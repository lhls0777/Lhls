"""Desktop interface for HA Desktop Companion."""
import tkinter as tk
from tkinter import ttk, filedialog
import threading, queue

TITLE = "HA Desktop Companion"
ACCENT = "#38bdf8"
FIELDS = [["URL","HA_URL",""],["Token","HA_TOKEN",""]]

def execute(values):
    import urllib.request,json
    req=urllib.request.Request(values[0].rstrip('/')+'/api/states',headers={'Authorization':'Bearer '+values[1]})
    with urllib.request.urlopen(req,timeout=10) as r: data=json.load(r)
    return '\n'.join(f"{s['entity_id']}   |   {s['state']}" for s in sorted(data,key=lambda x:x['entity_id']))

def control(values,entity,action):
    import urllib.request,urllib.parse,json,re
    if not re.fullmatch(r'light\.[a-z0-9_]+',entity) or action not in ('turn_on','turn_off'):
        raise ValueError('Only explicit light on/off supported')
    url=urllib.parse.urlsplit(values[0])
    if url.scheme!='https' or not url.hostname or url.username or url.password or url.query or url.fragment:
        raise ValueError('Controls require HTTPS without embedded credentials')
    class NoRedirect(urllib.request.HTTPRedirectHandler):
        def redirect_request(self,*args,**kwargs):
            return None
    req=urllib.request.Request(values[0].rstrip('/')+'/api/services/light/'+action,data=json.dumps({'entity_id':entity}).encode(),headers={'Authorization':'Bearer '+values[1],'Content-Type':'application/json'},method='POST')
    with urllib.request.build_opener(NoRedirect()).open(req,timeout=10) as response:
        json.load(response)
    return 'Command accepted / Comando aceito; refresh to verify / atualize para verificar'

def widget_rows(report, favorites):
    states={}
    for line in report.splitlines():
        entity,sep,state=line.partition('   |   ')
        if sep:states[entity]=state
    return [(entity,states.get(entity,'unknown')) for entity in favorites]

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
    auto=tk.BooleanVar(value=False)
    interval=tk.StringVar(value='60')
    def run():
        values=[e.get() for e in inputs];button.configure(state='disabled');phase[0]='working'; update_status()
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
    def light_control():
        from tkinter import simpledialog,messagebox
        if phase[0]=='working':return
        entity=simpledialog.askstring(TITLE,'Light entity ID / ID da luz',parent=root)
        if not entity:return
        action=simpledialog.askstring(TITLE,'turn_on or turn_off',parent=root)
        if action not in ('turn_on','turn_off'):return
        values=[e.get() for e in inputs]
        if not messagebox.askyesno(TITLE,f'{action}: {entity}?',parent=root):return
        phase[0]='working';button.configure(state='disabled');update_status()
        def task():
            try:result.put((True,control(values,entity,action)))
            except Exception as e:result.put((False,str(e)))
        threading.Thread(target=task,daemon=True).start()
    ttk.Button(bar,text='Light / Luz',command=light_control).pack(side='left',padx=5)
    frame=ttk.Frame(root,padding=24);frame.pack(fill='both',expand=True)
    search=tk.StringVar()
    ttk.Label(frame,text='Filter entities / Filtrar entidades').pack(anchor='w')
    ttk.Entry(frame,textvariable=search).pack(fill='x',pady=(0,8))
    all_rows=[]
    favorites=[]
    widgets=ttk.Frame(frame);widgets.pack(fill='x',pady=(0,8))
    def render_widgets():
        for child in widgets.winfo_children():child.destroy()
        for i,(entity,state) in enumerate(widget_rows('\n'.join(all_rows),favorites)):
            tile=ttk.Frame(widgets,padding=8);tile.grid(row=i//3,column=i%3,sticky='ew')
            widgets.columnconfigure(i%3,weight=1)
            ttk.Label(tile,text=entity,wraplength=200).pack(anchor='w')
            ttk.Label(tile,text=state,foreground=ACCENT).pack(anchor='w')
    def choose_widgets():
        from tkinter import simpledialog
        value=simpledialog.askstring(TITLE,'Entity IDs, comma separated / IDs separados por vírgula (max 6)',initialvalue=', '.join(favorites),parent=root)
        if value is not None:
            favorites[:]=list(dict.fromkeys(x.strip() for x in value.split(',') if x.strip()))[:6]
            render_widgets()
    ttk.Button(frame,text='Widgets / Favoritos',command=choose_widgets).pack(anchor='w')
    top=tk.BooleanVar(value=False)
    ttk.Checkbutton(frame,text='Always on top / Sempre visível',variable=top,command=lambda:root.attributes('-topmost',top.get())).pack(anchor='w')
    def filter_rows(*_):
        query=search.get().casefold()
        output.configure(state='normal');output.delete('1.0','end')
        output.insert('end','\n'.join(row for row in all_rows if query in row.casefold()))
        output.configure(state='disabled')
    search.trace_add('write',filter_rows)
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
            ok,msg=result.get_nowait();output.configure(state='normal');output.delete('1.0','end');output.insert('end',msg);output.configure(state='disabled');all_rows[:]=msg.splitlines() if ok and '   |   ' in msg else [];render_widgets();
            if all_rows:filter_rows()
            phase[0]='done' if ok else 'error';update_status();button.configure(state='normal')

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
