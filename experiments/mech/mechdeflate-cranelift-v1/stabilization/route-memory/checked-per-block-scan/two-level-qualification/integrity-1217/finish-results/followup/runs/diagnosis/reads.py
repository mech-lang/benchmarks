from pathlib import Path
import os,sys
from io import BytesIO
import csv,subprocess,re
sys.path.insert(0,str(Path(os.environ["NB"])/"integrity-1217/matched"))
from datasets import development
from streams import packet,verify_reply
from record_io import need
program=Path("trials/after-trace-link/paired").resolve()
with Path("followup/diagnosis/first-access.csv").open("x") as f:
    w=csv.writer(f,lineterminator="\n")
    w.writerow(["id","study","case","bytes","first","limit"])
    n=0
    for i,(m,s,p) in enumerate(development(Path(os.environ["BRIEF"]),Path(os.environ['WORK'])/'level6')):
        if m["level"]!=6:continue
        proc=subprocess.run([program,"emit","0"*64],input=packet(m,s,p,i),capture_output=True,check=True)
        frame=BytesIO(proc.stdout)
        verify_reply(frame,m,s,p,'mech')
        need(not frame.read(),"trailing bytes")
        marker=re.fullmatch(r'first (\d+) (\d+)\n',proc.stderr.decode()) if proc.stderr else None
        need(marker or not proc.stderr,'unexpected stderr')
        w.writerow([i,m['study'],m['case'],len(s),*(marker.groups() if marker else ['',''])])
        n+=1
    need(n==261,'incomplete coverage')
print(n,'checked')
