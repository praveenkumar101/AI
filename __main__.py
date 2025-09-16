#!/usr/bin/env python3
"""AI Observability Assistant Demo App"""

import tkinter as tk
from tkinter import scrolledtext, messagebox
import re, os, datetime, math

INTRO = """AI-Powered Observability Knowledge Base Assistant

Problem: Engineers face alert fatigue, siloed knowledge, and long MTTR.
Solution: Assistant using LLM + RAG over logs, runbooks, incidents.
Demo workflow: Engineer reports -> Assistant suggests -> Export report.
"""

RUNBOOKS = [
    {'title':'Auth Service Timeout Runbook','link':'https://company.runbooks/auth-timeout',
     'keywords':['timeout','504','auth'],'steps':'1) Rollback auth change\n2) Increase timeout\n3) Clear cache'},
    {'title':'DB Deadlock Mitigation','link':'https://company.runbooks/db-deadlock',
     'keywords':['deadlock','database'],'steps':'1) Identify conflicts\n2) Restart workers\n3) Apply DB fix'},
    {'title':'General Incident Playbook','link':'https://company.runbooks/general-incident',
     'keywords':['error','fail','exception'],'steps':'1) Gather logs\n2) Remediate\n3) Escalate if needed'}
]

def tokenize(text): return re.findall(r"\w+", text.lower())
def tf_vector(tokens): return {t:tokens.count(t) for t in set(tokens)}
def cosine_sim(a,b):
    dot = sum(v*b.get(k,0) for k,v in a.items())
    na = math.sqrt(sum(v*v for v in a.values()))
    nb = math.sqrt(sum(v*v for v in b.values()))
    return dot/(na*nb) if na and nb else 0.0

def retrieve_tf(text):
    v = tf_vector(tokenize(text))
    best = (RUNBOOKS[-1],0.0)
    for rb in RUNBOOKS:
        vec = tf_vector(tokenize(rb['title']+rb['steps']))
        s = cosine_sim(v, vec)
        if s>best[1]: best=(rb,s)
    return best

def severity_score(text):
    errs = len(re.findall(r'\b(error|fail|timeout|504|deadlock)\b', text.lower()))
    return 'High' if errs>=3 else 'Medium' if errs==2 else 'Low'

def suggest(text):
    rb, sim = retrieve_tf(text)
    sev = severity_score(text)
    suggestion = f"Severity: {sev}\nSimilarity: {sim:.3f}\nRunbook: {rb['title']}\nLink: {rb['link']}\nSteps:\n{rb['steps']}"
    return suggestion, rb

def export_report(incident, suggestion, runbook):
    now = datetime.datetime.now().strftime('%Y%m%d_%H%M%S')
    fname = f"observability_report_{now}.txt"
    with open(fname,'w') as f:
        f.write('=== Incident ===\n'+incident+'\n\n')
        f.write('=== Suggestion ===\n'+suggestion+'\n\n')
        f.write('=== Runbook ===\n'+runbook['title']+' - '+runbook['link']+'\n')
    return os.path.abspath(fname)

def create_gui():
    root=tk.Tk(); root.title('AI Observability Assistant'); root.geometry('800x600')
    tk.Label(root,text='AI Observability Assistant Demo',font=('Helvetica',14,'bold')).pack()
    intro=scrolledtext.ScrolledText(root,height=6); intro.insert('1.0',INTRO); intro.configure(state='disabled'); intro.pack(fill='x',pady=4)
    tk.Label(root,text='Incident / Logs:').pack(anchor='w')
    incident=scrolledtext.ScrolledText(root,height=10); incident.pack(fill='x')
    output=scrolledtext.ScrolledText(root,height=12); output.configure(state='disabled'); output.pack(fill='both',expand=True,pady=6)
    def do_suggest():
        txt=incident.get('1.0','end').strip()
        if not txt: messagebox.showinfo('Empty','Paste incident first'); return
        sug,rb=suggest(txt)
        output.configure(state='normal'); output.delete('1.0','end')
        output.insert('1.0',sug); output.configure(state='disabled')
    def do_export():
        txt=incident.get('1.0','end').strip()
        sug,rb=suggest(txt)
        path=export_report(txt,sug,rb); messagebox.showinfo('Saved','Report: '+path)
    tk.Button(root,text='Suggest Resolution',command=do_suggest).pack(side='left',padx=6,pady=4)
    tk.Button(root,text='Export Report',command=do_export).pack(side='left',padx=6,pady=4)
    root.mainloop()

if __name__=='__main__': create_gui()
