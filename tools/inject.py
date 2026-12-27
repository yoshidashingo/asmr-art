# 石の表・図案・石の絵を、ゲームのページに入れ直す（何度でも実行できる）
import json, re
P='/home/claude/diamond/index.html'
s=open(P,encoding='utf-8').read()
table=json.load(open('/home/claude/gem/stones_table.json'))
kits=[json.load(open('/home/claude/art/work/cat.json'))]+json.load(open('/home/claude/art/work/kits.json'))
used=set(k for kit in kits for k in kit['pal'])
stones={t['key']:dict(name=t['name'],hex=t['hex']) for t in table if t['key'] in used}
for k in kits: k['sizes']={str(a):b for a,b in k['sizes'].items()}
data='var STONES = '+json.dumps(stones,ensure_ascii=False,separators=(',',':'))+';\nvar KITS = [\n'+',\n'.join(json.dumps(k,ensure_ascii=False,separators=(',',':')) for k in kits)+'\n];\n'
a=s.index('/*DATA-BEGIN*/')+len('/*DATA-BEGIN*/\n'); b=s.index('/*DATA-END*/'); s=s[:a]+data+s[b:]
# 石の絵：使う石だけを入れる
blocks=open('/home/claude/gem/gem_blocks2.html').read().strip().split('\n')
keep=[bl for bl in blocks if re.match(r'<script type="application/octet-stream" id="gem-([a-z_]+?)(_r)?(_halo)?">', bl).group(1) in used]
a=s.index('<!-- 石の絵'); b=s.index('<script type="application/octet-stream" id="rec-bird"')
s=s[:a]+'<!-- 石の絵（光の向きを変えた16こまを横に並べた絵。_r は角が丸い形、_halo は石の外に出る光のにじみ） -->\n'+'\n'.join(keep)+'\n'+s[b:]
open(P,'w',encoding='utf-8').write(s); print('kits', len(kits), 'stones', len(stones), 'blocks', len(keep), 'size', len(s.encode()))
