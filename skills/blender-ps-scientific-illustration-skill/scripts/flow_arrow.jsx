/* ES3 for Illustrator and Node. Numeric masters follow the supplied PNG in
   source-pixel coordinates, top row first. No user-defined head or tail.
   Absolute placement uses the tail anchor and tip. See references/arrows.md. */
var FixedFlow = (function () {
    var masters = {
        A01:{a:[-1.9,40.8],b:[69.1,105],u:[55.6,81.6],l:[44.4,94.1],
             h:[60.0,76.9,40.0,98.6],color:"4386C7"},
        A02:{a:[96.8,112.1],b:[180.4,40.5],u:[153.6,52.2],l:[165.1,64.8],
             h:[149.6,47.6,168.9,69.8],color:"ED8A87"},
        A03:{a:[245.5,103.8],b:[369.9,49.6],u:[349.5,43.2],l:[351.8,63.6],
             cu:[253,84.92,283,55.74],cl:[281,74.1,316.6,66.96],
             h:[348.3,32.9,353.1,73.9],color:"3C81C2"},
        A04:{a:[428,43.6],b:[554.5,95.6],u:[537.7,72.1],l:[527.8,83.5],
             cu:[464.6,33.8,501.1,46.9],cl:[461.3,45.0,494.7,52.5],
             h:[545.1,63.4,520.0,91.9],color:"EF8B87"},
        A05:{a:[644,45.1],b:[694.7,83.3],color:"4487C7",elbow:
             [[638,45.1],[650,45.1],[650,77.25],[676.9,77.25],[676.9,70.9],
              [694.7,83.3],[676.9,95.9],[676.9,89.35],[638,89.35]]},
        A06:{a:[14,161.9],b:[129,161.9],tu:[14,152.1],tl:[14,171.8],
             cu:[42,154.1,69,155.6],cl:[42,169.7,69,168.4],
             u:[99.4,154.75],l:[99.4,169.1],h:[94.5,140.7,94.5,183.2],
             notch:[30,161.9],color:"A66F45"},
        A07:{a:[139.9,161.8],b:[214.4,161.8],tu:[139.9,154.8],tl:[139.9,169.1],
             u:[195.3,154.8],l:[195.3,169.1],h:[191.5,140.6,191.5,183.1],color:"A8734A"},
        A08:{a:[296,150.9],b:[424.2,150.9],tu:[296,142.3],tl:[296,159.45],
             u:[407.1,142.3],l:[407.1,159.45],h:[407.1,133.8,407.1,168.1],
             notch:[304.6,150.9],color:"2A70B4",second:"F18480"},
        A09:{a:[539.2,153.9],b:[665.2,153.9],tu:[539.2,146.3],tl:[539.2,161.5],
             u:[650,146.3],l:[650,161.5],h:[650,138.7,650,169.1],
             notch:[546.8,153.9],color:"BE1E43",split:true}
    };
    function check(v,msg){if(!v)throw Error("FixedFlow: "+msg);}
    function num(x){return typeof x==="number"&&isFinite(x);}
    function point(p){return p&&p.length===2&&num(p[0])&&num(p[1]);}
    function between(p,q,t){return [p[0]+(q[0]-p[0])*t,p[1]+(q[1]-p[1])*t];}
    function dist(p,q){var a=p[0]-q[0],b=p[1]-q[1];return Math.sqrt(a*a+b*b);}
    function angle(p,q){return Math.atan2(q[1]-p[1],q[0]-p[0]);}
    function turn(p,o,r){
        var x=p[0]-o[0],y=p[1]-o[1],c=Math.cos(r),s=Math.sin(r);
        return [o[0]+x*c-y*s,o[1]+x*s+y*c];
    }
    function hex(s){
        check(typeof s==="string" && /^#?[A-Fa-f0-9]{6}$/.test(s),"supply six-digit RGB");
        return s.replace(/^#/,"").toUpperCase();
    }
    function mix(x,y,t){
        var out="";
        for(var i=0;i<6;i+=2){
            var k=Math.round((1-t)*parseInt(x.substr(i,2),16)+t*parseInt(y.substr(i,2),16));
            out+=("0"+k.toString(16)).slice(-2);
        }
        return out.toUpperCase();
    }
    function spec(id,start,end,o){
        o=o||{};
        check(typeof id==="string"&&/^A0[1-9]$/.test(id),"choose A01 through A09");
        var m=masters[id],deg=o.bend==null?0:o.bend;
        check(num(deg)&&Math.abs(deg)<=35,"bend is an additional angle in degrees (-35 to 35)");
        check(!m.elbow||deg===0,"A05 is a fixed right angle");
        check(!o.second||m.second,"two independent colors are reserved for A08");
        var k;for(k in o)if(o.hasOwnProperty(k))
            check(/^(bend|color|second|name)$/.test(k),"style is locked; remove option "+k);
        if(start==null&&end==null){start=m.a;end=m.b;}
        check(point(start)&&point(end)&&dist(start,end)>0.001,"invalid tail or tip");
        var zoom=dist(start,end)/dist(m.a,m.b),spin=angle(start,end)-angle(m.a,m.b);
        var delta=deg*Math.PI/180,clr=hex(o.color||m.color),two=m.second?hex(o.second||m.second):null;
        check(!two||clr!==two,"A08 requires two distinct colors");
        function pos(p){
            var v=turn(p,m.a,spin);
            return [start[0]+zoom*(v[0]-m.a[0]),start[1]+zoom*(v[1]-m.a[1])];
        }
        function front(p){return pos(turn(p,m.b,delta));}
        function back(p){return pos(turn(p,m.a,-delta));}
        function node(v){return {p:v,left:v,right:v};}
        function controls(a,b,cu){
            return cu?[[cu[0],cu[1]],[cu[2],cu[3]]]:[between(a,b,1/3),between(a,b,2/3)];
        }
        var result={id:id,tail:start,tip:end,scale:zoom,rotation:spin,parts:[],bend:deg};
        function part(path,stops,outline,width){
            result.parts.push({path:path,stops:stops,stroke:outline||null,width:(width||0)*zoom});
        }
        var list=[],i;
        if(m.elbow){
            for(i=0;i<m.elbow.length;i++)list.push(node(pos(m.elbow[i])));
        }else{
            var tu=m.tu||m.a,tl=m.tl||m.a,uc=controls(tu,m.u,m.cu),lc=controls(tl,m.l,m.cl);
            var a=node(back(tu)),b=node(front(m.u)),d=node(front(m.l)),e=m.tl?node(back(tl)):a;
            a.right=back(uc[0]);b.left=front(uc[1]);d.right=front(lc[1]);e.left=back(lc[0]);
            list=[a,b,node(front([m.h[0],m.h[1]])),node(end),node(front([m.h[2],m.h[3]])),d];
            if(m.tl)list.push(e);
            if(m.notch)list.push(node(back(m.notch)));
        }
        if(m.split){
            part(list,[[0,clr,100]],"C2C3C6",4.35);
            part(list,[[0,clr,100]],"FFFFFF",3.1);
            part(list,[[0,clr,100]]);
            var center=node(back(m.notch)),neck=node(front(between(m.u,m.l,.5)));
            center.right=back(between(m.notch,between(m.u,m.l,.5),1/3));
            neck.left=front(between(m.notch,between(m.u,m.l,.5),2/3));
            part([center,neck,list[3],list[4],d,e],[[0,mix(clr,"000000",.18),100]]);
        }else if(two){
            part(list,[[0,clr,100],[50,mix(clr,two,.55),100],[100,two,100]]);
        }else{
            part(list,[[0,clr,0],[100,clr,100]]);
        }
        return result;
    }
    return {spec:spec};
})();

/* Coordinates relative to the top left of the active artboard, y downward.
   The plug-in creates paths only when explicitly called by a document script. */
function drawFixedArrow(parent,id,start,tip,options){
    var s=FixedFlow.spec(id,start,tip,options),doc=app.activeDocument;
    var r=doc.artboards[doc.artboards.getActiveArtboardIndex()].artboardRect;
    var g=parent.groupItems.add(),grads=[];
    function xy(v){return [r[0]+v[0],r[1]-v[1]];}
    function rgb(h){
        var c=new RGBColor();c.red=parseInt(h.substr(0,2),16);c.green=parseInt(h.substr(2,2),16);
        c.blue=parseInt(h.substr(4,2),16);return c;
    }
    try{
        g.name=(options&&options.name?options.name:"Flow")+" / "+id;
        g.note=id+" bend="+s.bend;
        for(var i=0;i<s.parts.length;i++){
            var z=s.parts[i],v=[],j,p=g.pathItems.add();
            for(j=0;j<z.path.length;j++)v.push(xy(z.path[j].p));
            p.setEntirePath(v);p.closed=true;
            for(j=0;j<v.length;j++){
                p.pathPoints[j].leftDirection=xy(z.path[j].left);
                p.pathPoints[j].rightDirection=xy(z.path[j].right);
            }
            p.filled=true;p.stroked=!!z.stroke;
            if(z.stroke){p.strokeWidth=z.width;p.strokeColor=rgb(z.stroke);p.strokeJoin=StrokeJoin.MITERENDJOIN;}
            if(z.stops.length===1){p.fillColor=rgb(z.stops[0][1]);continue;}
            var gradient=doc.gradients.add();grads.push(gradient);gradient.type=GradientType.LINEAR;
            while(gradient.gradientStops.length<z.stops.length)gradient.gradientStops.add();
            for(j=0;j<z.stops.length;j++){
                var stop=gradient.gradientStops[j];stop.rampPoint=z.stops[j][0];
                stop.color=rgb(z.stops[j][1]);stop.opacity=z.stops[j][2];
            }
            var fill=new GradientColor(),dx=tip[0]-start[0],dy=tip[1]-start[1];
            fill.gradient=gradient;fill.origin=xy(start);fill.length=Math.sqrt(dx*dx+dy*dy);
            p.fillColor=fill;
            var theta=Math.atan2(-dy,dx)*180/Math.PI;
            if(Math.abs(theta)>.0001)p.rotate(theta,false,false,true,false,Transformation.CENTER);
        }
        return g;
    } catch(err){
        g.remove();for(var k=grads.length-1;k>=0;k--)try{grads[k].remove();}catch(ignored){}
        throw err;
    }
}
/* Legacy five-point calls keep the endpoints and infer a fixed template.
   Old width, dash, bevel and border overrides never reach the template. */
function drawFlowArrow(parent,points,palette,options){
    if(!points||points.length!==5)throw Error("Expected five points");
    var o=options||{},a=points[0],b=points[4],dx=b[0]-a[0],dy=b[1]-a[1];
    var t=points[2],s=(dx*(t[1]-a[1])-dy*(t[0]-a[0]))/(dx*dx+dy*dy);
    var id=o.style||(Math.abs(s)<.04?"A01":(s<0?"A04":"A03"));
    var value={name:o.name,bend:o.bend,color:o.color||(palette&&palette[palette.length-1])};
    if(id==="A08")value.second=o.second||(palette&&palette[0]);
    return drawFixedArrow(parent,id,a,b,value);
}
if(typeof module!=="undefined"&&module.exports)module.exports={spec:FixedFlow.spec,draw:drawFixedArrow,legacy:drawFlowArrow};