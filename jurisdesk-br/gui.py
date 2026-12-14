"""Desktop interface for JurisDesk BR."""
import tkinter as tk
from tkinter import ttk, filedialog
import threading, queue

TITLE = "JurisDesk BR"
ACCENT = "#fbbf24"
FIELDS = [["Date (ISO)","Data (ISO)",""],["Hearing title","Título da audiência",""]]

def execute(values):
    import sqlite3,datetime
    from pathlib import Path
    with sqlite3.connect(Path.home()/'.jurisdesk.sqlite') as db:
        db.execute('create table if not exists hearings (date text, title text)')
        if values[0] or values[1]:
            if not all(values): raise ValueError('Date and title required')
            db.execute('insert into hearings values (?,?)',(datetime.datetime.fromisoformat(values[0]).isoformat(),values[1]))
        return '\n'.join(f'{d} | {t}' for d,t in db.execute('select * from hearings order by date')) or 'No hearings / Sem audiências'

def calendar_ics(rows):
    import datetime,uuid
    def escape(value):
        return value.replace('\\','\\\\').replace('\r\n','\\n').replace('\r','\\n').replace('\n','\\n').replace(';','\\;').replace(',','\\,')
    def fold(line):
        parts=[];part=''
        for char in line:
            if len((part+char).encode('utf-8'))>75:
                parts.append(part);part=' '
            part+=char
        return '\r\n'.join(parts+[part])
    stamp=datetime.datetime.now(datetime.timezone.utc).strftime('%Y%m%dT%H%M%SZ')
    lines=['BEGIN:VCALENDAR','VERSION:2.0','PRODID:-//LHLS//JurisDesk BR//EN','CALSCALE:GREGORIAN']
    for ident,date,title in rows:
        start=datetime.datetime.fromisoformat(date)
        if start.tzinfo is not None:
            start=start.astimezone(datetime.timezone.utc)
            dt=start.strftime('%Y%m%dT%H%M%SZ')
        else:
            dt=start.strftime('%Y%m%dT%H%M%S')
        uid=uuid.uuid5(uuid.NAMESPACE_URL,f'jurisdesk:{ident}:{date}:{title}')
        lines.extend(['BEGIN:VEVENT',f'UID:{uid}@jurisdesk.local',f'DTSTAMP:{stamp}',f'DTSTART:{dt}','SUMMARY:'+escape(title),'CLASS:PRIVATE','BEGIN:VALARM','TRIGGER:-PT30M','ACTION:DISPLAY','DESCRIPTION:Hearing reminder','END:VALARM','END:VEVENT'])
    lines.append('END:VCALENDAR')
    return '\r\n'.join(map(fold,lines))+'\r\n'

def upcoming_reminders(rows,now,minutes=30):
    import datetime
    found=[]
    for ident,date,title in rows:
        try:
            start=datetime.datetime.fromisoformat(date)
            if start.tzinfo is None:start=start.astimezone()
            remaining=(start-now).total_seconds()
            if 0<=remaining<=minutes*60:found.append((ident,date,title,remaining))
        except (ValueError,TypeError,OverflowError):continue
    return sorted(found,key=lambda row:row[3])

def main():
    root=tk.Tk();root.title(TITLE);root.geometry('940x820');root.minsize(700,480)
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
    import calendar,datetime
    today=datetime.date.today()
    month=[today.year,today.month]
    calendar_bar=ttk.Frame(frame);calendar_bar.pack(fill='x')
    month_label=ttk.Label(calendar_bar);month_label.pack(side='left',expand=True)
    grid=ttk.Frame(frame);grid.pack(fill='x')
    def draw_calendar():
        for child in grid.winfo_children():child.destroy()
        y,m=month
        month_label.configure(text=f'{y:04}-{m:02}')
        for i,day in enumerate(['Mon/Seg','Tue/Ter','Wed/Qua','Thu/Qui','Fri/Sex','Sat/Sáb','Sun/Dom']):
            grid.columnconfigure(i,weight=1);ttk.Label(grid,text=day).grid(row=0,column=i)
        def choose(day):
            inputs[0].delete(0,'end');inputs[0].insert(0,f'{y:04}-{m:02}-{day:02}T09:00')
        for row,week in enumerate(calendar.monthcalendar(y,m),1):
            for col,day in enumerate(week):
                if day:ttk.Button(grid,text=str(day),command=lambda d=day:choose(d)).grid(row=row,column=col,sticky='ew')
    def shift(delta):
        index=month[0]*12+month[1]-1+delta
        month[:]=[index//12,index%12+1];draw_calendar()
    ttk.Button(calendar_bar,text='‹',command=lambda:shift(-1)).pack(side='left')
    ttk.Button(calendar_bar,text='›',command=lambda:shift(1)).pack(side='right')
    draw_calendar()
    output=tk.Text(frame,bg='#172235',fg='#e2e8f0',font=('Consolas',11),relief='flat',padx=14,pady=14,wrap='word',state='disabled')
    scroll=ttk.Scrollbar(frame,command=output.yview);output.configure(yscrollcommand=scroll.set);scroll.pack(side='right',fill='y');output.pack(fill='both',expand=True)
    def manage():
        import sqlite3,datetime
        from pathlib import Path
        from tkinter import messagebox
        if phase[0]=='working':return
        win=tk.Toplevel(root);win.title('Manage hearings / Gerenciar audiências');win.geometry('720x420')
        tree=ttk.Treeview(win,columns=('date','title'),show='headings',selectmode='browse')
        tree.heading('date',text='Date / Data');tree.heading('title',text='Title / Título');tree.pack(fill='both',expand=True)
        path=Path.home()/'.jurisdesk.sqlite'
        def reload():
            tree.delete(*tree.get_children())
            with sqlite3.connect(path) as db:
                db.execute('create table if not exists hearings (date text, title text)')
                for ident,date,title in db.execute('select rowid,date,title from hearings order by date'):
                    tree.insert('', 'end',iid=str(ident),values=(date,title))
        date=ttk.Entry(win);date.pack(fill='x');title=ttk.Entry(win);title.pack(fill='x')
        def select(_):
            if tree.selection():
                d,t=tree.item(tree.selection()[0],'values')
                date.delete(0,'end');date.insert(0,d);title.delete(0,'end');title.insert(0,t)
        tree.bind('<<TreeviewSelect>>',select)
        def change(delete=False):
            if not tree.selection():return
            ident=int(tree.selection()[0])
            try:
                if delete and not messagebox.askyesno(TITLE,'Delete selected hearing? / Excluir audiência?',parent=win):return
                with sqlite3.connect(path) as db:
                    if delete:db.execute('delete from hearings where rowid=?',(ident,))
                    else:
                        if not title.get().strip():raise ValueError('Title required / Título obrigatório')
                        db.execute('update hearings set date=?,title=? where rowid=?',(datetime.datetime.fromisoformat(date.get()).isoformat(),title.get(),ident))
                reload()
            except (ValueError,sqlite3.Error) as e:messagebox.showerror(TITLE,str(e),parent=win)
        ttk.Button(win,text='Save / Salvar',command=change).pack(side='left')
        ttk.Button(win,text='Delete / Excluir',command=lambda:change(True)).pack(side='left')
        reload()
    ttk.Button(bar,text='Manage / Gerenciar',command=manage).pack(side='left',padx=6)
    def export_calendar():
        import sqlite3
        from pathlib import Path
        from tkinter import messagebox
        if phase[0]=='working':return
        if not messagebox.askyesno(TITLE,'Export hearing titles and dates? Keep this file private. / Exportar títulos e datas? Mantenha o arquivo privado.'):return
        path=filedialog.asksaveasfilename(defaultextension='.ics',filetypes=[('iCalendar','*.ics')])
        if not path:return
        try:
            with sqlite3.connect(Path.home()/'.jurisdesk.sqlite') as db:
                db.execute('create table if not exists hearings (date text, title text)')
                rows=db.execute('select rowid,date,title from hearings order by date').fetchall()
            Path(path).write_bytes(calendar_ics(rows).encode('utf-8'))
        except (OSError,ValueError,sqlite3.Error) as e:messagebox.showerror(TITLE,str(e))
    ttk.Button(bar,text='Calendar / Agenda (.ics)',command=export_calendar).pack(side='left',padx=6)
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
    reminders=tk.BooleanVar(value=True)
    ttk.Checkbutton(header,text='Local reminders / Alertas locais',variable=reminders).pack(anchor='e')
    notified=set()
    def reminder_tick():
        import sqlite3
        from pathlib import Path
        from tkinter import messagebox
        try:
            if reminders.get() and phase[0]!='working':
                with sqlite3.connect(Path.home()/'.jurisdesk.sqlite',timeout=1) as db:
                    db.execute('create table if not exists hearings (date text, title text)')
                    rows=db.execute('select rowid,date,title from hearings').fetchall()
                due=upcoming_reminders(rows,datetime.datetime.now(datetime.timezone.utc))
                for ident,date,title,remaining in due:
                    key=(ident,date,title)
                    if key not in notified:
                        notified.add(key)
                        messagebox.showinfo(TITLE,'Upcoming hearing / Audiência próxima: '+str(int(remaining//60))+' min',parent=root)
        except sqlite3.Error:
            status.set('Reminder query failed / Falha na consulta de alertas')
        finally:root.after(30000,reminder_tick)
    root.after(30000,reminder_tick)
    root.after(100,poll)
    import os
    if os.environ.get('LHLS_UI_SMOKE') == '1':
        root.after(1800, root.destroy)
    root.mainloop()

if __name__=='__main__':
    main()
