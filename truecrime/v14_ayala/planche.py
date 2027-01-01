import sys,glob
from PIL import Image
# planche.py préfixe colonnes largeur t1,t2,... sortie
p,c,w,ts,out=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),sys.argv[4].split(','),sys.argv[5]
I=[Image.open(f'{p}_{t}.jpg') for t in ts]; h=I[0].height*w//I[0].width; r=-(-len(I)//c); S=Image.new('RGB',(w*c,h*r))
for i,m in enumerate(I): S.paste(m.resize((w,h),Image.LANCZOS),((i%c)*w,(i//c)*h))
S.save(out)
