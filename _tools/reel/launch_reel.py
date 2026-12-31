import subprocess as sp,numpy as np,math,functools
from PIL import Image,ImageDraw,ImageFont,ImageFilter,ImageOps
W,H=1080,1920; N=765; R='/home/claude/byesosa/'; U='/mnt/user-data/uploads/byesosa-work/'; CREAM=(242,232,213); GOLD=(201,162,75); FOREST=(31,61,46)
def cover(i,w=W,h=H,cx=.5,cy=.5): return ImageOps.fit(i.convert('RGB'),(w,h),Image.LANCZOS,centering=(cx,cy))
def clip(f,t,n):
    raw=sp.run(['ffmpeg','-v','error','-ss',str(t),'-i',U+f,'-frames:v',str(n),'-r','30','-vf',f'scale={W}:{H}:force_original_aspect_ratio=increase:flags=lanczos,crop={W}:{H}','-pix_fmt','rgb24','-f','rawvideo','-'],capture_output=True).stdout
    a=np.frombuffer(raw,dtype='uint8').reshape(-1,H,W,3); return [Image.fromarray(x) for x in a]
def still(i,z0=1.0,z1=1.07,n=90,cx=.5,cy=.5):
    b=cover(i,int(W*1.12),int(H*1.12),cx,cy)
    def f(k):
        z=z0+(z1-z0)*min(1,k/n); w,h=b.width/z/1.0,b.height/z/1.0; x,y=(b.width-w)/2,(b.height-h)/2; return b.resize((W,H),Image.BICUBIC,box=(x,y,x+w,y+h))
    return f
def scroll(name,y0,y1,n):
    p=Image.open(f'/tmp/rl/p_{name}.png').convert('RGB'); m=p.height-H
    def f(k):
        t=min(1,k/n); e=t*t*(3-2*t)*.6+t*.4; y=min(m,max(0,int(y0+(y1-y0)*e))); return p.crop((0,y,W,y+H))
    return f
def vid(f,t,n):
    c=clip(f,t,n); return lambda k: c[min(max(k,0),len(c)-1)]
M=lambda k: Image.open(R+f'media/{k}.webp')
POP='GINO/GINO POP UP/REEL VIDEO.mp4'
B=scroll('home',0,2300,90); C=vid(POP,6.05,24); D=scroll('np',0,1900,34); Ei=cover(M('edo-1')); E=still(M('edo-1'),1.03,1.1,16)
F=vid('LeapbyDigiengage/LEAP5-Speakers-1080x1920.mp4',10.87,12); G=vid('NowPost/NowPost - Boxing Day (Motion).mp4',12.0,12); Hh=scroll('gino',0,2100,50)
fr=lambda f,t: Image.open(__import__('io').BytesIO(sp.run(['ffmpeg','-v','error','-ss',str(t),'-i',U+f,'-frames:v','1','-f','image2pipe','-c:v','png','-'],capture_output=True).stdout)).convert('RGB')
DG='Digiengage/Digiengage - Website Launch Video_.mp4'
sea=fr(DG,1.1); A=still(sea,1.0,1.1,95); fish=fr(DG,1.1); red=vid(POP,18.6,28); I_=still(fish,1.0,1.08,40)
K=scroll('leapp',0,2600,42); L=vid('GINO/Gino - Spice it up (Products).mp4',1.4,42); Mm=scroll('about',500,3000,46); Nn=vid('LeapbyDigiengage/LEAP 4.0 - Speaker 2 Reveal.mp4',6.2,40)
O=vid('BAMA/BAMA - We do Mayo Better(1).mp4',15.3,60); P=vid('NowPost/NowPost - 500 Pickup Points.mp4',1.6,38); Q=still(Image.open('/tmp/rl/p_shelf.png'),1.0,1.05,24); Rr=scroll('home',3000,5400,52)
shots=[(0,A),(94,B),(182,C),(201,D),(232,E),(245,F),(256,G),(268,Hh),(317,I_),(339,red),(355,K),(396,L),(437,Mm),(482,Nn),(522,O),(579,P),(615,Q),(637,Rr),(687,None)]
# growing centre windows: start, end, width fraction, picture, white first frame
win=[(127,133,.38,'nowpost-newmonth',1),(133,138,.42,'gino-popup-enugu',0),(138,144,.46,'leap-pink',0),(144,156,.50,'bama-aol',1),(156,161,.56,'edo-6',1),(161,167,.63,'flava',0),(167,176,.70,'gino-popup-fashion-jos',0),(176,182,.79,'leap-flyer1',1),
 (301,307,.50,'@fish',1),(307,311,.62,'@fish',0),(311,317,.82,'@fish',0),
 (540,546,.38,'dibrief-ig',1),(546,561,.46,'digi-kh1',0),(561,566,.55,'gino-popup-tees',0),(566,572,.66,'gino-newpack-gpc',0),(572,579,.80,'bama-tbp',0),
 (653,658,.38,'flava-b',0),(658,664,.47,'bama-unitecol',0),(664,670,.55,'gino-popup-lagos',0),(670,675,.63,'nowpost-golden',1),(675,680,.73,'leap-register',1),(680,687,.86,'edo-9',2)]
@functools.lru_cache(None)
def pic(k,w,h): return cover(fish if k=='@fish' else M(k),w,h)
strips=[(215,232,0,Ei),(221,232,1,Ei),(226,232,2,Ei),(322,339,0,None),(328,339,1,None),(334,339,2,None)]
flash={94:1,95:.6,96:.25,182:.92,183:.35,232:.95,233:.4,245:.25,246:.6,247:.3,256:.6,257:.25,268:.6,269:.25,317:.3,339:.25,687:.5}
strobe={199:D,200:C,201:D,202:D,203:C,520:O,521:Nn,522:Nn,523:O,524:Nn}
sig=Image.open(R+'sig.png'); s=np.asarray(sig).astype(float); order,al=s[...,0],s[...,3]
def signature(w,col,prog=1.0,cv=None):
    a=al if prog>=1 else al*np.clip((prog*262-order)/5,0,1); m=Image.fromarray(a.astype('uint8')).resize((w,int(w*533/994)),Image.LANCZOS); return Image.new('RGB',m.size,col),m
import glob
from fontTools.ttLib import TTFont
def font(src,out): f=TTFont(R+'assets/fonts/'+src); f.flavor=None; f.save(out); return out
big=font('bsd-900.woff2','/tmp/rl/b.ttf'); body=font('hg-600.woff2','/tmp/rl/h.ttf'); f1=ImageFont.truetype(body,46); f2=ImageFont.truetype(body,64)
def intro(n):
    # flicker through the palette on the template's strobe frames, write on cream, swap colours on the title beat
    pal={2:GOLD,4:FOREST,6:(110,31,42),8:GOLD,10:FOREST}
    bg=pal.get(n,CREAM); ink=FOREST
    if n>=57: bg,ink=FOREST,CREAM
    im=Image.new('RGB',(W,H),bg)
    if n>=11:
        t=min(1,(n-11)/40); w=int(880*(1+.05*n/93)); c,m=signature(w,ink,t*t*(3-2*t)*.5+t*.5 if t<1 else 1); im.paste(c,((W-w)//2-10,930-m.height//2),m)
    return im
def lum(im,box): return np.asarray(im.crop(box).convert('L').resize((8,4))).mean()
def tag(t,bg,fg,ang):
    f=ImageFont.truetype(big,58); w=int(f.getlength(t)); i=Image.new('RGBA',((w+60)*2,104*2),(0,0,0,0)); f=ImageFont.truetype(big,116); d=ImageDraw.Draw(i)
    d.rectangle((8+8,8+8,(w+44)*2+8,84*2+8),fill=(0,0,0,70)); d.rectangle((8,8,(w+44)*2,84*2),fill=bg+(255,)); d.text((8+((w+44)*2-8)//2,8+(84*2-8)//2+4),t,font=f,fill=fg+(255,),anchor='mm')
    return i.rotate(ang,Image.BICUBIC,expand=True).resize((int(i.rotate(ang,expand=True).width/2),int(i.rotate(ang,expand=True).height/2)),Image.LANCZOS)
TAG1=tag('BYESOSA',CREAM,FOREST,2.5); TAG2=tag('IS LIVE',GOLD,FOREST,-2.5)
def frame(n):
    st,fn=[x for x in shots if x[0]<=n][-1]
    if n in strobe:
        g=strobe[n]; st={id(C):182,id(D):201,id(Nn):482,id(O):522}[id(g)]; fn=g
    if fn is None:
        im=Image.new('RGB',(W,H),FOREST); k=n-687; c,m=signature(760,CREAM,min(1,.12+k/22)); im.paste(c,(160,640),m)
        if k>=14:
            d=ImageDraw.Draw(im); a=min(1,(k-14)/6); d.text((W//2,1190+int(14*(1-a))),'byesosa.com',font=f2,fill=tuple(int(FOREST[i]+(GOLD[i]-FOREST[i])*a) for i in range(3)),anchor='mm')
    else:
        im=intro(n) if n<94 else fn(max(0,n-st)).copy()
        for a,b,x,src in strips:
            if a<=n<b:
                full=src if src else red(0); w,h=246,1180; x0=[72,372,672][x]; y0=370; t=full.crop((x0,y0,x0+w,y0+h))
                if n==a: t=Image.blend(t,Image.new('RGB',t.size,CREAM),.85)
                im.paste(t,(x0,y0))
        for a,b,w,k,fl in win:
            if a<=n<b:
                e=min(1,(n-a+1)/3); w2=int(W*w*(.93+.07*e)); h2=int(w2*1.25); t=pic(k,w2,h2) if e>=1 else pic(k,int(W*w),int(W*w*1.25)).resize((w2,h2))
                if fl and n-a<fl: t=Image.new('RGB',t.size,CREAM)
                elif fl and n-a<fl+1: t=Image.blend(t,Image.new('RGB',t.size,CREAM),.45)
                im.paste(t,((W-w2)//2,(H-h2)//2-20))
        if n in(93,95,96): im=im.resize((36 if n!=96 else 90,H)).resize((W,H),Image.BICUBIC)
        if False:
            p=1 if n>=50 else .3+.7*(n-42)/8; c,m=signature(800,(255,214,92) if n<57 else (255,250,240),p); im.paste(c,(120,330),m)
    if n in flash: im=Image.blend(im,Image.new('RGB',(W,H),CREAM),flash[n])
    if 95<=n<687:
        for t,x,right in((TAG1,60,0),(TAG2,936,1)): im.paste(t,(x-(t.width if right else 0),940-t.height//2),t)
    return im
if __name__=='__main__':
    out='/home/claude/byesosa-is-live.mp4'
    p=sp.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r','30','-i','-','-i','/tmp/rl/ref.mp4','-map','0:v','-map','1:a','-af',f'apad=whole_dur={N/30}','-t',str(N/30),'-c:v','libx264','-preset','veryfast','-crf','17','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-c:a','aac','-b:a','256k','-movflags','+faststart',out],stdin=sp.PIPE)
    for n in range(N): p.stdin.write(frame(n).tobytes())
    p.stdin.close(); print(p.wait())
