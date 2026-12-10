from PIL import Image, ImageDraw, ImageFont
import sys
N='/usr/share/fonts/truetype/noto/NotoNaskhArabic-Bold.ttf'
R='/usr/share/fonts/truetype/noto/NotoNaskhArabic-Regular.ttf'
SUR={'7':'سورة الأعراف','2':'سورة البقرة','18':'سورة الكهف','40':'سورة غافر','28':'سورة القصص','20':'سورة طه','26':'سورة الشعراء','10':'سورة يونس','79':'سورة النازعات'}
def wrap(d,text,font,maxw):
    words=text.split(' '); lines=[]; cur=''
    for w in words:
        t=(cur+' '+w).strip()
        if d.textlength(t,font=font,direction='rtl')<=maxw: cur=t
        else: lines.append(cur); cur=w
    if cur: lines.append(cur)
    return lines
def verse(key,text,out):
    W,H=1080,1920; im=Image.new('RGBA',(W,H),(0,0,0,0)); d=ImageDraw.Draw(im)
    f=ImageFont.truetype(N,58); fr=ImageFont.truetype(R,40)
    lines=wrap(d,text,f,940)
    lh=108; boxh=len(lines)*lh+130; y0=H-boxh-170
    d.rounded_rectangle((40,y0,W-40,y0+boxh),radius=30,fill=(0,0,0,150))
    y=y0+30
    for ln in lines:
        w=d.textlength(ln,font=f,direction='rtl')
        d.text(((W-w)/2+2,y+2),ln,font=f,fill=(0,0,0,255),direction='rtl')
        d.text(((W-w)/2,y),ln,font=f,fill=(255,224,150,255),direction='rtl'); y+=lh
    s,a=key.split(':'); ref=(f'{SUR[s]}، الآيات '+a.replace('-',' إلى ') if '-' in a else f'{SUR[s]}، الآية {a}')
    w=d.textlength(ref,font=fr,direction='rtl'); d.text(((W-w)/2,y+8),ref,font=fr,fill=(235,235,235,255),direction='rtl')
    im.save(out)
for line in open(sys.argv[1],encoding='utf-8'):
    k,t=[x.strip() for x in line.split('|',1)]
    verse(k,t,'v_'+k.replace(':','_')+'.png')
