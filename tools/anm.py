"""Pictures inside the animation files (anmNNNN.dat).  python tools/anm.py out.png file...  -> overview
File: u32 number of animations, then from 0x10 one block after another: u32 size, u32 id, 8 x u16 counts ([2] palettes, [3] textures, [4] parts),
9 x u32 offsets from the block ([3] palettes: u32 offset, u16 colours, ..; [4] textures: u32 offset, u16 w, u16 h, u8 bpp, .., .., u8 swizzled; [5] parts: 8 x u16 texture, palette, .., .., x, y, w, h)."""
import glob,struct,sys,os
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); import txp, numpy as np
from PIL import Image,ImageDraw
def anims(b):
    n=struct.unpack_from('<I',b,0)[0]; o=0x10
    for k in range(n):
        size,aid=struct.unpack_from('<II',b,o); c=struct.unpack_from('<8H',b,o+8); p=struct.unpack_from('<9I',b,o+24)
        yield k,o,size,aid,c,p; o+=size
def texs(b):
    for k,o,size,aid,c,p in anims(b):
        np_,nt=c[2],c[3]; pal=[struct.unpack_from('<II',b,o+p[3]+8*i) for i in range(np_)]; tex=[struct.unpack_from('<IHHBBBB',b,o+p[4]+12*i) for i in range(nt)]
        yield k,o,size,aid,c,p,pal,tex
def pic(b,o,t,pal):
    off,w,h,bpp,x,y,s=t; q=b[o+off:o+off+w*h*bpp//8]
    if s: q=txp.unswizzle(q,w*bpp//8,h)
    a=np.frombuffer(q,np.uint8)
    if bpp==4: a=np.stack([a&15,a>>4],1).ravel()
    P=np.frombuffer(b[o+pal[0]:o+pal[0]+pal[1]*4],np.uint8).reshape(-1,4); return Image.fromarray(P[a.reshape(h,w)%len(P)],'RGBA')
def replace(b,k,i,pi,im):
    """new file with texture i of animation k drawn from im; keeps the palette pi, touches only pixels that changed"""
    _,o,size,aid,c,p,pal,tex=list(texs(b))[k]; off,w,h,bpp,x,y,s=tex[i]; old=pic(b,o,tex[i],pal[pi]); assert bpp==8 and old.size==im.size
    q=b[o+off:o+off+w*h]; q=txp.unswizzle(q,w,h) if s else q; a=np.frombuffer(q,np.uint8).copy(); P=np.frombuffer(b[o+pal[pi][0]:o+pal[pi][0]+1024],np.uint8).reshape(-1,4).astype(int)
    n=np.asarray(im.convert('RGBA')).reshape(-1,4).astype(int); r=np.asarray(old).reshape(-1,4).astype(int); ch=np.nonzero(np.abs(n-r).max(1)>0)[0]; pre=lambda v:np.concatenate([v[...,:3]*v[...,3:]//255,v[...,3:]],-1)
    PP=pre(P)
    for z in range(0,len(ch),4096): j=ch[z:z+4096]; a[j]=((pre(n[j])[:,None]-PP[None])**2).sum(2).argmin(1)
    d=a.tobytes(); d=txp.unswizzle(d,w,h,inv=True) if s else d; assert len(d)==w*h; out=bytearray(b); out[o+off:o+off+w*h]=d; return bytes(out)
if __name__=='__main__':
    S=Image.new('RGB',(1600,6000),(70,90,70)); D=ImageDraw.Draw(S); x=y=hh=0
    for f in sys.argv[2:]:
        b=open(f,'rb').read()
        for k,o,size,aid,c,p,pal,tex in texs(b):
            print(os.path.basename(f),k,hex(o),hex(size),hex(aid),c,[hex(v) for v in p],[(hex(a),z) for a,z in pal],[(hex(t[0]),)+t[1:] for t in tex])
            for i,t in enumerate(tex):
                for j in range(len(pal)) if len(pal)<=3 else [min(i,len(pal)-1)]:
                    im=pic(b,o,t,pal[j])
                    if x+im.width>1600: x=0;y+=hh+14;hh=0
                    S.paste(im,(x,y+12),im); D.text((x,y),'%s/%d t%d p%d'%(os.path.basename(f)[3:7],k,i,j),fill=(255,255,0)); x+=im.width+4; hh=max(hh,im.height)
    S.crop((0,0,1600,min(6000,y+hh+14))).save(sys.argv[1])
