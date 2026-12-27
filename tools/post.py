import numpy as np, sys
from PIL import Image
SAT=float(sys.argv[5]) if len(sys.argv)>5 else 1.3; EXP=float(sys.argv[6]) if len(sys.argv)>6 else 0.9; TH=2.2
T=int(sys.argv[3]) if len(sys.argv)>3 else 128; N=int(sys.argv[4]) if len(sys.argv)>4 else 24
def gauss(img, s):
    r=int(s*3); k=np.exp(-0.5*(np.arange(-r,r+1)/s)**2); k/=k.sum()
    out=np.apply_along_axis(lambda v:np.convolve(v,k,'same'),0,img); return np.apply_along_axis(lambda v:np.convolve(v,k,'same'),1,out)
def finish(hdr, cov, exposure=0.9):
    """hdr: (T,T,3) 放射輝度, cov: (T,T) → (本体RGBA, にじみRGB)。にじみは加算で重ねる"""
    tone=lambda c: 1-np.exp(-c*exposure)
    base=tone(hdr)
    lum=base@np.array([0.3,0.55,0.15]); base=np.clip(lum[...,None]+(base-lum[...,None])*SAT,0,1)
    ex=np.maximum(hdr-TH,0)*cov[...,None]
    bloom=np.stack([gauss(ex[...,c],1.0*T/128)*0.55+gauss(ex[...,c],3.5*T/128)*0.7 for c in range(3)],-1)
    bl=np.clip(1-np.exp(-bloom*0.45),0,1)
    return (np.dstack([base,cov])*255+0.5).astype(np.uint8), (bl*255+0.5).astype(np.uint8)
if __name__=='__main__':
    raw=np.fromfile(sys.argv[1],dtype=np.float32).reshape(N,T,T,4)
    fr=[finish(raw[i,...,:3].astype(np.float64),raw[i,...,3].astype(np.float64),EXP) for i in range(N)]
    Image.fromarray(np.concatenate([f[0] for f in fr],axis=1),'RGBA').save(sys.argv[2])
    Image.fromarray(np.concatenate([f[1] for f in fr],axis=1),'RGB').save(sys.argv[2].replace('.png','_glow.png'))
    print('max hdr', float(raw[...,:3].max()), 'mean', float(raw[...,:3][raw[...,3]>0.5].mean()))
