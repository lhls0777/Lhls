import os,json,urllib.request

def main():
    url=os.environ['HA_URL'].rstrip('/')+'/api/states'
    req=urllib.request.Request(url,headers={'Authorization':'Bearer '+os.environ['HA_TOKEN']})
    with urllib.request.urlopen(req,timeout=10) as r: states=json.load(r)
    import tkinter as tk
    from tkinter import ttk
    w=tk.Tk();w.title('HA Desktop Companion');w.attributes('-topmost',True)
    t=ttk.Treeview(w,columns=('state',),show='tree headings');t.heading('#0',text='Entity');t.heading('state',text='State');t.pack(fill='both',expand=True)
    for s in sorted(states,key=lambda s:s['entity_id']):t.insert('', 'end',text=s['entity_id'],values=(s['state'],))
    w.mainloop()

if __name__ == "__main__":
    main()
