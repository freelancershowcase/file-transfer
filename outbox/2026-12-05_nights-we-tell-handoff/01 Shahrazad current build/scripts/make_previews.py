from PIL import Image, ImageDraw, ImageFont
R='/home/claude/work/r8'; S='/home/claude/file-transfer/inbox/2026-12-05_j---the-nights-we-tell---game-development/05 Shahrazad - Character Assets/02 Character Sheets/'
O='/home/claude/work/previews/'
F=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',22)
ims=[Image.open(f'{R}/body_{v}.png').convert('RGB') for v in ['front','profile','back','threeq']]
W=1600; r=Image.open(S+'Shahrazad-Full-Body-Turnaround.png').convert('RGB'); r=r.resize((W,int(r.height*W/r.width)))
c=Image.new('RGB',(W,r.height+1040),(70,64,64)); c.paste(r,(0,0)); d=ImageDraw.Draw(c)
for i,(im,l) in enumerate(zip(ims,['Front','Profile','Back','Three-quarter'])):
    c.paste(im,(i*400,r.height)); d.text((i*400+12,r.height+1008),l,fill=(235,225,220),font=F)
d.text((12,r.height+8),'v02 fixed - Blender render',fill=(255,240,200),font=F); c.save(O+'Shahrazad-v02-fixed-Full-Body-vs-Sheet.png')
order=['front','threeq','profile','right34','rightprof','back']
ims=[Image.open(f'{R}/head_{v}.png').convert('RGB').crop((60,0,540,480)).resize((512,512)) for v in order]
g=Image.new('RGB',(1536,1024))
for i,im in enumerate(ims): g.paste(im,((i%3)*512,(i//3)*512))
ref=Image.open(S+'Shahrazad-Head-Turnaround-v01.png').convert('RGB').resize((1536,1024))
o=Image.new('RGB',(1536,2048)); o.paste(ref,(0,0)); o.paste(g,(0,1024)); o.save(O+'Shahrazad-v02-fixed-Head-vs-Sheet.png')
ims=[Image.open(f'{R}/hair/head_{v}.png').convert('RGB').crop((60,0,540,480)).resize((384,384)) for v in ['front','threeq','profile','back']]
g=Image.new('RGB',(1536,384))
for i,im in enumerate(ims): g.paste(im,(i*384,0))
ref=Image.open(S+'Shahrazad-Loose-Hair-Turnaround.png').convert('RGB').resize((1536,1024))
o=Image.new('RGB',(1536,1408)); o.paste(ref,(0,0)); o.paste(g,(0,1024)); o.save(O+'Shahrazad-v02-fixed-Loose-Hair-vs-Sheet.png')
b=Image.open('/home/claude/work/r0/body_front.png').convert('RGB'); a=Image.open(f'{R}/body_front.png').convert('RGB')
o=Image.new('RGB',(800,1040),(70,64,64)); o.paste(b,(0,0)); o.paste(a,(400,0)); d=ImageDraw.Draw(o)
d.text((12,1008),'v02 as delivered',fill=(235,225,220),font=F); d.text((412,1008),'v02 fixed',fill=(255,240,200),font=F)
o.save(O+'Shahrazad-v02-Before-After.png')
