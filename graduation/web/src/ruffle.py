"""Invitation card with a softly gathered lace edge, as SVG.  python ruffle.py width height trim out.svg"""
import sys,math,random
w,h,t=map(float,sys.argv[1:4]); random.seed(4); r=t*1.5
def ring(o,n):                                                    # points + outward normals along a rounded rectangle
    a,b,R=w/2-o,h/2-o,max(r+ (t-o)*.6,4); seg=[(2*(a-R),0),(math.pi*R/2,1),(2*(b-R),0),(math.pi*R/2,1)]*2; T=sum(s for s,_ in seg); P=[]
    for i in range(n):
        d=T*i/n; x,y,an=-(a-R),-b,-math.pi/2
        for L,c in seg:
            if d<L:
                if c: cx,cy=x-R*math.cos(an),y-R*math.sin(an); an+=d/R; x,y=cx+R*math.cos(an),cy+R*math.sin(an)
                else: x-=d*math.sin(an); y+=d*math.cos(an)
                break
            d-=L
            if c: cx,cy=x-R*math.cos(an),y-R*math.sin(an); an+=math.pi/2; x,y=cx+R*math.cos(an),cy+R*math.sin(an)
            else: x-=L*math.sin(an); y+=L*math.cos(an)
        P.append((w/2+x,h/2+y,math.cos(an),math.sin(an)))
    return P
K=round((w+h)*2/(t*1.05)); M=18; o=[]; P=ring(t*.62,K*M); body=[];hem=[];pl=[];ey=[]
for i,(x,y,a,b) in enumerate(P):
    s=abs(math.sin(math.pi*i/M))**.62; e=t*.60*s*.62-t*.05; body.append(f'{x+a*e:.1f} {y+b*e:.1f}'); hem.append(f'{x+a*(e-t*.10):.1f} {y+b*(e-t*.10):.1f}')
    if i%3!=0: z=random.uniform(.25,.95); pl.append((z,f'M{x-a*t*.52:.1f} {y-b*t*.52:.1f}L{x+a*(e-t*.12)*z:.1f} {y+b*(e-t*.12)*z:.1f}'))
    if i%M==M//2:
        for q,rr in((.10,.075),(-.14,.05)): ey.append(f'<circle cx="{x+a*t*q:.1f}" cy="{y+b*t*q:.1f}" r="{t*rr:.1f}"/>')
    if i%M in(4,14): ey.append(f'<circle cx="{x-a*t*.02:.1f}" cy="{y-b*t*.02:.1f}" r="{t*.04:.1f}"/>')
i_=t*1.12; j=t*1.42
o=f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w:g} {h:g}"><defs><linearGradient id="a" x1="0" y1="0" x2=".5" y2="1"><stop stop-color="#fffdf6"/><stop offset="1" stop-color="#f7f3e8"/></linearGradient><filter id="s" x="-10%" y="-10%" width="120%" height="120%"><feDropShadow dx="0" dy="{t*.12:.1f}" stdDeviation="{t*.16:.1f}" flood-color="#5d6b52" flood-opacity=".34"/></filter></defs>
<path d="M{'L'.join(body)}Z" fill="#faf6ea" filter="url(#s)"/><path d="M{'L'.join(hem)}Z" fill="none" stroke="#a9b89f" stroke-width="{t*.022:.2f}" opacity=".8"/>
<path d="{''.join(p for z,p in pl if z<.6)}" stroke="#a7b59c" stroke-width="{t*.03:.2f}" opacity=".42" stroke-linecap="round"/><path d="{''.join(p for z,p in pl if z>=.6)}" stroke="#8fa286" stroke-width="{t*.022:.2f}" opacity=".45" stroke-linecap="round"/><g fill="#b9c6af" opacity=".85">{''.join(ey)}</g>
<rect x="{i_:g}" y="{i_:g}" width="{w-2*i_:g}" height="{h-2*i_:g}" rx="{r*.95:g}" fill="url(#a)" filter="url(#s)"/><rect x="{j:g}" y="{j:g}" width="{w-2*j:g}" height="{h-2*j:g}" rx="{r*.75:g}" fill="none" stroke="#c9a35a" stroke-width="{t*.028:.2f}" opacity=".85"/></svg>'''
open(sys.argv[4],'w').write(o)
