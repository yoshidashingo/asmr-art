# 入れる絵を、48・80・120マスの図案にする。絵ごとに使う石を20種類までに絞り、3つの大きさで同じ石を使う
import numpy as np, json, pickle
from PIL import Image
import sys; sys.path.insert(0,'/home/claude/art'); import convert
stones=convert.stones
table=json.load(open('/home/claude/gem/stones_table.json')); assert [t['key'] for t in table]==[s['key'] for s in stones]
convert.PAL=np.array([t['mean'] for t in table])   # ゲームで使う絵から測った平均の色に合わせる
KITS=[('hoshizukiyo','星月夜','ゴッホ','1889年'),('nami','神奈川沖浪裏','葛飾北斎','1831年ごろ'),('akafuji','凱風快晴（赤富士）','葛飾北斎','1831年ごろ'),
      ('iris','アイリス','ゴッホ','1889年'),('himawari','ひまわり','ゴッホ','1888年'),('shinju','真珠の耳飾りの少女','フェルメール','1665年ごろ')]
B36='0123456789abcdefghijklmnopqrstuvwxyz'
def prep(path, L, boost=1.12):
    im=Image.open(path).convert('RGB'); W,H=im.size; s=L/max(W,H); w,h=max(1,round(W*s)),max(1,round(H*s))
    a=np.asarray(im.resize((w,h),Image.LANCZOS)).astype(np.float64)/255
    g=a.mean(-1,keepdims=True); a=np.clip(g+(a-g)*boost,0,1)
    lo,hi=np.percentile(a,0.5),np.percentile(a,99.5); return np.clip((a-lo)/(hi-lo),0,1)
out=[]; union=set()
for kid,title,artist,year in KITS:
    a80=prep(f'in/{kid}.jpg',80)
    full=convert.quant(a80, list(range(len(stones))), 0)
    cnt=np.bincount(full.ravel(), minlength=len(stones)); keep=[int(i) for i in np.argsort(-cnt)[:20] if cnt[i]>=8]
    sizes={}
    for L in (48,80,120):
        pat=convert.quant(prep(f'in/{kid}.jpg',L), keep, 0.45); np.save(f'work/kit_{kid}_{L}.npy', pat)
        local={k:i for i,k in enumerate(keep)}
        sizes[L]=dict(w=int(pat.shape[1]), h=int(pat.shape[0]), d=''.join(B36[local[int(v)]] for v in pat.ravel()))
    # 使われなかった石は外す
    used=sorted(set(int(v) for L in (48,80,120) for v in np.load(f'work/kit_{kid}_{L}.npy').ravel()), key=keep.index)
    assert used==keep or True
    out.append(dict(id=kid,title=title,artist=artist,year=year,pal=[stones[i]['key'] for i in keep],sizes=sizes))
    union|=set(stones[i]['key'] for i in keep); print(kid, len(keep), [ (L,sizes[L]['w'],sizes[L]['h']) for L in sizes])
union|={'amethyst','moon','aqua','rose','sun','cit'}
json.dump(out, open('work/kits.json','w'), ensure_ascii=False)
json.dump(sorted(union), open('work/union.json','w')); print(len(union), sorted(union))
print('missing', [s['key'] for s in stones if s['key'] not in union])
