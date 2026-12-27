# 絵を、石の色の図案に変える。1マスずつ一番近い石に置き換え、色の段差は少しだけ散らしてなじませる
import numpy as np, pickle, sys, json
from PIL import Image
stones=pickle.load(open('work/stones.pkl','rb'))
PAL=np.array([s['mean'] for s in stones])
def lin(c): return np.where(c<=0.04045, c/12.92, ((c+0.055)/1.055)**2.4)
def oklab(rgb):
    l=lin(rgb); M1=np.array([[0.4122214708,0.5363325363,0.0514459929],[0.2119034982,0.6806995451,0.1073969566],[0.0883024619,0.2817188376,0.6299787005]])
    lms=np.cbrt(l@M1.T); M2=np.array([[0.2104542553,0.7936177850,-0.0040720468],[1.9779984951,-2.4285922050,0.4505937099],[0.0259040371,0.7827717662,-0.8086757660]])
    return lms@M2.T
def quant(img, idxs, dither=0.45):
    pal=oklab(PAL[idxs]); h,w,_=img.shape; lab=oklab(img).copy(); out=np.zeros((h,w),int)
    for y in range(h):
        for x in range(w):
            d=((pal-lab[y,x])**2*np.array([1.0,1.6,1.6])).sum(1); k=int(d.argmin()); out[y,x]=k
            e=(lab[y,x]-pal[k])*dither
            if x+1<w: lab[y,x+1]+=e*7/16
            if y+1<h:
                if x>0: lab[y+1,x-1]+=e*3/16
                lab[y+1,x]+=e*5/16
                if x+1<w: lab[y+1,x+1]+=e*1/16
    return np.array(idxs)[out]
def make(path, long_side, ncol=18, dither=0.45, boost=1.12):
    im=Image.open(path).convert('RGB'); W,H=im.size; s=long_side/max(W,H); w,h=max(1,round(W*s)),max(1,round(H*s))
    a=np.asarray(im.resize((w,h),Image.LANCZOS)).astype(np.float64)/255
    g=a.mean(-1,keepdims=True); a=np.clip(g+(a-g)*boost,0,1)                       # 色を少しだけ濃くする
    lo,hi=np.percentile(a,0.5),np.percentile(a,99.5); a=np.clip((a-lo)/(hi-lo),0,1)     # 明るさの幅を広げる
    full=quant(a, list(range(len(stones))), 0)
    cnt=np.bincount(full.ravel(), minlength=len(stones)); keep=[int(i) for i in np.argsort(-cnt)[:ncol] if cnt[i]>0]   # よく使う石だけに絞る
    return quant(a, keep, dither)
def render(pat, px=12, paper=(246,242,232), seed=1):
    rng=np.random.default_rng(seed); h,w=pat.shape; bs=int(round(px*0.975))
    tiles={}
    for k in np.unique(pat):
        tiles[k]=[np.asarray(Image.fromarray((np.clip(t,0,1)*255).astype(np.uint8),'RGBA').resize((bs,bs),Image.LANCZOS)).astype(np.float64)/255 for t in stones[k]['tiles']]
    out=np.ones((h*px,w*px,3))*np.array(paper)/255; o=(px-bs)//2
    for y in range(h):
        for x in range(w):
            t=tiles[pat[y,x]][rng.integers(4)]; ys,xs=y*px+o,x*px+o
            out[ys:ys+bs,xs:xs+bs]=t[...,:3]*t[...,3:]+out[ys:ys+bs,xs:xs+bs]*(1-t[...,3:])
    return Image.fromarray((np.clip(out,0,1)*255).astype(np.uint8))
if __name__=='__main__':
    name,L=sys.argv[1],int(sys.argv[2]); nc=int(sys.argv[3]) if len(sys.argv)>3 else 18; px=int(sys.argv[4]) if len(sys.argv)>4 else 12
    pat=make(f'in/{name}.jpg', L, nc); np.save(f'work/{name}_{L}.npy', pat)
    render(pat, px).save(f'work/{name}_{L}.png')
    used=np.bincount(pat.ravel(), minlength=len(stones)); print(name, pat.shape[::-1], pat.size, '粒', ' '.join(f"{stones[i]['name']}{used[i]}" for i in np.argsort(-used) if used[i]))
