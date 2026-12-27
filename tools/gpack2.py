# ゲーム用にまとめる（96px・16こま）。石の中のにじみは本体の絵に重ね、石の外に出るにじみだけを別の絵にする
import io, base64, json, numpy as np
from PIL import Image
T=96; D='/home/claude/gem/prod/'
cut=[(l.split()[0], l.split()[1]) for l in open('/home/claude/art/stones.txt')]
cab=[('moon','ムーンストーン'),('rose','ローズクォーツ'),('sun','サンストーン'),('pearl','パール'),('ivory','マザーオブパール'),('onyxc','ブラックオニキス'),('hema','ヘマタイト'),('lapis','ラピスラズリ'),('soda','ソーダライト'),('larimar','ラリマー'),('turq','ターコイズ'),('mala','マラカイト'),('jade','翡翠'),('honey','イエロージェード'),('tiger','タイガーアイ'),('coral','珊瑚'),('jasper','レッドジャスパー'),('bronz','ブロンザイト')]
names=dict(cut+cab); names['onyx']='オニキス'
def pack(name, rim):
    im=np.asarray(Image.open(D+name+'.png').convert('RGBA')).astype(np.float64)/255; n=im.shape[1]//T
    if rim:
        yy,xx=np.mgrid[0:T,0:T]; u=(xx+0.5-T/2)/(T*0.375); v=(yy+0.5-T/2)/(T*0.375)
        d=1-np.maximum(np.abs(u),np.abs(v)); t=np.clip(d/0.075,0,1); t=t*t*(3-2*t); im[...,:3]*=np.tile(0.42+0.58*t,(1,n))[...,None]
    g=np.asarray(Image.open(D+name+'_glow.png').convert('RGB')).astype(np.float64)/255
    ga=g.max(-1); grgb=np.where(ga[...,None]>1e-3, g/np.maximum(ga[...,None],1e-3), 0); a=im[...,3]
    base=np.dstack([im[...,:3]*(1-ga[...,None])+grgb*ga[...,None], a]); halo=np.dstack([grgb, ga*(1-a)])
    out=[]
    for arr in (base,halo):
        b=io.BytesIO(); Image.fromarray((np.clip(arr,0,1)*255+0.5).astype(np.uint8),'RGBA').save(b,'WEBP',quality=84,method=5); out.append(b.getvalue())
    # 並べたときの平均の色（明るい台紙の上、石の部分だけ、光の量で平均）
    s=int(T*0.125); st=base.reshape(T,n,T,4)[s:T-s,:,s:T-s]; rgb=st[...,:3]*st[...,3:]+np.array([0.96,0.95,0.91])*(1-st[...,3:])
    mean=((rgb**2.2).mean((0,1,2)))**(1/2.2)
    return out[0], out[1], mean
blocks=[]; table=[]; tot=0
for key,_ in cut+cab:
    iscut = key in dict(cut)
    for sfx in ('_r',''):
        b,h,mean=pack(key+sfx, iscut and sfx=='')
        tot+=len(b)+len(h)
        blocks.append('<script type="application/octet-stream" id="gem-%s">%s</script>'%(key+sfx, base64.b64encode(b).decode()))
        blocks.append('<script type="application/octet-stream" id="gem-%s_halo">%s</script>'%(key+sfx, base64.b64encode(h).decode()))
    table.append(dict(key=key, name=names[key], hex='#%02x%02x%02x'%tuple(int(round(c*255)) for c in mean), mean=[float(c) for c in mean]))
open('gem_blocks2.html','w').write('\n'.join(blocks)+'\n'); json.dump(table, open('stones_table.json','w'), ensure_ascii=False)
print('stones', len(table), 'bytes', tot, 'html', sum(map(len,blocks)))
for t in table[:6]+table[25:31]: print(t['key'], t['name'], t['hex'])
