import json, math
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib import font_manager as fm
from matplotlib.patches import Circle
fp=[f for f in fm.findSystemFonts() if 'NotoSansCJK' in f and ('Regular' in f or 'Medium' in f or 'Bold' in f)]
reg=[f for f in fp if 'Regular' in f][0]; bold=[f for f in fp if 'Bold' in f][0]
for f in (reg,bold): fm.fontManager.addfont(f)
FN=fm.FontProperties(fname=reg).get_name()
plt.rcParams['font.family']=FN
P=json.load(open('/tmp/planets.json'))
sk={'테튀스':(400,350),'에리다노스':(430,290),'네일로스':(270,395),'파시스':(485,385),'할리아크몬':(290,490),'로디오스':(408,490),
'마이안드로스':(158,490),'그라니코스':(520,225),'아이세포스':(510,525),'시모에이스':(125,360),'헤르모스':(260,565),'카이코스':(365,580),'상가리오스':(180,245),'파르테니오스':(600,395),'스카만드로스':(350,180),
'이스트로스':(470,95),'에우에노스':(640,95),'스튁스':(195,155),'스트뤼몬':(65,260),'헵타포로스':(135,600),'레소스':(290,670),'라돈':(410,670),'아켈로오스':(680,485),'알페이오스':(650,570),'아르데스코스':(575,620),'페네이오스':(735,385)}
R={'태양계':0.13,'중심권':0.36,'중간권':0.62,'외곽권':0.88}
BAND={'태양계':(0,0.2),'중심권':(0.2,0.49),'중간권':(0.49,0.75),'외곽권':(0.75,1.0)}
COL={'태양계':'#f2c14e','E계':'#5ec8f2','N계':'#b48cff','P계':'#ff7f6b','R계':'#7ee0a1','H계':'#f59bd0','M계':'#e8e07a','G계':'#9fb4ff','A계':'#ffa94d','S계':'#6fd6d0','K계':'#d9a5ff'}
BG='#0c1020'; FG='#e8e4d8'; MUT='#8d93a8'
fig=plt.figure(figsize=(16,13.5),dpi=120); ax=fig.add_axes([0.02,0.02,0.72,0.9]); ax.set_xlim(-1.08,1.08); ax.set_ylim(-1.08,1.08); ax.set_aspect('equal'); ax.axis('off')
fig.patch.set_facecolor(BG)
for name,(a,b) in BAND.items():
    ax.add_patch(Circle((0,0),b,fill=False,ls=(0,(4,4)),lw=1.2,ec='#3d4a75'))
    if name=='태양계': ax.text(0,b-0.04,name,ha='center',va='top',color='#7f8fc4',fontsize=13,fontweight='bold')
    else:
        t=math.radians(30); ax.text(b*math.cos(t),b*math.sin(t),name,ha='center',va='center',color='#7f8fc4',fontsize=13,fontweight='bold',bbox=dict(fc=BG,ec='none',pad=2))
cx,cy=350,385
# Earth
def moons_draw(x,y,n,r0):
    for i in range(n):
        t=2*math.pi*i/max(n,1)+0.3
        ax.add_patch(Circle((x+math.cos(t)*r0,y+math.sin(t)*r0),0.0065,color='#c9cbd6',zorder=4))
    if n: ax.add_patch(Circle((x,y),r0,fill=False,lw=0.5,ec='#55607e',zorder=3))
for n,en,gw,gye,moons in P:
    if n=='지구': x,y=0,0
    else:
        sx,sy=sk[n]; ang=math.atan2(-(sy-cy),sx-cx); r=R[gw]
        if n=='테튀스': x,y=0.11*math.cos(ang),0.11*math.sin(ang)
        else: x,y=r*math.cos(ang),r*math.sin(ang)
    c=COL[gye]; size=0.032 if n=='지구' else (0.012 if n=='테튀스' else 0.022)
    ax.add_patch(Circle((x,y),size*1.9,color=c,alpha=0.18,zorder=4))
    ax.add_patch(Circle((x,y),size,color=c,zorder=5))
    if n not in('지구','테튀스'): moons_draw(x,y,len(moons),size+0.022)
    if n=='지구': moons_draw(x,y,0,0)
    if n=='테튀스':
        ax.text(x+0.03,y+0.012,n,ha='left',va='center',color=FG,fontsize=11,fontweight='bold',zorder=6)
        ax.text(x+0.03,y-0.025,'Tethys · 위성',ha='left',va='center',color=MUT,fontsize=9,zorder=6)
    else:
        dy=-(size+0.05)
        ax.text(x,y+dy,n,ha='center',va='top',color=FG,fontsize=13,fontweight='bold',zorder=6)
        ax.text(x,y+dy-0.042,f'{en} · {gye}',ha='center',va='top',color=MUT,fontsize=9,zorder=6)
fig.text(0.04,0.955,'오케아노스 연합 26개 행성권',color=FG,fontsize=26,fontweight='bold')
fig.text(0.04,0.93,'태양계를 가운데 두고 중심권 · 중간권 · 외곽권으로 나뉜다. 점의 색은 계, 행성 둘레의 작은 점은 위성의 수.',color=MUT,fontsize=12)
# legend
groups={}
for n,en,gw,gye,moons in P: groups.setdefault(gye,[]).append(n)
y0=0.86
lg=fig.add_axes([0,0,1,1]); lg.set_xlim(0,1); lg.set_ylim(0,1); lg.axis('off'); lg.patch.set_alpha(0)
fig.text(0.765,y0+0.02,'계',color=FG,fontsize=16,fontweight='bold')
for gye in ['태양계','E계','N계','P계','R계','H계','M계','G계','A계','S계','K계']:
    y0-=0.068
    lg.plot([0.775],[y0+0.012],'o',ms=13,color=COL[gye])
    fig.text(0.795,y0+0.004,gye,color=FG,fontsize=13,fontweight='bold')
    names=groups[gye]; line=' · '.join(names)
    if len(line)>18:
        mid=(len(names)+1)//2; line=' · '.join(names[:mid])+'\n'+' · '.join(names[mid:])
    fig.text(0.795,y0-0.03,line,color=MUT,fontsize=10.5,va='bottom' if '\n' not in line else 'bottom')
fig.savefig('planets_map.png',facecolor=BG)
