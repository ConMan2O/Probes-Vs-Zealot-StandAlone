"""python preview.py out.png : contact sheet of the nine-slice panels"""
from icons import rd
from panels import OUT as O
from sdf import png
import numpy as np,sys
s=np.zeros((900,1500,3))+[.16,.2,.18]
def place(n,x,y,w,h,b):
    q=rd(O/(n+".png"));H,W=q.shape[:2]
    f=lambda S,s_:np.concatenate([np.arange(b),np.linspace(b,S-b-1,s_-2*b),np.arange(S-b,S)]).astype(int)
    q=q[f(H,h)][:,f(W,w)]; s[y:y+h,x:x+w]=s[y:y+h,x:x+w]*(1-q[...,3:])+q[...,:3]*q[...,3:]
place("console_probe",10,10,640,300,60);place("console_hunter",670,10,640,300,60);place("top_probe",10,320,500,90,40)
t=rd(O.parent/"Icons/chrono.png").reshape(128,2,128,2,3).mean((1,3))
for i,n in enumerate(["slot","slot_hover","slot_on","slot_off","slot_empty","slot_down"]):
    if n!="slot_empty":s[430:558,10+i*140:138+i*140]=t
    place(n,10+i*140,430,128,128,30)
for i,n in enumerate(["btn","btn_hover","btn_down","btn_on","btn_off","btn_red","btn_red_hover"]): place(n,10+(i%4)*310,580+90*(i//4),300,80,30)
place("tip",900,420,300,140,24);place("well",1220,420,200,140,24);place("menu",1320,20,170,380,40)
q=rd(O/"logo.png"); h,w=q.shape[:2]; q=q[:h//2*2,:w//2*2].reshape(h//2,2,w//2,2,4).mean((1,3))[10:140,:1480]; h,w=q.shape[:2]
s[765:765+h,10:10+w]=s[765:765+h,10:10+w]*(1-q[...,3:])+q[...,:3]*q[...,3:]
png(sys.argv[1],s)
