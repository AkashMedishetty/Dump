import sys, time, random; sys.path.insert(0, '.')
from phe3d.core import *
from phe3d import finish as FX
SPP=int(sys.argv[1]) if len(sys.argv)>1 else 24; PCT=int(sys.argv[2]) if len(sys.argv)>2 else 50
sc=reset(); setup(1080,1920,SPP,PCT,blur=False,view='Raw'); random.seed(3)
panel=anodised('panel','#08080C',.34,.17); metal=anodised('metal','#3A3A44',.26,.12,metal=1.,streak=(1,1,10)); dark=anodised('dark','#050507',.5,.12)
keym=principled('key','#0C0C12',rough=.55,spec=.4,bump=(90,.08,.01)); rub=principled('rub','#060608',rough=.7,spec=.3)
steel=principled('steel','#8C8C98',rough=.16,metal=1.); dustm=principled('dust','#9A93A8',rough=.9)
rbox('panel',74,52,2,.18,panel,loc=(0,4,-1))
for x in (-9.6,9.6): rbox('seam',.07,52,.3,.03,rub,loc=(x,4,-.1))
# --- the GO button
lathe('bezel',[(1.72,-.4),(1.72,.16),(1.80,.27),(1.98,.30),(2.14,.24),(2.24,.0)],steel)
lathe('collar',[(2.24,.0),(2.30,.05),(2.62,.05),(2.70,-.02)],dark)
glow=emission('gap','#2B6BFF',34); lathe('gap',[(1.56,.03),(1.70,.03)],glow)
prof=[(0,.66)]+[(1.25*math.sin(a)/math.sin(.5),.66-.055*(1-math.cos(a*1.0))/(1-math.cos(.5))) for a in np.linspace(.05,.5,12)]+[(1.25+.27*math.sin(a),.605-.27+.27*math.cos(a)) for a in np.linspace(.15,math.pi/2,10)]+[(1.52,-.2)]
cap=lathe('cap',prof,lit_cap('cap','#1A4BE8',2.5,.10,1.52),seg=128)
text('GO',.92,emission('go','#DCE9FF',7),(0,-.02,.672),face='AnekLatin-ExpandedSemiBold')
# --- keys, faders, encoders
leg=[emission('l1','#C9B8FF',1.3),emission('l2','#FF6A3D',2.6),emission('l3','#FF3DB8',2.2)]
words=['STBY','BACK','CUE','TRK','AUX','DBO','SEL','REC','FOH','LX','SND','VID','FLY','HOUSE','TABS','PYRO']
k=0
for j in range(7):
    for i in range(-4,5):
        x=i*2.02; y=-3.9+j*2.02
        if abs(x)<3.0 and abs(y)<3.0: continue
        rbox('k',1.62,1.62,.62,.13,keym,loc=(x,y,.27)); w=words[k%len(words)]; k+=1
        text(w,.34,leg[0] if k%9 else leg[1 if k%2 else 2],(x,y+.0,.585),face='AnekLatin-CondensedSemiBold')
for i in range(8):
    x=-13.2-(i%4)*2.7 if i<4 else 13.2+(i-4)*2.7
    rbox('slot',.26,15,.1,.04,rub,loc=(x,3,.02)); y=random.uniform(-2,8)
    rbox('fc',1.25,2.5,.95,.22,dark,loc=(x,y,.85)); rbox('fl',1.27,.09,.97,.02,emission('fl%d'%i,'#E9E2FF',.9),loc=(x,y,.85))
for i in range(5): knurl('enc',1.0,1.5,metal,n=44,rows=16,depth=.05,loc=(-8+i*4,13.2,0)); lathe('er',[(1.15,.02),(1.3,.02)],emission('er%d'%i,['#7A3CFF','#FF3DB8','#2B6BFF','#7A3CFF','#FF7A3D'][i],9),loc=(-8+i*4,13.2,0))
# --- displays
for x in (-5.4,5.4):
    rbox('scr',9.4,5.0,.3,.1,rub,loc=(x,18.2,.4)); 
    for r in range(6):
        for c in range(5):
            if random.random()<.8: rbox('bar',random.uniform(.5,1.5),.26,.02,.01,emission('b',random.choice(['#6C37FF','#6C37FF','#FF3DB8','#3F7BFF']),random.uniform(1.5,5)),loc=(x-3.7+c*1.8,16.3+r*.72,.57))
# --- desk lamp: the one warm thing in the room
warm='#FF9A4A'; tube('neck',[(16.5+ -5.5*math.sin(a),19,8-8*math.cos(a)) for a in np.linspace(0,2.0,40)],.22,rub); 
hood=empty('hood',(11.4,18.6,10.9)); lathe('h',[(0,.9),(.8,.9),(1.0,.6),(1.05,-1.2),(.95,-1.2),(.9,.5)],dark,parent=hood); lathe('hb',[(0,-.6),(.86,-.6)],emission('hb',warm,60),parent=hood)
area('lamp',(11.0,18,9.4),(4.5,9.5,0),1.2,1500,warm,spread=100)
# --- arena behind: only out-of-focus light
for i in range(46):
    ball('bk',random.uniform(.25,.6),emission('bk%d'%i,random.choice(['#7A3CFF','#7A3CFF','#FF3DB8','#2B6BFF','#FF9A4A']),random.uniform(10,46)),(random.uniform(-60,60),random.uniform(110,170),random.uniform(6,70)),seg=16)
# --- light
area('rimV',(-16,30,12),(0,2,0),26,5200,'#6A2BFF',size_y=3); area('rimM',(-30,-2,9),(0,0,0),20,1500,'#FF2FA8',size_y=2); area('top',(8,-16,26),(0,0,0),3,520,'#5B6BFF')
world('#05030C',None,.25)
dust(900,(-11,11,-6,9),dustm,(.008,.024),2,z=lambda x,y: None if (x*x+y*y<2.35**2 and x*x+y*y>1.45**2) else (.655 if x*x+y*y<1.4**2 else .02))
cam=camera(); look(cam,(-3.6,-14.4,8.2),(.15,2.3,.6),roll=-8,lens=70,fstop=.085,focus=(0,-.6,.66))
t=time.time(); shoot('/opt/phe/work/go.exr'); print('T',round(time.time()-t,1))
a=FX.load('/opt/phe/work/go.exr'); print('range',a.min(),np.percentile(a,[50,90,99,99.9])); FX.save('/opt/phe/work/go.png',FX.finish(a,1,grain_amt=.009,bloom=.10,ev=-.15))
