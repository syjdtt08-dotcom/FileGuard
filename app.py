import csv
import tempfile
import time
import tkinter as tk
from tkinter import ttk, filedialog, messagebox
from pathlib import Path
from core import Monitor

class App:
    def __init__(self, root):
        self.root=root
        self.monitor=None
        self.demo=None
        root.title('FileGuard | Integrity Monitor')
        root.geometry('1000x650')
        root.configure(bg='#142033')
        ttk.Style().theme_use('clam')
        tk.Label(root,text='FileGuard  /  파일 무결성 모니터',font=('Arial',22,'bold'),bg='#142033',fg='white').pack(pady=18)
        bar=ttk.Frame(root); bar.pack(fill='x',padx=20)
        for text,cmd in [('폴더 선택',self.choose),('안전한 데모',self.simulate),('CSV 보고서',self.export),('감시 중지',self.stop)]:
            ttk.Button(bar,text=text,command=cmd).pack(side='left',padx=4)
        self.status=tk.StringVar(value='감시할 폴더를 선택하세요.')
        tk.Label(root,textvariable=self.status,bg='#142033',fg='white',wraplength=940).pack(pady=12)
        self.score=tk.StringVar(value='위험 점수: 0 / 100')
        tk.Label(root,textvariable=self.score,bg='#142033',fg='#fbbf24',font=('Arial',18,'bold')).pack()
        self.progress=ttk.Progressbar(root,maximum=100); self.progress.pack(fill='x',padx=24,pady=10)
        tabs=ttk.Notebook(root); tabs.pack(fill='both',expand=True,padx=20,pady=10)
        self.log=self.table(tabs,'변경 기록',('시간','파일','종류','이전 SHA-256','현재 SHA-256'))
        self.diff=self.table(tabs,'기준 상태 비교',('파일','종류','이전 SHA-256','현재 SHA-256'))
        root.after(1500,self.tick)
    def table(self,tabs,title,cols):
        frame=ttk.Frame(tabs); tabs.add(frame,text=title)
        tree=ttk.Treeview(frame,columns=cols,show='headings'); tree.pack(side='left',fill='both',expand=True)
        scroll=ttk.Scrollbar(frame,command=tree.yview); scroll.pack(side='right',fill='y'); tree.configure(yscrollcommand=scroll.set)
        for c in cols: tree.heading(c,text=c); tree.column(c,width=150)
        return tree
    def start(self,path):
        try: self.monitor=Monitor(path)
        except (OSError,RuntimeError) as e: messagebox.showerror('오류',str(e)); return
        for tree in (self.log,self.diff): tree.delete(*tree.get_children())
        self.status.set(str(path)); self.score.set('위험 점수: 0 / 100'); self.progress['value']=0
    def choose(self):
        p=filedialog.askdirectory()
        if p: self.start(p)
    def stop(self):
        self.monitor=None; self.status.set('감시 중지')
    def simulate(self):
        self.demo=tempfile.TemporaryDirectory(prefix='fileguard_demo_')
        p=Path(self.demo.name)
        for i in range(12): (p/f'sample_{i}.txt').write_text('Original demo data')
        self.start(p)
        for i in range(8): (p/f'sample_{i}.txt').write_text('Modified demo data')
        (p/'sample_8.txt').unlink(); (p/'new.txt').write_text('New demo file')
    def tick(self):
        if self.monitor:
            try:
                score,diff=self.monitor.scan()
                self.score.set(f'위험 점수: {score} / 100 | '+('대량 변경 경고' if score>=70 else '관찰 중'))
                self.progress['value']=score
                for tree in (self.log,self.diff): tree.delete(*tree.get_children())
                for ts,*event in reversed(self.monitor.events[-500:]): self.log.insert('', 'end',values=(time.strftime('%H:%M:%S',time.localtime(ts)),*event))
                for event in diff: self.diff.insert('','end',values=event)
            except (OSError,RuntimeError) as e: self.status.set(str(e))
        self.root.after(1500,self.tick)
    def export(self):
        if not self.monitor: return messagebox.showinfo('안내','먼저 감시를 시작하세요.')
        p=filedialog.asksaveasfilename(defaultextension='.csv',filetypes=[('CSV','*.csv')])
        if p:
            try:
                with open(p,'w',newline='',encoding='utf-8-sig') as f:
                    w=csv.writer(f); w.writerow(['timestamp','file','type','old_sha256','new_sha256']); w.writerows(self.monitor.events)
            except OSError as e: messagebox.showerror('오류',str(e))
if __name__=='__main__':
    root=tk.Tk(); App(root); root.mainloop()
