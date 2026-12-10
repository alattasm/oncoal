# Strengthen the radiant light over Musa's face so no facial feature shows.
import sys, subprocess, numpy as np, json
src,dst=sys.argv[1],sys.argv[2]
info=json.loads(subprocess.check_output(['ffprobe','-v','error','-select_streams','v','-show_entries','stream=width,height,r_frame_rate','-of','json',src]))['streams'][0]
W,H=info['width'],info['height']; fr=info['r_frame_rate']
dec=subprocess.Popen(['ffmpeg','-v','error','-i',src,'-f','rawvideo','-pix_fmt','rgb24','-'],stdout=subprocess.PIPE)
enc=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',fr,'-i','-','-i',src,'-map','0:v','-map','1:a?','-c:v','libx264','-crf','16','-pix_fmt','yuv420p','-c:a','copy',dst],stdin=subprocess.PIPE)
yy,xx=np.mgrid[0:H,0:W].astype(np.float32)
c=np.array([float(sys.argv[3]),float(sys.argv[4])]); rx=0.12*W; ry=0.20*W
while True:
    b=dec.stdout.read(W*H*3)
    if len(b)<W*H*3: break
    f=np.frombuffer(b,np.uint8).reshape(H,W,3).astype(np.float32)
    lum=f.mean(2)
    if c is None:
        m=lum>=250; m[int(H*0.75):]=False
    else:
        m=(lum>=245)&(np.abs(xx-c[0])<0.12*W)&(np.abs(yy-c[1])<0.12*W)
    if m.sum()>20:
        ys,xs=np.nonzero(m); w=(lum[ys,xs]-240)
        nc=np.array([np.average(xs,weights=w),np.average(ys,weights=w)])
        c=nc if c is None else 0.6*c+0.4*nc
    if c is not None:
        cx,cy=c[0],c[1]+0.05*W
        d=((xx-cx)/rx)**2+((yy-cy)/ry)**2
        g=np.clip(1.15*np.exp(-d*1.6),0,1)[...,None]
        tint=np.array([255,248,230],np.float32)
        f=f*(1-g)+tint*g
    enc.stdin.write(f.astype(np.uint8).tobytes())
enc.stdin.close(); enc.wait(); dec.wait()
