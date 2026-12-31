import pickle,sys
from PIL import Image,ImageDraw,ImageFont
ft=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',22)
def sheet(items,out,cols=2,sc=1):
    R=(len(items)+cols-1)//cols; im=Image.new('RGB',(cols*660+20,R*530+20),'#22262b'); d=ImageDraw.Draw(im)
    for i,(n,c) in enumerate(items):
        x,y=20+(i%cols)*660,(i//cols)*530+10; d.text((x,y+6),c,font=ft,fill='white'); im.paste(Image.open(n+'.png'),(x,y+40))
    if sc!=1: im=im.resize((int(im.width*sc),int(im.height*sc)),Image.LANCZOS)
    im.save(out)
if __name__=='__main__':
    P=[p for p in pickle.load(open('P.pkl','rb')) if not p[0].startswith('zz')]
    sheet(P[:12],'r1.png',3,.8); sheet(P[12:],'r2.png',3,.8)
