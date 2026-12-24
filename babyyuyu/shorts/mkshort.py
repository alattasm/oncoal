# usage: mkshort.py <dir> "<title line1>" "<title line2>" out.mp4
import sys,json,random,subprocess,re
from PIL import Image,ImageDraw,ImageFont,ImageFilter
d,t1,t2,out=sys.argv[1:5]
W,H=1080,1920; VW,VH=1040,585; VX=(W-VW)//2; VY=640
F='/usr/share/fonts/opentype/inter/InterDisplay-Black.otf'
# ---- background
bg=Image.new('RGB',(W,H))
px=ImageDraw.Draw(bg)
for y in range(H):
    t=y/H; c=(int(20+25*t),int(60+20*t),int(190-40*t)); px.line([(0,y),(W,y)],fill=c)
random.seed(7)
def star(dr,cx,cy,r,fill):
    import math
    pts=[]
    for i in range(10):
        a=math.pi/2+i*math.pi/5; rr=r if i%2==0 else r*0.45
        pts.append((cx+rr*math.cos(a),cy-rr*math.sin(a)))
    dr.polygon(pts,fill=fill)
lay=Image.new('RGBA',(W,H),(0,0,0,0)); ld=ImageDraw.Draw(lay)
for _ in range(70):
    star(ld,random.randint(0,W),random.randint(0,H),random.randint(8,26),(255,255,255,random.randint(40,110)))
bg=Image.alpha_composite(bg.convert('RGBA'),lay)
dr=ImageDraw.Draw(bg)
# video frame: shadow + white rounded border
sh=Image.new('RGBA',(W,H),(0,0,0,0)); sd=ImageDraw.Draw(sh)
sd.rounded_rectangle([VX-14,VY-6,VX+VW+14,VY+VH+22],radius=40,fill=(0,0,0,120))
bg=Image.alpha_composite(bg,sh.filter(ImageFilter.GaussianBlur(14)))
dr=ImageDraw.Draw(bg)
dr.rounded_rectangle([VX-12,VY-12,VX+VW+12,VY+VH+12],radius=36,fill=(255,255,255))
# channel pill
pf=ImageFont.truetype(F,44); pt='BABY YUYU'
bw=dr.textlength(pt,font=pf)
dr.rounded_rectangle([(W-bw)/2-40,120,(W+bw)/2+40,196],radius=38,fill=(255,205,40))
dr.text((W/2,158),pt,font=pf,fill=(25,55,170),anchor='mm')
# rainbow title
cols=[(255,90,90),(255,170,40),(255,230,60),(90,220,110),(80,200,255),(200,120,255)]
def rainbow(text,y,size):
    f=ImageFont.truetype(F,size)
    while dr.textlength(text,font=f)>W-80: size-=4; f=ImageFont.truetype(F,size)
    x=(W-dr.textlength(text,font=f))/2; i=0
    for ch in text:
        c=cols[i%len(cols)] if ch!=' ' else None
        dr.text((x,y),ch,font=f,fill=c or (0,0,0,0),anchor='ls',stroke_width=10,stroke_fill=(255,255,255))
        x+=dr.textlength(ch,font=f)
        if ch!=' ': i+=1
rainbow(t1,360,118)
rainbow(t2,500,118)
bg.convert('RGB').save(d+'/bg.png')
# ---- karaoke ASS
L=json.load(open(d+'/lyr.json'))
def fixw(seg):
    for w in seg:
        w[2]=re.sub(r'(?i)yoo','YuYu',w[2])
    m=[]
    for w in seg:
        if w[2].startswith('-') and m:
            if 'YuYu' in m[-1][2]: m[-1][2]=m[-1][2].rstrip(',!?.')+w[2][len(w[2].rstrip(',!?.')):]
            else: m[-1][2]=m[-1][2]+'-'+w[2].lstrip('-').lower()
            m[-1][1]=w[1]
        else: m.append(list(w))
    return m
lines=[]
for seg in L:
    seg=fixw(seg); cur=[]
    for j,w in enumerate(seg):
        cur.append(w)
        rest=len(seg)-j-1
        if (re.search(r'[!?.,]$',w[2]) and len(cur)>=3 and rest>=2) or len(cur)>=6 and rest>=2:
            lines.append(cur);cur=[]
    if cur: lines.append(cur)
def ts(t):
    t=max(t,0); h=int(t//3600); mi=int(t%3600//60); s=t%60
    return f'{h}:{mi:02d}:{s:05.2f}'
ass=['[Script Info]','ScriptType: v4.00+','PlayResX: 1080','PlayResY: 1920','',
'[V4+ Styles]','Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding',
'Style: K,Inter Display Black,92,&H0028D2FF,&H00FFFFFF,&H00A0371E,&H64000000,0,0,0,0,100,100,0,0,1,9,4,5,40,40,0,1',
'Style: N,Inter Display Black,62,&H00FFFFFF,&H00FFFFFF,&H00A0371E,&H64000000,0,0,0,0,100,100,0,0,1,6,0,5,40,40,0,1',
'','[Events]','Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text']
for i,ln in enumerate(lines):
    st=ln[0][0]-0.15; en=(lines[i+1][0][0]-0.15) if i+1<len(lines) else ln[-1][1]+1.5
    en=min(en,ln[-1][1]+2.5)
    txt='';prev=st
    for w in ln:
        txt+='{\\kf%d}%s '%(max(1,round((w[1]-prev)*100)),w[2]); prev=w[1]
    ass.append(f'Dialogue: 1,{ts(st)},{ts(en)},K,,0,0,0,,{{\\pos(540,1480)\\fad(120,120)}}{txt.strip()}')
    if i+1<len(lines):
        nx=' '.join(w[2] for w in lines[i+1])
        ass.append(f'Dialogue: 0,{ts(st)},{ts(en)},N,,0,0,0,,{{\\pos(540,1660)\\alpha&H70&\\fad(120,120)}}{nx}')
if not lines:
    ass.append('Dialogue: 1,0:00:00.00,9:00:00.00,K,,0,0,0,,{\\pos(540,1520)}Dance along!')
    ass.append('Dialogue: 1,0:00:00.00,9:00:00.00,N,,0,0,0,,{\\pos(540,1660)}Sing with Baby YuYu')
open(d+'/k.ass','w').write('\n'.join(ass)+'\n')
# ---- compose
vf=(f"[1:v]scale={VW}:{VH}:flags=lanczos,format=yuva420p,geq=lum='p(X,Y)':a='if(gt(abs(X-{VW}/2),{VW}/2-28)*gt(abs(Y-{VH}/2),{VH}/2-28),if(lte(hypot(abs(X-{VW}/2)-({VW}/2-28),abs(Y-{VH}/2)-({VH}/2-28)),28),255,0),255)'[v];"
    f"[0:v][v]overlay={VX}:{VY},ass={d}/k.ass,format=yuv420p[o]")
subprocess.run(['ffmpeg','-v','error','-y','-loop','1','-framerate','30','-i',d+'/bg.png','-i',d+'/src.mp4','-filter_complex',vf,
 '-map','[o]','-map','1:a','-shortest','-r','30','-c:v','libx264','-profile:v','high','-crf','19','-preset','medium','-c:a','aac','-b:a','192k','-movflags','+faststart',out],check=True)
