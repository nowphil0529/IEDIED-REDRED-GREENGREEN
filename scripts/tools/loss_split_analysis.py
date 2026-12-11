# Loss split analysis (methods 2, 3, 4) from exported Fluent cell/wall CSVs.
# Put <ID>_cells.csv and <ID>_walls.csv in ./data, edit CASES/CD, run: python loss_split_analysis.py
# Columns: cells = cellnumber,x,y,x,y,cell-volume(per rad),cell-volume-2d,axial-velocity,radial-velocity,strain-rate-mag,pressure,total-pressure,density,viscosity-lam
#          walls = cellnumber,x,y,x,y,pressure,axial-wall-shear,radial-wall-shear,wall-shear
import numpy as np, math, sys, json
Q=3.91e-5; A=math.pi*1e-6; V=Q/A; B4=0.0625
CASES={'D09':('sharp',40),'D01':('sharp',0),'D10':('chamfer',0),'D14':('chamfer',20),'D18':('chamfer',40),'D27':('round',40)}
CD={'D09':0.8407,'D01':0.7366,'D10':0.7626,'D14':0.8442,'D18':0.8915,'D27':0.8928}
def load(f):
    raw=np.genfromtxt(f,delimiter=',',skip_header=1)
    return raw
def wallR(edge,x):  # x in mm
    if x<0: return 2.0
    if x>=0.4 or edge=='sharp': return 1.0
    if edge=='chamfer': return 1.0+(0.4-x)
    return 1.0+0.4-math.sqrt(max(0.0,0.16-(0.4-x)**2))
out={}
for cid,(edge,T) in CASES.items():
    c=load(f'data/{cid}_cells.csv')
    x=c[:,3]; r=c[:,4]; vol=c[:,5]*2*math.pi; a2=c[:,6]; u=c[:,7]; v=c[:,8]; sr=c[:,9]; p=c[:,10]; p0=c[:,11]; rho=c[:,12]; mu=c[:,13]
    rho0=rho[0]; dyn=0.5*rho0*V*V
    phi=mu*sr**2
    w=load(f'data/{cid}_walls.csv')
    wx=w[:,1]; wr=w[:,2]; tau=w[:,6]
    # --- wall shear on orifice inner surfaces (entry face + bore), x in [0,2] mm and r <= 1.45 mm
    m=(wx>=-1e-9)&(wx<=2.0e-3+1e-9)&(wr<=1.45e-3)&(wr>=0.999e-3)
    # exclude the vertical front face part (r>wallR at x≈0): keep faces whose r matches wall radius at x
    sel=[i for i in np.where(m)[0] if abs(wr[i]*1e3-wallR(edge,wx[i]*1e3))<0.01]
    sel=sorted(sel,key=lambda i:wx[i])
    xs=wx[sel]*1e3; ts=tau[sel]
    neg=xs[ts<0]
    # friction force x on these faces: need face area -> approximate with ds along contour
    pts=np.c_[wx[sel],wr[sel]]
    ds=np.zeros(len(sel)); 
    if len(sel)>1:
        seg=np.sqrt(np.sum(np.diff(pts,axis=0)**2,axis=1)); ds[:-1]+=seg/2; ds[1:]+=seg/2
    F=np.sum(tau[sel]*2*math.pi*wr[sel]*ds)   # axial shear * area (axial component already)
    K2=F/A/dyn
    # --- sections: group cells into columns by x
    xr=np.round(x*1e7)/1e7
    def section(x0):
        cand=np.unique(xr[np.abs(xr-x0)<1.2e-4])
        if len(cand)==0: return None
        xc=cand[np.argmin(np.abs(cand-x0))]
        k=np.where(xr==xc)[0]
        Rw=wallR(edge,xc*1e3)*1e-3
        k=k[r[k]<=Rw+1e-9]
        o=np.argsort(r[k]); k=k[o]; rr=r[k]
        edges=np.r_[0,(rr[1:]+rr[:-1])/2,Rw]
        dA=math.pi*(edges[1:]**2-edges[:-1]**2)
        q=np.sum(u[k]*dA)
        cum=np.cumsum(u[k]*dA)
        # dividing streamline radius: where cumulative flux reaches Q (last crossing)
        rds=Rw
        if np.any(u[k]<0):
            j=np.argmax(cum)  # max cumulative = edge of forward flow
            rds=edges[j+1]
        Um=np.sum(u[k]*dA)/np.sum(dA)
        alpha=np.sum(u[k]**3*dA)/(np.sum(dA)*Um**3)
        p0m=np.sum(p0[k]*u[k]*dA)/q
        pm=np.sum(p[k]*dA)/np.sum(dA)
        return dict(x=xc*1e3,q=q/Q,rds=rds*1e3,Rw=Rw*1e3,alpha=alpha,p0m=p0m,pm=pm,nrev=int(np.sum(u[k]<0)))
    secs=[section(x0*1e-3) for x0 in np.r_[-1.0,np.arange(0.05,2.0001,0.05)]]
    secs=[s for s in secs if s]
    up=secs[0]; ex=min(secs,key=lambda s:abs(s['x']-2.0))
    inb=[s for s in secs if 0<s['x']<=2.0]
    smin=min(inb,key=lambda s:s['rds']/s['Rw'])
    Cc=(smin['rds']/smin['Rw'])**2
    # --- dissipation regions
    reg_cv=(x>=up['x']*1e-3)&(x<=ex['x']*1e-3)   # channel station to exit (includes upstream chamber? no: x>=-1mm only channel)
    Pdis_cv=np.sum(phi[reg_cv]*vol[reg_cv])
    Pdis_all=np.sum(phi*vol)
    rev=reg_cv&(u<0)
    Pdis_rev=np.sum(phi[rev]*vol[rev])
    dP0=(up['p0m']-ex['p0m'])
    Ktot=1/CD[cid]**2-0.9375
    Kdis=Pdis_cv/(Q*dyn)
    K_alpha=(ex['alpha']-1)-B4*(up['alpha']-1)
    out[cid]=dict(edge=edge,T=T,Ktot=round(Ktot,3),K2_wallshear=round(K2,3),alpha_exit=round(ex['alpha'],3),K3=round(ex['alpha']-1,3),
        K1_m3=round(Ktot-K2-(ex['alpha']-1),3),Cc=round(Cc,3),Cc_x=smin['x'],K1_m2=round((1/Cc-1)**2,3) if Cc<1 else 0.0,
        Kdis_cv=round(Kdis,3),K_alpha=round(K_alpha,3),closure=round((Kdis+K_alpha)/Ktot,3),dP0_check=round(dP0*Q/Pdis_cv,3),
        Kdis_rev=round(Pdis_rev/(Q*dyn),4),neg_wall_x=(round(float(neg.min()),3),round(float(neg.max()),3)) if len(neg) else None,
        flux_err=round(max(abs(s['q']-1) for s in secs),4), nrev_cells=int(np.sum(rev)), vol_bore=round(np.sum(vol[(x>0)&(x<2e-3)&(r<1e-3)])*1e9,3))
    print(cid,json.dumps(out[cid],ensure_ascii=False))
json.dump(out,open('ana_out.json','w'),ensure_ascii=False,indent=1)
