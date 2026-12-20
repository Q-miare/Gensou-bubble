// Print composition. All measurements are in design pixels at 7200 × 5040.
// The world is rendered by the same camera and shaders as the offline board.
import {createScene} from './scene.js'
const W=7200,H=5040
const ink='#203348', red='#af3526', gold='#f1c777', ivory='#fff5dc'
const serif='"Yu Mincho","Hiragino Mincho ProN","Noto Serif JP",serif'
const sans='"Yu Gothic UI","Meiryo","Hiragino Sans","Noto Sans JP",sans-serif'
const clamp=(v,l,h)=>Math.max(l,Math.min(h,v))
const number=i=>String(i).padStart(2,'0')
const cv=document.querySelector('#ink'),ct=cv.getContext('2d')
cv.width=innerWidth;cv.height=innerHeight
ct.setTransform(innerWidth/W,0,0,innerHeight/H,0,0)
const pen=(color,width)=>{ct.lineWidth=width;ct.strokeStyle=color;ct.stroke()}
const fill=c=>{ct.fillStyle=c;ct.fill()}
function polygon(points,close=true){
 ct.beginPath();points.forEach(([x,y],i)=>i?ct.lineTo(x,y):ct.moveTo(x,y));if(close)ct.closePath()
}
function circle(x,y,r){ct.beginPath();ct.arc(x,y,r,0,Math.PI*2)}
function panel(x,y,w,h,k){
 polygon([[x+k,y],[x+w-k,y],[x+w,y+k],[x+w,y+h-k],[x+w-k,y+h],[x+k,y+h],[x,y+h-k],[x,y+k]])
}
function shadow(n){
 const k=n*innerWidth/W
 ct.shadowColor=n?'#2f152181':'transparent';ct.shadowBlur=k;ct.shadowOffsetY=k*.41
}
function font(size,roman=false){return (roman?'700 ':'900 ')+size+'px '+(roman?sans:serif)}
function text(t,x,y,size,c=ink,align='center',roman=false,gap=0){
 ct.font=font(size,roman);ct.textBaseline='middle';ct.textAlign=align
 ct.letterSpacing=gap+'px';ct.fillStyle=c;ct.fillText(t,x,y);ct.letterSpacing='0px'
}
function line(x,y,a,b,c,width){polygon([[x,y],[a,b]],false);pen(c,width)}
function diamond(x,y,r,c){polygon([[x,y-r],[x+r,y],[x,y+r],[x-r,y]]);fill(c)}
// Keep printing and interactive hit coordinates identical.
function layout(v){
 const {map}=v, scale=W/v.params.span,tmp=new v.T.Vector3()
 function project(pos){
  tmp.fromArray(pos).project(v.camera)
  return {x:(1+tmp.x)*W/2,y:(1-tmp.y)*H/2}
 }
 const stops=map.nodes.map((n,i)=>({
  ...project(n.xyz),i,n,r:(i===0?2.68:n.hub?1.27:n.kind==='event'?1.025:.914)*scale
 }))
 const structures=[]
 for(const s of stops){
  const p=s.n.model||s.n.anchor
  if(!p)continue
  const c=project(p),r=p[3]*scale
  structures.push({...c,y:c.y-r*.21,r:r*.86,key:s.n.id,hub:!!s.n.hub})
 }
 const trails=[]
 for(const r of map.roads){
  for(let k=0;k<r.path.length;k+=2)trails.push(project(r.path[k]))
 }
 const regions=new Set('hakurei mist mountain genbu sun lily magic grave kyuto out kasen sky sanzu hell animal dream hokkai makai oldM oldE oldH bamboo old palace temple muenzuka torifune shore shinsen way hieda school suzu pub kourin stairs nether rail'.split(' '))
 const names=stops.filter(s=>s.n.cite||s.i===0)
 const ranges=stops.map(s=>s.n.name.length)
 const overlap=(a,b,pad=12)=>Math.min(a.x+a.w,b.x+b.w)-Math.max(a.x,b.x)>-pad&&Math.min(a.y+a.h,b.y+b.h)-Math.max(a.y,b.y)>-pad
 function boxDistance(b,p){return Math.hypot(Math.max(b.x-p.x,0,p.x-b.x-b.w),Math.max(b.y-p.y,0,p.y-b.y-b.h))}
 function segDistance(c,p){
  const dx=c.tx-c.s.x,dy=c.ty-c.s.y
  const k=clamp(((p.x-c.s.x)*dx+(p.y-c.s.y)*dy)/(dx*dx+dy*dy),0,1)
  return Math.hypot(p.x-c.s.x-k*dx,p.y-c.s.y-k*dy)
 }
 function clipBox(c,b){
  if(Math.max(c.s.x,c.tx)<b.x-4||Math.min(c.s.x,c.tx)>b.x+b.w+4||Math.max(c.s.y,c.ty)<b.y-4||Math.min(c.s.y,c.ty)>b.y+b.h+4)return false
  let low=0,high=1
  for(const [pos,d,left,right] of [[c.s.x,c.tx-c.s.x,b.x-4,b.x+b.w+4],[c.s.y,c.ty-c.s.y,b.y-4,b.y+b.h+4]]){
   if(Math.abs(d)<.001){if(pos<left||pos>right)return false;continue}
   const t1=(left-pos)/d,t2=(right-pos)/d
   low=Math.max(low,Math.min(t1,t2));high=Math.min(high,Math.max(t1,t2))
  }
  return high>=low
 }
 function cross(c,b){
  const ax=c.tx-c.s.x,ay=c.ty-c.s.y,bx=b.tx-b.s.x,by=b.ty-b.s.y
  const x=b.s.x-c.s.x,y=b.s.y-c.s.y,d=ax*by-ay*bx
  if(Math.abs(d)<.01)return false
  const t=(x*by-y*bx)/d,u=(x*ay-y*ax)/d
  return t>=0&&t<=1&&u>=0&&u<=1
 }
 const choices=new Map()
 for(const s of names){
  const n=s.n,idx=s.i,tag=!idx||n.hub,zone=regions.has(n.id)
  const size=tag?(!idx?41:45):zone?31:n.detail?23:26
  if(!idx){
   choices.set(0,[{s,tag,zone,x:s.x-49,y:s.y-50,w:98,h:100,tx:s.x,ty:s.y,score:0,len:0,size:21,lines:[n.name]}])
   continue
  }
  const nearby=q=>Math.abs(q.x-s.x)<645&&Math.abs(q.y-s.y)<492
  const dots=stops.filter(nearby),buildings=structures.filter(nearby),roads=trails.filter(nearby)
  const area=[]
  function tryFormat(lines,fontSize,price){
   ct.font=font(fontSize,!tag&&!zone)
   const w=Math.ceil(Math.max(...lines.map(t=>ct.measureText(t).width)))+(n.hub?116:tag?60:zone?33:23)
   const h=tag?75:Math.ceil(fontSize*1.15*lines.length)+(zone?19:14)
   function test(x,y,cost){
    const b={x:Math.round(x-w/2),y:Math.round(y-h/2),w,h,size:fontSize,s,zone,tag,lines}
    if(b.x<94||b.y<305||b.x+w>W-94||b.y+h>H-314)return
    b.tx=clamp(s.x,b.x+14,b.x+w-14);b.ty=clamp(s.y,b.y+10,b.y+h-10)
    if(s.x<b.x)b.tx=b.x
    if(s.x>b.x+w)b.tx=b.x+w
    if(s.y<b.y)b.ty=b.y
    if(s.y>b.y+h)b.ty=b.y+h
    const len=Math.hypot(b.tx-s.x,b.ty-s.y)
    let value=price+cost+(len-s.r)*.91
    for(const p of dots){
     const d=boxDistance(b,p)-p.r
     if(d<1.3)return
     if(d<9)value+=(9-d)*.95
     if(p.i!==s.i&&len>42&&segDistance(b,p)<p.r+2)return
    }
    for(const p of buildings){
     const d=boxDistance(b,p)-p.r
     if(d<0&&p.hub)return
     if(p.hub&&len>80&&segDistance(b,p)<p.r)value+=140
     if(d<0)value+=Math.min(-d,32)*2.2
    }
    for(const p of roads){
     if(p.x<b.x-9||p.x>b.x+w+9||p.y<b.y-9||p.y>b.y+h+9)continue
     value+=1.75*clamp(10-boxDistance(b,p),0,10)
    }
    b.score=value;b.len=len
    area.push(b)
   }
   for(const off of [10,22,38,56,77,101,129,165,209,257,313]){
    const span=s.r+off
    for(const d of [1,-1]){
     for(const k of [0,-.24,.24,-.44,.44,-.56,.56,-.75,.75]){
      test(s.x+k*w,s.y+d*(h*.5+span),Math.abs(k)*19+(d<0?2:0))
     }
     for(const y of [0,-.48,.48,-.93,.93,-1.38,1.38,-2,2]){
      test(s.x+d*(w*.5+span),s.y+h*y,5+Math.abs(y)*5)
     }
    }
   }
  }
  tryFormat([n.name],size,0)
  if(n.id==='moriya')tryFormat([n.name],39,18)
  if(!tag&&n.name.length>=6){
   let k=Math.ceil(n.name.length*.5)
   for(const token of ['の','・','へ'])if(n.name.indexOf(token)>=2&&Math.abs(n.name.indexOf(token)+1-k)<=1)k=n.name.indexOf(token)+1
   const manual={'夢のジェットコースター':5,'太陽の畑のライブステージ':5,'ゾルタクスの唯心迷宮':6,'月行きロケットの組立場':7,'間欠泉地下センター通路':5,'間欠泉地下センター':5,'雛人形の無人販売所':4,'汚染された化石の森':5,'バー・オールドアダム':3,'ラルバの冬眠場所':4,'紅魔館大図書館':3,'里の共同墓地':2}
   k=manual[n.name]||k
   tryFormat([n.name.slice(0,k),n.name.slice(k)],size,34)
  }
  if(!tag)tryFormat([n.name],Math.max(size-4,20),49)
  area.sort((a,b)=>a.score-b.score)
  if(!area.length)throw Error('No position for '+n.name)
  choices.set(idx,area)
 }
 const placed=new Map()
 function conflict(a,b){return overlap(a,b,a.tag&&b.tag?30:9)||clipBox(a,b)||clipBox(b,a)||cross(a,b)}
 names.sort((a,b)=>((!b.i||!!b.n.hub)-(!a.i||!!a.n.hub))||choices.get(a.i).length-choices.get(b.i).length||ranges[b.i]-ranges[a.i])
 function choose(s){
  const box=choices.get(s.i)
  const inRange=[...placed.values()].filter(b=>Math.abs(b.s.x-s.x)<1180&&Math.abs(b.s.y-s.y)<845)
  const p=box.find(q=>!inRange.some(b=>conflict(q,b)))
  if(!p)throw Error('Could not untangle '+s.n.name)
  placed.set(s.i,p)
 }
 for(const s of names)choose(s)
 // Swap conflicting pairs if the result shortens a long leader or clears a street.
 for(let pass=0;pass<4;pass++){
  for(const b of [...placed.values()].sort((a,b)=>b.score-a.score)){
   if(b.score<=choices.get(b.s.i)[0].score+.01)continue
   const around=[...placed.values()].filter(o=>o!==b&&Math.abs(o.s.x-b.s.x)<1280&&Math.abs(o.s.y-b.s.y)<980)
   let gain=.01,best=null,other=null
   const seen=new Map()
   for(const candidate of choices.get(b.s.i).slice(0,110)){
    const saving=b.score-candidate.score
    if(saving<gain)break
    const block=around.filter(o=>conflict(candidate,o))
    if(block.length>1)continue
    if(!block.length){gain=saving;best=candidate;other=null;break}
    const [o]=block
    if(!seen.has(o)){
     const rest=[...placed.values()].filter(q=>q!==o&&q!==b&&Math.abs(q.s.x-o.s.x)<1280&&Math.abs(q.s.y-o.s.y)<980)
     seen.set(o,choices.get(o.s.i).filter(g=>g.score<=o.score+saving&&!rest.some(q=>conflict(q,g))))
    }
    const g=seen.get(o).find(q=>!conflict(q,candidate))
    if(g&&saving+o.score-g.score>gain){
     gain=saving+o.score-g.score;best=candidate;other=g
    }
   }
   if(best){placed.set(best.s.i,best);if(other)placed.set(other.s.i,other)}
  }
 }
 const result=[...placed.values()]
 const issues=[]
 for(const b of result){
  for(const q of result)if(q!==b&&conflict(b,q))issues.push([b.s.n.name,q.s.n.name])
  for(const s of stops)if(b.s.i!==0&&boxDistance(b,s)<s.r)issues.push([b.s.n.name,s.n.id])
 }
 if(issues.length)throw Error('Overlap: '+JSON.stringify(issues))
 return result
}

function labels(boxes){
 ct.lineCap='round'
 for(const b of boxes){
  const {s,tx,ty,len,tag}=b
  if(!s.i)continue
  const x=s.x+(tx-s.x)*s.r*.84/len,y=s.y+(ty-s.y)*s.r*.84/len
  line(x,y,tx,ty,'#402a27',tag?9:5.5)
  line(x,y,tx,ty,tag?'#ffcc6d':'#fff5cd',tag?5:2.5)
  circle(x,y,tag?6:3.6);fill('#ffe392');pen('#523022',1.7)
 }
 for(const b of boxes){
  const {s,x,y,w,h,size,lines,zone,tag}=b,n=s.n,cy=y+h*.5
  if(!s.i){
   ct.save();ct.translate(s.x,s.y)
   ct.beginPath();ct.arc(0,0,46,-.04,Math.PI+.04);pen(red,29);ct.beginPath();ct.arc(0,0,61,-.04,Math.PI+.04);pen('#ffe596',2)
   Array.from(n.name).forEach((ch,i)=>{
    const a=(3-i)*.425
    ct.save();ct.rotate(a);text(ch,0,46,20,ivory);ct.restore()
   })
   ct.restore();continue
  }
  shadow(tag?12:5)
  if(tag||zone)panel(x,y,w,h,tag?14:9)
  else{ct.beginPath();ct.roundRect(x,y,w,h,5)}
  fill(tag?(s.i?ink:red):zone?'#ffebbb':'#fff7e6f8')
  shadow(0)
  pen(tag?gold:zone?'#754833':'#8c6249',tag?3:zone?2.3:1.43)
  if(tag){
   panel(x+6,y+6,w-12,h-12,11);pen('#f6d992a4',1.35)
   if(n.hub){
    text(number(n.hub),x+43,cy-1,36,gold,'center',true)
    line(x+79,y+18,x+79,y+h-18,'#f8df99ba',1.8)
   }
   text(n.name,x+w*.5+(n.hub?33:0),cy+1,size,ivory)
  }else{
   for(let i=0;i<lines.length;i++)text(lines[i],x+w*.5,cy+(i-(lines.length-1)*.5)*size*1.14+.2,size,zone?'#50301f':'#312820','center',!zone)
  }
 }
 ct.lineCap='butt'
}
async function print(){
 const surface=document.querySelector('#map')
 // Large WebGL drawing buffers may be silently clamped even when the requested
 // dimensions fit MAX_TEXTURE_SIZE. Render the final plate in native tiles.
 const tiles=innerWidth>3600?2:1
 const tw=innerWidth/tiles,th=innerHeight/tiles
 surface.style.width=tw+'px';surface.style.height=th+'px'
 const v=await createScene(surface)
 Object.assign(v.params,{x:0,z:0,y:3,yaw:0,elev:68,span:372})
 v.resize(1);v.draw()
 const gl=v.renderer.getContext()
 if(gl.drawingBufferWidth!==tw||gl.drawingBufferHeight!==th)
  throw Error('Unexpected tile framebuffer '+gl.drawingBufferWidth+' × '+gl.drawingBufferHeight)
 const triangles=v.renderer.info.render.triangles
 ct.save();ct.resetTransform()
 for(let row=0;row<tiles;row++)for(let col=0;col<tiles;col++){
  v.camera.setViewOffset(innerWidth,innerHeight,col*tw,row*th,tw,th)
  v.draw()
  ct.drawImage(surface,col*tw,row*th)
 }
 ct.restore()
 surface.style.visibility='hidden'
 v.camera.clearViewOffset()
 v.camera.updateProjectionMatrix()
 const boxes=layout(v)
 labels(boxes)
 if(typeof furniture==='function')furniture(v.map)
 v.renderer.getContext().finish()
 window.plateResult={labels:boxes.length,issueCount:0,rows:boxes.map(b=>[b.s.i,b.s.n.name,b.s.x,b.s.y,b.x,b.y,b.w,b.h,b.lines,b.size,Math.round(b.len),Math.round(b.score)]),triangles,tileSize:[tw,th],tiles:tiles*tiles}
}
print().catch(err=>{window.plateError=err.stack;console.error(err.stack)})

// Onmyo-dama crest and clean shape+color tile symbols (no cranes, no tile icons).
function crest(x,y,r){
 ct.save();ct.translate(x,y)
 const R=r*.86
 circle(0,0,R);fill('#fff6df');pen(gold,R*.10)
 ct.beginPath()
 ct.arc(0,0,R,-Math.PI/2,Math.PI/2,false)
 ct.arc(0,R/2,R/2,Math.PI/2,-Math.PI/2,false)
 ct.arc(0,-R/2,R/2,Math.PI/2,-Math.PI/2,true)
 ct.closePath();fill('#c53629')
 circle(0,-R/2,R*.175);fill('#c53629')
 circle(0,R/2,R*.175);fill('#fff6df')
 ct.restore()
}
function symbol(x,y,t){
 ct.save();ct.translate(x,y)
 if(t===0){
  panel(-36,-36,72,72,5)
 }else if(t===1){
  diamond(0,0,46,red)
 }else if(t===2){
  circle(0,0,39)
 }else{
  const pts=[];for(let i=0;i<8;i++){const a=Math.PI/8+i*Math.PI/4;pts.push([44*Math.cos(a),44*Math.sin(a)])}
  polygon(pts)
 }
 shadow(7);fill(['#f8c84b','#e8523d','#48aca7','#be2f37'][t]);shadow(0);pen(t===3?'#ffdf82':ivory,5.5)
 ct.restore()
}
function furniture(map){
 const dist=new Int16Array(map.nodes.length).fill(-1),q=[map.start]
 dist[map.start]=0
 for(const i of q)for(const j of map.nodes[i].links)if(dist[j]===-1){dist[j]=dist[i]+1;q.push(j)}
 const hubs=map.nodes.map((n,i)=>({...n,d:dist[i]})).filter(n=>n.hub).sort((a,b)=>a.hub-b.hub)
 // A thin bookbinder's rule, leaving the clouds and folded edges in full view.
 for(const [d,c,r] of [[24,'#493224b8',3],[29,'#fff4c8',4],[39,'#a87038',2]]){
  panel(d,d,W-2*d,H-2*d,28);pen(c,r)
 }
 for(const x of [38,W-38])for(const y of [38,H-38]){
  diamond(x,y,24,ink);diamond(x,y,19,gold);diamond(x,y,12,red)
 }
 shadow(20)
 polygon([[85,98],[119,64],[1455,64],[1418,174],[1455,284],[85,284]])
 fill(ink);shadow(0);pen(gold,5)
 polygon([[90,231],[155,284],[90,284]]);fill('#354758')
 polygon([[1317,67],[1450,67],[1416,172]]);fill('#3a4c5b')
 crest(226,171,113)
 text('幻想バブル',393,121,42,gold,'left',false,19)
 line(722,117,1264,117,'#f8dc94ac',2);diamond(1277,117,11,gold)
 text('幻想郷大絵図',386,213,107,ivory,'left',false,50)
 text('全  28  地域',1604,137,59,ink,'left',false,7)
 line(1606,184,2108,184,'#ad7944',2)
 text('1,200 マス',1600,236,54,red,'left',true,7)
 const counts={property:0,event:0,gain:0}
 for(const n of map.nodes)if(counts[n.kind]!==undefined)counts[n.kind]++
 shadow(14);panel(4220,74,2495,179,26);fill('#fff6dfec');shadow(0);pen('#935932',2)
 for(const [i,x,label,sub] of [[0,4343,'物 件',counts.property+' マス'],[1,4932,'イベント',counts.event+' マス'],[2,5543,'無 印',counts.gain+' マス'],[3,6229,'大拠点','イベントのうち 13']]){
  if(i)line(x-132,109,x-132,216,'#b6814b9c',2.2)
  symbol(x,162,i)
  text(label,x+85,135,50,ink,'left',false,4)
  text(sub,x+87,201,35,'#805033','left',true,3)
 }
 // The start occupies the only remaining space.
 shadow(6);circle(3628,164,46);fill(red);shadow(0);pen('#ffe18d',5);circle(3628,164,28);pen(ivory,3);circle(3628,164,11);fill(gold)
 text('人里・中央広場',3716,135,48,ink,'left',false,6)
 text('出発点　1 マス',3722,201,35,'#833e23','left',true,4)
 ct.save();ct.translate(6904,196)
 circle(0,0,115);fill(ink);pen(gold,5)
 circle(0,0,101);pen('#ddb36e',2)
 for(let i=0;i<8;i++){
  const rr=i%2?58:93
  polygon([[0,0],[-15,-12],[0,-rr]]);fill(i?'#f3ce87':'#ed503b')
  polygon([[0,0],[15,-12],[0,-rr]]);fill(i?'#fff7d2':'#ff8b59')
  ct.rotate(Math.PI/4)
 }
 circle(0,0,10);fill(red);pen(ivory,3)
 ct.restore()
 circle(6904,196,29);fill(ink);pen(gold,2)
 text('北',6904,196,32,ivory)
 shadow(13);panel(92,H-279,W-184,202,29);fill('#1e3246f9');shadow(0);pen(gold,5)
 panel(102,H-269,W-204,182,21);pen('#d8ab678f',2)
 text('大拠点への道',468,H-217,53,ivory,'center',false,10)
 text('広場からの最短マス数',469,H-141,37,gold,'center',false,6)
 const left=817,sp=(W-left-148)/13
 for(const n of hubs){
  const x=left+sp*(n.hub-.5)
  line(x-sp*.5,H-232,x-sp*.5,H-124,'#d4a971a0',2)
  text(n.name,x,H-145,48,ivory,'center',false,4)
  text(number(n.hub),x-92,H-215,37,'#ffcd7d','center',true,2)
  diamond(x-25,H-213,7,'#dc7e4f')
  text(n.d+' マス',x+67,H-215,38,'#ffdd97','center',true,1.6)
 }
}
