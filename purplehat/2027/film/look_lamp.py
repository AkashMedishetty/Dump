import sys, time, random; sys.path.insert(0, '.')
from phe3d.stage import *
from phe3d import finish as FX
SPP=int(sys.argv[1]) if len(sys.argv)>1 else 16; PCT=int(sys.argv[2]) if len(sys.argv)>2 else 40; OPEN=float(sys.argv[3]) if len(sys.argv)>3 else .42
sc=reset(); setup(1080,1920,SPP,PCT,blur=False,view='Raw',bounces=7); random.seed(4)
M=kit_mats()
hero=Lamp(M,loc=(0,0,0),scale=.2,hero=True); hero.optics(M,'#FFB46A',90); hero.iris.set(OPEN)
eye=(.10,-2.9,-1.02); hero.aim(eye)
# the rest of the row, asleep
tm=principled('trussm','#5A5A66',rough=.33,metal=1.); tr=truss_module(tm,.42)
truss(tr,(-7,0,.24),(7,0,.24)); truss(tr,(-7,3.2,.24),(7,3.2,.24)); truss(tr,(-7,6.4,.34),(7,6.4,.34))
cols=['#6A2BFF','#FF2FA8','#2B6BFF','#6A2BFF','#FF2FA8']
k=0
for row,(y,zz) in enumerate([(0,0),(3.2,0),(6.4,.1)]):
    for i in range(-4,5):
        if row==0 and i==0: continue
        l=Lamp(M,loc=(i*1.25+(0 if row%2==0 else .6),y,zz),scale=.2); l.set(random.uniform(-.25,.25)+(math.pi if row else 0)*0,random.uniform(.05,.30)); k+=1
        if row>0:
            c=cols[k%5]; m=beam_mat('bm%d'%k,c,random.uniform(.35,.8),8,.18,1.1,core=2.6,fall=1.6); l.beam(m,.85,8,r0=.88)
            d=lathe('d',[(0,0),(.9,0)],nolight(emission('ld',c,9)),seg=32,parent=l.head); d.location.z=1.9
world('#04020A',None,.4)
area('rimV',(-2.6,1.6,-.2),(0,0,-.6),1.2,150,'#6A2BFF',size_y=.35); area('rimM',(2.2,1.2,-1.4),(0,0,-.65),.9,70,'#FF2FA8',size_y=.3)
area('boxL',(-1.35,-1.5,-.35),(0,-.2,-.68),.16,16,'#5A4BFF',size_y=1.5); area('boxR',(1.25,-1.25,-.9),(0,-.2,-.72),.12,9,'#FF3DA8',size_y=1.3); area('topB',(.1,-.9,.75),(0,-.1,-.5),1.3,9,'#3F6BFF',size_y=.16)
area('iris',(-.42,-1.05,-.30),(0,-.2,-.70),.10,2.2,'#A8B8FF')
cam=camera(); look(cam,eye,(0,0,-.62),roll=-5,lens=72,fstop=1.1,focus=(0,-.35,-.70))
t=time.time(); shoot('/opt/phe/work/lamp.exr',z=True); print('T',round(time.time()-t,1))
a=FX.load('/opt/phe/work/lamp.exr'); FX.save('/opt/phe/work/lamp.png',FX.finish(a,1,grain_amt=.009))
