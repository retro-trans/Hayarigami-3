import sys,glob,os; sys.path.insert(0,'tools'); import art,txp
from PIL import Image
# round trip through the game's format, 2x
N=sys.argv[2:]; H=[Image.open('work/art/en/%s.png'%n).height for n in N]; S=Image.new('RGB',(1440,sum(h*3//2*2//2+4 for h in H))); y=0
for n in N:
    old=open('work/source/unpacked/DATA.DAT/%s.txp'%n,'rb').read(); i=txp.decode(art.encode(Image.open('work/art/en/%s.png'%n),old)).convert('RGB')
    o=txp.decode(old).convert('RGB'); k=1.5; S.paste(o.resize((720,int(o.height*k)),Image.LANCZOS),(0,y)); S.paste(i.resize((720,int(i.height*k)),Image.LANCZOS),(720,y)); y+=int(i.height*k)+4
S.crop((0,0,1440,y)).save(sys.argv[1])
