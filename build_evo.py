#!/usr/bin/env python3
"""Build Self-Evolving urlriderlite AI with live self-updating URL persistence (#hash) in a QR code."""
import os, sys, zlib, zopfli.zlib, qrcode, subprocess
from qrcode.util import QRData, MODE_NUMBER, MODE_ALPHA_NUM, MODE_8BIT_BYTE

sys.set_int_max_str_digits(20000)

JS = (
"M.innerHTML='<canvas id=c style=position:fixed;inset:0;background:#111;touch-action:none>';"
"with(Math)with(c.getContext('2d')){"
"R=random;"
"D=_=>[[-60,60,300,80],[400,160,340,-20],[460,100,220,0],[900,160,320,-40],[1000,80,160,-20],[1400,160,420,-20]];"
"s=D();S=1;g=0;z=1;lt=dt=0;P=0;G=1;B=0;I0=0;"
"if(t=location.hash.slice(1)){t=t.split(',').map(v=>+v);[G,B]=t;I0=t.slice(2,12);if(t.length>12)for(P=1,s=[],j=12;j<t.length;j+=4)s.push(t.slice(j,j+4))}"
"F=_=>{t='#'+[G,B|0,...b[0].W.map(v=>v*99|0),...(P?s.flat():[])];try{history.replaceState(0,'',t)}catch{location.hash=t}};"
"N=t=>{t?t>1&&(G=1,B=I0=0):(b.sort((p,q)=>q.n-p.n),G++);T=J=0;tr=[];a=150;x=80;o=[];"
"for(j=40;j--;){W=[];for(k=10;k--;)W[k]=t?I0?I0[k]/99+(j&&R()<.3)*(R()-R()):R()-R():j<4?b[j].W[k]:b[R()*8|0].W[k]+(R()<.3)*(R()-R());o[j]={n:40,i:20,u:0,v:0,k:1,W,I:[],O:[]}}b=o;L=b[0];t!=1&&F()};"
"Z=(x,y,[X,Y,d,p])=>(H=x-X,U=y-Y,t=min(1,max(0,(H*d+U*p)/(d*d+p*p))),(H-=d*t)*H+(U-=p*t)*U);"
"K=(x,y,r,C)=>{fillStyle=C;beginPath();arc(x,y,r,0,7);fill()};"
"A=(x,y,X,Y,C)=>{strokeStyle=C;beginPath();moveTo(x,y);lineTo(X,Y);stroke()};"
"N(1);"
"(onresize=_=>(w=c.width=innerWidth,h=c.height=innerHeight,lineCap='round',lineWidth=2))();"
"oncontextmenu=_=>!1;"
"onwheel=t=>z=min(2,max(.4,z*(1-t.deltaY/1e3)));"
"onpointerup=_=>P&&F();"
"onpointerdown=onpointermove=t=>(e=t.buttons)&&(u=(t.x-w/2)/z+a,v=(t.y-h/2)/z+x,t.type[7]<'e'&&(X=u,q=v),d=u-X,p=v-q,e&2?(s=s.filter(o=>Z(u,v,o)>225),P=1):e&4?(a-=d,x-=p):d*d+p*p>25&&(s.push([X|0,q|0,d|0,p|0]),X=u,q=v,P=1));"
"onkeydown=t=>(k=t.which,k-32?k-70?k-78?k-82?k-67?k-90||(s.pop(),P=1,F()):(s=D(),P=0,N(2)):N(2):N():S^=7:g^=1);"
"V=_=>{C=0;for(r of b)if(r.k){C++;n=r.n;i=r.i;u=r.u;v=r.v;"
"for(j=2;j--;){n+=u*=.998;i+=v=v*.998+.24;f=0;"
"for(p=2;p--;)for(o of s)m=Z(n,i,o),m&&m<25&&(k=5/m**.5-1,n+=H*k,i+=U*k,k=(u*H+v*U)/m,k<0&&(d=U>2?.6:1,u=(u-k*H)*d,v=(v-k*U)*d),U<-1&&(f=1))}"
"W=r.W;I=r.I;I[0]=u/8;I[1]=v/8;"
"for(j=2;j--;){m=4e3;for(o of s)d=Z(n+35,i+(j?-35:25),o),d<m&&(m=d);I[2+j]=m**.5/32-1}"
"for(j=2;j--;){for(d=W[8+j],k=4;k--;)d+=I[k]*W[j*4+k];r.O[j]=tanh(d)}"
"u=min(8,u+r.O[0]*(f?.14:.02));f&&r.O[1]>0&&(v-=5.6);"
"r.n=n;r.i=i;r.u=u;r.v=v;B=max(B,n);r.k=i<340;"
"if(r.k&&(!L.k||n>L.n))L=r}"
"tr.push([L.n,L.i])>20&&tr.shift();"
"L.n>J?(J=L.n+3,T=0):T++;(!C||T>130)&&N()};"
"V();requestAnimationFrame(Y=t=>{"
"for(dt+=min(50,t-lt),lt=t;dt>15;dt-=16)for(l=g?0:S;l--;)V();"
"n=L.n;i=L.i;g||(a+=(n+99-a)*.2,x+=(min(220,i)-x)*.2);"
"clearRect(0,0,w,h);setTransform(z,0,0,z,w/2-a*z,h/2-x*z);"
"strokeStyle='#7af';beginPath();for([u,v,d,p]of s)moveTo(u,v),lineTo(u+d,v+p);stroke();"
"strokeStyle='#fc05';beginPath();for([u,v]of tr)lineTo(u,v);stroke();"
"A(B,-99,B,340,'#fc05');"
"for(r of b)r.k&&K(r.n,r.i,4,'#7af5');"
"for(j=2;j--;)A(n,i,u=n+35,v=i+(j?-35:25),'#7af5'),K(u,v,3,L.I[2+j]<0?'#4f8':'#f55');"
"K(n,i,5,'#fc0');setTransform(1,0,0,1,0,0);"
"fillText([G,B|0,C,S],9,19);"
"for(i=4;i--;){for(j=2;j--;)A(w-60,20+i*12,w-20,20+j*24,L.W[j*4+i]>0?'#4f8':'#f55'),i||K(w-20,20+j*24,4,L.O[j]>0?'#4f8':'#f55');K(w-60,20+i*12,4,L.I[i]>0?'#4f8':'#f55')}"
"requestAnimationFrame(Y)})}"
)

p = subprocess.run(["node", "--check"], input=JS, text=True, capture_output=True)
assert p.returncode == 0, f"Syntax error:\n{p.stderr}"

comp = zopfli.zlib.compress(JS.encode("utf-8"), numiterations=400)[2:-4]
assert zlib.decompress(comp, -15) == JS.encode("utf-8")

if comp[0] < 0x10:
    dec = str(int.from_bytes(b"\x10" + comp, "big"))
    hex_expr = "n.toString(16).slice(2)"
else:
    dec = str(int.from_bytes(comp, "big"))
    hex_expr = "n.toString(16)"

p1 = "DATA:TEXT/HTML"
p2 = ',<body id=M onload="R=Response;new R(new R(Uint8Array.from('
p3 = f"{hex_expr}.match(/../g),x=>'0x'+x)).body.pipeThrough(new DecompressionStream('deflate-raw'))).text().then(eval)\">"

segs = [(p1, MODE_ALPHA_NUM), (p2, MODE_8BIT_BYTE), (dec, MODE_NUMBER), (p3, MODE_8BIT_BYTE)]
url = "".join(t for t, _ in segs)

for ecc_name, ecc in [("L", qrcode.constants.ERROR_CORRECT_L), ("M", qrcode.constants.ERROR_CORRECT_M)]:
    q = qrcode.QRCode(error_correction=ecc, box_size=10, border=4)
    for t, m in segs:
        q.add_data(QRData(t.encode("utf-8"), mode=m))
    q.make(fit=True)
    mods = 17 + 4 * q.version
    os.makedirs("assets", exist_ok=True)
    out_png = f"assets/qr_urlrider_evo_v{q.version}{ecc_name}.png"
    q.make_image(fill_color="black", back_color="white").save(out_png)
    scanned = subprocess.check_output(["zbarimg", "--raw", "-q", out_png]).decode().rstrip("\r\n")
    assert scanned == url, f"zbar mismatch on {out_png}!"
    print(f"JS raw={len(JS)} B -> Zopfli={len(comp)} B -> {out_png}: V{q.version}-{ecc_name} ({mods}x{mods} mods) | zbar=OK")

os.makedirs("dist", exist_ok=True)
open("dist/urlrider_evo.txt", "w").write(url)
