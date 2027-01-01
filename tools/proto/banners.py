# 1/2 제이: 마늘 천국 · 빛과 어둠 · 빙하기 배너 (DLC 타이틀 느낌) — 글씨 = 게임 ADV_Title_* (resources.assets) · 배경 = 직접 그림 · 캐릭터 = 게임 그림
import base64,sys,random
from playwright.sync_api import sync_playwright as P
R='/home/claude/site';T=sys.argv[1] if len(sys.argv)>1 else '/tmp'
b64=lambda f:'data:image/png;base64,'+base64.b64encode(open(f,'rb').read()).decode()
C=lambda n,x,y,h,fl=0,ex='':f'<img src="{b64(R+"/assets/vs/c/"+n+".png")}" style="left:{x}px;bottom:{270-y}px;height:{h}px;{"transform:scaleX(-1);" if fl else ""}{ex}">'
def stars(n,w,h,s):
    r=random.Random(s);return ''.join(f'<circle cx="{r.randint(0,w)}" cy="{r.randint(0,h)}" r="{r.choice([1,1,1.6])}" fill="#fff" opacity="{r.uniform(.3,.9):.2f}"/>' for _ in range(n))
def hill(y,a,c,s,step=80):
    r=random.Random(s);p=f'M0 270 L0 {y}';x=0
    while x<1280:nx=x+step;p+=f' Q{x+step/2} {y-r.randint(0,a)} {nx} {y-r.randint(0,a)//2}';x=nx
    return f'<path d="{p} L1280 270Z" fill="{c}"/>'
def bulb(x,y,s,o=1):return f'<g transform="translate({x} {y}) scale({s})" opacity="{o}"><path d="M0 -34 C4 -20 24 -14 24 6 C24 20 12 24 0 24 C-12 24 -24 20 -24 6 C-24 -14 -4 -20 0 -34Z" fill="#f4eede" stroke="#8d8066" stroke-width="3"/><path d="M-9 -8 C-13 4 -11 14 -6 22 M9 -8 C13 4 11 14 6 22 M0 -18 V23" stroke="#c9bd9f" stroke-width="2.4" fill="none"/></g>'
def tree(x,y,h,c):return ''.join(f'<path d="M{x} {y-h*(1-i*.24)} L{x+h*(.16+i*.07)} {y-h*(.52-i*.2)} L{x-h*(.16+i*.07)} {y-h*(.52-i*.2)}Z" fill="{c}"/>' for i in range(3))
G=lambda i,a:f'<linearGradient id="{i}" x1="0" y1="0" x2="0" y2="1">'+''.join(f'<stop offset="{o}" stop-color="{c}"/>' for o,c in a)+'</linearGradient>'
garlic=('<defs>'+G('s',[(0,'#1d2b12'),(.45,'#4d6b1e'),(.75,'#c9b53e'),(1,'#f0d873')])+'<radialGradient id="r"><stop offset="0" stop-color="#fff6c0"/><stop offset=".4" stop-color="#ffe98a" stop-opacity=".7"/><stop offset="1" stop-color="#ffe98a" stop-opacity="0"/></radialGradient></defs><rect width="1280" height="270" fill="url(#s)"/><circle cx="800" cy="130" r="210" fill="url(#r)"/><circle cx="800" cy="130" r="62" fill="#fffbe0"/>'
 +hill(190,34,'#3d5a1a',3)+''.join(tree(x,214,h,'#22380f') for x,h in((470,120),(540,90),(1080,110),(1160,140),(1240,110),(380,100)))+hill(218,18,'#1c300d',5,110)+bulb(452,226,1.15)+bulb(506,240,.8)+bulb(1128,228,1.2)+bulb(1188,242,.85)+bulb(1236,234,1.0),
 C('antonio',556,226,112)+C('tatanka',660,232,62)+C('camillo',742,230,128)+C('imelda',862,228,112,1)+C('pugnala',974,236,128,1),'AGarlicParadise',565,500)
light=('<defs>'+G('a',[(0,'#0c0b24'),(1,'#3a2c70')])+G('b',[(0,'#7a5b2a'),(1,'#f2d79a')])+'<radialGradient id="r"><stop offset="0" stop-color="#fff"/><stop offset=".35" stop-color="#fff3c8" stop-opacity=".8"/><stop offset="1" stop-color="#ffe9a8" stop-opacity="0"/></radialGradient></defs><rect width="1280" height="270" fill="url(#a)"/>'+stars(70,800,170,4)+'<path d="M850 0H1280V270H750Z" fill="url(#b)"/><circle cx="1010" cy="74" r="130" fill="url(#r)"/><circle cx="1010" cy="74" r="34" fill="#fffdf0"/><circle cx="560" cy="62" r="34" fill="#dfe3ff"/><circle cx="574" cy="54" r="29" fill="#1c1746"/>'
 +'<g fill="#0a0818"><path d="M640 270V150L700 104V60L722 24L744 60V104L804 150V270Z"/><path d="M804 270V150L812 156V270Z" opacity=".6"/></g><g fill="#ffd978"><path d="M712 78a10 12 0 0 1 20 0V96H712Z"/><circle cx="722" cy="142" r="15"/></g>'+hill(236,14,'#0a0818',8,120),
 C('giovanna',500,206,104)+C('concetta',604,236,104)+C('germana',846,236,116,1)+C('cavallo',944,238,112,1)+C('croci',1052,236,112,1),'WorldOfLightAndDark',500,560)
ice=('<defs>'+G('s',[(0,'#0a1a38'),(.5,'#1f5c86'),(1,'#a5e3ee')])+G('u',[(0,'#7dffd8'),(1,'#7dffd8')]).replace('/><stop offset="1" stop-color="#7dffd8"','/><stop offset="1" stop-opacity="0" stop-color="#7dffd8"')+'</defs><rect width="1280" height="270" fill="url(#s)"/>'+stars(80,1280,120,6)
 +'<path d="M0 110 Q200 130 330 90 Q520 10 700 70 T1100 50 T1280 80 V0 H0Z" fill="url(#u)" opacity=".34"/><path d="M0 150 Q220 150 420 120 Q640 60 860 110 T1280 110 V40 Q1100 10 900 50 T420 60 T0 70Z" fill="url(#u)" opacity=".22"/>'
 +''.join(f'<path d="M{x-w} 232 L{x} {232-h} L{x+w} 232Z" fill="#2e6d92"/><path d="M{x} {232-h} L{x+w*.34} {232-h*.64} L{x+w*.1} {232-h*.7} L{x-w*.12} {232-h*.58} L{x-w*.32} {232-h*.66}Z" fill="#eafcff"/>' for x,w,h in((430,130,120),(610,150,160),(1120,170,170),(1280,120,120),(930,140,110)))
 +hill(222,16,'#d9f5fb',9,140)+hill(246,10,'#f5fdff',12,160),
 C('mortaccio',508,240,112)+C('cristina',610,240,116)+C('shemoonita',748,236,136)+C('yolo',866,226,104,1)+C('pavone',990,196,96,1)+C('maria',1078,242,116,1,'opacity:.95;'),'ToEndAnIceAge',575,480)
with P() as p:
    b=p.chromium.launch();g=b.new_page(viewport={'width':1280,'height':270})
    for k,(sv,im,t,x,w) in {'garlic':garlic,'lightdark':light,'iceage':ice}.items():
        g.set_content(f'<style>body{{margin:0;position:relative;width:1280px;height:270px;overflow:hidden}}svg{{position:absolute;inset:0}}img{{position:absolute;image-rendering:pixelated;filter:drop-shadow(0 0 2px #0009) drop-shadow(0 3px 4px #0008)}}.sh{{position:absolute;left:0;right:0;bottom:0;height:120px;background:linear-gradient(0deg,#000a,#0000)}}.t{{top:142px;filter:drop-shadow(0 0 6px #000) drop-shadow(0 3px 5px #000c);image-rendering:auto}}</style><svg width="1280" height="270">{sv}</svg>{im}<div class="sh"></div><img class="t" src="{b64(T+"/adt_ADV_Title_"+t+".png")}" style="left:{x}px;width:{w*1.1:.0f}px">')
        g.wait_for_timeout(300);g.screenshot(path=f'{R}/assets/vs/adv/ban/{k}.jpg',type='jpeg',quality=88)
