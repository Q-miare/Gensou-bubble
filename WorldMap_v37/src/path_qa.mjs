// Verify the exact function used by the browser for every pair of stops.
// Reverse distances from each target give an independent check of the forward path.
import {readFileSync,writeFileSync} from 'node:fs'
import assert from 'node:assert/strict'
import {route,choices,landings} from './path.js'
const file=name=>new URL('../'+name,import.meta.url)
const {nodes}=JSON.parse(readFileSync(file('data/map.json'),'utf8'))
const N=nodes.length
const matrix=new Uint16Array(N*N).fill(65535)
const queue=new Uint16Array(N)
for(let target=0;target<N;target++){
 const offset=target*N
 matrix[offset+target]=0
 let count=1
 queue[0]=target
 for(let i=0;i<count;i++){
  const k=queue[i]
  for(const j of nodes[k].links){
   if(matrix[offset+j]!==65535)continue
   matrix[offset+j]=matrix[offset+k]+1
   queue[count++]=j
  }
 }
 assert.equal(count,N)
}
let steps=0,forbidden=0,diameter=0
for(let start=0;start<N;start++){
 for(let target=0;target<N;target++){
  const path=route(nodes,start,target),off=target*N
  const count=matrix[off+start]
  assert.equal(path.length,count+1)
  assert.equal(path[0],start)
  assert.equal(path.at(-1),target)
  diameter=Math.max(count,diameter)
  for(let i=1;i<path.length;i++){
   const a=path[i-1],b=path[i]
   assert.ok(nodes[a].links.includes(b)&&matrix[off+b]===count-i)
  }
  steps+=count
 }
 for(const last of nodes[start].links){
  const list=choices(nodes,[last,start])
  assert.ok(!list.includes(last)&&list.length===nodes[start].links.length-1)
  for(const [target,n] of nodes.entries()){
   if(!n.hub&&target!==last&&target!==0)continue
   const alt=route(nodes,start,target,last)
   assert.equal(alt[0],start)
   assert.equal(alt.at(-1),target)
   if(start!==target)assert.ok(list.includes(alt[1]))
   forbidden++
  }
 }
}
assert.ok(diameter>=80 && diameter<=140,diameter)
// Compare every partial roll with exhaustive routes, including loops back to the plaza.
let landing_checks=0,walks=0
const totals=[],from_plaza=[]
for(let length=1;length<=6;length++){
 let total=0
 for(let start=0;start<N;start++){
  const prefixes=new Map()
  function visit(path){
   const a=path.at(-1)
   if(path.length===length+1){
    walks++
    for(let j=1;j<=length;j++){
     const prefix=path.slice(0,j).join('/')
     if(!prefixes.has(prefix))prefixes.set(prefix,new Map())
     const ends=prefixes.get(prefix)
     if(!ends.has(a))ends.set(a,new Set())
     ends.get(a).add(path.slice(j).join('/'))
    }
    return
   }
   for(const b of nodes[a].links)if(b!==path.at(-2))visit([...path,b])
  }
  visit([start])
  for(const [key,ends] of prefixes){
   const trail=key.split('/').map(Number)
   const left=length+1-trail.length
   const actual=landings(nodes,trail,left)
   assert.equal(actual.size,ends.size)
   if(trail.length===1){
    total+=actual.size
    if(start===0)from_plaza.push(actual.size)
   }
   for(const [dest,paths] of ends){
    assert.ok(paths.has(actual.get(dest)?.join('/')))
    landing_checks++
   }
  }
 }
 totals.push(total)
}
assert.ok(from_plaza.every(v=>v>0) && totals.every(v=>v>0))
const report={walks,landing_checks,exact_destinations_by_roll:totals,from_plaza,ordered_pairs:N*N,steps_checked:steps,no_immediate_return:forbidden,diameter}
writeFileSync(file('.work/tested-paths.json'),JSON.stringify(report,null,2))
console.log('PASS',report)

