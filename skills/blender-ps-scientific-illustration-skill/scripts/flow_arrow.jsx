/* Illustrator ExtendScript. Coordinates in points from the active artboard's
   upper left. Load once. Calling drawFlowArrow creates one editable group.
   Five points: tail, two shaft controls, neck, tip. See references/arrows.md. */
function drawFlowArrow(parent, points, palette, options) {
    var o = options || {}, doc = app.activeDocument;
    var rect = doc.artboards[doc.artboards.getActiveArtboardIndex()].artboardRect;
    var name = o.name || "Flow";
    function minus(a,b){return [a[0]-b[0],a[1]-b[1]];}
    function lengthOf(v){return Math.sqrt(v[0]*v[0]+v[1]*v[1]);}
    function move(p,d,t){return [p[0]+d[0]*t,p[1]+d[1]*t];}
    function normal(a){return [-a[1],a[0]];}
    function unit(v){
        var r=lengthOf(v);
        if(r<0.000001) throw Error("Degenerate flow path");
        return [v[0]/r,v[1]/r];
    }
    function check(ok,msg){if(!ok) throw Error("Flow arrow: "+msg);}
    check(points && points.length===5,"expected 5 points");
    var i;
    for(i=0;i<5;i++) check(points[i] && points[i].length===2 &&
        typeof points[i][0]==="number" && typeof points[i][1]==="number" &&
        isFinite(points[i][0]) && isFinite(points[i][1]),"invalid point");
    var tip=points[4], neck=points[3], head=minus(tip,neck), dir=unit(head);
    var wingDir=normal(dir), h=lengthOf(head);
    var tailWidth=o.tail==null?h*.14:o.tail, width=o.neck==null?h*.52:o.neck;
    var wing=o.wing==null?h*.61:o.wing, halo=o.halo||0, n=o.segments||0;
    check(tailWidth>0 && width>0 && wing>width*.5 && halo>=0 &&
        isFinite(tailWidth+width+wing+halo),"invalid widths");
    check(!n || (n>=2 && n===Math.floor(n) && isFinite(n)),"invalid dash count");
    function color(s){
        check(/^[a-f0-9]{6}$/i.test(s),"use six-digit RGB colors");
        var c=new RGBColor();
        c.red=parseInt(s.substr(0,2),16); c.green=parseInt(s.substr(2,2),16);
        c.blue=parseInt(s.substr(4,2),16);
        return c;
    }
    function blend(a,b,t){
        var c=new RGBColor(), ks=["red","green","blue"];
        for(var j=0;j<3;j++){var k=ks[j];c[k]=a[k]*(1-t)+b[k]*t;}
        return c;
    }
    check(palette && palette.length===3,"expected three face colors");
    var face=[], shade=[], white=color("FFFFFF"), black=color("000000");
    for(i=0;i<3;i++){
        face.push(color(palette[i]));
        shade.push(o.shade ? color(o.shade[i]) : blend(face[i],black,.19));
    }
    function curve(t){
        var u=1-t,v=[];
        for(var j=0;j<2;j++) v[j]=u*u*u*points[0][j]+3*t*u*u*points[1][j]+
            3*t*t*u*points[2][j]+t*t*t*neck[j];
        return v;
    }
    function offset(t,side){
        var tangent=unit(minus(curve(t+.001),curve(t-.001)));
        var w=tailWidth+(width-tailWidth)*(.28*t+.72*Math.sin(Math.PI*t*t/2));
        return move(curve(t),normal(tangent),w*side*.5);
    }
    function edge(a,b,side,k){
        var out=[],dt=(b-a)/k;
        for(var j=0;j<=k;j++){
            var t=a+j*dt,p=offset(t,side);
            var d=minus(offset(t+.0001,side),offset(t-.0001,side)),m=dt/.0006;
            out.push(p.concat(move(p,d,j===0?0:-m)).concat(move(p,d,j===k?0:m)));
        }
        return out;
    }
    function shoulder(side){return move(move(neck,dir,-h*.23),wingDir,side*wing);}
    function shape(a,b,arrow,half){
        var side=half?-1:1, pts=edge(a,b,side,4);
        if(arrow){
            pts.push(shoulder(side),tip);
            if(!half)pts.push(shoulder(-1));
        }
        return pts.concat(edge(b,a,half?0:-1,4));
    }
    function xy(p,j){return [rect[0]+p[j],rect[1]-p[j+1]];}
    function draw(pts,fill,w){
        var path=group.pathItems.add(),v=[],j;
        for(j=0;j<pts.length;j++)v.push(xy(pts[j],0));
        path.setEntirePath(v);path.closed=true;
        for(j=0;j<pts.length;j++)if(pts[j].length>2){
            path.pathPoints[j].leftDirection=xy(pts[j],2);
            path.pathPoints[j].rightDirection=xy(pts[j],4);
        }
        path.filled=true;path.fillColor=fill;path.stroked=w>0;
        if(w>0){path.strokeColor=white;path.strokeWidth=w;path.strokeJoin=StrokeJoin.ROUNDENDJOIN;}
        return path;
    }
    function gradient(p,colors){
        var g=doc.gradients.add();created.push(g);g.type=GradientType.LINEAR;
        g.gradientStops.add();
        for(var j=0;j<3;j++){
            g.gradientStops[j].rampPoint=[0,51,100][j];
            g.gradientStops[j].color=colors[j];
        }
        var fill=new GradientColor();fill.gradient=g;p.fillColor=fill;
        if(o.angle)p.rotate(o.angle,false,false,false,true,Transformation.CENTER);
    }
    // Equal-length dash spacing even on non-uniform cubic curves.
    var samples=[0],total=0;
    function atLength(f){
        for(var j=1;j<samples.length;j++)if(samples[j]>=total*f){
            var delta=samples[j]-samples[j-1];
            return (j-1+(delta?(total*f-samples[j-1])/delta:0))/(samples.length-1);
        }
        return 1;
    }
    var created=[],group=parent.groupItems.add();
    try {
        group.name=name;
        if(!n){
            var body=shape(0,1,true,false);
            if(halo)draw(body,white,halo);
            gradient(draw(body,shade[0],0),shade);
            gradient(draw(shape(0,1,true,true),face[0],0),face);
        }else{
            var count=Math.max(160,n*8);
            for(i=1;i<=count;i++){
                total+=lengthOf(minus(curve(i/count),curve((i-1)/count)));
                samples.push(total);
            }
            for(i=0;i<n;i++){
                var a=atLength(i/(n-.28)),b=atLength((i+.72)/(n-.28)),last=i===n-1;
                var v=2*i/(n-1),l=v<1?0:1;
                var tone=blend(face[l],face[l+1],v-l);
                var tint=blend(shade[l],shade[l+1],v-l);
                var seg=shape(a,b,last,false);
                if(halo)draw(seg,white,halo);
                draw(seg,tint,0);
                draw(shape(a,b,last,true),tone,0);
            }
        }
        return group;
    }catch(e){
        group.remove();
        for(i=created.length-1;i>=0;i--)try{created[i].remove();}catch(ignore){}
        throw e;
    }
}
