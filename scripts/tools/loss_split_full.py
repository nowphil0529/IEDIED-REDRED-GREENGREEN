# Full loss budget for the 9 WP1 cases (3 edges x 0/20/40 C) from exported Fluent cell/wall CSVs.
# Reads columns by header name (handles axial-/x-velocity, viscosity-lam/molecular-viscosity, axial-/x-wall-shear).
# Put files in ./data as <ID>_cells.csv, <ID>_walls.csv. Output: full_out.json
import numpy as np, math, json, csv
Q=3.91e-5; A=math.pi*1e-6; V=Q/A; B4=0.0625
CASES=[('D01','sharp',0,0.7366),('D05','sharp',20,0.8137),('D09','sharp',40,0.8407),
       ('D10','chamfer',0,0.7626),('D14','chamfer',20,0.8442),('D18','chamfer',40,0.8915),
       ('D19','round',0,0.7588),('D23','round',20,0.8430),('D27','round',40,0.8928)]
FILES={'D09':('data/D09_cells_v2.csv','data/D09_walls_v2.csv')}
ALIAS={'u':['axial-velocity','x-velocity'],'v':['radial-velocity','y-velocity'],'mu':['viscosity-lam','molecular-viscosity'],
       'tau':['axial-wall-shear','x-wall-shear'],'vol':['cell-volume'],'sr':['strain-rate-mag'],'p':['pressure'],'p0':['total-pressure'],'rho':['density']}
def load(path):
    with open(path) as fh: hdr=[h.strip() for h in fh.readline().split(',')]
    d=np.genfromtxt(path,delimiter=',',skip_header=1)
    col={}
    for i,h in enumerate(hdr): col.setdefault(h,i)
    def g(key):
        if key in ('x','y'): return d[:,col[key+'-coordinate']]
        for n in ALIAS[key]:
            if n in col: return d[:,col[n]]
        raise KeyError(key)
    return g
def wallR(edge,x):
    if x<0: return 2.0
    if x>=0.4 or edge=='sharp': return 1.0
    if edge=='chamfer': return 1.0+(0.4-x)
    return 1.0+0.4-math.sqrt(max(0.0,0.16-(0.4-x)**2))
out={}
for cid,edge,T,cd in CASES:
    fc,fw=FILES.get(cid,(f'data/{cid}_cells.csv',f'data/{cid}_walls.csv'))
    g=load(fc); x=g('x'); r=g('y'); vol=g('vol')*2*math.pi; u=g('u'); sr=g('sr'); mu=g('mu'); p0=g('p0'); rho=g('rho')[0]
    dyn=0.5*rho*V*V; phi=mu*sr**2; X=x*1e3; Rr=r*1e3
    gw=load(fw); wx=gw('x')*1e3; wr=gw('y')*1e3; tau=gw('tau')
    m=(wx>=0)&(wx<=2.0005)&(np.abs(wr-1.0)<0.002); o=np.argsort(wx[m]); bx=wx[m][o]; bt=tau[m][o]
    neg=bx[bt<0]; reatt=None
    if len(neg):
        last=np.where(bt<0)[0].max(); reatt=float((bx[last]+bx[min(last+1,len(bx)-1)])/2)
    # sections
    xr=np.round(x*1e7)/1e7
    def sec(x0):
        cand=np.unique(xr[np.abs(xr-x0*1e-3)<1.2e-4]); xc=cand[np.argmin(np.abs(cand-x0*1e-3))]
        Rw=wallR(edge,xc*1e3)*1e-3; k=np.where((xr==xc)&(r<=Rw+1e-9))[0]; k=k[np.argsort(r[k])]; rr=r[k]
        e=np.r_[0,(rr[1:]+rr[:-1])/2,Rw]; dA=math.pi*(e[1:]**2-e[:-1]**2); uu=u[k]
        q=np.sum(uu*dA); Um=q/np.sum(dA); al=np.sum(uu**3*dA)/(np.sum(dA)*Um**3)
        cum=np.cumsum(uu*dA); rds=e[np.argmax(cum)+1] if np.any(uu<0) else Rw
        Uc=uu.max(); dsd=np.sum((1-uu/Uc)*dA)/(2*math.pi*Rw)
        return dict(x=round(xc*1e3,3),q=q/Q,alpha=al,rds=rds*1e3,Rw=Rw*1e3,dstar=dsd*1e3)
    up=sec(-1.0); ex=sec(2.0)
    secs=[sec(xx) for xx in np.arange(0.45,2.01,0.05)] + ([sec(xx) for xx in np.arange(0.02,0.45,0.02)] if edge=='sharp' else [])
    Cc=min((s['rds']/s['Rw'])**2 for s in secs)
    def band(a,b): mm=(X>=a)&(X<b); return float(np.sum(phi[mm]*vol[mm])/(Q*dyn))
    K_up=band(-1.0,-0.2); K_edge=band(-0.2,0.1); K_bore=band(0.1,2.0)
    K_alpha=(ex['alpha']-1)-B4*(up['alpha']-1)
    Ktot=1/cd**2-0.9375
    rev=(u<0)&(X>0)&(X<2)
    out[cid]=dict(edge=edge,T=T,Ktot=Ktot,K_up=K_up,K_edge=K_edge,K_bore=K_bore,K_alpha=K_alpha,alpha_exit=ex['alpha'],
        closure=(K_up+K_edge+K_bore+K_alpha)/Ktot,reattach=reatt,sep=bool(len(neg)),rev_thick=float(1.0-Rr[rev].min()) if rev.any() else 0.0,
        Cc=Cc,flux_up=up['q'],flux_ex=ex['q'],dstar={s['x']:s['dstar'] for s in [sec(0.5),sec(1.0),sec(1.5),ex]},
        volcheck=float(np.sum(vol[(X>0)&(X<2)&(Rr<1)])*1e9))
    o_=out[cid]
    print(f"{cid} {edge:7s}{T:3d}C Ktot {Ktot:.3f} | up {K_up:.3f} edge {K_edge:.3f} bore {K_bore:.3f} alpha {K_alpha:.3f} (a={ex['alpha']:.3f}) | closure {o_['closure']:.3f} | sep {o_['sep']} reatt {reatt} thick {o_['rev_thick']:.3f} Cc {Cc:.3f} | flux {up['q']:.4f}/{ex['q']:.4f} vol {o_['volcheck']:.3f} | d* exit {ex['dstar']:.4f}")
json.dump(out,open('full_out.json','w'),indent=1,default=float)
