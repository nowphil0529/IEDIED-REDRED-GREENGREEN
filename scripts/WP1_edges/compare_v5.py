"""V5 (sharp, downstream Ø4 pipe) vs WP1 D01-D09 and Golijanek 2023 experiment.
Run from anywhere: python scripts/WP1_edges/compare_v5.py
Exp C at V5 Re = linear fit of the 4 nearest experimental points."""
import json,csv,numpy as np
import logging; logging.getLogger("matplotlib.font_manager").setLevel(logging.ERROR)
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
import os
R=os.path.join(os.path.dirname(os.path.abspath(__file__)),"..","..")
OUT=os.path.join(R,"results","V5_summary")
# D06 has no top-level result.json (oscillated; 3-attempt mean in results/D06_sharp_T25/README.md)
D06={"Cd":0.8261,"F_N":112.64}
def load_d(i,T):
    if T=="25": return D06
    return json.load(open(os.path.join(R,"results",f"D0{i}_sharp_T{T}","result.json")))
exp=list(csv.DictReader(open(os.path.join(R,"results/V0_golijanek_v2/00_paper/review_table.csv"),encoding="utf-8-sig")))
eR=np.array([float(r["Re_paper"]) for r in exp]); eC=np.array([float(r["C_paper"]) for r in exp]); eS=[r["series"] for r in exp]
v0=list(csv.DictReader(open(os.path.join(R,"results/V0_golijanek_v2/06_results/results.csv"),encoding="utf-8-sig")))
rows=[]
for i,T in enumerate(["00","05","10","15","20","25","30","35","40"],1):
    v=json.load(open(os.path.join(R,"results",f"V5_sharp_pipe_T{T}","result.json"))); d=load_d(i,T)
    Re=v["Re_D"]; idx=np.argsort(abs(eR-Re))[:4]; p=np.polyfit(eR[idx],eC[idx],1); Ce=np.polyval(p,Re)
    rows.append((int(T),Re,v["Cd"],(v["Cd"]/d["Cd"]-1)*100,v["C"],Ce,(v["C"]/Ce-1)*100,v["F_N"],d["F_N"]))
for r in rows: print("%2d Re%6.0f Cd %.4f vsD %+.3f%% C %.4f exp %.4f %+.2f%%"%r[:7])
print("F0/F40 V5 %.3f D %.3f"%(rows[0][7]/rows[-1][7],rows[0][8]/rows[-1][8]))
e=[r[6] for r in rows]; print("err range %.2f..%.2f mean %.2f"%(min(e),max(e),np.mean(e)))
plt.rcParams["font.family"]=["AppleGothic","Malgun Gothic","NanumGothic","DejaVu Sans"]; plt.rcParams["axes.unicode_minus"]=False
fig,ax=plt.subplots(figsize=(7.5,4.6))
for s,m in zip(["S1","S2","S3","S4"],["o","s","^","D"]):
    k=[i for i,x in enumerate(eS) if x==s]
    T={"S1":48.9,"S2":44.4,"S3":35.1,"S4":25.1}[s]
    ax.scatter(eR[k],eC[k],marker=m,facecolors="none",edgecolors="#555",s=36,label=f"골리야넥 실험 {s} ({T} °C)")
ax.scatter([float(r["Re"]) for r in v0],[float(r["C_cfd"]) for r in v0],marker="x",color="#1f77b4",s=40,label="V0 CFD (골리야넥 Ø25 재현, 12점)")
ax.plot([r[1] for r in rows],[r[4] for r in rows],"-o",color="#d62728",ms=5,label="V5 CFD (쇼바 Ø2, 하류 Ø4 관, 9점)")
ax.set_xlabel("Re_D"); ax.set_ylabel("C = Cd·√(1-β⁴)"); ax.grid(alpha=.3)
ax.set_title("샤프 오리피스 β0.5, L/d 1: 실험 vs CFD")
ax.legend(fontsize=8,loc="lower right"); fig.tight_layout(); fig.savefig(os.path.join(OUT,"V5_vs_golijanek.png"),dpi=160)
with open(os.path.join(OUT,"V5_compare.csv"),"w",newline="") as f:
    w=csv.writer(f); w.writerow(["T_C","Re_D","Cd_V5","Cd_vs_D_pct","C_V5","C_exp_interp","C_vs_exp_pct","F_V5_N","F_D_N"])
    for r in rows: w.writerow([r[0],round(r[1],1),round(r[2],5),round(r[3],3),round(r[4],4),round(r[5],4),round(r[6],2),round(r[7],2),round(r[8],2)])
