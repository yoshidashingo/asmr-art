# 石ごとに、見本用の小さい絵（石の部分だけ・4つの向き）と、並べたときの平均の色を作る
import numpy as np, json
from PIL import Image
G='/home/claude/gem/'
def stone_tiles(path, T, phases, rim):
    im=np.asarray(Image.open(path).convert('RGBA')).astype(np.float64)/255
    out=[]
    for ph in phases:
        t=im[:, ph*T:(ph+1)*T]
        a=int(round(T*0.125)); t=t[a:T-a, a:T-a].copy()          # 石の部分だけ（幅の75%）
        if rim:
            n=t.shape[0]; yy,xx=np.mgrid[0:n,0:n]; u=(xx+0.5-n/2)/(n/2); v=(yy+0.5-n/2)/(n/2)
            d=1-np.maximum(np.abs(u),np.abs(v)); s=np.clip(d/0.075,0,1); s=s*s*(3-2*s); t[...,:3]*=(0.5+0.5*s)[...,None]
        out.append(t)
    return out
stones=[]
for line in open('stones.txt'):
    key,name=line.split()[:2]
    stones.append(dict(key=key,name=name,tiles=stone_tiles(f'st/{key}.png',64,range(4),True)))
for key,name in [('moon','ムーンストーン'),('rose','ローズクォーツ'),('sun','サンストーン')]:
    stones.append(dict(key=key,name=name,tiles=stone_tiles(G+key+'.png',128,[0,6,12,18],False)))
CABS=[('pearl','パール'),('ivory','マザーオブパール'),('onyxc','オニキス（つや石）'),('hema','ヘマタイト'),('lapis','ラピスラズリ'),('soda','ソーダライト'),('larimar','ラリマー'),('turq','ターコイズ'),('mala','マラカイト'),('jade','翡翠'),('honey','イエロージェード'),('tiger','タイガーアイ'),('coral','珊瑚'),('jasper','レッドジャスパー'),('bronz','ブロンザイト')]
for key,name in CABS:
    stones.append(dict(key=key,name=name,tiles=stone_tiles(f'st/{key}.png',64,[0,6,12,18],False)))
for s in stones:
    # 半透明の石は、明るい台紙の上に置いたときの色で測る
    cols=[]
    for t in s['tiles']:
        rgb=t[...,:3]*t[...,3:]+np.array([0.96,0.95,0.91])*(1-t[...,3:]); cols.append((rgb**2.2).mean((0,1)))   # 光の量で平均する
    s['mean']=(np.mean(cols,0)**(1/2.2)).tolist()
np.save('work/palette.npy', np.array([s['mean'] for s in stones]))
json.dump([dict(key=s['key'],name=s['name'],mean=s['mean']) for s in stones], open('work/palette.json','w'), ensure_ascii=False)
import pickle; pickle.dump(stones, open('work/stones.pkl','wb'))
# 色見本
S=44; sw=Image.new('RGB',(S*len(stones), S*2+4),'#f5f2e9')
for i,s in enumerate(stones):
    t=s['tiles'][0]; rgb=t[...,:3]*t[...,3:]+np.array([0.96,0.95,0.91])*(1-t[...,3:])
    sw.paste(Image.fromarray((np.clip(rgb,0,1)*255).astype(np.uint8)).resize((S-4,S-4),Image.LANCZOS),(i*S+2,2))
    sw.paste(Image.new('RGB',(S-4,S-4),tuple(int(c*255) for c in s['mean'])),(i*S+2,S+2))
sw.save('work/swatch.png'); print(len(stones))
for s in stones: print(s['key'], [round(c,2) for c in s['mean']])
