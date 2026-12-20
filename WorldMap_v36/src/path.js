// A suggestion only. The normal move check still uses the actual adjacency list.
// On a roll you can turn at a junction, but cannot immediately retrace one edge.
export function route(nodes,from,to,previous=-1){
 if(from===to)return [from]
 const parents=new Int32Array(nodes.length).fill(-1)
 const queue=[from]
 parents[from]=from
 for(const a of queue){
  for(const b of nodes[a].links){
   if((a===from&&b===previous)||parents[b]!==-1)continue
   parents[b]=a
   if(b===to){
    const path=[b]
    for(let p=a;p!==from;p=parents[p])path.push(p)
    path.push(from)
    return path.reverse()
   }
   queue.push(b)
  }
 }
 return []
}
export function choices(nodes,trail){
 const last=trail.at(-2)
 return nodes[trail.at(-1)].links.filter(i=>i!==last)
}

// The suggested destination uses exactly the remaining pips. Different
// approaches to the same tile stay available via the manual step controls.
export function landings(nodes,trail,left,suggested=[]){
 const found=new Map(),rank=new Map(),steps=[]
 if(!Number.isInteger(left)||left<1||left>6)return found
 function visit(here,previous,seen,penalty){
  for(const next of nodes[here].links){
   if(next===previous)continue
   steps.push(next)
   const repeated=seen.has(next)
   const score=penalty+(repeated?16:0)+(suggested.length>steps.length&&suggested[steps.length]!==next?1:0)
   if(steps.length===left){
    if(!found.has(next)||score<rank.get(next)){
     found.set(next,steps.slice());rank.set(next,score)
    }
   }else{
    seen.add(next)
    visit(next,here,seen,score)
    if(!repeated)seen.delete(next)
   }
   steps.pop()
  }
 }
 visit(trail.at(-1),trail.at(-2),new Set(trail),0)
 return found
}

