# つるんとした天然石（カボション）。石ごとに、中に浮く光や、きらめく内包物を入れる
# 使い方: cab.py <タイルの大きさ> <出力名> <round|square> <moon|rose|sun>
import numpy as np
from PIL import Image
import sys
import os
T=int(sys.argv[1]); N=int(os.environ.get("NPH","24")); HALF=T*0.375; SS=2
rng=np.random.default_rng(11)
def gauss(img, s):
    r=int(s*3)+1; k=np.exp(-0.5*(np.arange(-r,r+1)/s)**2); k/=k.sum()
    out=np.apply_along_axis(lambda v:np.convolve(v,k,'same'),0,img); return np.apply_along_axis(lambda v:np.convolve(v,k,'same'),1,out)
def noise(n, s):
    a=gauss(rng.standard_normal((n,n)), s); a-=a.min(); return a/a.max()
M=T*SS
yy,xx=np.mgrid[0:M,0:M]; u=(xx+0.5-M/2)/(HALF*SS); v=(yy+0.5-M/2)/(HALF*SS)
SHAPE=sys.argv[3]; KIND=sys.argv[4]
CFG={
 'moon': dict(tint=[0.96,0.99,1.06], base=0.62, rim=[0.75,0.9,1.1], a0=0.50, a1=0.42, sh0=[0.16,0.50,1.0], sh1=[0.78,0.93,1.0], shk=1.0, fres=[0.8,0.88,1.0], edge=[0.96,0.98,1.0], veilc=0.10, glit=0),
 'rose': dict(tint=[1.10,0.74,0.86], base=0.66, rim=[1.1,0.70,0.82], a0=0.66, a1=0.30, sh0=[1.0,0.56,0.74], sh1=[1.0,0.93,0.96], shk=0.62, fres=[1.0,0.86,0.92], edge=[1.0,0.93,0.96], veilc=0.20, glit=0),
 'sun':  dict(tint=[1.16,0.66,0.34], base=0.64, rim=[1.2,0.72,0.30], a0=0.60, a1=0.34, sh0=[1.0,0.50,0.12], sh1=[1.0,0.90,0.62], shk=0.50, fres=[1.0,0.86,0.70], edge=[1.0,0.92,0.86], veilc=0.12, glit=54),
 'pearl':  dict(tint=[1.02,0.98,0.93], base=0.80, rim=[1.0,0.95,0.9], a0=0.97, a1=0.03, sh0=[1.0,0.82,0.90], sh1=[1.0,1.0,1.0], shk=0.30, fres=[1.0,0.97,0.95], edge=[1.0,0.97,0.94], veilc=0.05, glit=0),
 'ivory':  dict(tint=[1.02,0.90,0.72], base=0.76, rim=[1.0,0.9,0.7], a0=0.97, a1=0.03, sh0=[1.0,0.86,0.6], sh1=[1.0,0.98,0.9], shk=0.25, fres=[1.0,0.95,0.85], edge=[1.0,0.94,0.86], veilc=0.08, glit=0),
 'onyxc':  dict(tint=[0.07,0.07,0.09], base=0.55, rim=[0.10,0.10,0.14], a0=0.98, a1=0.02, sh0=[0.2,0.2,0.3], sh1=[0.6,0.6,0.7], shk=0.0, fres=[0.5,0.52,0.6], edge=[1.0,1.0,1.0], veilc=0.05, glit=0),
 'hema':   dict(tint=[0.42,0.43,0.48], base=0.60, rim=[0.5,0.5,0.6], a0=0.98, a1=0.02, sh0=[0.6,0.62,0.7], sh1=[0.95,0.95,1.0], shk=0.45, fres=[0.8,0.82,0.9], edge=[1.0,1.0,1.0], veilc=0.06, glit=0),
 'lapis':  dict(tint=[0.14,0.25,0.86], base=0.60, rim=[0.2,0.3,0.9], a0=0.97, a1=0.03, sh0=[0.25,0.4,1.0], sh1=[0.7,0.8,1.0], shk=0.22, fres=[0.6,0.7,1.0], edge=[0.9,0.92,1.0], veilc=0.22, glit=22),
 'soda':   dict(tint=[0.09,0.12,0.40], base=0.58, rim=[0.12,0.16,0.5], a0=0.98, a1=0.02, sh0=[0.2,0.3,0.8], sh1=[0.6,0.7,1.0], shk=0.12, fres=[0.5,0.6,0.9], edge=[0.9,0.92,1.0], veilc=0.25, glit=0),
 'larimar':dict(tint=[0.56,0.82,0.98], base=0.74, rim=[0.6,0.85,1.0], a0=0.95, a1=0.05, sh0=[0.5,0.8,1.0], sh1=[0.9,0.97,1.0], shk=0.35, fres=[0.85,0.93,1.0], edge=[0.95,0.98,1.0], veilc=0.22, glit=0),
 'turq':   dict(tint=[0.20,0.80,0.80], base=0.70, rim=[0.25,0.85,0.85], a0=0.97, a1=0.03, sh0=[0.3,0.9,0.9], sh1=[0.8,1.0,1.0], shk=0.15, fres=[0.7,0.95,0.95], edge=[0.92,1.0,1.0], veilc=0.18, glit=0),
 'mala':   dict(tint=[0.08,0.60,0.34], base=0.62, rim=[0.1,0.7,0.4], a0=0.98, a1=0.02, sh0=[0.2,0.8,0.5], sh1=[0.7,1.0,0.85], shk=0.2, fres=[0.6,0.9,0.75], edge=[0.9,1.0,0.94], veilc=0.30, glit=0),
 'jade':   dict(tint=[0.60,0.90,0.64], base=0.74, rim=[0.65,0.95,0.7], a0=0.86, a1=0.12, sh0=[0.6,0.95,0.7], sh1=[0.92,1.0,0.94], shk=0.35, fres=[0.85,1.0,0.9], edge=[0.94,1.0,0.95], veilc=0.14, glit=0),
 'honey':  dict(tint=[1.06,0.84,0.28], base=0.72, rim=[1.1,0.85,0.3], a0=0.92, a1=0.08, sh0=[1.0,0.8,0.3], sh1=[1.0,0.97,0.8], shk=0.35, fres=[1.0,0.93,0.7], edge=[1.0,0.95,0.85], veilc=0.12, glit=0),
 'tiger':  dict(tint=[0.74,0.46,0.14], base=0.56, rim=[0.9,0.6,0.2], a0=0.98, a1=0.02, sh0=[1.0,0.68,0.18], sh1=[1.0,0.93,0.65], shk=0.95, fres=[0.95,0.8,0.55], edge=[1.0,0.92,0.8], veilc=0.2, glit=0),
 'coral':  dict(tint=[1.08,0.34,0.28], base=0.68, rim=[1.1,0.4,0.3], a0=0.97, a1=0.03, sh0=[1.0,0.5,0.4], sh1=[1.0,0.9,0.85], shk=0.2, fres=[1.0,0.8,0.75], edge=[1.0,0.9,0.88], veilc=0.10, glit=0),
 'jasper': dict(tint=[0.60,0.22,0.15], base=0.60, rim=[0.7,0.28,0.2], a0=0.98, a1=0.02, sh0=[0.9,0.4,0.3], sh1=[1.0,0.8,0.7], shk=0.12, fres=[0.9,0.7,0.65], edge=[1.0,0.92,0.9], veilc=0.22, glit=0),
 'bronz':  dict(tint=[0.33,0.21,0.14], base=0.58, rim=[0.45,0.3,0.2], a0=0.98, a1=0.02, sh0=[0.8,0.55,0.3], sh1=[1.0,0.85,0.6], shk=0.35, fres=[0.8,0.7,0.6], edge=[1.0,0.95,0.9], veilc=0.2, glit=14),
}[KIND]
if SHAPE=='square':
    P=30.0
    r=(np.abs(u)**P+np.abs(v)**P)**(1/P)               # ほぼ正方形（角を落とさない）
else:
    P=3.6
    r=(np.abs(u)**P+np.abs(v)**P)**(1/P)               # 角の丸い正方形
inside0=np.clip((1-r)*HALF*SS*0.9,0,1)
if SHAPE=='square':
    h=np.sqrt(np.clip(1-np.clip(np.abs(u),0,1)**2.8,0,1)*np.clip(1-np.clip(np.abs(v),0,1)**2.8,0,1))*0.62   # 対角線に折れ目の出ない、枕のようなドーム
else:
    h=np.sqrt(np.clip(1-np.clip(r,0,1)**2.6,0,1))*0.62      # ドームの高さ
gy,gx=np.gradient(h, 1/(HALF*SS))
nz=1/np.sqrt(gx*gx+gy*gy+1); nx=-gx*nz; ny=-gy*nz
veil=noise(M,9*SS)*0.6+noise(M,3*SS)*0.4                # 中のもや
grng=np.random.default_rng(5)
GL=[(grng.uniform(-0.8,0.8),grng.uniform(-0.8,0.8),grng.uniform(0,2*np.pi),grng.uniform(0.022,0.05),grng.uniform(0,np.pi),grng.uniform(0.6,1.0)) for _ in range(CFG['glit'])]
GLM=[np.exp(-(((u-gx_)*np.cos(go)+(v-gy_)*np.sin(go))/gs)**4-((-(u-gx_)*np.sin(go)+(v-gy_)*np.cos(go))/(gs*0.55))**4) for gx_,gy_,gp,gs,go,gi in GL]   # 平たい内包物の形
frames=[]; glows=[]
for ph in range(N):
    a=2*np.pi*ph/N; lx,ly=np.cos(a),np.sin(a); el=np.radians(52); L=np.array([lx*np.cos(el),ly*np.cos(el),np.sin(el)])
    ndl=np.clip(nx*L[0]+ny*L[1]+nz*L[2],0,1)
    hn=np.clip(h/0.62,0,1)
    # ガラスのように透ける地：光の入る側は影、反対側のふちに光がたまる
    side=-(u*lx+v*ly)
    rimlight=np.clip(side*0.9+0.25,0,1)*np.clip((r-0.55)/0.4,0,1)**1.5*np.clip((1-r)*9,0,1)
    body=CFG['base']+0.22*ndl+CFG['veilc']*veil
    col=body[...,None]*np.array(CFG['tint'])
    col+=rimlight[...,None]*np.array(CFG['rim'])
    col*= (1-0.30*np.clip((r-0.72)/0.28,0,1)**2*np.clip(-side*0.8+0.6,0,1))[...,None]
    alpha_body=CFG['a0']+CFG['a1']*np.clip((r-0.35)/0.65,0,1)**1.6+0.10*veil
    # 青白い光：石の中に浮いて、光の向きで流れる
    cx,cy=-lx*0.26,-ly*0.26
    du=(u-cx)*lx+(v-cy)*ly; dv=-(u-cx)*ly+(v-cy)*lx
    k=0.55+0.45*np.cos(a*2+0.7)
    core=np.exp(-(du/0.26)**2-(dv/0.50)**2)
    halo=np.exp(-(du/0.55)**2-(dv/0.85)**2)
    sh=(core*(0.35+0.75*k)+halo*0.40*(0.6+0.4*k))*(0.70+0.30*veil)*np.clip(hn*1.6,0,1)
    sh=np.clip(sh*CFG['shk'],0,1.15)
    blue=np.array(CFG['sh0']); white=np.array(CFG['sh1'])
    shcol=blue+(white-blue)*np.clip(sh*1.25-0.35,0,1)[...,None]
    mix=np.clip(sh*0.95,0,1)[...,None]
    col=col*(1-mix)+shcol*mix*1.15
    alpha_body=np.clip(alpha_body+sh*0.6,0,1)
    # つや：小さくはっきりした点と、やわらかい窓の映り込み
    H=L+np.array([0,0,1.0]); H/=np.linalg.norm(H); ndh=np.clip(nx*H[0]+ny*H[1]+nz*H[2],0,1)
    spec=np.clip((ndh-0.9965)/0.0022,0,1)*0.95+ndh**260*0.30+ndh**24*0.10
    H2=np.array([-lx*0.55+ly*0.25,-ly*0.55-lx*0.25,1.0]); H2/=np.linalg.norm(H2); spec2=np.clip(nx*H2[0]+ny*H2[1]+nz*H2[2],0,1)**900*0.6
    fres=(1-nz)**2.5*0.45
    sp=(spec+spec2)
    col=col*(1-np.clip(sp,0,1)[...,None])+np.clip(sp,0,1)[...,None]+fres[...,None]*np.array(CFG['fres'])
    alpha_body=np.clip(alpha_body+sp+fres,0,1)
    col*= (1-0.20*np.clip((r-0.80)/0.20,0,1)**2)[...,None]*np.array(CFG['edge'])
    gl=np.zeros_like(h)
    for (gx_,gy_,gp,gs,go,gi),m in zip(GL,GLM):
        gl+=m*gi*(0.16+2.0*np.clip(np.cos(a-gp),0,1)**14)     # 光の向きが合った粒だけが強く光る
    gl*=np.clip(hn*1.5,0,1)
    glc=np.array([1.0,0.70,0.30])+(np.array([1.0,0.97,0.85])-np.array([1.0,0.70,0.30]))*np.clip(gl-0.5,0,1)[...,None]
    col=col*(1-np.clip(gl,0,1)[...,None]*0.85)+glc*np.clip(gl,0,1.3)[...,None]
    alpha_body=np.clip(alpha_body+gl,0,1)
    out=np.clip(col,0,1)
    inside=inside0*alpha_body
    glow=shcol*np.clip(sh-0.25,0,None)[...,None]*1.3+np.clip(sp-0.4,0,None)[...,None]*1.2+glc*np.clip(gl-0.55,0,None)[...,None]*1.6
    out=out*inside0[...,None]
    def down(x): return x.reshape(T,SS,T,SS,-1).mean((1,3))
    al=down(inside[...,None])[...,0]; rgbp=down(out*alpha_body[...,None]); rgb=np.where(al[...,None]>1e-3, rgbp/np.maximum(al[...,None],1e-3), 0); rgb=np.clip(rgb,0,1); g=down(glow*inside0[...,None])
    g=np.stack([gauss(g[...,c],1.2*T/128)*0.5+gauss(g[...,c],4*T/128)*0.8 for c in range(3)],-1)
    frames.append((np.dstack([rgb,al])*255+0.5).astype(np.uint8)); glows.append((np.clip(1-np.exp(-g*1.1),0,1)*255+0.5).astype(np.uint8))
Image.fromarray(np.concatenate(frames,1),'RGBA').save(sys.argv[2]+'.png'); Image.fromarray(np.concatenate(glows,1),'RGB').save(sys.argv[2]+'_glow.png')
