"""Video corto del tour: paneos suaves sobre los panoramas 4K. 1920x1080, 30 fps, sin audio."""
import cv2, numpy as np, subprocess, math, sys
F='/home/claude/tour/final/'; W,H=1920,1080; FPS=30
C=[('sala-dia',-8,44,-5,-8,84,78,4.4),('cocina-dia',-172,-128,-8,-8,84,80,3.8),('cuarto-dia',30,74,-7,-8,82,78,3.8),('bano-dia',-164,-122,-6,-8,80,78,3.2),('terraza-dia',-34,4,-5,-5,88,82,3.6),('terraza-noche',4,34,-5,-4,82,86,4.2),('sala-noche',40,8,-6,-6,80,84,3.6)]
X=int(.55*FPS); y,x=np.mgrid[0:H,0:W].astype(np.float32); x=(x+.5)/W*2-1; y=1-(y+.5)/H*2
def fr(im,lon,lat,fov):
    h,w=im.shape[:2]; tx=math.tan(math.radians(fov/2)); ty=tx*H/W; dx=x*tx; dy=y*ty; c,s=math.cos(math.radians(lat)),math.sin(math.radians(lat)); Y=dy*c+s; Z=c-dy*s
    lo=np.arctan2(dx,Z)+math.radians(lon); la=np.arctan2(Y,np.sqrt(dx*dx+Z*Z)); u=((lo/(2*math.pi)+.5)%1)*w-.5; v=(.5-la/math.pi)*h-.5
    return cv2.remap(im,u.astype(np.float32),v.astype(np.float32),cv2.INTER_CUBIC,borderMode=cv2.BORDER_WRAP)
p=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-c:v','libx264','-preset','medium','-crf','20','-pix_fmt','yuv420p','-colorspace','bt709','-movflags','+faststart',sys.argv[1]],stdin=subprocess.PIPE)
tail=None
for k,(n,a0,a1,b0,b1,f0,f1,d) in enumerate(C):
    im=cv2.cvtColor(cv2.imread(F+n+'.png'),cv2.COLOR_BGR2RGB); N=int(d*FPS)+X; new=[]
    for i in range(N):
        t=i/(N-1); g=fr(im,a0+(a1-a0)*t,b0+(b1-b0)*t,f0+(f1-f0)*t)
        if tail and i<X: q=(i+1)/(X+1); q=q*q*(3-2*q); g=cv2.addWeighted(tail[i],1-q,g,q,0)
        if i>=N-X and k<len(C)-1: new.append(g)
        else: p.stdin.write(g.tobytes())
    tail=new
p.stdin.close(); p.wait(); print('video listo')
