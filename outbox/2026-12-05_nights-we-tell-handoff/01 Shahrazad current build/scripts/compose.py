import sys
from PIL import Image, ImageDraw
# usage: compose.py out.png ref.png render1 render2 ...  (ref on top row, renders bottom row)
out, ref, *rs = sys.argv[1:]
ims=[Image.open(r).convert('RGB') for r in rs]
h=ims[0].height; W=sum(i.width for i in ims)
R=Image.open(ref).convert('RGB'); R=R.resize((W, int(R.height*W/R.width)))
c=Image.new('RGB',(W,R.height+h),(60,60,60)); c.paste(R,(0,0)); x=0
for i in ims: c.paste(i,(x,R.height)); x+=i.width
c.save(out)
