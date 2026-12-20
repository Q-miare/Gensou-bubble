import * as T from 'three'
import {horizon} from './horizon.js'
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js'

export async function unpack(id){
 const b=atob(document.getElementById(id).textContent.trim()),a=new Uint8Array(b.length)
 for(let i=0;i<a.length;i++)a[i]=b.charCodeAt(i)
 const stream=new Blob([a]).stream().pipeThrough(new DecompressionStream('gzip'))
 return new Response(stream).arrayBuffer()
}
export async function createScene(canvas){
 const map=JSON.parse(new TextDecoder().decode(await unpack('atlas')))
 const gltf=await new GLTFLoader().parseAsync(await unpack('world'),'')
 const scene=new T.Scene(), wideCamera=new T.OrthographicCamera(-1,1,1,-1,.2,910)
 const lens=new T.PerspectiveCamera(53,1,.13,680)
 let camera=wideCamera,landscape=false
 const sun={value:new T.Vector4()},showSky={value:0},skyMesh=horizon(scene,sun)
 const renderer=new T.WebGLRenderer({canvas,antialias:true,alpha:true,preserveDrawingBuffer:false,powerPreference:'high-performance'})
 renderer.setClearColor(0xffebc2,0)
 const mobile=matchMedia('(pointer:coarse)').matches||innerWidth<760
 const lights=new T.DirectionalLight(0xffdfae,2.36)
 lights.position.set(-132,193,85);lights.castShadow=true
 const sh=lights.shadow
 const size=mobile?2048:4096
 sh.mapSize.set(size,size)
 Object.assign(sh.camera,{left:-206,right:206,bottom:-174,top:174,near:12,far:510})
 sh.camera.updateProjectionMatrix()
 sh.bias=-.00019;sh.normalBias=.026;sh.radius=2.2
 renderer.shadowMap.enabled=true
 renderer.shadowMap.type=T.PCFSoftShadowMap
 renderer.shadowMap.autoUpdate=false;renderer.shadowMap.needsUpdate=true
 const skyLight=new T.HemisphereLight(0xfffaf5,0xffb997,1.50)
 scene.add(lights,skyLight)
 const rim=new T.DirectionalLight(0xfff7f1,.61)
 rim.position.set(52,16,-50);scene.add(rim)
 const far={value:320},soft={value:.13},detail={value:1}
 const materials=new Map(), largeBatches=[],cells=new T.Group()
 const chunks=map.geometry.chunks||{}
 cells.name='Local view'
 gltf.scene.traverse(o=>{
  if(!o.isMesh)return
  if(!o.geometry.attributes.normal)o.geometry.computeVertexNormals()
  o.castShadow=o.receiveShadow=true
  const type=o.material.name
  if(!materials.has(type)){
   const m=new T.MeshLambertMaterial({side:T.DoubleSide,vertexColors:true,flatShading:true})
   m.name=type
   if(type==='water')m.emissive.setHex(0x07313b)
   if(type==='light')m.emissive.setHex(0xff983b)
   m.shadowSide=T.DoubleSide
   m.onBeforeCompile=shader=>{
    shader.uniforms.night=skyMesh.material.uniforms.night;shader.uniforms.hazeAt=far;shader.uniforms.hazeSoft=soft;shader.uniforms.detail=detail;shader.uniforms.sunAt=sun;shader.uniforms.showSky=showSky
    shader.vertexShader='varying vec3 atlasPos;\n'+shader.vertexShader.replace('#include <worldpos_vertex>', '#include <worldpos_vertex>\natlasPos=position;')
    shader.fragmentShader=`
    varying vec3 atlasPos;
    uniform float night;
    uniform float hazeAt;
    uniform float hazeSoft;
    uniform float detail;
    uniform float showSky;
    uniform vec4 sunAt;
    float paperRand(vec2 p){
     vec3 q=fract(p.xyx*vec3(.1031,.1030,.0973));q+=dot(q,q.yzx+33.33);return fract((q.x+q.y)*q.z);
    }
    float paperNoise(vec2 p){
     vec2 a=floor(p),f=fract(p);f=f*f*(3.-2.*f);
     return mix(mix(paperRand(a),paperRand(a+vec2(1.,0.)),f.x),mix(paperRand(a+vec2(0.,1.)),paperRand(a+1.),f.x),f.y);
    }
    `+shader.fragmentShader.replace('#include <opaque_fragment>',`
    vec2 uvp=atlasPos.xz+atlasPos.y*vec2(.57,.31);
    float fiber=paperNoise(uvp*vec2(11.,54.))-.5;
    float pulp=paperNoise(uvp*vec2(2.22,3.5))-.5;
    float gr=paperRand(gl_FragCoord.xy)-.5;
    outgoingLight*=.967+(.115*fiber+.058*pulp)*detail+.048*gr;
    // Lunar light, red windows and reflected sky are part of the miniature.
    if(distance(atlasPos.xz,vec2(-11.26,-92.16))<7. && atlasPos.y>11.35){
      vec3 pig=diffuseColor.rgb;
      float moonlight=smoothstep(.38,.76,pig.b)*smoothstep(.3,.64,pig.g);
      outgoingLight+=moonlight*vec3(.37,.64,.98)+pig*.185;
    }
    if(atlasPos.x< -104. && atlasPos.z< -16. && atlasPos.z> -57. && diffuseColor.r>diffuseColor.g*3.){
      outgoingLight+=vec3(.34,.013,.002)*diffuseColor.r;
    }
    float fog=smoothstep(hazeAt-.15/hazeSoft,hazeAt+1.42/hazeSoft,vViewPosition.z);
    if(showSky>.5){
     vec2 screen=gl_FragCoord.xy/sunAt.w*2.-vec2(sunAt.z,1.);
     vec2 delta=screen-sunAt.xy*vec2(sunAt.z,1.);
     float glow=exp(-3.18*length(delta));
     float beam=pow(.5+.5*sin(19.*atan(delta.x,delta.y)+.7),5.)*.14;
     float dist=max(0.,vViewPosition.z-.53*hazeAt);
     float haze=1.-exp(-dist*hazeSoft*(.67+.31*smoothstep(.44,1.2,dist*hazeSoft)));
     vec3 wash=mix(vec3(1.,.512,.221),vec3(1.,.711,.423),smoothstep(.21,.83,haze));
     vec3 pigment=diffuseColor.rgb;
     vec3 lit=outgoingLight*vec3(.44,.62,1.05)+vec3(.016,.014,.043);
     if(pigment.r>.25&&pigment.r>pigment.b*1.75)lit+=pigment*vec3(.91,.49,.22);
     if(distance(atlasPos.xz,vec2(-11.26,-92.16))<7. && atlasPos.y>11.35)lit=outgoingLight*vec3(.93,1.04,1.27);
     outgoingLight=mix(outgoingLight,lit,night);
     wash=mix(wash,vec3(.103,.088,.224),night);
     outgoingLight=mix(outgoingLight,wash,.93*haze);
     outgoingLight+=(1.-night)*vec3(1.,.793,.401)*((.71+beam)*glow+.017*beam)*smoothstep(.16,.89,haze+.372);
    }else outgoingLight=mix(outgoingLight,vec3(1.,.76,.52),.46*fog);
    #include <opaque_fragment>`)
   }
   materials.set(type,m)
  }
  o.material=materials.get(type)
  const ranges=chunks[gltf.parser.associations.get(o)?.meshes]
  if(ranges){
   largeBatches.push(o)
   for(const [start,count,x,y,z,r] of ranges){
    const geom=new T.BufferGeometry()
    geom.setIndex(o.geometry.index)
    for(const [key,attr] of Object.entries(o.geometry.attributes))geom.setAttribute(key,attr)
    geom.setDrawRange(start,count)
    geom.boundingSphere=new T.Sphere(new T.Vector3(x,y,z),r)
    const sub=new T.Mesh(geom,o.material)
    sub.castShadow=sub.receiveShadow=true;sub.matrixAutoUpdate=false
    cells.add(sub)
   }
  }
 })
 const piece=(await new GLTFLoader().parseAsync(await unpack('piece'),'' )).scene
 piece.traverse(o=>{
  if(!o.isMesh)return
  if(!o.geometry.attributes.normal)o.geometry.computeVertexNormals()
  o.material=new T.MeshLambertMaterial({vertexColors:true,flatShading:true,side:T.DoubleSide})
 })
 piece.visible=false;scene.add(gltf.scene,cells,piece)
 const sea=new T.ShaderMaterial({
  vertexShader:`varying vec3 v;void main(){v=(modelMatrix*vec4(position,1.)).xyz;gl_Position=projectionMatrix*viewMatrix*vec4(v,1.);}`,
  fragmentShader:`
   varying vec3 v;
   float rand(vec2 p){vec3 q=fract(p.xyx*vec3(.1031,.103,.0973));q+=dot(q,q.yzx+33.33);return fract((q.x+q.y)*q.z);}
   float noise(vec2 p){vec2 a=floor(p),f=fract(p);f=f*f*(3.-2.*f);
    return mix(mix(rand(a),rand(a+vec2(1.,0.)),f.x),mix(rand(a+vec2(0.,1.)),rand(a+1.),f.x),f.y);}
   void main(){
    vec2 p=v.xz;
    float h=smoothstep(-116.,128.,p.y+.19*p.x);
    float f=noise(p*vec2(.026,.051)+noise(p*.02))*.55+noise(p*vec2(.043,.12))*.26+noise(p*vec2(.11,.2))*.12;
    vec3 sky=mix(vec3(1.,.946,.777),vec3(.762,.48,.39),h);
    sky=mix(sky,vec3(1.,.85,.633),smoothstep(.31,.58,f)*.73);
    sky=mix(sky,vec3(1.,.953,.832),smoothstep(.51,.66,f)*.77);
    sky+=.037*(rand(gl_FragCoord.xy)-.5)+.036*sin(1.2*p.y+f*11.)*smoothstep(.53,.7,f);
    gl_FragColor=vec4(sky,1.);
   }`})
 const ground=new T.Mesh(new T.PlaneGeometry(1520,1520),sea)
 ground.rotation.x=-Math.PI/2;ground.position.y=-51;ground.receiveShadow=false;scene.add(ground)
 const params={x:0,z:0,y:1.3,yaw:0,elev:55,span:51}
 let w=1,h=1
 function resize(pixelRatio){
  w=canvas.clientWidth||innerWidth;h=canvas.clientHeight||innerHeight
  // Keep projections and DOM lettering registered on high-DPI or large displays.
  // Some browsers allocate a smaller drawing buffer than the canvas requests.
  const gl=renderer.getContext()
  let ratio=pixelRatio||Math.min(mobile?1.65:2,devicePixelRatio,Math.sqrt(32000000/(w*h)))
  renderer.setPixelRatio(ratio);renderer.setSize(w,h,false)
  if(gl.drawingBufferWidth!==canvas.width||gl.drawingBufferHeight!==canvas.height){
   ratio*=.99*Math.min(gl.drawingBufferWidth/canvas.width,gl.drawingBufferHeight/canvas.height)
   renderer.setPixelRatio(ratio);renderer.setSize(w,h,false)
  }
  if(gl.drawingBufferWidth!==canvas.width||gl.drawingBufferHeight!==canvas.height){
   renderer.setViewport(0,0,gl.drawingBufferWidth/ratio,gl.drawingBufferHeight/ratio)
  }
 }
 function update(){
  const p=params,th=p.yaw ,el=p.elev*Math.PI/180
  const width=p.span,height=p.span*h/w
  const aspect=w/h,fov=Math.tan(lens.fov*Math.PI/360)
  const reach=(offset,dir,limit)=>Math.abs(dir)<1e-6?Infinity:(limit-Math.sign(dir)*offset)/Math.abs(dir)
  let d=landscape?Math.min(height/(2*fov),
   reach(p.x,Math.sin(th)*Math.cos(el),map.boundary.lensX),
   reach(p.z,Math.cos(th)*Math.cos(el),map.boundary.lensZ)):367
  if(landscape){
   const dx=Math.sin(th)*Math.cos(el),dz=Math.cos(th)*Math.cos(el)
   const inside=t=>map.nodes.some(({xyz})=>(p.x+t*dx-xyz[0])**2+(p.z+t*dz-xyz[2])**2<23**2)
   if(!inside(d)){
    let low=0,high=d
    for(let j=0;j<11;j++){
     const mid=(low+high)*.5
     if(inside(mid))low=mid
     else high=mid
    }
    d=low
   }
  }
  lens.aspect=aspect
  skyMesh.material.uniforms.bearing.value=th
  sun.value.set(-.39+.36*Math.sin(th),Math.tan(el+.105)/fov,aspect,renderer.domElement.height)
  cells.visible=!landscape&&Math.max(width,height)<117
  for(const o of largeBatches)o.visible=!cells.visible
  camera.position.set(p.x+d*Math.sin(th)*Math.cos(el),p.y+d*Math.sin(el),p.z+d*Math.cos(th)*Math.cos(el))
  camera.lookAt(p.x,p.y,p.z)
  Object.assign(camera,{left:-width/2,right:width/2,top:height/2,bottom:-height/2})
  camera.updateProjectionMatrix();camera.updateMatrixWorld()
  far.value=d-.02*p.span;soft.value=landscape?1/Math.max(39,d*2.3):1.95/p.span;detail.value=Math.min(1,80/p.span)
 }
 function evening(id){
  // Two close-ups look under raised routes. Restore the overlay on every exit.
  for(const kind of ['road','token'])materials.get(kind).visible=!['signal','reactor'].includes(id)
  skyMesh.material.uniforms.night.value=({makai:.94,kyutoE:.69,onsen:.62,reactor:.76,palace:.38,stage:.59,grave:.54,genbu:.34,canal:.16,bamboo:.81,eientei:.7,rainbow:1,doors:1,animal:.94,firepit:.81,kyuto:.7,garden:.81,moon:.87,dream:.95,scarlet:.4,castle:.52})[id]||0
 }
 function journey(on){
  if(!on)evening(null)
  if(landscape===on)return
  landscape=on;ground.visible=!on;camera=on?lens:wideCamera;skyMesh.visible=on;showSky.value=on?1:0
  lights.position.set(...(on?[-166,113,-122]:[-132,193,85]))
  lights.intensity=on?3.16:2.36
  lights.color.setHex(on?0xffcb84:0xffdfae)
  skyLight.intensity=on?1.67:1.50;rim.intensity=on?.51:.61
  renderer.shadowMap.needsUpdate=true
 }
 function draw(){update();renderer.render(scene,camera)}
 resize();update()
 return {scene,map,piece,renderer,get camera(){return camera},params,journey,evening,draw,resize,update,ground,root:gltf.scene,T}
}
