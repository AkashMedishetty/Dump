import cv2, numpy as np, glob, os, sys
F=sorted(glob.glob('/opt/phe/cache/ph/hdri/*_4k.hdr')); W=900; H=450; T=[]
for f in F:
    A=cv2.imread(f,cv2.IMREAD_UNCHANGED).astype(np.float32); A=cv2.resize(A,(W,H),interpolation=cv2.INTER_AREA); k=.45/np.median(A[H//4:H//2].max(2)); B=A*k; B=np.clip(B/(1+B*.35),0,1)**(1/2.2)*255; B=B.astype(np.uint8); cv2.putText(B,os.path.basename(f)[:-7],(10,26),cv2.FONT_HERSHEY_SIMPLEX,.8,(255,255,255),2); T.append(B)
c=3; r=(len(T)+c-1)//c; S=np.zeros((r*(H+6),c*(W+6),3),np.uint8)
for i,t in enumerate(T): y,x=i//c*(H+6),i%c*(W+6); S[y:y+H,x:x+W]=t
cv2.imwrite('/tmp/claude-0/s/816789538416/scratchpad/drop/skies.jpg',S,[1,86]); print(S.shape,len(T))
