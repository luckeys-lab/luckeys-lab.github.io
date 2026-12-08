import re,sys,json
from pathlib import Path
from PIL import Image
root=Path(sys.argv[1]);out=Path(sys.argv[2]);want=[tuple(x) for x in json.loads(sys.argv[3])]
tex={}
for m in root.rglob('*.png.meta'):
    g=re.search(r'guid: (\w+)',m.read_text(errors='ignore'))
    if g:tex[g.group(1)]=m.with_suffix('')
SP={}
for a in root.rglob('*.asset'):
    t=a.read_text(errors='ignore')
    if 'Sprite:' not in t[:200]:continue
    n=re.search(r'm_Name: (.+)',t).group(1).strip().lower()
    r=re.search(r'm_Rect:\s+serializedVersion: \d+\s+x: ([\d.e+-]+)\s+y: ([\d.e+-]+)\s+width: ([\d.e+-]+)\s+height: ([\d.e+-]+)',t)
    g=re.search(r'texture: \{fileID: \d+, guid: (\w+)',t)
    if r and g:SP[n]=(tuple(float(x) for x in r.groups()),g.group(1))
cache={};res={}
for key,fr in want:
    s=SP.get(fr.replace('.png','').lower())
    if not s or s[1] not in tex:continue
    (x,y,w,h),gid=s
    if gid not in cache:cache[gid]=Image.open(tex[gid]).convert('RGBA')
    im=cache[gid];H=im.size[1]
    c=im.crop((int(x),int(H-y-h),int(x+w),int(H-y)));bb=c.getbbox()
    if not bb:continue
    c=c.crop(bb);n=max(1,min(4,96//max(c.size)));c=c.resize((c.size[0]*n,c.size[1]*n),Image.NEAREST)
    c.save(out/f'{key.lower()}.png',optimize=True);res[key]=1
print(json.dumps(list(res)))
