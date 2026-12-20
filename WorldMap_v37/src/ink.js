// Screen-space lettering stays crisp at every scale. Terrain remains part of the GLB.
const priority='hakurei mist mountain magic sun bamboo out sanzu temple oldM dream hell torifune oldE oldH palace kyuto kasen sky animal hokkai shinsen kourin genbu muenzuka stage suzu pub school canal mari alice tengu library grave heaven dreamM fairy oldShip capital kaian orchard near'.split(' ')
const serif='"Yu Mincho","Hiragino Mincho ProN","Noto Serif JP",serif'
const sans='"Yu Gothic UI","Meiryo","Hiragino Sans","Noto Sans JP",sans-serif'
export function makeInk(view,state){
 const {map,T,params:p}=view, nodes=map.nodes
 const cv=document.getElementById('overlay'),ctx=cv.getContext('2d')
 const mini=document.getElementById('mini'),m=mini.getContext('2d')
 const obstacle=[...document.querySelectorAll('.obstacle')]
 const v=new T.Vector3(),xy=nodes.map(()=>({})),paths=new Map()
 let w,h,ratio,scale,px,compact,labels=[],mask=[],footprints=[]
 for(const r of map.roads){
  for(let i=1;i<r.nodes.length;i++){
   const a=r.nodes[i-1],b=r.nodes[i],chunk=r.path.slice((i-1)*r.stride,i*r.stride+1)
   paths.set(a*nodes.length+b,chunk); paths.set(b*nodes.length+a,chunk.slice().reverse())
  }
 }
 const indexed=nodes.map((n,i)=>{
  const k=priority.indexOf(n.id)
  const order=n.hub?1:n.kind==='start'?0:k<0?n.detail?300:n.origin?400:200:k+2
  return {i,order}
 }).filter(({i})=>!!nodes[i].cite||nodes[i].kind==='start').sort((a,b)=>a.order-b.order)
 const zones=new Map(map.zones.map(z=>[z.id,z.name]))
 function resize(){
  w=cv.clientWidth;h=cv.clientHeight
  ratio=Math.min(2,devicePixelRatio)
  cv.width=w*ratio;cv.height=h*ratio;ctx.setTransform(ratio,0,0,ratio,0,0)
  compact=w<=770||h<=540;scale=Math.min(1.22,Math.max(.90,w/1440))
 }
 function project(pos,to={}){
  v.fromArray(pos).project(view.camera)
  to.x=(v.x+1)*w*.5;to.y=(1-v.y)*h*.5
  return to
 }
 function blockers(){
  mask=obstacle.filter(el=>el.offsetWidth>0).map(el=>{
   const b=el.getBoundingClientRect()
   return {x:b.x-3,y:b.y-3,w:b.width+6,h:b.height+6}
  })
 }
 function plaque(i,order){
  const node=nodes[i],{x,y}=xy[i],strong=order<2,local=order<13,near=px>12
  if(x<0||y<0||x>w||y>h)return
  if(!strong){
   if(order>=300&&px<(order===300?21:25))return
   if(!local&&px<(order>100?13.5:7.3))return
   if(px<5.4&&(!local||w<860))return
  }
  const size=compact?(strong?(px<2.55?10:12):11):Math.round((strong?16:local?14:13)*scale)
  const title=node.name
  const full=!near&&strong,simple=!strong&&order>100
  ctx.font=(strong?'900 ':'700 ')+size+'px '+(strong?serif:sans)
  const width=Math.ceil(ctx.measureText(title).width)+(strong?(compact?14:24):simple?13:16),height=size+(strong?(compact?7:10):7)
  let offset=px*(i===0?2.85:1.06)+height/2+5
  if(full)offset=Math.max(offset,22)
  const options=[[0,offset],[0,-offset]]
  if(!strong&&node.zone==='village'&&px>15){
   if(node.xyz[2]<0)options.reverse()
  }
  if(strong){
   const side=width*.5+Math.max(13,px*1.25)
   options.push([side,0],[-side,0],[side,offset],[-side,offset],[side,-offset],[-side,-offset],[0,offset+height+5],[0,-offset-height-5])
  }
  let found
  for(const [dx,dy] of options){
   const a=x+dx-width*.5,b=y+dy-height*.5
   if(a<6||a+width>w-6||b<6||b+height>h-6)continue
   const pad=strong?6:4
   if(mask.some(q=>a+width+pad>q.x&&a-pad<q.x+q.w&&b+height+pad>q.y&&b-pad<q.y+q.h))continue
   found={x:a,y:b,w:width,h:height,i};break
  }
  if(!found)return
  mask.push(found);labels.push(found)
  const left=Math.round(found.x),top=Math.round(found.y),cx=left+width*.5,cy=top+height*.5
  const dx=cx-x,dy=cy-y,d=Math.hypot(dx,dy),f=Math.min((offset-height*.5-4)*.83,d*.8)/d
  const bg=strong?i===0?'#ad3428':'#203348':simple?'#fff6e4e8':'#fff1d3f5'
  ctx.beginPath();ctx.moveTo(x+dx*f,y+dy*f);ctx.lineTo(cx,cy)
  ctx.strokeStyle=strong?'#563529':'#705137';ctx.lineWidth=strong?2.6:1.45;ctx.stroke()
  if(strong){
   ctx.strokeStyle='#ffdb89';ctx.lineWidth=1.2;ctx.stroke()
  }
  ctx.beginPath()
  if(strong){
   const cut=5
   ctx.moveTo(left+cut,top);ctx.lineTo(left+width-cut,top);ctx.lineTo(left+width,top+cut);ctx.lineTo(left+width,top+height-cut);ctx.lineTo(left+width-cut,top+height);ctx.lineTo(left+cut,top+height);ctx.lineTo(left,top+height-cut);ctx.lineTo(left,top+cut);ctx.closePath()
  }else ctx.roundRect(left,top,width,height,4)
  ctx.fillStyle=bg;ctx.shadowColor='#37130670';ctx.shadowBlur=5*ratio;ctx.shadowOffsetY=2*ratio;ctx.fill();ctx.shadowColor='transparent';ctx.shadowBlur=ctx.shadowOffsetY=0
  ctx.strokeStyle=strong?'#ffdc90':simple?'#ab845783':'#a57337';ctx.lineWidth=strong?1.25:.85;ctx.stroke()
  ctx.fillStyle=strong?'#fff5dd':'#322a26'
  ctx.textAlign='center';ctx.textBaseline='middle';ctx.fillText(title,cx,cy+.7)
 }
 function drawLine(a,b,mode){
  let path=paths.get(a*nodes.length+b)
  if(a===0||b===0)path=path.filter(v=>Math.hypot(v[0],v[2])>1.93)
  const first=xy[a],last=xy[b]
  const d1=px*(a===0?2.15:.72),d2=px*(b===0?2.15:.72)
  path=path.filter(pos=>{const pt=project(pos);return Math.hypot(pt.x-first.x,pt.y-first.y)>=d1&&Math.hypot(pt.x-last.x,pt.y-last.y)>=d2})
  if(path.length<2)return
  ctx.beginPath()
  path.forEach((pos,j)=>{const {x,y}=project(pos);if(!j)ctx.moveTo(x,y);else ctx.lineTo(x,y)})
  ctx.lineJoin='round';ctx.lineCap='round'
  ctx.strokeStyle=mode?'#7a251c':'#744716a8';ctx.lineWidth=Math.max(3,px*.30);ctx.stroke()
  ctx.strokeStyle=mode?'#ff6838':'#ffed94';ctx.lineWidth=Math.max(1.8,px*.164);ctx.stroke()
 }
 function guidance(full,ids=state.route){
  if(ids.length<2)return
  if(full){ctx.fillStyle='#19263845';ctx.fillRect(0,0,w,h)}
  ctx.save()
  ctx.lineJoin=ctx.lineCap='round'
  const width=Math.min(full?10:6.5,Math.max(full?4:2,px*.32))
  ctx.beginPath()
  ctx.moveTo(xy[ids[0]].x,xy[ids[0]].y)
  for(let j=1;j<ids.length;j++){
   const path=paths.get(ids[j-1]*nodes.length+ids[j])
   for(const q of path){
    const end=project(q);ctx.lineTo(end.x,end.y)
   }
  }
  const stroke=(c,r)=>{ctx.lineWidth=r;ctx.strokeStyle=c;ctx.stroke()}
  if(full){
   stroke('#131f2eda',width+5);stroke('#ffeca2',width+1);stroke('#da4429',width*.62)
  }else{
   stroke('#204962',width+2)
   ctx.setLineDash([width*1.75,width*1.38]);stroke('#fff2a5',width*.76);ctx.setLineDash([])
  }
  if(full){
   const step=Math.max(2.7,Math.min(px*.47,7.4))
   for(const i of ids.slice(1,-1)){
    const {x,y}=xy[i]
    ctx.beginPath();ctx.arc(x,y,step,0,Math.PI*2)
    ctx.fillStyle='#fff3bd';ctx.fill();stroke('#7c3821',1.6)
   }
   for(const last of [false,true]){
    if(!last&&ids.at(-1)===ids[0])continue
    const i=last?ids.at(-1):ids[0],{x,y}=xy[i]
    const r=Math.max(10,Math.min(21,px*.99))
    ctx.beginPath();ctx.arc(x,y,r,0,Math.PI*2)
    ctx.fillStyle=last?'#ab3526':'#16364b';ctx.fill()
    stroke('#48291f',4);stroke('#fff0b6',2.3)
    ctx.fillStyle='#fffae4';ctx.font='900 '+Math.round(r*1.22)+'px '+serif
    ctx.textAlign='center';ctx.textBaseline='middle'
    ctx.fillText(last?'着':'発',x,y+.45)
   }
  }else if(state.target>=0&&ids.length>1){
   const {x,y}=xy[state.target],r=Math.max(9,Math.min(50,px*1.3))
   halo(state.target,r)
   stroke('#562c22',5);stroke('#ffbf54',3)
  }
  ctx.restore()
 }
 // Project an actual circle on the selected tile's tangent plane.
 function halo(i,r){
  const {x,y}=xy[i],n=new T.Vector3(...nodes[i].normal)
  const a=new T.Vector3(1,0,0).projectOnPlane(n).normalize(),b=a.clone().cross(n)
  const pos=nodes[i].xyz
  const tip=dir=>project(pos.map((v,j)=>v+dir.getComponent(j)))
  const A=tip(a),B=tip(b),k=r/px
  ctx.beginPath()
  for(let j=0;j<=48;j++){
   const angle=j*Math.PI/24,u=k*Math.cos(angle),v=k*Math.sin(angle)
   const tx=x+u*(A.x-x)+v*(B.x-x),ty=y+u*(A.y-y)+v*(B.y-y)
   j?ctx.lineTo(tx,ty):ctx.moveTo(tx,ty)
  }
  ctx.closePath()
 }
 function ring(i,key){
  const {x,y}=xy[i],r=Math.max(10,Math.min(55,px*(i===0?1.47:1.03)))
  const height=r*Math.max(.72,Math.sin(p.elev*Math.PI/180))
  halo(i,r)
  ctx.lineWidth=key==='next'?6:5;ctx.strokeStyle=key==='next'?'#1f4854':'#82331d';ctx.stroke()
  ctx.lineWidth=key==='next'?3.7:3;ctx.strokeStyle=key==='next'?'#ffffcf':'#ffcb55';ctx.stroke()
  if(key==='next'){
   ctx.beginPath();ctx.moveTo(x-6,y-height-10);ctx.lineTo(x+6,y-height-10);ctx.lineTo(x,y-height-3);ctx.closePath()
   ctx.strokeStyle='#233d42';ctx.lineWidth=2;ctx.stroke();ctx.fillStyle='#fff6b5';ctx.fill()
  }
  if(key==='current'&&i!==0){
   ctx.save();ctx.translate(x,y-height-2);ctx.scale(scale,scale)
   ctx.shadowColor='#55290f85';ctx.shadowBlur=4;ctx.shadowOffsetY=2
   ctx.beginPath();ctx.moveTo(0,0);ctx.lineTo(-11,-17);ctx.lineTo(-9,-23);ctx.lineTo(0,-29);ctx.lineTo(9,-23);ctx.lineTo(11,-17);ctx.closePath()
   ctx.fillStyle='#ca3822';ctx.fill();ctx.shadowColor='transparent';ctx.strokeStyle='#fff7cc';ctx.lineWidth=2;ctx.stroke()
   ctx.beginPath();ctx.moveTo(0,-25);ctx.lineTo(5,-19);ctx.lineTo(0,-12);ctx.lineTo(-5,-19);ctx.fillStyle='#fff1cb';ctx.fill()
   ctx.restore()
  }
 }
 function drawLandings(){
  const ids=Array.from(state.destinations.keys()),position=state.trail.at(-1)
  blockers()
  const spaces=ids.map(i=>{
   const {x,y}=xy[i]
   let r=Math.max(8.4,Math.min(50,px*(i===0?1.75:1.04)))
   for(const j of ids)if(i!==j)r=Math.min(r,Math.max(4.8,Math.hypot(x-xy[j].x,y-xy[j].y)*.456))
   const ry=r*Math.max(.77,Math.sin(p.elev*Math.PI/180))
   mask.push({x:x-r-1,y:y-ry-1,w:2*r+2,h:2*ry+2})
   return {i,x,y,r,ry}
  })
  ctx.save()
  ctx.fillStyle='#12283875';ctx.fillRect(0,0,w,h)
  ctx.globalCompositeOperation='destination-out'
  for(const point of spaces){
   const {i,x,y,r,ry}=point
   halo(i,r);ctx.fillStyle='#fff';ctx.fill()
  }
  ctx.globalCompositeOperation='source-over'
  for(const {i,x,y,r,ry} of spaces){
   halo(i,r)
   ctx.strokeStyle='#0b303c';ctx.lineWidth=r<9?3:5;ctx.stroke()
   ctx.strokeStyle=i===state.target?'#ffc33b':'#fffcdf';ctx.lineWidth=r<9?1.7:2.8;ctx.stroke()
  }
  ctx.restore()
  if(!state.destinations.has(position))ring(position,'current')
  if(!state.labels)return
  for(const {i,order} of indexed)if(state.destinations.has(i))plaque(i,Math.min(12,order))
 }
 let relief
 function miniTerrain(){
  // Cache a north-up relief from the same mesh as the large board.
  const canvas=document.createElement('canvas')
  canvas.width=mini.width;canvas.height=mini.height
  const ctx=canvas.getContext('2d')
  ctx.setTransform(568/328,0,0,394/224,284,197)
  const tone=x=>Math.round(215*Math.pow(x,1/2.2))
  view.root.traverse(o=>{
   if(!o.isMesh||!(/^Land.*watershed/.test(o.name)||o.material.name==='water'))return
   const {position:p,color:c}=o.geometry.attributes,ix=o.geometry.index
   ctx.lineWidth=.54
   for(let j=0;j<ix.count;j+=3){
    const a=ix.getX(j)
    if(Math.abs(p.getX(a))>172||Math.abs(p.getZ(a))>121)continue
    ctx.fillStyle=ctx.strokeStyle='rgb('+[tone(c.getX(a)),tone(c.getY(a)),tone(c.getZ(a))]+')'
    ctx.beginPath()
    for(let l=0;l<3;l++){
     const t=ix.getX(j+l)
     ctx.lineTo(p.getX(t),p.getZ(t))
    }
    ctx.closePath();ctx.fill();ctx.stroke()
   }
  })
  return canvas
 }
 function minimap(){
  if(mini.hidden)return
  m.setTransform(1,0,0,1,0,0);m.clearRect(0,0,mini.width,mini.height)
  relief??=miniTerrain()
  m.drawImage(relief,0,0)
  m.setTransform(568/328,0,0,394/224,284,197)
  m.lineWidth=.55;m.strokeStyle='#fff7dd81'
  for(const r of map.roads){
   m.beginPath()
   r.nodes.forEach((i,j)=>{const [x,,z]=nodes[i].xyz;j?m.lineTo(x,z):m.moveTo(x,z)})
   m.stroke()
  }
  for(const i of [0,...indexed.filter(t=>t.order===1).map(t=>t.i)]){
   const [x,,z]=nodes[i].xyz;m.beginPath();m.arc(x,z,2.5,0,2*Math.PI);m.fillStyle='#c13c2f';m.strokeStyle='#fff3d1';m.lineWidth=.8;m.fill();m.stroke()
  }
  m.save();m.translate(p.x,p.z);m.rotate(-p.yaw)
  const dh=p.span*h/w/Math.sin(p.elev*Math.PI/180)
  m.lineWidth=1.2;m.fillStyle='#ffedc327';m.strokeStyle='#fffdd7'
  m.fillRect(-p.span/2,-dh/2,p.span,dh);m.strokeRect(-p.span/2,-dh/2,p.span,dh);m.restore()
  m.beginPath();m.arc(p.x,p.z,2.6,0,Math.PI*2);m.fillStyle='#fff5c3';m.fill();m.strokeStyle='#794823';m.stroke()
 }
 function paint(){
  ctx.clearRect(0,0,w,h);labels=[];footprints=[]
  if(state.clean||state.journey)return
  px=w/p.span
  let closest=Infinity,region
  for(let i=0;i<nodes.length;i++){
   const n=nodes[i];project(n.xyz,xy[i])
   const axis=n.model||n.anchor
   if(!state.walk&&axis&&axis[3]*px>=7){
    const {x,y}=project(axis),r=axis[3]*px
    if(x>-r&&x<w+r&&y>-r&&y<h+2*r){
     const tilt=Math.cos(p.elev*Math.PI/180)
     footprints.push({i,x,y:y-.54*tilt*r,rx:r*.927,ry:r*(.87+.53*tilt)})
    }
   }
   const d=(n.xyz[0]-p.x)**2+(n.xyz[2]-p.z)**2
   if(d<closest){closest=d;region=zones.get(n.zone)}
  }
  document.getElementById('district').textContent=p.span>=240?'幻想郷と異界':region
  document.querySelector('#north div').style.transform='rotate('+(-p.yaw)+'rad)'
  minimap()
  if(state.preview){guidance(true);return}
  if(state.walk){
   if(state.fitTrail){guidance(true,state.trail);return}
   guidance(false)
   const trail=state.trail
   const tail=trail.at(-1)
   for(let i=1;i<trail.length;i++)drawLine(trail[i-1],trail[i],true)
   if(state.destinations){drawLandings();return}
   for(const i of state.options)drawLine(tail,i,false)
   for(const i of state.options)ring(i,'next')
   ring(tail,'current')
  }else if(state.labels){
   blockers()
   for(const n of nodes)if(n.model){
    const {x,y}=project(n.model),s=n.model[3]*px
    mask.push({x:x-.76*s,y:y-1.26*s,w:s*1.52,h:s*1.79})
   }
   if(state.focus>=0) {
    const {x,y}=xy[state.focus]
    mask.push({x:x-px*1.15,y:y-px*1.15,w:2.3*px,h:2.3*px})
   }
   for(const {i,order} of indexed)if(i!==state.focus)plaque(i,order)
  }
  if(state.focus>=0)ring(state.focus,'focus')
 }
 function hit(x,y,fingers){
  if(state.clean||state.journey)return -1
  const label=labels.find(box=>x>=box.x&&x<=box.x+box.w&&y>=box.y&&y<=box.y+box.h)
  if(label)return label.i
  let best=-1,dist=Infinity
  const radius=state.walk?Math.max(19,px*1.38):Math.max(fingers?13:6,px*.98)
  const test=i=>{
   const a=(xy[i].x-x)**2+(xy[i].y-y)**2
   if(a<dist&&a<(i===0?Math.max(radius,px*2.8):radius)**2){best=i;dist=a}
  }
  if(state.destinations)for(const i of state.destinations.keys())test(i)
  else if(state.walk)state.options.forEach(test)
  else for(let i=0;i<nodes.length;i++)test(i)
  if(best<0&&!state.walk){
   let bestFraction=1
   for(const box of footprints){
    const z=((x-box.x)/box.rx)**2+((y-box.y)/box.ry)**2
    if(z<bestFraction){bestFraction=z;best=box.i}
   }
  }
  return best
 }
 resize()
 return {resize,paint,hit,project}
}

