// Celik et al. (2008) GCI, 2D: h = N^(-1/2). Grid 1 = fine, 2 = medium (level 1.0, production), 3 = coarse.
function gci(N1,N2,N3,f1,f2,f3){
  const r21=Math.sqrt(N1/N2), r32=Math.sqrt(N2/N3), e21=f2-f1, e32=f3-f2, s=Math.sign(e32/e21);
  let p=Math.abs(Math.log(Math.abs(e32/e21)))/Math.log(r21);
  for(let i=0;i<100;i++){const q=Math.log((r21**p-s)/(r32**p-s)); p=Math.abs(Math.log(Math.abs(e32/e21))+q)/Math.log(r21);}
  const ext=(r21**p*f1-f2)/(r21**p-1), ea21=Math.abs(e21/f1), ea32=Math.abs(e32/f2);
  return {r21,r32,p,ext,ea21:ea21*100,eext21:Math.abs((ext-f1)/ext)*100,gci21:1.25*ea21/(r21**p-1)*100,
          gci32:1.25*ea32/(r32**p-1)*100,err_medium_vs_ext:(f2-ext)/ext*100,conv:s>0&&Math.abs(e21)<Math.abs(e32)?'monotonic':'other'};
}
const N=[200882,102156,50177];
const cases={'0 C dp':[127090.6,126961.6,126777.7],'40 C dp':[94455.3,94825.8,95342.0],'0 C Cd':[0.73619,0.73656,0.73710],'40 C Cd':[0.84184,0.84020,0.83792]};
for(const [k,v] of Object.entries(cases)){const g=gci(...N,...v);console.log(k.padEnd(8),Object.entries(g).map(([a,b])=>a+'='+(typeof b==='number'?b.toFixed(4):b)).join(' '));}
