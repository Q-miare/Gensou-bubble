// Atmospheric view for inspecting the handmade layers at a low angle.
import * as T from 'three'
export function horizon(scene,sun){
 const mat=new T.ShaderMaterial({
  uniforms:{hSun:sun,night:{value:0},bearing:{value:0}},depthWrite:false,depthTest:false,
  vertexShader:'varying vec2 v;void main(){v=position.xy; gl_Position=vec4(position.xy,1.,1.);}',
  fragmentShader:`
  varying vec2 v;
  uniform vec4 hSun;
  float ran(vec2 p){vec3 q=fract(p.xyx*vec3(.1031,.103,.0973));q+=dot(q,q.yzx+33.33);return fract((q.x+q.y)*q.z);}
  uniform float bearing,night;
  float tooth(float r){return abs(fract(r*.15915494+.5)*2.-1.);}
  float ridge(float a,float seed){
   return .184*tooth(a*11.+seed)+.067*tooth(a*27.-seed*1.3)+.047*tooth(a*55.+seed*1.87)+.031*tooth(a*108.-seed);
  }
  // Scenery behind the cut edges. Successive folds fade into backlit mist.
  vec3 mountain(vec3 sky,vec3 tint,float offset,float z,float height,float slope){
   float edge=offset-height;
   float band=(1.-smoothstep(-.003,.004,edge))*(1.-smoothstep(.03,.278,-edge));
   vec3 paper=tint+vec3(.062,.079,.060)*slope;
   return mix(sky,paper,z*band);
  }
  void main(){
   vec2 p=(v-hSun.xy)*vec2(hSun.z,1.);
   float d=length(p);
   float glow=exp(-3.42*d);
   float y=max(0.,v.y-hSun.y+.09);
   vec3 c=mix(vec3(1.,.843,.632),vec3(.796,.443,.352),smoothstep(.0,.87,y));
   float f=(.57*sin(6.*v.y+cos(v.x*7.))+.24*sin(v.y*27.+cos(v.x*2.3))+.15*sin(v.y*59.+v.x*2.));
   c+=vec3(.11,.109,.086)*smoothstep(.34,.79,f)*smoothstep(0.,.17,y);
   c=mix(c,vec3(1.,.959,.76),min(1.,1.18*glow));
   c+=vec3(1.,.959,.683)*(.029*glow*(1.+sin(11.*atan(p.x,p.y)+1.7)));
   float az=bearing-atan(.499*v.x*hSun.z);
   float h=p.y-.05;
   float r1=-ridge(az,1.7),r2=-ridge(az,27.)-.154,r3=-ridge(az,11.82)-.317;
   c=mountain(c,vec3(1.,.777,.57),h,.51*(1.-glow),r1,.5-tooth(az*26.+h*7.7));
   c=mountain(c,vec3(.918,.625,.487),h,.40*(1.-glow),r2,clamp(15.*sin(az*23.+h*6.),-.46,.58));
   c=mountain(c,vec3(.827,.495,.438),h,.34*(1.-glow),r3,clamp(17.*sin(az*26.+h*6.+21.),-.46,.58));
   float rise=clamp(-h-.21,0.,1.1),roll=sin(8.0*az+2.8*rise)+.54*sin(23.*az-3.*rise);
   float crest=rise+.028*roll;
   float mist=.5+.46*sin(crest*18.+roll*.53)+.18*sin(crest*57.-roll);
   vec3 clouds=mix(vec3(.922,.57,.497),vec3(1.,.844,.602),smoothstep(-.1,.93,mist));
   float gild=smoothstep(.68,.96,mist)*smoothstep(.12,.86,rise);
   clouds+=vec3(.099,.109,.093)*gild*(.78+.22*cos(crest*178.));
   c=mix(c,clouds,.66*smoothstep(.12,.72,crest));
   c+=min(.155,exp(-abs(p.x)*5.2)*.132)*vec3(1.,.898,.66)*smoothstep(.034,.32,rise);
   c=mix(c,vec3(1.,1.,.916),1.-smoothstep(.098,.105,d));
   if(night>.0){vec2 skyUV=(v+vec2(.3*bearing,0.))*vec2(120.,80.);float star=step(.992,ran(floor(skyUV)))*(1.-smoothstep(.035,.19,length(fract(skyUV)-.5)));vec3 dusk=mix(vec3(.05,.055,.19),vec3(.345,.298,.52),1.-smoothstep(-.69,.91,v.y));dusk+=star*.77+(c.g-.68)*vec3(.19,.21,.27);c=mix(c,dusk,night);}
   c+=.028*(ran(gl_FragCoord.xy)-.5);
   gl_FragColor=vec4(c,1.);
  }`
 })
 const mesh=new T.Mesh(new T.PlaneGeometry(2,2),mat)
 mesh.frustumCulled=false;mesh.renderOrder=-50;mesh.visible=false;scene.add(mesh);return mesh
}
export const bookmarks=[
 ["start","人里・中央広場",0,2.3,0,38,15,0.22],
 ["scarlet","紅魔館",-58,3.1,-26,38,16,-0.32],
 ["hakugyoku","白玉楼",130,15.2,-90,33,14,0.12],
 ["eientei","永遠亭",47,4.8,42,31,14,-0.2],
 ["moriya","守矢神社",-58,10.8,-56,31,15,-0.36],
 ["firepit","灼熱地獄跡",-132,0.5,28,32,16,-0.09],
 ["ship","聖輦船",-92,9.2,58,33,14,0.25],
 ["yume","夢殿大祀廟",-36,2.7,34,31,15,0.01],
 ["castle","輝針城",44,16.2,-96,35,13,0.33],
 ["moon","月の都",118,14.2,76,35,16,0.22],
 ["doors","後戸の国",6,8.65,90,34,14,0.27],
 ["garden","霊長園",-126,1.85,-32,30,15,0.12],
 ["rainbow","月虹市場",-22,15.2,-90,33,14,0.45],
 ["asama","浅間浄穢山",-81,7.7,-64,30,14,-0.29],
 ["hakurei","博麗神社",86,6.6,-6,34,13,0.21],
 ["sun","太陽の畑",5,2,50,28,17,-0.42],
 ["dream","夢の世界",52,8.2,90,30,16,0.31]
]
