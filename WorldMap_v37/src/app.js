import {createScene} from './scene.js'
import {bookmarks} from './horizon.js'
import {route,choices,landings} from './path.js'
import {makeInk} from './ink.js'
const $=id=>document.getElementById(id)
const on=(id,fn)=>$(id).addEventListener('click',fn)
const icon=name=>'<svg aria-hidden="true"><use href="#'+name+'I"/></svg>'
document.querySelectorAll('[data-icon]').forEach(el=>el.innerHTML=icon(el.dataset.icon))
const clamp=(v,a,b)=>Math.max(a,Math.min(b,v))
const mix=(a,b,t)=>a+(b-a)*t
const tau=2*Math.PI
const textKinds={start:'出発点',gain:'無印',event:'イベント',property:'物件'}
const normalize=s=>s.normalize('NFKC').toLowerCase().replace(/[ァ-ヶ]/g,a=>String.fromCharCode(a.charCodeAt(0)-96)).replace(/[・ー\s　]/g,'')
const state={labels:true,clean:false,journey:false,walk:false,focus:-1,location:0,steps:0,trail:[0],options:[],destinations:null,fitTrail:false,preview:false,target:-1,route:[]}
async function start(){
 const canvas=$('map'),view=await createScene(canvas),{params:p,map}=view
 const {nodes,zones}=map,ink=makeInk(view,state)
 const id=new Map(nodes.map((n,i)=>[n.id,i])),zoneName=new Map(zones.map(z=>[z.id,z.name]))
 const motion=matchMedia('(prefers-reduced-motion: reduce)')
 const mobile=()=>innerWidth<=770||innerHeight<=540
 const portrait=()=>innerHeight>innerWidth*1.13
 const w=()=>innerWidth,h=()=>innerHeight
 const village=()=>({x:0,z:0,y:1.4,yaw:0,elev:55,span:Math.min(82,Math.max(42,Math.max(58*w()/h(),54)*.82))})
 const atlas=()=>portrait()?{x:0,z:-8,y:3,yaw:Math.PI/2,elev:73,span:Math.max(293,350*w()/(h()-118))}:{x:0,z:0,y:4,yaw:0,elev:68,span:Math.max(392,247*w()/Math.max(200,h()-(h()<600?90:117)))}
 const stepSpan=()=>clamp((mobile()?16:21)*w()/h(),19,56)
 const legs=new Map()
 for(const r of map.roads)for(let j=1;j<r.nodes.length;j++){
  const a=r.nodes[j-1],b=r.nodes[j],path=r.path.slice((j-1)*r.stride,j*r.stride+1)
  path.forEach((point,i)=>{point.normal=r.normals[(j-1)*r.stride+i]})
  legs.set(a+':'+b,path);legs.set(b+':'+a,path.slice().reverse())
 }
 let travel=null,lastTrail=[]
 const up=new view.T.Vector3(0,1,0)
 const surfaceUp=new view.T.Vector3()
 function align(a,b=a,t=0){
  surfaceUp.set(...a).lerp(new view.T.Vector3(...b),t).normalize()
  view.piece.quaternion.setFromUnitVectors(up,surfaceUp)
 }
 function pose(i){
  const n=nodes[i],q=[...(i===map.start?map.spawns[0]:n.xyz)]
  q.normal=n.normal
  return q
 }
 function roll(trail){
  const target=pose(trail.at(-1))
  if(!motion.matches&&lastTrail.length&&lastTrail.length<trail.length&&lastTrail.every((v,j)=>v===trail[j])){
   const path=[pose(trail[lastTrail.length-1])]
   for(let j=lastTrail.length;j<trail.length;j++){
    const a=trail[j-1],b=trail[j],points=legs.get(a+':'+b)
    for(const q of points.slice(1,-1)){
     if((a===map.start||b===map.start)&&Math.hypot(q[0],q[2])<2.18)continue
     const nearest=Math.min(...[a,b].map(i=>Math.hypot(nodes[i].xyz[0]-q[0],nodes[i].xyz[2]-q[2])-(nodes[i].hub?1.2:nodes[i].kind==='gain'?.63:.9)))
     const sample=[q[0],q[1]-.169*clamp((nearest-.23)/.53,0,1),q[2]]
     sample.normal=q.normal
     path.push(sample)
    }
    path.push(pose(b))
   }
   travel={path,start:performance.now(),duration:330*(trail.length-lastTrail.length)}
   invalidate()
  }else{
   travel=null
   view.piece.position.fromArray(target)
   align(target.normal)
  }
  lastTrail=trail.slice()
 }
 let frame=0,drawing=false,tween=null,wide=false
 function restrain(){
  const b=map.boundary
  p.x=clamp(p.x,-b.x,b.x);p.z=clamp(p.z,-b.z,b.z)
  // Follow the actual perimeter even at the indented corners of the map.
  let nearest=null,d2=Infinity
  for(const n of nodes){
   const dx=p.x-n.xyz[0],dz=p.z-n.xyz[2],d=dx*dx+dz*dz
   if(d<d2){nearest=n;d2=d}
  }
  if(d2>15*15){
   const t=15/Math.sqrt(d2)
   p.x=mix(nearest.xyz[0],p.x,t);p.z=mix(nearest.xyz[2],p.z,t)
  }
  if(state.journey){
   p.span=clamp(p.span,Math.max(6,6*w()/h()),Math.max(65,54*w()/h()))
   p.elev=clamp(p.elev,6,77)
   p.y=clamp(p.y,-20,40)
  }else{
   p.span=clamp(p.span,Math.max(9,11*w()/h()),Math.max(405,atlas().span*1.05,state.preview?880:0))
   p.elev=clamp(p.elev,28,88)
  }
 }
 function invalidate(three=true){
  drawing||=three
  if(!frame)frame=requestAnimationFrame(draw)
 }
 function draw(t){
  frame=0
  if(travel){
   const {path,start,duration}=travel
   const u=clamp((t-start)/duration,0,1)*(path.length-1)
   const i=Math.min(path.length-2,Math.floor(u))
   align(path[i].normal,path[i+1].normal,u-i)
   view.piece.position.fromArray(path[i].map((v,j)=>mix(v,path[i+1][j],u-i)))
   drawing=true
   if(u>=path.length-1)travel=null
   else invalidate()
  }
  if(tween){
   const {from,to,delay,began}=tween
   const k=clamp((t-began)/delay,0,1),u=k*k*(3-2*k)
   for(const a in from)p[a]=mix(from[a],to[a],u)
   p.span+=Math.sin(Math.PI*u)*tween.arc
   drawing=true
   if(k===1)tween=null
   else invalidate()
  }
  restrain()
  if(drawing){view.draw();drawing=false}
  ink.paint()
 }
 function stop(){tween=null;wide=false}
 function glide(target,delay=375,arc=false){
  stop()
  const from={...p},to={...p,...target}
  to.yaw-=Math.round((to.yaw-from.yaw)/tau)*tau
  if(!motion.matches&&delay){
   tween={from,to,began:performance.now(),delay,arc:arc?Math.min(94,Math.hypot(to.x-from.x,to.z-from.z)*.64):0}
  }else Object.assign(p,to)
  invalidate()
 }
 function offset(dx,dy,span=p.span,elev=p.elev,yaw=p.yaw){
  const sx=dx*span/w(),sz=dy*span/w()/Math.sin(elev*Math.PI/180)
  return [Math.cos(yaw)*sx+Math.sin(yaw)*sz,Math.cos(yaw)*sz-Math.sin(yaw)*sx]
 }
 function pan(dx,dy){
  const [ox,oz]=offset(dx,dy)
  p.x-=ox;p.z-=oz
 }
 function zoom(factor,x=w()/2,y=h()/2){
  stop()
  const a=p.span;p.span*=factor;restrain()
  if(state.journey){invalidate();return}
  const [ox,oz]=offset(x-w()/2,y-h()/2,a-p.span)
  p.x+=ox;p.z+=oz;invalidate()
 }
 function closeCard(){
  $('card').hidden=true;state.focus=-1
  if(state.preview){state.preview=false;state.route=[]}
  invalidate(false)
 }
 function closeList(){
  const returnFocus=$('list').contains(document.activeElement)
  $('list').hidden=true
  if(returnFocus)$('browse').focus({preventScroll:true})
  invalidate(false)
 }
 function closeMini(){$('mini').hidden=true;$('miniOpen').setAttribute('aria-expanded','false');invalidate(false)}
 function closeAll(){closeCard();closeList();closeMini();exitWalk()}
 function moveToOverview(){closeAll();glide(atlas(),435);wide=true}
 function moveToPlaza(){closeAll();glide(village(),455,true)}
 function centered(index,span,angle,yaw,ox,oy,model=false){
  const n=nodes[index],data=n.xyz.slice()
  const axis=n.model||n.anchor
  if(model&&axis)for(let k=0;k<3;k++)data[k]=mix(data[k],axis[k],n.hub?.63:.49)
  const [dx,dz]=offset(ox,oy,span,angle,yaw)
  return {x:data[0]-dx,y:data[1]+(model&&n.hub?1.06:0),z:data[2]-dz,elev:angle,span,yaw}
 }
 function detail(i,jump=false,sub=0){
  if(i<0||!nodes[i])return
  closeAll()
  const parent=nodes[i],pages=[parent,...(parent.inside||[])]
  const n=sub?{...parent,...pages[sub]}:parent
  const selector=$('inside')
  selector.hidden=pages.length<2
  selector.replaceChildren(...pages.map((v,j)=>new Option(j?'　'+v.name:'案内　'+v.name,j)))
  selector.value=sub
  selector.onchange=()=>detail(i,false,+selector.value)
  state.focus=i;$('card').hidden=false
  $('follow').hidden=$('showPlace').hidden=true;$('from').hidden=false
  $('plan').hidden=state.location===i
  if(!$('plan').hidden){
   const count=route(nodes,state.location,i).length-1
   $('planTitle').textContent='道を見る　'+(state.location?'現在地':'広場')+'から最短 '+count+' マス'
  }
  $('cardTop').textContent=zoneName.get(n.zone)+'　／　'+(n.hub?'大拠点 '+String(n.hub).padStart(2,'0')+'・':'')+textKinds[n.kind]
  $('place').textContent=n.name
  $('citeTag').hidden=!n.cite
  if(n.cite)$('citeTag').textContent='元ネタ：'+n.cite
  $('note').textContent=n.note||'このマスでは何も起きません。'
  if(n.origin&&!n.note){
   const [a,b,k,l]=n.origin
   $('note').textContent='特に決まった催しのない道中の無印マスです。'+nodes[id.get(a)].name+'と'+nodes[id.get(b)].name+'を結ぶ道の '+k+' マス目にあたります。'
  }
  $('source').hidden=!n.source
  $('source').textContent=n.ref==='+'?'参考資料 ↗':'THBWiki ↗'
  if(n.source)$('source').href=n.source
  else $('source').removeAttribute('href')
  const small=mobile(),landscape=h()<=600&&w()>h(),side=!small||landscape
  const ox=side?Math.max(0,Math.min(180,405-w()*.28)):-18,oy=!side?-Math.min(88,h()*.135):0
  const span=clamp((n.hub?23:18)*w()/h(),n.hub?19:14,54)
  const face=['scarlet','garden','hakugyoku','mari','alice','hole','lift','onsen','palace','mine'].includes(n.id)
  const yaw=face?n.yaw+(n.id==='hakugyoku'?-.36:.22):n.hub?(n.id==='yume'?n.yaw:0):jump?0:p.yaw
  const amount=n.id==='hakugyoku'?Math.max(span,38):span
  glide(centered(i,amount,face?53:n.hub?45:65,yaw,ox,oy,true),jump?480:310,jump)
 }
 function routePose(indices=state.route,selecting=false){
  // Frame the actual terrain at a high angle, keeping the ends outside of the card.
  const panel=$(selecting?'walk':'card').getBoundingClientRect(),tools=$('tools').getBoundingClientRect()
  const angle=69,c=Math.cos(angle*Math.PI/180),s=Math.sin(angle*Math.PI/180)
  const xs=[],zs=[]
  for(const i of indices){
   const [x,y,z]=nodes[i].xyz
   xs.push(x);zs.push(z*s-y*c)
  }
  const x0=Math.min(...xs),z0=Math.min(...zs),x1=Math.max(...xs),z1=Math.max(...zs)
  const side=panel.right<w()*.49&&panel.left<w()*.15&&(w()/h()>1.23||h()<=600)
  const left=side?panel.right+13:12,right=tools.left-8,top=mobile()?62:101,bottom=side?h()-21:panel.top-12
  const freeW=Math.max(65,right-left),freeH=Math.max(83,bottom-top)
  const marginX=selecting?Math.min(44,.18*freeW):Math.min(76,.29*freeW)
  const marginY=selecting?Math.min(44,.18*freeH):Math.min(87,.31*freeH)
  const span=Math.max(18,18*w()/h(),(x1-x0+6)*w()/(freeW-marginX),(z1-z0+6)*w()/(freeH-marginY))
  const dx=((left+right-w())*.5)*span/w(),dy=((top+bottom-h())*.5)*span/w()
  return {x:(x0+x1)*.5-dx,y:3,z:((z0+z1)*.5+3*c-dy)/s,span,elev:angle,yaw:0}
 }
 on('plan',()=>{
  state.route=route(nodes,state.location,state.focus)
  if(state.route.length<2)return
  state.preview=true
  $('inside').hidden=true
  $('cardTop').textContent='出発　'+nodes[state.location].name
  $('citeTag').hidden=true
  $('plan').hidden=$('from').hidden=$('source').hidden=true
  $('showPlace').hidden=$('follow').hidden=false
  $('note').textContent='最短 '+(state.route.length-1)+' マス'
  glide(routePose(),395)
 })
 on('showPlace',()=>detail(state.focus,true,+$('inside').value))
 on('follow',()=>enterWalk(state.location,state.focus))
 const list=nodes.flatMap((parent,i)=>parent.cite?[parent,...(parent.inside||[])].map((page,sub)=>{
  const n=sub?{...page,zone:parent.zone,kind:'insideMark'}:parent
  return {n,i,sub,key:normalize([n.name,zoneName.get(n.zone),n.cite||'',...(n.aliases||[]),n.ref||'',n.id].join(' '))}
 }):[])
 const realms=new Set('sky nether air moon animal hell higan old fire legacyM makai back dream outside'.split(' '))
 let filter='all'
 function search(){
  const query=normalize($('query').value)
  const results=list.filter(({n,key})=>key.includes(query)&&(filter==='all'||(filter==='hubs'&&n.hub)||(filter==='shops'&&n.kind==='property')||(filter==='other'&&realms.has(n.zone))))
  const box=$('entries');box.replaceChildren();box.scrollTop=0
  $('count').textContent=results.length+' 件'
  if(!results.length)box.innerHTML='<p>一致する場所が見つかりません。<br>地名の一部でも検索できます。</p>'
  const frag=document.createDocumentFragment()
  for(const z of zones){
   const found=results.filter(t=>t.n.zone===z.id)
   if(!found.length)continue
   const title=document.createElement('h3');title.textContent=z.name;frag.append(title)
   for(const {n,i,sub} of found){
    const b=document.createElement('button')
    const symbol=document.createElement('b');symbol.className=n.hub?'hub':n.kind
    const arrow=document.createElement('i');arrow.innerHTML=icon('go')
    b.dataset.id=n.id
    b.append(symbol,document.createTextNode(n.name),arrow)
    b.onclick=()=>detail(i,true,sub)
    frag.append(b)
   }
  }
  box.append(frag)
 }
 function chooseFilter(k){
  filter=k
  for(const btn of $('filter').children)btn.setAttribute('aria-pressed',String(btn.value===filter))
  search()
 }
 function browse(){
  if(!$('list').hidden)return closeList()
  closeAll();$('query').value='';$('list').hidden=false;chooseFilter('all')
  if(!mobile())$('query').focus()
 }
 $('query').oninput=search
 $('query').onkeydown=e=>{if(e.key==='Enter'&&!e.isComposing)$('entries').querySelector('button')?.click()}
 $('filter').onclick=e=>{if(e.target.value)chooseFilter(e.target.value)}
 function positionWalk(animate=true){
  if(state.fitTrail)return glide(routePose(state.trail,true),animate?265:0)
  if(state.destinations){
   const fit=routePose([...state.trail,...state.destinations.keys()],true)
   return glide(fit,animate?275:0)
  }
  const landscape=h()<=600&&w()>h()
  const tx=landscape?Math.min(122,w()*.2):mobile()?-15:0
  const ty=mobile()&&!landscape?-Math.min(65,h()*.09):0
  const span=stepSpan()
  const i=state.trail.at(-1)
  glide(centered(i,span,74,p.yaw,tx,ty),animate?195:0)
 }
 function landingOptions(){
  const list=$('landingList'),ends=state.destinations
  list.hidden=!ends
  $('walkStatus').hidden=!!ends
  if(!ends)return
  const title=new Option('止まれる '+ends.size+' か所から選択','')
  title.disabled=true
  list.replaceChildren(title)
  for(const kind of ['property','event','gain','start']){
   const group=document.createElement('optgroup')
   group.label=textKinds[kind]
   for(const i of ends.keys()){
    const n=nodes[i]
    if(n.kind!==kind)continue
    let label=n.name
    if(!n.note&&n.origin){
     const [a,b,k]=n.origin
     label=nodes[id.get(a)].name+' → '+nodes[id.get(b)].name+'　'+k+'マス目'
    }
    group.append(new Option(label,String(i)))
   }
   if(group.children.length)list.append(group)
  }
  list.selectedIndex=0
 }
 $('landingList').onchange=e=>{if(e.target.value!=='')chooseStep(Number(e.target.value))}
 function updateWalk(move=true,selecting=false,fit=false){
  const trail=state.trail,here=trail.at(-1),previous=trail.at(-2),left=state.steps-trail.length+1
  roll(trail)
  view.piece.visible=true
  state.options=left>0?choices(nodes,trail):[]
  state.route=state.target>=0?route(nodes,here,state.target,previous):[]
  state.fitTrail=fit&&trail.length>=3
  state.destinations=selecting&&left>1?landings(nodes,trail,left,state.route):null
  $('reach').hidden=left<2
  $('reach').setAttribute('aria-pressed',String(!!state.destinations))
  $('reach').textContent=state.destinations?'一歩ずつ':'行き先'
  $('reach').title=state.destinations?'一歩ずつ選ぶ':'残りの歩数でちょうど到着できるマスを表示'
  $('hint').hidden=state.target<0
  if(state.target>=0){
   const distance=state.route.length-1
   $('hintPlace').textContent=nodes[state.target].name+(distance?'まで '+distance+' マス':left?'を通過':'に到着')
   $('advance').hidden=left<=0||distance<left
   $('advance').textContent='道なりに '+left+' 歩'
  }
  $('numbers').hidden=!!state.steps;$('steps').hidden=!state.steps
  $('undo').disabled=trail.length===1
  $('accept').disabled=left>0
  $('walkTitle').textContent=state.steps?(left?'あと '+left+' マス':'到着を確認'):'歩数を選択'
  $('walkStatus').textContent=(left>0?'光るマスを選択　':state.steps?'到着　':'出発　')+nodes[here].name
  if(state.steps&&left===0&&nodes[here].name.indexOf('・無印')===-1&&!nodes[here].name.endsWith('・出来事'))$('walkStatus').textContent+='　'+textKinds[nodes[here].kind]
  landingOptions()
  if(move)positionWalk()
  invalidate(false)
 }
 function enterWalk(i=state.location,target=-1){
  closeAll()
  state.location=i;state.walk=true;state.target=target;state.trail=[i];state.steps=0
  $('trial').hidden=true;$('walk').hidden=false
  updateWalk()
 }
 function exitWalk(){
  travel=null;lastTrail=[]
  state.walk=false;state.steps=0;state.target=-1;state.route=[];state.options=[];state.destinations=null;state.fitTrail=false;state.trail=[state.location]
  if(view.piece.visible){view.piece.visible=false;invalidate()}
  $('trial').hidden=false;$('walk').hidden=true;invalidate(false)
 }
 function chooseStep(i){
  if(state.destinations){
   const path=state.destinations.get(i)
   if(!path)return
   state.trail.push(...path);updateWalk(true,false,true)
   return
  }
  if(!state.options.includes(i))return
  state.trail.push(i);updateWalk()
 }
 function chooseNumber(num){
  state.steps=num;state.trail=[state.location];updateWalk()
 }
 $('numbers').onclick=e=>{
  const b=e.target.closest('button');if(b)chooseNumber(b.id==='roll'?Math.floor(Math.random()*6)+1:Number(b.value))
 }
 on('restart',()=>enterWalk(0))
 on('trial',()=>enterWalk());on('from',()=>enterWalk(state.focus));on('exitWalk',exitWalk)
 on('reach',()=>{
  if(!state.walk)return
  closeMini()
  updateWalk(true,!state.destinations)
 })
 on('advance',()=>{
  const rest=state.steps-state.trail.length+1
  if(rest<=0||!state.walk||state.route.length<=rest)return
  state.trail.push(...state.route.slice(1,rest+1))
  updateWalk(true,false,true)
 })
 on('undo',()=>{if(state.trail.length>1){state.trail.pop();updateWalk()}})
 on('abort',()=>chooseNumber(0))
 on('accept',()=>{if(state.trail.length===state.steps+1){state.location=state.trail.at(-1);if(state.location===state.target)state.target=-1;chooseNumber(0)}})
 on('center',()=>{state.fitTrail=false;positionWalk()})
 const lookouts=[
  ['pub','鯢呑亭',7.56,2.14,-1.72,8.6,24,.52],
  ['suzu','鈴奈庵',10.82,2.09,-14.92,8.8,21,.08],
  ['hieda','稗田邸',-13.36,2.32,-14,14,34,.12],
  ['paddy','里の田園',-11,1.55,27,22,34,.24],
  ['bamboo','迷いの竹林',45,4.26,44,25,27,-.26],
  ['eastSpring','博麗神社の間欠泉',91.1,4.1,8.75,19,29,-.16],
  ['pond','置いてけ堀',43,2.1,-31,16,31,.22],
  ['rope','守矢の索道',-60,7,-47.4,40,33,.25],
  ['sanzu','三途の河',-118,2.95,-80,44,37,.06],
  ['kyuto','旧都',-128,-1,10,40,26,.23],
  ['animal','畜生界',-126,3,-34,49,29,.39],
  ['tokyo','外の世界',139,7,-6,53,27,.51],
  ['scarletGate','紅魔館正門',-63,7,-18.6,14,27,.58],
  ['fall','九天の滝',-34.6,8.2,-50.8,23,35,.29],
  ['mine','虹龍洞',-18.5,15.3,-77.1,12.5,31,1.54],
  ['ropeStreet','索道前商店町',-57.57,4.58,-39.8,21,40,-.27]
 ]
 for(const b of bookmarks){
  const n=nodes[id.get(b[0])],a=n.model||n.anchor
  if(a&&n.id!=='start'){
   const r=a[3]
   b[2]=a[0];b[3]=a[1]+(n.id==='castle'?3.2:n.id==='hakugyoku'?-2.83:n.id==='firepit'?-2:.65);b[4]=a[2]
   b[5]=Math.max(n.id==='castle'?35:17,({firepit:4.25,hakugyoku:3.86,doors:4.5,garden:4.15,rainbow:4.48,scarlet:4.13,moon:4.36,asama:3.85,yume:3.94})[n.id]*r||3.7*r)
   b[6]=({garden:55,firepit:43,hakugyoku:51,moriya:34,eientei:37,doors:34,ship:22,rainbow:22,moon:33})[n.id]||24
   b[7]=(n.yaw||0)+(n.id==='doors'?.016:n.id==='hakugyoku'?-.24:.23)
  }
  if(['scarlet','hakugyoku','garden'].includes(n.id)){
   b[2]=mix(b[2],n.xyz[0],.29);b[4]=mix(b[4],n.xyz[2],.29)
   b[3]=mix(b[3],n.xyz[1],.36)
   b[6]=n.id==='scarlet'?33:55
  }
  if(n.id==='sun')b[3]=6.3
 }
 const levels={bamboo:8.1,eastSpring:9.7,pond:5.6,rope:12.8,kyuto:-11,animal:-5,tokyo:9,fall:13.8,ropeStreet:10.25}
 for(const b of lookouts)if(b[0] in levels)b[3]=levels[b[0]]
 const terrace=nodes[id.get('paddy')]
 if(terrace.anchor)lookouts[3].splice(2,6,...terrace.anchor.slice(0,3),16,35,terrace.yaw+.37)
 const details=[
  ['canal','柳の運河',21,32,-.77],['fire','火の見櫓',11,26,.22,1.36],
  ['temple','命蓮寺',13.7,16,.08],['grave','命蓮寺墓地',14,31,.18],
  ['shinsen','神霊廟',14,19,.14],['villa','茨華仙邸',14,28,.29],
  ['casino','駒草の賭場',13,22,.17],['tengu','天狗の集落',16,29,.26],
  ['power','間欠泉センター地上',13,22,.22,1.32],['genbu','玄武の沢',12.2,24,-.17],
  ['kourin','香霖堂',13,16,.09],['mari','霧雨魔法店',14,18,.18],
  ['alice','アリスの家',12,20,.25],['signal','電波塔',14,33,.52,2.2],
  ['ice','チルノの家',10,24,.3],['stage','太陽の畑のライブステージ',14,18,.08],
  ['onsen','旧地獄温泉街',16,25,.23],['palace','地霊殿',14,17,.12],
  ['reactor','核融合炉',16,37,-.47],['watatsuki','綿月邸',12,23,.12],
  ['school2','東深見高校',17,45,-.37],['zenko','善光寺',13,15,.12]
 ]
 for(const [key,label,span,elev,offset,dy=0] of details){
  const n=nodes[id.get(key)], [x,y,z]=n.anchor
  const angle=['power','genbu','canal'].includes(key)?0:(n.yaw??clamp(Math.atan2(n.xyz[0]-x,n.xyz[2]-z),-.55,.55))
  const scale=({mari:1.39,canal:1.13,fire:1.18,signal:1.22,stage:1.29,shinsen:1.28,alice:1.38,zenko:1.43,power:1.27,kourin:1.28,palace:1.48,temple:1.43})[key]||1.19
  const up=({signal:.74,stage:1.02,zenko:.91,mari:.52,temple:.78,shinsen:.55,watatsuki:.51,alice:.88,power:.53,villa:.28,palace:1.03,reactor:.68,kourin:.25})[key]||0
  lookouts.push([key,label,x,y+dy+up,z,span*scale,elev,angle+offset])
 }
 lookouts.push(['sai','賽の河原',-107,3.55,-82,16,34,.21],['kyutoE','旧地獄街道',-116,-9.6,11,31,35,-.89],
  ['makai','魔界と法界',-134,-4,69,49,37,.23],['kyoto','秘封倶楽部の時代',137,10.3,-29,45,31,-.42],
  ['sumireko','菫子の時代',123,9.2,4.8,32,47,.42])
 const arch=nodes[id.get('torii')].gate
 const [gx,gy,gz]=arch.center
 lookouts.push(['torii','博麗の大鳥居',gx,gy+1.77,gz,11,16,arch.yaw+.08],
  ['rim','外輪の峰々',-14,14,-36,82,18,-.49])
 bookmarks.push(...lookouts)
 $('tourTitle').replaceChildren(...bookmarks.map((b,j)=>new Option(b[1],String(j))))
 $('tourTitle').onchange=()=>{showScene(Number($('tourTitle').value));$('tourTitle').blur()}
 let savedView=null,bookmark=0
 function showScene(k){
  bookmark=(k+bookmarks.length)%bookmarks.length
  const [,name,x,y,z,span,elev,yaw]=bookmarks[bookmark]
  $('tourNo').textContent='夕 景　'+String(bookmark+1).padStart(2,'0')+' ／ '+bookmarks.length
  $('tourTitle').value=String(bookmark)
  stop();view.evening(bookmarks[bookmark][0])
  Object.assign(p,{x,y,z,span:span*clamp(w()/h()/1.71,.42,1.37),elev,yaw})
  invalidate()
 }
 function enterTour(k){
  if(state.journey)return
  if(k===undefined){
   const focus=nodes[state.focus]
   if(focus)k=bookmarks.findIndex(b=>b[0]===focus.id)
   if(!focus||k===-1)k=wide?0:bookmarks.map(([,n,x,,z],i)=>[Math.hypot(p.x-x,p.z-z),i]).sort((a,b)=>a[0]-b[0])[0][1]
  }
  savedView={p:{...(tween?.to||p)},wide,showPiece:view.piece.visible}
  view.piece.visible=false
  state.journey=true;view.journey(true);document.body.classList.add('tour');$('tour').hidden=false
  showScene(k)
 }
 function exitTour(){
  if(!state.journey)return
  stop();state.journey=false;view.journey(false);document.body.classList.remove('tour');$('tour').hidden=true
  wide=savedView.wide
  Object.assign(p,wide?atlas():savedView.p);view.piece.visible=savedView.showPiece
  if(state.walk)positionWalk(false)
  else if(state.preview)Object.assign(p,routePose())
  invalidate()
 }
 on('journey',()=>enterTour());on('prevScene',()=>showScene(bookmark-1));on('nextScene',()=>showScene(bookmark+1))
 on('finishTour',exitTour)
 function toggleClean(){
  state.clean=!state.clean;$('furniture').hidden=state.clean;$('back').hidden=!state.clean
  invalidate(false)
 }
 function toggleLabels(){
  state.labels=!state.labels;$('tags').setAttribute('aria-pressed',String(state.labels));$('tags').querySelector('i').innerHTML=icon(state.labels?'tag':'hidden')
  invalidate(false)
 }
 on('all',moveToOverview);on('home',moveToPlaza);on('browse',browse)
 on('exitCard',closeCard);on('exitList',closeList)
 on('near',()=>zoom(.74));on('far',()=>zoom(1/.74))
 on('tilt',()=>glide({elev:p.elev<47?58:p.elev<72?86:35}))
 on('north',()=>glide({yaw:0}))
 on('tags',toggleLabels);on('clear',toggleClean);on('back',toggleClean)
 on('help',()=>$('guide').showModal());on('exitGuide',()=>$('guide').close())
 $('guide').onclick=e=>{if(e.target===$('guide')){
  const r=$('guide').getBoundingClientRect()
  if(e.clientX<r.left||e.clientX>r.right||e.clientY<r.top||e.clientY>r.bottom)$('guide').close()
 }}
 on('miniOpen',()=>{
  if(!$('mini').hidden)return closeMini()
  closeCard();$('mini').hidden=false;$('miniOpen').setAttribute('aria-expanded','true');invalidate(false)
 })
 on('mini',e=>{
  const r=$('mini').getBoundingClientRect()
  const x=((e.clientX-r.left)/r.width-.5)*328,z=((e.clientY-r.top)/r.height-.5)*224
  const nearest=nodes.reduce((a,n,i)=>{
   const d=Math.hypot(n.xyz[0]-x,n.xyz[2]-z)
   return d<a.d?{d,i}:a
  },{d:Infinity})
  if(mobile())closeMini()
  glide({x,z,y:nodes[nearest.i].xyz[1],span:clamp(p.span,30,65)},380,true)
 })
 function hit(e){return ink.hit(e.clientX,e.clientY,e.pointerType!=='mouse')}
 const pts=new Map()
 let gesture=null
 function two(){
  const [a,b]=[...pts.values()]
  return {x:(a.clientX+b.clientX)*.5,y:(a.clientY+b.clientY)*.5,
   angle:Math.atan2(a.clientY-b.clientY,a.clientX-b.clientX),
   length:Math.max(10,Math.hypot(a.clientY-b.clientY,a.clientX-b.clientX))}
 }
 canvas.oncontextmenu=e=>e.preventDefault()
 canvas.onwheel=e=>{
  e.preventDefault()
  const d=e.deltaY*(e.deltaMode===1?17:e.deltaMode===2?540:1)
  zoom(Math.exp(clamp(d*(e.ctrlKey?.005:.00138),-.55,.55)),e.clientX,e.clientY)
 }
 canvas.onpointerdown=e=>{
  if(pts.size>=2)return
  canvas.setPointerCapture(e.pointerId)
  pts.set(e.pointerId,e);canvas.style.cursor='grabbing'
  if(pts.size===1)gesture={x:e.clientX,y:e.clientY,rotate:e.button!==0||e.shiftKey,moved:false}
  else gesture.moved=true
 }
 canvas.onpointermove=e=>{
  if(!pts.has(e.pointerId)){
   if(e.pointerType==='mouse')canvas.style.cursor=hit(e)===-1?'grab':'pointer'
   return
  }
  const last=pts.get(e.pointerId),prev=pts.size===2?two():null
  pts.set(e.pointerId,e)
  if(!gesture.moved&&Math.hypot(e.clientX-gesture.x,e.clientY-gesture.y)<5)return
  gesture.moved=true;stop()
  const dx=e.clientX-last.clientX,dy=e.clientY-last.clientY
  if(prev){
   const curr=two()
   pan(curr.x-prev.x,curr.y-prev.y)
   zoom(prev.length/curr.length,curr.x,curr.y)
   p.yaw+=curr.angle-prev.angle
  }else if(gesture.rotate){p.yaw+=dx*.008;p.elev+=dy*.265}
  else pan(dx,dy)
  invalidate()
 }
 function release(e){
  if(!pts.has(e.pointerId))return
  pts.delete(e.pointerId)
  if(pts.size)return
  canvas.style.cursor='grab'
  if(e.type==='pointerup'&&!gesture.moved&&!state.clean&&!gesture.rotate&&!state.journey){
   if(!$('list').hidden)return closeList()
   const i=hit(e)
   if(state.walk)chooseStep(i)
   else if(i<0)closeCard()
   else detail(i)
  }
 }
 canvas.onpointerup=canvas.onpointercancel=canvas.onlostpointercapture=release
 window.addEventListener('keydown',e=>{
  if(e.metaKey||e.ctrlKey||e.altKey||e.isComposing||$('guide').open||e.target.tagName==='SELECT')return
  if(e.key==='Escape'){
   if(state.clean)toggleClean()
   else if(state.journey)exitTour()
   else if(state.destinations)updateWalk()
   else if(state.walk)exitWalk()
   else closeAll()
   e.preventDefault();return
  }
  if(e.target.tagName==='INPUT'&&!$('list').hidden)return
  const key=e.key.toLowerCase()
  if(key==='p'&&!state.clean){if(state.journey)exitTour();else enterTour();return}
  if(state.journey){
   if(['arrowleft','arrowright'].includes(key)){e.preventDefault();showScene(bookmark+(key==='arrowleft'?-1:1));return}
   if(['arrowup','arrowdown'].includes(key)){p.y+=key==='arrowup'?1:-1;invalidate();e.preventDefault();return}
   if(!['e','q','f','+','=','-','?'].includes(key))return
  }
  const nav={arrowleft:[1,0],arrowright:[-1,0],arrowup:[0,1],arrowdown:[0,-1]}[key]
  if(nav){stop();pan(nav[0]*73,nav[1]*73);invalidate();e.preventDefault();return}
  if(['q','e'].includes(key)){stop();p.yaw+=(key==='e'?1:-1)*.137;invalidate();return}
  const btn={m:'all',h:'home',g:'miniOpen',t:'tilt',n:'north',l:'tags',f:'clear','/':'browse','?':'help','+':'near','=':'near','-':'far'}[key]
  if(btn&&(!state.clean||['f','+','=','-','t','n'].includes(key))){e.preventDefault();$(btn).click()}
 })
 function resized(){
  view.resize();ink.resize()
  if(state.journey)showScene(bookmark)
  else if(wide){tween=null;Object.assign(p,atlas())}
  else if(state.walk)positionWalk(false)
  else if(state.preview){tween=null;Object.assign(p,routePose())}
  invalidate()
 }
 window.addEventListener('resize',resized)
 canvas.addEventListener('webglcontextlost',e=>{e.preventDefault();$('loading').hidden=false})
 canvas.addEventListener('webglcontextrestored',()=>{view.renderer.shadowMap.needsUpdate=true;invalidate();$('loading').hidden=true})
 const init=location.hash.slice(1)
 if(init==='world'){wide=true;Object.assign(p,atlas())}
 else Object.assign(p,village())
 if(init&&id.has(init)&&init!=='start')detail(id.get(init),true)
 if(init==='journey'||init.startsWith('journey/'))enterTour(Math.max(0,bookmarks.findIndex(b=>b[0]===init.slice(8))))
 $('furniture').hidden=false
 $('loading').hidden=true
 invalidate()
}
start().catch(e=>{
 console.error(e);$('loading').querySelector('p').textContent='盤面を開けませんでした。WebGL 2 が有効な最新版の Chrome または Edge でお試しください。'
})
