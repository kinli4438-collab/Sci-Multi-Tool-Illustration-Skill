/* Portable renderer for the exact same nine Illustrator templates. No packages. */
'use strict'
const fs=require('node:fs'), flow=require('./flow_arrow.jsx')
const r=x=>String(Math.round(x*1e4)/1e4)
const pt=p=>p.map(r).join(' ')
function paths(s,prefix) {
  const defs=[],body=[]
  s.parts.forEach(({path,stops,stroke,width},k)=>{
    const to=path.map((q,i)=>{const p=path[(i+path.length-1)%path.length]
      return (q.left===q.p&&p.right===p.p?'L':'C'+pt(p.right)+' '+pt(q.left)+' ')+pt(q.p)})
    const d='M'+pt(path[0].p)+to.slice(1).join('')+to[0]+'Z'
    let paint='#'+stops[0][1]
    if(stops.length>1) {
      const id=prefix+'-'+k
      const a=s.tail.map(r),b=s.tip.map(r)
      defs.push('<linearGradient id="'+id+'" gradientUnits="userSpaceOnUse" x1="'+a[0]+'" y1="'+a[1]+'" x2="'+b[0]+'" y2="'+b[1]+'">'+stops.map(([pos,col,alpha])=>'<stop offset="'+pos+'%" stop-color="#'+col+'" stop-opacity="'+r(alpha/100)+'"/>').join('')+'</linearGradient>')
      paint='url(#'+id+')'
    }
    body.push('<path d="'+d+'" fill="'+paint+'"'+(stroke?' stroke="#'+stroke+'" stroke-width="'+r(width)+'" stroke-linejoin="miter"':'')+'/>')
  })
  return '<g data-template="'+s.id+'">'+(defs.length?'<defs>'+defs.join('')+'</defs>':'')+body.join('')+'</g>'
}
function svg(s) {
  const pts=s.parts.flatMap(z=>z.path.flatMap(n=>[n.p,n.left,n.right]))
  const pad=s.scale*(s.id==='A09'?6:1)
  const extent=i=>{let values=pts.map(p=>p[i]);return [Math.min(...values)-pad,Math.max(...values)+pad]}
  const [a,b]=extent(0),[c,d]=extent(1),w=b-a,h=d-c
  return '<svg xmlns="http://www.w3.org/2000/svg" width="'+r(w)+'" height="'+r(h)+'" viewBox="'+[a,c,w,h].map(r).join(' ')+'">'+paths(s,s.id)+'</svg>\n'
}
if(require.main===module){
  try{
    const [id,out,...args]=process.argv.slice(2)
    if(!out||!/\.svg$/i.test(out)||args.length%2)throw Error('node scripts/arrow_svg.cjs A03 output.svg [--bend 12] [--color 41559B] [--second DC684F]')
    const o={}
    for(let i=0;i<args.length;i+=2){
      if(!/^--(bend|color|second)$/.test(args[i])||!args[i+1])throw Error('Unknown or missing option '+args[i])
      o[args[i].slice(2)]=args[i]==='--bend'?Number(args[i+1]):args[i+1]
    }
    fs.writeFileSync(out,svg(flow.spec(id,null,null,o)),{flag:'wx'})
  }catch(e){console.error(e.message);process.exitCode=1}
}
module.exports={paths,svg}