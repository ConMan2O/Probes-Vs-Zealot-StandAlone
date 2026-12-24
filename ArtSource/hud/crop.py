import sys; from icons import rd; from sdf import png
a=sys.argv; x,y,w,h=map(int,a[3:7]); png(a[2],rd(a[1])[y:y+h,x:x+w])
