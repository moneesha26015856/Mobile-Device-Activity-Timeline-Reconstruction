import tkinter as tk
from tkinter import ttk, filedialog, messagebox
import csv, hashlib
from pathlib import Path
from collections import Counter
from datetime import datetime
import matplotlib.pyplot as plt

root=tk.Tk()
root.title('Mobile Device Activity Timeline Reconstruction')
root.geometry('1150x650')
rows=[]
source=None
category=tk.StringVar(value='ALL')
search=tk.StringVar()
status=tk.StringVar(value='Open an evidence CSV file')
summary=tk.StringVar(value='No evidence loaded')
ttk.Label(root,text='MOBILE DEVICE ACTIVITY TIMELINE',font=('Arial',20,'bold')).pack(pady=15)
bar=ttk.Frame(root); bar.pack(fill='x',padx=12,pady=8)
cols=('Received_Date_Time','Event_ID','Timestamp_ms','Category','Event','Details')
frame=ttk.Frame(root); frame.pack(fill='both',expand=True,padx=12)
tree=ttk.Treeview(frame,columns=cols,show='headings')
for c,w in zip(cols,[245,65,100,105,170,290]):
    tree.heading(c,text=c); tree.column(c,width=w,stretch=True)
scroll=ttk.Scrollbar(frame,orient='vertical',command=tree.yview); tree.configure(yscrollcommand=scroll.set)
scroll.pack(side='right',fill='y'); tree.pack(fill='both',expand=True)

def refresh(*args):
    tree.delete(*tree.get_children())
    for r in rows:
        if category.get() not in ('ALL',r['Category']): continue
        if search.get().lower() not in ' '.join(r.values()).lower(): continue
        tree.insert('', 'end',values=[r[c] for c in cols])

def load():
    global rows,source
    p=filedialog.askopenfilename(filetypes=[('CSV evidence','*.csv')])
    if not p:return
    try:
        with open(p,encoding='utf-8-sig',newline='') as f:
            reader=csv.DictReader(f)
            if not set(cols).issubset(reader.fieldnames or []): raise ValueError('Missing evidence columns')
            new=list(reader)
        new.sort(key=lambda r:datetime.fromisoformat(r['Received_Date_Time']))
        rows=new; source=Path(p)
        counts=Counter(r['Category'] for r in rows)
        summary.set(f'Total: {len(rows)} | Sensor: {counts["SENSOR"]} | Connection: {counts["CONNECTION"]} | Interaction: {counts["INTERACTION"]}')
        status.set('Loaded: '+source.name); refresh()
    except Exception as e: messagebox.showerror('Load error',str(e))

def verify():
    if source is None:return messagebox.showwarning('Evidence','Open CSV first')
    p=filedialog.askopenfilename(title='Select matching SHA256 text file',filetypes=[('Text','*.txt')])
    if not p:return
    try:
        results=[]; found=False
        for line in Path(p).read_text().splitlines():
            if not line.strip():continue
            expected,name=line.split(maxsplit=1); name=name.strip()
            if Path(name).name!=name:raise ValueError('Unexpected file name in manifest')
            if name==source.name:found=True
            target=source.parent/name
            actual=hashlib.sha256(target.read_bytes()).hexdigest() if target.is_file() else None
            results.append(f'{name}: '+('MATCH' if actual==expected.lower() else 'MISSING' if actual is None else 'MISMATCH'))
        if not found:results.append('Selected CSV not listed in manifest')
        messagebox.showinfo('Integrity verification','\n'.join(results))
    except Exception as e:messagebox.showerror('Verification error',str(e))

def graph():
    try:
        data=[(datetime.fromisoformat(r['Received_Date_Time']),float(r['Details'].split()[0])) for r in rows if r['Event']=='TEMPERATURE_READING']
        if not data:return messagebox.showwarning('Graph','No temperature data')
        plt.figure(); plt.plot([(t-data[0][0]).total_seconds() for t,v in data],[v for t,v in data],marker='o'); plt.xlabel('Seconds since first sensor reception'); plt.ylabel('ESP32 chip temperature (C)'); plt.title('Temperature evidence'); plt.grid(); plt.tight_layout(); plt.show(block=False)
    except Exception as e:messagebox.showerror('Graph error',str(e))

ttk.Button(bar,text='Open Evidence',command=load).pack(side='left',padx=4)
ttk.Button(bar,text='Verify SHA-256',command=verify).pack(side='left',padx=4)
ttk.Button(bar,text='Temperature Graph',command=graph).pack(side='left',padx=4)
combo=ttk.Combobox(bar,textvariable=category,values=['ALL','SYSTEM','SENSOR','CONNECTION','INTERACTION'],state='readonly',width=15); combo.pack(side='left',padx=5); combo.bind('<<ComboboxSelected>>',refresh)
ttk.Label(bar,text='Search:').pack(side='left'); ttk.Entry(bar,textvariable=search).pack(side='left',padx=4); search.trace_add('write',refresh)
ttk.Label(root,textvariable=summary,font=('Arial',12,'bold')).pack(pady=10)
ttk.Label(root,textvariable=status).pack(pady=5)
root.mainloop()
