import sys, time, random; sys.path.insert(0, '.')
from phe3d.stage import *
from phe3d import finish as FX
SPP=int(sys.argv[1]) if len(sys.argv)>1 else 12; PCT=int(sys.argv[2]) if len(sys.argv)>2 else 40
sc=reset(); setup(1080,1920,SPP,PCT,blur=False,view='Raw',bounces=5); random.seed(7); sc.cycles.transparent_max_bounces=48
t0=time.time(); M=kit_mats()
cloth=principled('cloth','#0E0C16',rough=.8,bump=(160,.35,.004)); scr=screen_mat('/opt/phe/work/phone.png',1.5)
kinds=[person(s,p,[cloth,M['screen'],scr],.0115) for s,p in [(1,'up'),(2,'up'),(3,'fist'),(4,'one'),(5,'phone'),(6,'phone2'),(7,'phone'),(8,'clap'),(9,'rest'),(10,'one'),(11,'up'),(12,'fist'),(13,'rest'),(14,'phone'),(15,'one'),(16,'up'),(17,'clap'),(18,'phone2')]]
for k in kinds: k.location=(0,0,-300)
print('people',round(time.time()-t0,1),flush=True)
# audience: standing floor, denser near the stage; stage edge at y=0, audience at y<0
rr=np.random.default_rng(3); spots=[]
for i in range(26):
    y=-1.6-i*.82
    for x in np.arange(-17,17,.62):
        if rr.random()<.93: spots.append((x+rr.uniform(-.17,.17)+(i%2)*.31,y+rr.uniform(-.2,.2),0))
crowd(kinds,spots,11); print('crowd',len(spots))
# stage
rbox('deck',26,14,1.2,.03,principled('deckm','#060608',rough=.35,spec=.5),loc=(0,7,.61)); fl=wet_floor('sfl',25.8,scale=.5); fl.location=(0,7+6.0,1.212); fl.scale=(1,.55,1); fl.location.y=7.2
tm=principled('trussm','#6A6A78',rough=.33,metal=1.); tr=truss_module(tm,.52)
for y,z in ((1.5,11.5),(5.5,12.2),(9.5,11.2),(12.8,10.0)): truss(tr,(-13,y,z),(13,y,z))
for x in (-13,13): truss(tr,(x,1.5,0),(x,1.5,11.5)); truss(tr,(x,12.8,0),(x,12.8,11))
# led wall
led=bpy.data.materials.new('led'); led.use_nodes=True; nt=led.node_tree; nt.nodes.clear(); N,K=nt.nodes.new,nt.links.new
g=N('ShaderNodeNewGeometry'); sp=N('ShaderNodeSeparateXYZ'); K(g.outputs['Position'],sp.inputs[0]); mr=N('ShaderNodeMapRange'); mr.inputs[1].default_value=1.2; mr.inputs[2].default_value=9; K(sp.outputs[2],mr.inputs[0]); rp=N('ShaderNodeValToRGB'); K(mr.outputs[0],rp.inputs[0])
cr=rp.color_ramp; cr.elements[0].color=(*lin('#FF2FA8'),1); cr.elements[1].color=(*lin('#1B0B6B'),1); e_=cr.elements.new(.35); e_.color=(*lin('#6A2BFF'),1)
em=N('ShaderNodeEmission'); em.inputs[1].default_value=1.15; K(rp.outputs[0],em.inputs[0]); o=N('ShaderNodeOutputMaterial'); K(em.outputs[0],o.inputs[0])
mesh_obj('wall',[(-9,13,1.2),(9,13,1.2),(9,13,8.8),(-9,13,8.8)],[(0,1,2,3)],led,smooth=False)
# lamps and beams: a fan from the back truss, a crown from the front, floor units kicking up
cols=['#5A2BFF','#7A3CFF','#FF2FA8','#2B6BFF']; bms={}
def B(c,p,L,r1):
    k=(c,p,L,r1)
    if k not in bms: bms[k]=beam_mat('b%d'%len(bms),c,p,L/.2,.9,r1/.2,core=2.3,fall=1.1,hot=.5)
    return bms[k]
n=0
def lamp(x,y,z,tgt,c,p=1.0,L=20,r1=.9,stand=False,w=700):
    global n
    l=Lamp(M,loc=(x,y,z),scale=.2,stand=stand); l.aim(tgt); l.beam(B(c,p,L,r1),r1,L); d=lathe('d',[(0,0),(.9,0)],lens[c],seg=20,parent=l.head); d.location.z=1.92; n+=1
    if w: l.spot(c,w,6.5,.35)
    return l
lens={c:nolight(emission('ln'+c,c,26)) for c in cols+['#FFB46A']}
for i in range(13): x=-12+i*2; lamp(x,12.8,9.7,(x*2.6,-16,1.0+4*abs(x)/12),cols[0 if i%2 else 1],1.5,30,1.7,w=900)
for i in range(11): x=-11+i*2.2; lamp(x,5.5,11.9,(x*.25,2+abs(x)*.3,1.2),cols[2],1.0,14,.8,w=500)
for i in range(9): x=-10+i*2.5; lamp(x,10.5,1.22,(x*2.2,2,18),cols[3],1.2,20,1.1,stand=True,w=0)
print('lamps',n,flush=True)
# haze glow low over the stage
world('#05030F',None,.35)
area('back',(0,12,6),(0,-10,1),14,3400,'#6A2BFF',size_y=5); area('wash',(0,3,11),(0,-6,0),16,2600,'#FF2FA8',size_y=1)
cam=camera(); look(cam,(-.55,-15.35,2.06),(-.2,4,4.4),roll=-4,lens=31,fstop=1.3,focus=(0,-9.5,1.8))
print('built',round(time.time()-t0,1),flush=True); t=time.time(); shoot('/opt/phe/work/arena.exr'); print('T',round(time.time()-t,1))
a=FX.load('/opt/phe/work/arena.exr'); print('range',np.percentile(a,[50,90,99,99.9])); FX.save('/opt/phe/work/arena.png',FX.finish(a,1,grain_amt=.009,bloom=.10,thr=1.1))
