from estates import estate
"""Large silhouette studies, in local units with the entrance on the south."""
from architecture import *
from places import roof,window,imperial


def arch(a,r,w,y,z,c,count=18,phase=0,arc=pi):
 for j in range(count):
  u=phase+j*arc/count;v=u+arc/count
  def pt(q,l):return (l*cos(q),y,z+l*sin(q))
  a.quad(pt(u,r),pt(v,r),pt(v,r-w),pt(u,r-w),c)
  a.quad(pt(u,r),pt(v,r),pt(v,r)[:1]+(y+.045,pt(v,r)[2]),pt(u,r)[:1]+(y+.045,pt(u,r)[2]),tint(c,.87))

def firepit(k):
 k.cyl(0,0,-.76,.98,.81,'702837',32,top='c82b18')
 for j in range(7):
  for i in range(24):
   def pt(t,r):return (r*cos(t),r*sin(t),.063+.01*j)
   t=j*.9+i*.19;r=.03+i*.033
   k.quad(pt(t,r),pt(t+.19,r+.034),pt(t+.19,r+.062),pt(t,r+.031),'ff7722' if j%2 else 'ffad28')
 for j,(x,y) in enumerate(circle(44,0)):
  h=(.27+.51*(y+1)*.5)*(.71+.29*cos(j*4.57))
  k.cone(.83*x,.83*y,.057,.131,h,'f54a16',5,.076,.014)
  k.cone(.74*x,.74*y,.06,.104,h*.61,'ffc43e',4,.061,.0)
  if j%2:k.gem(.72*x,.72*y,h+.19,.018,GOLD,.056)
 for j in range(5):
  k.cone(-.41+.17*j,.19,.068,.16,.23+.15*sin(j*4),'502335',5)

def garden_hub(k):
 k.cyl(0,0,-.6,1,.64,'265761',32,.99,'398e90')
 k.cyl(0,0,.04,.91,.015,'1b686e',24,top='28798a')
 for j in range(3):
  r=.56-j*.067;z=.055+.1*j
  k.cyl(0,.238,z,r,.10,'3b594b',20,r-.045,['74a458','82bf61','a2be55'][j])
  # Each terrace connects the burial circle to its flared, squared approach
  def row(w,z):return [k.p(-w,-.68+j*.04,z),k.p(w,-.68+j*.04,z),k.p(w*.57,.12,z),k.p(-w*.57,.12,z)]
  k.g.block(row(r*.85,z),row(r*.85-.035,z+.1),'536641','92b75c')
 for j in range(18):
  t=tau*j/18
  if sin(t)<-.76:continue
  a=k.at(.445*cos(t),.23+.445*sin(t),.21,.19)
  a.trunk(1+.3*sin(5*t),['167966','2d944f','87bc45'][j%3])
 for s in [-1,1]:
  for j in range(4):
   a=k.at(s*(.24+.035*j),-.16-j*.125,.246,.115)
   a.cyl(0,0,0,.36,.85,'b9613c',7,.28)
   a.gem(0,0,.91,.32,'eaa55a')
   for i in [-1,1]:a.rod((0,0,.52),(.51*i,0,.72),.09,'bc703d')
 for s in [-1,1]:
  for j in range(2):
   b=k.at(s*(.71-.18*j),-.27-.39*j,.02)
   h=.77-.18*j
   b.box(0,0,0,.147,.149,h,'231929')
   for f in range(4):
    face=b.at(0,0,0,1,f*pi/2)
    for i in range(18):
     for j in range(4):
      if (7*i+11*j+f)%9<2:continue
      face.box((j-1.5)*.032,-.075,.047+i*(h-.072)/18,.024,.004,.011,'ed5748' if (i+j)%3 else '8d293e')
 # The crown is wooded all the way across; no shrine or dais at the summit.
 for i in range(34):
  t=i*2.4;r=.346*sqrt(i/34)
  x,y=r*cos(t),.238+r*sin(t)
  k.gem(x,y,.356,.095+.024*cos(3*t),['204943','315d4b','37755a','224540'][i%4],.052+.038*(1-r*2))
 for j in range(8):k.box(0,-.87+j*.081,.05,.25,.09,.034*(j+1),WA,top='ffe3a6')

def castle(k):
 # The entire keep, including its eaves, roof ridge and corner turrets, is inverted.

 for j in range(7):
  z=.16+.19*j
  for i in range(14):
   def point(t,r):return (r*cos(t),.67*r*sin(t),z+(t-j*1.68)*.045)
   t=j*1.68+i*.19
   k.quad(point(t,.94),point(t+.19,.94),point(t+.19,.82),point(t,.82),['fff7dd','d6e9ff','9ea4d6'][j%3])
 # Crown the exposed underside with split, floating slabs of basalt.
 k.cyl(0,0,1.91,.9,.065,'423152',8,.84,'5d4973')
 for i,(x,y) in enumerate(circle(8,pi/8)):
  k.cone(.55*x,.55*y,1.97,.305,.22+.165*sin(i*4),'715684' if i%2 else '59466d',5,.13*x,.09*y)
  k.rod((.65*x,.65*y,1.99),(.19*x,.19*y,2.08),.019,GOLD)
 k.cyl(0,0,1.97,.41,.118,'846083',8,.31,'4a345a')
 k.gem(0,0,2.16,.172,'e0a0cb',.32)
 a=Sheet();a.group('inverted')
 def tower(o,n):
  for j in range(n):
   f=1-j*.146
   b=o.at(0,0,j*.44,f)
   b.box(0,0,0,1.04,.87,.41,'fff4de')
   b.box(0,0,.12,1.06,.88,.094,'713447')
   for i in range(-2,3):b.box(i*.182,-.443,.25,.073,.022,.118,'482e4e')
   b.roof(0,0,.38,1.4,1.16,.29,'45375d',GOLD,1,True)
  o.rod((0,0,n*.44),(0,0,n*.44+.26),.045,GOLD)
 b=Kit(a,0,0,0)
 b.cyl(0,0,-.19,.91,.19,'73547e',8,.8,top='bc9e9a')
 b.cyl(0,0,-.22,.95,.04,'e8bb68',8)
 tower(b.at(0,0,0,.69),4)
 for x,y in circle(4,pi/4):tower(b.at(.78*x,.78*y,0,.287),2)
 a.flush()
 for v,col in a.groups['inverted']:
  q=v.copy();q[:,:,2]=1.69-q[:,:,2]
  q=q@np.array([[k.cs,k.sn,0],[-k.sn,k.cs,0],[0,0,k.r]])+[k.x,k.y,k.z]
  k.g.batch(q[:,::-1],col)
 for j in range(12):
  x,y=circle(12,.1)[j];k.gem(.86*x,.86*y,1.03+.61*sin(j*3.67),.052,'ffc35c')


def scarlet(a):
 # The east and west wings turn towards a rose court. The road gate is linked below.
 estate(a,'scarlet','b89879',(1.06,'99423b','4c3548'))
 def hall(x,y,w,d,h,rot=0):
  b=a.at(x,y,0,1,rot)
  b.box(0,0,0,w,d,h,'a43b36');b.box(0,0,.06,w+.07,d+.07,.28,'7c3535')
  gable(b,w+.35,d+.42,h,1.36,'382a42','832c33',.03)
  for j in range(round(w/1.04)):
   x=(j+.5)*w/round(w/1.04)-w*.5
   for l in [.53,1.97]:
    b.box(x,-d*.51,l,.413,.105,.92,'e6a570')
    b.box(x,-d*.516,l+.074,.314,.111,.74,'423147')
    b.box(x,-d*.527,l+.09,.034,.124,.71,'ffdb83')
    b.box(x,-d*.529,l+.49,.31,.13,.037,'ffdb83')
    b.tri((x-.216,-d*.54,l+.93),(x+.216,-d*.54,l+.93),(x,-d*.54,l+1.17),WA)
  b.box(0,0,1.66,w+.069,d+.15,.1,'db9663')
  for s in (-1,1):b.box(s*(w/2-.08),-d/2,.04,.18,.24,h,'e7ae82')
 hall(0,1.99,8.37,2.91,3.36)
 for s in [-1,1]:
  hall(s*3.31,-.36,3.36,1.84,3.08,pi/2)
  b=a.at(s*3.33,-2.01,0)
  b.cyl(0,0,0,.92,3.86,'aa433d',8)
  b.cyl(0,0,3.8,1.04,.18,'f5b882',8)
  b.cone(0,0,3.98,1.08,1.91,'352942',8);b.gem(0,0,5.95,.108,GOLD)
  for j in range(3):
   a.box(s*1.62,-1-j*1.11,0,1.26,.74,.28,'365540')
   for i in range(5):a.gem(s*(1.12+.246*i),-1-j*1.11+.15*cos(i*3),.31,.142,'db2735' if i%2 else 'f0513c')
 a.box(0,-1.79,.0,1.59,5.98,.044,'edccaa')
 for j in range(4):
  for s in [-1,1]:
   a.box(s*1.04,-.91-j*.77,.1,.09,.077,.67,'28333c')
   a.box(s*1.04,-.91-j*.77,.71,.19,.13,.22,'ffc973')
   a.cone(s*1.04,-.91-j*.77,.93,.164,.183,INK,4)
 b=a.at(-2.34,2.41,0)
 b.box(0,0,0,2.13,1.53,6.29,'a02e33')
 for s in (-1,1):
  b.box(.99*s,-.78,0,.175,.2,6.31,'d98452')
 b.box(0,0,6.29,2.38,1.85,.21,'f1b673')
 b.at(0,-.9,4.54,.91).dial('692937')
 b.cone(0,0,6.5,1.65,2.37,'32263e',4)
 # A recessed arcade faces the rose garden.
 for j in range(7):
  x=.61*(j-3)
  a.box(x,.28,.1,.095,.12,2.76,'e8ae83')
  if j<6:arch(a.at(x+.305,0,0),.315,.069,.266,1.45,'e5aa85',9)
 a.box(0,.19,1.81,4.21,.72,.194,'9d4843')
 for j in range(24):a.box((j-11.5)*.17,-.146,1.91,.047,.054,.51,WA)
 a.box(0,-.146,2.41,4.21,.091,.083,WA)
 for s in [-1,1]:
  for x in [1.74,2.65]:
   gable(a.at(s*x,.58,0,1,pi/2),1.31,.87,3.37,.71,'59384a','ad5343',0)
 b.rod((0,0,7.7),(0,0,8.82),.044,GOLD)
 b.tri((0,0,8.18),(1.27,0,8.5),(0,0,8.79),'dc3035')
 b=a.at(0,.99,0)
 b.box(0,-.78,.27,1.22,.18,1.81,'442038')
 for j in range(4):b.box(0,-1.63+j*.19,0,1.83,.21,.084*(j+1),'dfc3a2')
 for s in [-1,1]:lamp(a,s*1.08,-4.16,0,1.5)

def hakugyoku(a):
 estate(a,'hakugyoku','e9dcc4')
 wing(a,0,2.23,8.65,2.34,1.95,'35435d')
 for s in [-1,1]:
  wing(a,s*3.28,-.91,4.69,1.68,1.6,'48536c',yaw=pi/2)
  lamp(a,s*2.07,-3.2,0,1.24)
  wall(a,(s*3.87,-3.71),(s*1.47,-3.91),.62)
  for j in range(4):a.box(s*(1.3+.4*j),-.66+.141*sin(j),.05,.31,.24,.07,'a39281',.2*j)
 for j in range(15):
  a.box(0,.75-.255*j,.01,4.42,.026,.023,'dac8b1')
 for x,y,h in [(-1.33,-1.1,.88),(.32,-.38,.46),(1.23,-2.01,.59)]:
  a.at(x,y,0,h).boulder(.97)
  for r in [.48,.64,.81]:
   loop=[(x+h*r*u,y+h*r*v*.7,.067) for u,v in circle(15,0)]
   for j in range(15):a.rod(loop[j-1],loop[j],.026,'fcf6da',3)
 for j in range(21):
  x=(j-10)*.397
  for h in [.46,.84,1.22,1.6]:a.box(x,1.139,h,.376,.043,.345,'f6e8cb')
 for x,y in [(-1.79,-1.29),(-1.98,-1),(1.68,-1.8)]:a.gem(x,y,.18,.3,'797d6d',.57)
 a.rod((-1.81,-1.28,0),(-1.41,-1.22,1.94),.14,BARK,6,.072)
 for i in range(6):
  x=-1.45+.66*cos(i*2.14);z=.88+.29*i
  a.rod((-1.56,-1.22,1.03),(x,-1.2,z),.078,BARK)
  a.gem(x,-1.22,z,.64,'24644e',.37)
 for j in range(2):wing(a,3.19,-2+j*2.41,2.63,1.17,1.7,'444659',yaw=pi/2)
 for j in range(2):a.box(0,-4.29+.255*j,-.21,2.57,.26,.242+.024*j,'c3a690',top='f8e6d4')
 # Saigyou Ayakashi behind the east gallery
 for i in range(5):
  a.rod((3.12,3.64,0),(3.1+.41*cos(1.21*i),3.54+.48*sin(1.2*i),4.1),.27,BARK,5,.161)
  maple(a,3.03+1.1*cos(i*1.25),3.32+1.11*sin(i*1.25),5.32+.59*sin(i*4),['ed848f','f9c5ba','ed91aa'][i%3])
 rope(a.at(3.04,2.9,.96),2.7,1.56,.59)
def eientei(a):
 estate(a,'eientei','a3a170',(1.53,'ead6b7','214b45'))
 entry(a.at(0,-4,0),2.37,1.91,'224342')
 wing(a,.0,2.31,8.71,2.27,2.02,'244245','642e28','f7d391',parapet=True)
 wing(a,-3.61,-.98,4.28,1.48,1.55,'314e46',yaw=pi/2)
 wing(a,3.66,-.72,3.38,1.63,1.97,'335451',yaw=pi/2)
 wing(a,-.26,2.3,6.08,1.73,1.62,'264347',BARK,'eab275',level=2.1,parapet=True)
 roof(a.at(-.26,2.3,0),6.98,2.42,3.72,1.01,'294447',.49)
 a.box(.11,-.8,.06,6.25,1.03,.12,'c28956')
 a.cyl(1.71,-1.11,.18,.38,.146,'7f402d')
 for i in range(3):
  b=a.at(1.04+.67*i,-1.72,0,.35)
  b.gem(0,0,.37,.45,IV);b.gem(-.25,0,.67,.29,IV)
  for s in [-1,1]:b.gem(-.23+s*.13,0,1.02,.092,IV,.35)
 wing(a,.06,-.06,6.39,.95,1.33,'36586a',CEDAR,'f7ad58',parapet=True)
 for j in range(15):
  a.box(-2.92+.42*j,-.521,.23,.034,.063,1,'613529')
  if j%3==1:lantern(a,-2.92+.42*j,-.77,1.22,.79)
 a.disc(0,-.583,.79,.395,'322e3c');a.disc(0,-.738,.79,.315,'ffedaf')
 koi(a,-1.68,-2.3,1.17,.81)
 a.box(0,-2.28,.0,.86,3.3,.07,'dbbf96')
 for s in [-1,1]:
  for j in range(3):lamp(a,s*.67,-1.22-j*1.01,0,.77)
 for j in range(8):
  b=a.at(2.37+.42*cos(j*2),-2.04+.71*sin(j*2),0)
  b.cyl(0,0,0,.081,2.4+.57*cos(j),'407149',6)
  b.gem(0,0,2.08+.63*cos(j),.32,'75a346')
def moriya(a):
 estate(a,'moriya','c2aa79')
 for j in range(2):
  b=a.at(0,1.72-j*2.18,0)
  wing(b,0,0,6.47,1.82,2.62,'424e54',BARK,IV,parapet=True)
  gable(b,7.11,2.69,2.72,1.22,'465258',BARK,.03,.15)
  for s in (-1,1):
   b.rod((3.44*s,0,3.94),(3.76*s,0,4.33),.072,WA)
   b.box(s*2.61,-1,.37,.25,.26,2.33,BARK)
 rope(a.at(0,-1.68,0),4.78,2.41,.52)
 for i in range(6):a.box(0,-3.22+i*.26,-.17,2.71,.28,.27+.055*i,'c1ac8c')
 for s in (-1,1):
  for y in [-2.43,2.84]:
   a.cyl(4.16*s,y,-.14,.257,4.92,'ad794c',8,.216,WA)
   for z in [1.16,4.39]:a.cyl(4.16*s,y,z,.263,.11,'eed494')
  lamp(a,s*1.81,-2.65,0,1.32)

 a.box(2.74,-2.31,0,2.33,.84,.42,WOOD)
 gable(a.at(2.74,-2.31,0),2.42,1.07,1.4,.48,SLATE)
 for i in range(4):a.box(1.75+.64*i,-2.65,0,.099,.098,1.42,BARK)

def rainbow(a):
 # The lunar rainbow is atmospheric. No stalls or shop icon.
 for j in range(9):
  b=a.at(0,1.49-.035*j,5.47)
  arch(b,5.68-j*.168,.17,0,.0,['73609b','775eb4','4361a1','508bc4','56b5bd','6bceb4','968cb7','d3869a','d19471'][j],48,0,tau)
 a.rod((0,1.6,5.47),(0,1.12,5.47),4.12,'b2e7f6',48)
 a.rod((0,1.12,5.47),(0,1.05,5.47),3.89,'dbf6ff',48)
 for x,z,r in [(-2.3,7.1,.65),(-1.29,7.38,.44),(-2.45,6,.49),(.7,3.25,.73),(1.42,3.6,.49),(1.97,5.68,1.12),(1.13,6.29,.79)]:
  for i in range(5):
   u=x+r*.46*cos(2.4*i);h=z+r*.49*sin(2.4*i)
   a.rod((u,1.044,h),(u,.99-i*.005,h),r*(.46+.15*sin(i*1.84)),'c9eafd' if i%2 else 'b8def3',7)
 # Thin iridescent light fragments and streaks passing in front of the moon
 for j in range(4):
  arch(a,5.87+.18*j,.037,1.21-.16*j,5.47,['7ba1d2','b58fcf','ecaccc','a2d8da'][j],29,.3+j*.61,pi*.66)
 for j in range(8):
  x=-3.65 if j%2 else 3.03;z=2.74+.39*j
  u=1.6+.81*cos(j*2.81)
  a.tri((x-u,.53,z),(x+u,.49,z+.16),(x+.41,.46,z+.23),'cae7ef' if j%2 else '96a9e6')
 # High cloud banks break up the lower silhouette.
 for j in range(3):
  for i in range(13):
   x=(i-6)*.93
   a.gem(x,2.9-j*2+.43*sin(i*2),.69+.35*cos(i+j)+.67*j,.94,['536eb9','91cbea','a798d7'][j],.5)
 for i in range(41):
  t=i*2.4
  a.gem(5.18*cos(t),2.9*sin(t),.43+.48*sin(t*4),.92,['93b6db','b0d6ee','cbace2','627bbe'][i%4],.68)
 for j in range(24):
  x,y=circle(24,.17)[j];a.gem(5.04*x,-2.17+1.3*y,4.91+4.59*y,.045,IV,.147)
def doorway(a,hue,open=True):
 for s in [-1,1]:
  a.box(.54*s,0,0,.088,.163,2.08,'205045')
  a.box(.54*s,-.092,.11,.039,.04,1.98,'8fb285')
 a.box(0,0,1.99,1.2,.22,.13,'51765b')
 a.box(0,0,0,1.17,.16,.09,'264234')
 a.box(0,.052,.089,1,.06,1.91,hue)
 b=a.at(-.49,-.06,.095,1,-1.14 if open else 0)
 b.box(.495,0,0,.99,.12,1.868,'316652')
 for j in [0,1]:
  b.box(.498,-.064,.126+.88*j,.77,.022,.714,'163c39')
  b.box(.498,-.083,.17+.88*j,.681,.014,.622,'42826a')
 for j in [0,1]:
  for i in range(4):
   t=i*pi*.5
   b.rod((.49+.19*cos(t),-.107,.48+.88*j+.21*sin(t)),(.49-.19*sin(t),-.107,.48+.88*j+.21*cos(t)),.027,'124341')
 b.gem(.836,-.118,.818,.067,'d7b768')
def doors(a):
 # One ring, with the two taller leaves at the rear. Leave a clear central well.
 for i,(x,y,r) in enumerate([(-4.5,1.05,1.15),(-2.35,3.49,1.42),(.26,4.03,1.67),(3,3.04,1.29),(4.75,.61,1.06),(3.43,-2.56,.91),(1.32,-4.12,.78),(-1.41,-4.21,.79),(-3.77,-2.72,.94)]):
  doorway(a.at(x,y,.84+.53*(y+4.3),r,-x*.076),['8d33b4','b04cca','6b3587'][i%3],i in (0,2,4,7))
 a.cyl(0,0,-1.48,5.67,1.52,'3b1d48',29,top='321843')
 for j in range(8):
  for i in range(26):
   t=j*pi/4+i*.183;r=.31+i*.189
   def pt(q,v):return v*cos(q),.87*v*sin(q),.09+2.46*math.exp(-v*.72)
   a.quad(pt(t,r),pt(t,r+.34),pt(t+.19,r+.55),pt(t+.19,r+.19),['782991','ac4ac6','5a276d','d478dc'][j%4])
 for i in range(52):a.gem(4.03*cos(i*1.53),3.13*sin(i*1.53),2.74+2.64*sin(i*3.71),.052,'ffe8ff')

def ship(a):
 def hull(w,d,z):
  return [a.p(w*x,d*y,z+(.37 if abs(x)>.86 else 0)) for x,y in [(-1,0),(-.71,-.79),(.53,-1),(.87,-.86),(.87,.86),(.53,1),(-.71,.79)]]
 l=hull(3.44,1.02,1)
 for i in range(5):
  b=hull(3.94+.378*i,1.18+.205*i,1.31+i*.37)
  a.g.rim(l,b,[BARK,'995129','c57937','efa44a','6a362a'][i]);l=b
 a.g.cap(l,'eba95c')
 for s in [-1,1]:
  a.box(0,s*1.87,2.83,6.47,.17,.36,'ae6333')
  for j in range(17):a.box(-3+.38*j,s*1.89,3.02,.066,.067,.54,WOOD)
  a.box(0,s*1.89,3.52,6.36,.102,.073,WOOD)
  a.rod((-5.5,0,3.29),(1.55,0,8.67),.042,WA)
 a.rod((1.55,0,2.71),(1.55,0,8.98),.123,BARK)
 b=a.at(1.41,0,3.62,1,.28)
 for j in range(9):
  def pt(t,s):return (s*2.21,-.66*sin(t*pi),4.64*t)
  u=j/9;v=(j+1)/9
  b.quad(pt(u,-1),pt(u,1),pt(v,1),pt(v,-1),IV if j else 'c83e23')
  b.rod(pt(u,-1),pt(u,1),.023,'d9ad75')
 for j in range(14):
  x=-2.68+j*.411
  a.box(x,-1.99,2.52,.29,.07,.23,IV if j%2 else BARK)
 for j in range(3):
  a.rod((-5.44,0,3.31+j*.11),(-3.52,-1.68,2.79+j*.137),.044,'e4a86c')
 for j in range(6):
  x,y=circle(6,.2)[j];a.gem(3.74*x,y,.67,.92,'f4faf4',.73)
def moon(a):
 estate(a,'moon','e5eff1')
 for j in range(3):
  w=9.4-j*2.6;d=8-j*1.7
  a.box(0,.37*j,j*.71,w,d,.68,'c0d4dc',top='fffbe4')
  wing(a,0,2.7-j*.42,w-.54,1.46,1.61,'38788d','698696',level=.68+j*.71)
 for s in [-1,1]:
  a.at(3.8*s,-1.87,.68,1.28).pagoda(4,'285577')
  a.at(2.36*s,-2.77,.72,.62).lunar_hall()
 imperial(a.at(0,1,2.08,1.39),'watatsuki')
 for i in range(5):
  x=(i-2)*1.68;h=4.3+1.56*sin(i*4)
  a.box(x,3.11,.14,.84,.91,h,'bfd5de')
  for j in range(6):a.box(x,2.62,h-.28*j,.63,.075,.105,'618691')
  a.cyl(x,3.11,h,.093,1.73,IV)
  a.gem(x,3.11,h+1.36,.24,'9ddfee')
 for i in range(11):a.box(0,-4.1+.26*i,.0,2.62,.29,.186*(i+1),'e9dcbd',top='f5eed3')
def yume(a):
 # Paired doors on the flat south face of the octagon.
 a.cyl(0,0,-2,5.88,2.04,'887c7f',32,5.81,'396681')
 koi(a,0,0,6.15,5.86,.03)
 b=a.at(0,0,0,1,pi/8)
 for j in range(3):b.cyl(0,0,.08+.28*j,3.54-.24*j,.29,'b9a6ba',8,top='fff2df')
 b.cyl(0,0,.92,2.35,5.62,'673b48',8)
 for i in range(8):
  f=a.at(0,0,.92,1,i*pi/4).at(0,-2.185,0)
  for x in [-.865,.865]:f.cyl(x,0,0,.11,5.62,'a56045')
  for j in range(3):
   z=1.83*j
   f.box(0,-.051,z,1.61,.09,1.71,'aa6550' if not (i or j) else '553346')
   for m in range(9):
    x=(m-4)*.164
    if i or j:f.box(x,-.11,z+.14,.063,.071,1.46,'a76452')
    elif m%2==0:
     for t in range(4):f.gem(x,-.15,.21+.4*t,.049,GOLD)
   f.box(0,-.157,z+1.68,1.79,.28,.14,'c98457')
  f.box(0,-.166,0,.038,.041,1.68,BARK)
 for z in (.96,2.68,4.46,5.01,6.42):b.cyl(0,0,z,2.58,.13,'995045',8,top=GOLD)
 b.cone(0,0,6.55,2.89,1.41,'463547',8)
 b.cyl(0,0,7.93,.085,.92,GOLD);b.gem(0,0,8.82,.18,GOLD)
 for i in range(53):
  x,y=circle(53,0)[i];r=4.38+.69*sin(2.4*i)
  a.cyl(x*r,y*r,.096,.44,.04,'619850',7)
  if i%3:
   for s,t in circle(5,.1):a.cone(r*x+s*.07,r*y+t*.07,.14,.139,.26,'ff97c4' if s>0 else 'ffe0ec',4,s*.19,t*.19)
   a.gem(r*x,r*y,.32,.097,GOLD)

def asama(a):
 # Square pyramid and suspended shards of the fossil labyrinth
 for j in range(16):
  w=8.2-j*.484
  a.box(0,0,j*.39-.36,w,w,.43,'946142',top='c08a4b')
 a.cone(0,0,5.93,.76,.78,'f2be5a',4)
 a.box(0,-3.84,0,1.72,.84,1.41,'532f37')
 for j in range(7):a.box(0,-5.34+j*.221,-.27,2,.24,.11+.08*j,'ad8056')
 for j in range(23):
  x,y=circle(23,.15)[j];a.gem(5.14*x,4.92*y,2.84+2.45*sin(5*j),.25,'bb8553' if j%2 else '79433b',.57)
def landmark(k,key,num):
 makers=dict(scarlet=scarlet,hakugyoku=hakugyoku,eientei=eientei,moriya=moriya,ship=ship,moon=moon,yume=yume,asama=asama,rainbow=rainbow,doors=doors)
 if key=='rainbow':rainbow(k.at(0,0,0,.895/6.6))
 elif key in makers:makers[key](k.at(0,0,0,1/6.6))
 else:{'garden':garden_hub,'firepit':firepit,'castle':castle}[key](k)
