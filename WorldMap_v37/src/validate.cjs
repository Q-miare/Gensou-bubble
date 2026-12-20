// Use Khronos' validator against the shipped binary assets.
const fs=require('node:fs')
const path=require('node:path')
const validator=require('../.work/node_modules/gltf-validator')
const dir=path.resolve(__dirname,'..')
async function verify(file){
 const data=fs.readFileSync(path.join(dir,'data',file))
 const report=await validator.validateBytes(new Uint8Array(data),{uri:file,maxIssues:60})
 const {issues}=report
 console.log(file,issues.numErrors,'errors,',issues.numWarnings,'warnings,',issues.numInfos,'information')
 if(issues.messages.length)console.log(issues.messages.slice(0,3))
 fs.writeFileSync(path.join(dir,'.work',file+'.validation.json'),JSON.stringify(report,null,1))
 if(issues.numErrors||issues.numWarnings)process.exitCode=1
}
;(async()=>{for(const f of ['Piece.glb','Gensokyo.glb'])await verify(f)})().catch(e=>{console.error(e);process.exitCode=1})

