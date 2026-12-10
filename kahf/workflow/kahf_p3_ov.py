import sys
sys.path.insert(0,'/tmp/claude-0/s/775875998460/scratchpad')
from PIL import Image, ImageDraw, ImageFont
N='/usr/share/fonts/truetype/noto/NotoNaskhArabic-Bold.ttf'
def card(t1,t2,out,y=330):
    W,H=1080,1920; im=Image.new('RGBA',(W,H),(0,0,0,0)); d=ImageDraw.Draw(im)
    f1=ImageFont.truetype(N,84); f2=ImageFont.truetype(N,50)
    w1=d.textlength(t1,font=f1,direction='rtl'); w2=d.textlength(t2,font=f2,direction='rtl')
    bw=max(w1,w2)+120; x0=(W-bw)/2
    d.rounded_rectangle((x0,y,x0+bw,y+300),radius=30,fill=(0,0,0,150))
    d.text(((W-w1)/2,y+30),t1,font=f1,fill=(255,224,150,255),direction='rtl')
    d.text(((W-w2)/2,y+170),t2,font=f2,fill=(240,240,240,255),direction='rtl')
    im.save(out)
card('قصة أصحاب الكهف','الجزء الثالث: آية للناس','title.png')
card('تمّت بحمد الله','قصة أصحاب الكهف','end.png',y=800)
card('٣٠٩ سنين','ثلاثمائة سنين وازدادوا تسعًا','n309.png',y=300)
