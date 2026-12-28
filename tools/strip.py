import sys; from PIL import Image
ims=[Image.open(f) for f in sys.argv[2:]]; w=Image.new('RGB',(sum(i.width for i in ims),ims[0].height)); x=0
for i in ims: w.paste(i,(x,0)); x+=i.width
w.save(sys.argv[1])
