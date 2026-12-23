"""python3 row.py <folder> <out.jpg> <cell width> <columns> <frames,comma>"""
import sys; from PIL import Image
d,o,w,c,fs=sys.argv[1],sys.argv[2],int(sys.argv[3]),int(sys.argv[4]),[int(x) for x in sys.argv[5].split(',')]
h=w*16//9; r=-(-len(fs)//c); im=Image.new('RGB',(c*(w+6),r*(h+6)))
for i,f in enumerate(fs):
    try: im.paste(Image.open('%s/%04d.jpg'%(d,f)).convert('RGB').resize((w,h),Image.LANCZOS),((i%c)*(w+6),(i//c)*(h+6)))
    except FileNotFoundError: pass
im.save(o,quality=88); print(im.size)
