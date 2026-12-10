// 擴充元素（第二批）：由 studio.html 載入，用同一套材質、光源和算圖流程
export default function more({THREE,TAU,SH,MATS,roundPoly,ext,puff,flatS,facet,mesh,sphere,tube,ParametricGeometry}){
const DS=m=>{m.side=THREE.DoubleSide;return m;};
const ring=(pts,r,m,seg=200)=>new THREE.Mesh(new THREE.TubeGeometry(new THREE.CatmullRomCurve3(pts.map(p=>new THREE.Vector3(...p)),true),seg,r,16,true),m);
const top=g=>{g.computeBoundingBox();return g.boundingBox.max.z;};
const heartPt=t=>[16*Math.pow(Math.sin(t),3)/17,(13*Math.cos(t)-5*Math.cos(2*t)-2*Math.cos(3*t)-Math.cos(4*t))/17+.1];
// 扁平化（給 flat 的管狀元素用）
const squash=(a,o)=>{if(o.flat)a.forEach(x=>{x.scale.z*=.12;x.position.z*=.12;});return a;};
const P={
  bolt:()=>roundPoly([[-.1,1],[.5,1],[.15,.2],[.55,.2],[-.25,-1],[0,-.15],[-.45,-.15]],.08),
  flame:()=>{const s=new THREE.Shape();s.moveTo(0,-1);s.bezierCurveTo(-.62,-1,-.8,-.45,-.56,0);s.bezierCurveTo(-.46,.22,-.48,.5,-.58,.76);s.bezierCurveTo(-.3,.56,-.16,.42,-.12,.3);
    s.bezierCurveTo(-.06,.62,.16,.86,.06,1.12);s.bezierCurveTo(.55,.78,.76,.32,.64,-.2);s.bezierCurveTo(.56,-.7,.34,-1,0,-1);return s;},
  sakura:()=>{const s=new THREE.Shape();s.moveTo(0,0);s.bezierCurveTo(.36,.14,.52,.7,.27,1);s.lineTo(0,.84);s.lineTo(-.27,1);s.bezierCurveTo(-.52,.7,-.36,.14,0,0);return s;},
  tulip:()=>{const s=new THREE.Shape();s.moveTo(0,-.25);s.bezierCurveTo(-.6,-.25,-.64,.3,-.52,.78);s.lineTo(-.26,.52);s.lineTo(0,.9);s.lineTo(.26,.52);s.lineTo(.52,.78);s.bezierCurveTo(.64,.3,.6,-.25,0,-.25);return s;},
  berry:()=>{const s=new THREE.Shape();s.moveTo(0,-1);s.bezierCurveTo(-.5,-.8,-.86,-.1,-.76,.35);s.bezierCurveTo(-.62,.72,-.2,.76,0,.66);s.bezierCurveTo(.2,.76,.62,.72,.76,.35);s.bezierCurveTo(.86,-.1,.5,-.8,0,-1);return s;},
  blob:(k=1)=>{const s=new THREE.Shape();for(let i=0;i<=120;i++){const a=i/120*TAU,r=1+.09*k*Math.sin(5*a)+.05*k*Math.sin(8*a+1)+.03*Math.sin(13*a+2);const p=[Math.cos(a)*r,Math.sin(a)*r];i?s.lineTo(...p):s.moveTo(...p);}return s;},
  drip:()=>{const s=new THREE.Shape(),Y=.2;s.moveTo(-1,.6);s.bezierCurveTo(-.5,.66,.5,.54,1,.6);s.lineTo(1,Y);
    [[.76,.42,.11],[.42,.9,.14],[.08,.36,.1],[-.3,1,.15],[-.68,.55,.12]].forEach(([cx,L,r])=>{s.lineTo(cx+r+.07,Y);s.quadraticCurveTo(cx+r,Y,cx+r,Y-L+r);s.absarc(cx,Y-L+r,r,0,Math.PI,true);s.quadraticCurveTo(cx-r,Y,cx-r-.07,Y);});
    s.lineTo(-1,Y);s.closePath();return s;},
  fan:()=>{const s=new THREE.Shape();s.moveTo(0,-.7);for(let i=0;i<=60;i++){const u=i/60,th=(u-.5)*2.3,r=1.55*(1-.035*(1-Math.abs(Math.cos(u*11*Math.PI))));s.lineTo(Math.sin(th)*r,-.7+Math.cos(th)*r);}s.closePath();return s;},
  fcross:()=>{const a=.09,b=.74;return roundPoly([[-a,b],[a,b],[a,a],[b,a],[b,-a],[a,-a],[a,-b],[-a,-b],[-a,-a],[-b,-a],[-b,a],[-a,a]],.12);},
};
const shapeEl=(sh,k=1)=>(m,o)=>[mesh(o.flat?flatS(sh()):puff(sh(),k),m)];
const leafM=o=>o.m2||MATS.gel(0x7FA86A);
return {
  // 玫瑰：一片片往外翻的花瓣，螺旋排列
  rose:(m,o)=>{DS(m);const out=[];
    const petal=(L,W,C,Rl)=>{const g=new ParametricGeometry((u,v,p)=>{const hw=W*Math.sqrt(Math.max(0,Math.sin(Math.PI*(.06+.94*v))))*(.55+.45*Math.sqrt(v));const uu=2*u-1;
      p.set(uu*hw,v*L,C*uu*uu*hw-Rl*v*v*v+.04*Math.sin(Math.PI*v));},28,24);return g;};
    [[3,.05,1.35,.42,.2,.9,.02,0],[5,.13,1.1,.58,.32,.85,.06,.6],[6,.26,.8,.72,.42,.65,.14,.2],[7,.42,.45,.8,.5,.45,.28,.9]].forEach(([n,r,a,L,W,C,Rl,off])=>{
      for(let k=0;k<n;k++){const g=petal(L,W,C,Rl);const M=new THREE.Matrix4().makeRotationZ(k/n*TAU+off).multiply(new THREE.Matrix4().makeTranslation(0,r,.05)).multiply(new THREE.Matrix4().makeRotationX(a));
        g.applyMatrix4(M);g.computeVertexNormals();out.push(new THREE.Mesh(g,m));}});
    const c=sphere(m,.1,0,0,.42);c.scale.set(1,1,1.6);out.push(c);return out;},
  // 金屬花十字：四端是三瓣花，中間一顆珠
  fleurcross:(m,o)=>{const out=[mesh(puff(P.fcross(),.5),m)];for(let k=0;k<4;k++){const a=k/4*TAU,c=Math.cos(a),s=Math.sin(a);
      [[.92,0,.15],[.78,.15,.11],[.78,-.15,.11]].forEach(([d,w,r])=>out.push(mesh(puff(SH.ellipse(r,r),.45),m,c*d-s*w,s*d+c*w)));}
    const b=sphere(o.m2||m,.17,0,0,.3);out.push(b);return out;},
  // 金屬滴落
  drip:shapeEl(P.drip,.55),
  // 水波：不規則的一攤
  ripple:(m,o)=>[mesh(o.flat?flatS(P.blob()):puff(P.blob(),.45),m)],
  // 捲草線條
  swirl:(m,o)=>{const pts=[];for(let i=0;i<=60;i++){const t=i/60,a=-.6+t*3.4*Math.PI,r=.95*(1-t*.86);pts.push([Math.cos(a)*r+.05,Math.sin(a)*r*.9,.14]);}
    return squash([tube(pts,.07,m,240),sphere(m,.1,pts[0][0],pts[0][1],.14),sphere(m,.09,pts[60][0],pts[60][1],.14)],o);},
  // 鑽面星
  gemstar:(m)=>[mesh(facet(SH.star(.48,.06)),m)],
  // 線框
  heartframe:(m,o)=>{const pts=[];for(let i=0;i<64;i++)pts.push([...heartPt(i/64*TAU),.12]);return squash([ring(pts,.075,m)],o);},
  starframe:(m,o)=>{const pts=[];for(let i=0;i<10;i++){const a=i/10*TAU+Math.PI/2,r=i%2?.48:1;pts.push([Math.cos(a)*r,Math.sin(a)*r,.12]);}return squash([ring(pts,.075,m)],o);},
  hoop:(m)=>[mesh(new THREE.TorusGeometry(.85,.13,32,96),m,0,0,.13)],
  // 雪花
  snowflake:(m,o)=>{const out=[];for(let k=0;k<6;k++){const a=k/6*TAU+Math.PI/2,c=Math.cos(a),s=Math.sin(a),R=(x,y)=>[x*c-y*s,x*s+y*c,.12];
      out.push(tube([R(0,0),R(.5,0),R(1,0)],.065,m,24));[[.48,.26],[.74,.2]].forEach(([d,l])=>[1,-1].forEach(sg=>out.push(tube([R(d,0),R(d+l*.7,sg*l*.7)],.05,m,8))));out.push(sphere(m,.08,...R(1,0).slice(0,2),.12));}
    out.push(sphere(m,.16,0,0,.14));return squash(out,o);},
  // 貝殼（扇貝）
  shell:(m,o)=>{if(o.flat)return [mesh(flatS(P.fan()),m,0,0,0,{s:[.66,.66,1]})];DS(m);const N=11;
    const g=new ParametricGeometry((u,v,p)=>{const th=(u-.5)*2.3,rb=Math.abs(Math.cos(u*N*Math.PI)),r=1.5*v*(1-.035*(1-rb)*v);
      const z=.05+.4*Math.sin(Math.PI*Math.pow(v,.75))*(1-.35*Math.pow(2*u-1,2))+.07*Math.pow(rb,.7)*v;p.set(Math.sin(th)*r,-.7+Math.cos(th)*r,z);},120,40);
    g.computeVertexNormals();const out=[new THREE.Mesh(g,m)];[-1,1].forEach(sg=>out.push(mesh(puff(roundPoly([[0,0],[.32,-.05],[.3,-.3],[0,-.28]],.2),.3),m,sg>0?0:0,-.55,0,{s:[sg,1,1]})));
    out.forEach(x=>{x.scale.x*=.68;x.scale.y*=.68;x.position.x*=.68;x.position.y*=.68;});return out;},
  // 海星
  starfish:(m,o)=>{const sh=SH.star(.42,.32);if(o.flat)return [mesh(flatS(sh),m)];const g=puff(sh,.8),z=top(g),out=[mesh(g,m)];
    for(let k=0;k<5;k++){const a=k/5*TAU+Math.PI/2;[.22,.42,.6].forEach((d,i)=>out.push(sphere(o.m2||m,.075-i*.012,Math.cos(a)*d,Math.sin(a)*d,z-.05-i*.06)));}return out;},
  bolt:shapeEl(P.bolt,.6),
  flame:shapeEl(P.flame,.5),
  // 愛心鎖
  lock:(m,o)=>{const g=puff(SH.heart(),1),out=[mesh(g,m,0,-.2,0,{s:[.8,.8,1]})];const pts=[];for(let i=0;i<=24;i++){const a=Math.PI*i/24;pts.push([Math.cos(a)*.36,.22+Math.sin(a)*.5,.22]);}
    out.push(tube(pts,.085,m,64));return out;},
  // 鑰匙（愛心頭）
  key:(m,o)=>{const pts=[];for(let i=0;i<64;i++){const [x,y]=heartPt(i/64*TAU);pts.push([x*.42,y*.42+.62,.1]);}
    return squash([ring(pts,.07,m),tube([[0,.3,.1],[0,-.4,.1],[0,-1,.1]],.075,m,24),tube([[0,-.72,.1],[.26,-.72,.1]],.065,m,8),tube([[0,-.92,.1],[.2,-.92,.1]],.065,m,8),sphere(m,.075,0,-1,.1)],o);},
  // 太陽
  sun:(m,o)=>{const F=o.flat?flatS:s=>puff(s,.35);const out=[mesh(o.flat?flatS(SH.ellipse(.48,.48)):puff(SH.ellipse(.48,.48),.8),m)];
    for(let k=0;k<12;k++)out.push(mesh(F(roundPoly([[-.1,.6],[.1,.6],[0,1]],.25)),m,0,0,0,{r:k/12*TAU}));return out;},
  // 鬱金香
  tulip:(m,o)=>{const L=leafM(o);if(o.flat){return [mesh(flatS(P.tulip()),m,0,.2),mesh(flatS(roundPoly([[-.04,-.05],[.04,-.05],[.04,-1],[-.04,-1]],.3)),L),mesh(flatS(SH.leaf()),L,.25,-.6,0,{s:[.22,.4,1],r:-.7})];}
    return [mesh(puff(P.tulip(),.7),m,0,.2),tube([[0,0,.12],[.02,-.5,.12],[0,-1,.1]],.05,L,24),mesh(puff(SH.leaf(),.3),L,.25,-.62,0,{s:[.22,.4,1],r:-.7})];},
  // 櫻花
  sakura:(m,o)=>{const out=[];for(let k=0;k<5;k++)out.push(mesh(o.flat?flatS(P.sakura()):puff(P.sakura(),.42),m,0,0,0,{r:k/5*TAU}));const c=o.m2||m;
    if(o.flat)out.push(mesh(flatS(SH.ellipse(.13,.13)),c,0,0,.05));else{out.push(sphere(c,.12,0,0,.24));for(let k=0;k<5;k++){const a=k/5*TAU+Math.PI/5;out.push(sphere(c,.05,Math.cos(a)*.22,Math.sin(a)*.22,.22));}}return out;},
  // 土星
  planet:(m,o)=>{const tor=new THREE.Mesh(new THREE.TorusGeometry(1,.09,24,120),m);tor.scale.set(1,1,.35);tor.rotation.x=1.15;tor.rotation.z=.35;tor.position.z=1;
    return [sphere(m,.58,0,0,1),tor];},
  // 月亮加小星星
  moonstar:(m,o)=>{const F=s=>o.flat?flatS(s):puff(s,.75);return [mesh(F(SH.moon()),m),mesh(F(SH.star(.45,.2)),m,.62,.05,0,{s:[.3,.3,1]})];},
  // 草莓
  strawberry:(m,o)=>{const g=puff(P.berry(),.9),z=top(g),out=[mesh(g,m)];const seed=o.m3||MATS.gel(0xF4E3A6);
    for(let j=-3;j<=3;j++)for(let i=-3;i<=3;i++){const x=i*.24+(j%2?.12:0),y=j*.24-.12;if(Math.abs(x)>.62-Math.max(0,-y)*.35||y<-.78||y>.48)continue;const s=sphere(seed,.035,x,y,z-.02);s.scale.set(1,1.5,.6);out.push(s);}
    out.push(mesh(puff(SH.star(.4,.25),.3),leafM(o),0,.62,z*.6,{s:[.42,.3,1]}));out.push(tube([[0,.66,z*.7],[.04,.85,z*.7],[.12,1,z*.6]],.035,leafM(o),12));return out;},
  // 蘑菇
  mushroom:(m,o)=>{const cap=sphere(m,1,0,.15,0);cap.scale.set(1,.68,.5);const spot=o.m2||MATS.gel(0xFAFAFA),stem=o.m3||MATS.gel(0xF4ECDF);const out=[cap];
    [[-.45,.3,.13],[.15,.42,.1],[.5,.1,.14],[-.1,.05,.16],[-.62,-.05,.08],[.3,-.2,.08]].forEach(([x,y,r])=>{const dz=1-Math.pow(x,2)-Math.pow((y-.15)/.68,2);if(dz<=0)return;const s=sphere(spot,r,x,y,.5*Math.sqrt(dz));s.scale.z=.35;out.push(s);});
    const st=new THREE.Mesh(new THREE.CapsuleGeometry(.26,.4,8,32),stem);st.position.set(0,-.55,.2);out.push(st);return out;},
  // 一小串泡泡／珍珠
  bubbles:(m)=>[[-.3,-.2,.55],[.45,.35,.35],[.55,-.45,.22],[-.1,.62,.16],[.05,.25,.1]].map(([x,y,r])=>sphere(m,r,x,y,r*.85)),
  pearlcluster:(m)=>[[-.25,-.1,.5],[.45,.12,.35],[.05,.62,.25],[.5,-.48,.18],[-.55,.48,.13]].map(([x,y,r])=>{const s=sphere(m,r,x,y,r*.7);s.scale.z=.8;return s;}),
  // 小水珠
  dewdrops:(m)=>[[0,0,.55,.3],[.62,.48,.3,-.4],[-.6,.55,.24,.5],[.55,-.55,.2,.2],[-.45,-.6,.16,-.3]].map(([x,y,s,r])=>mesh(puff(SH.drop(),1.1),m,x,y,0,{s:[s,s,s],r})),
  // 一大兩小閃光星
  twinkles:(m,o)=>{const F=s=>o.flat?flatS(s):puff(s,.7);return [[-.2,-.12,1],[.72,.62,.38],[.78,-.55,.24]].map(([x,y,s])=>mesh(F(SH.sparkle()),m,x,y,0,{s:[s,s,o.flat?1:s]}));},
  // 一排水鑽
  gemrow:(m)=>{const out=[];for(let i=-2;i<=2;i++){const pts=[[0,-.25],[.55,.12],[1,.34],[1,.42],[.66,.72],[.44,.78],[0,.78]].map(([x,y])=>new THREE.Vector2(x,y));const g=new THREE.LatheGeometry(pts,16).toNonIndexed();g.computeVertexNormals();
    const me=new THREE.Mesh(g,m);me.rotation.x=Math.PI/2;me.scale.setScalar(.3);me.position.set(i*.66,0,.08);out.push(me);}return out;},
  // 飄帶
  ribbon:(m)=>{DS(m);
    // 捲曲緞帶：一條寬緞帶繞一個圈再飄出去，寬面朝上、轉彎處稍微翻面露出摺痕；後段比前段高，交叉時從上面跨過
    const C=new THREE.CatmullRomCurve3([[-1.2,-.7],[-.75,-.2],[-.2,.35],[.4,.5],[.62,.05],[.25,-.38],[-.25,-.12],[-.12,.45],[.45,.85],[1.2,.6]].map(([x,y])=>new THREE.Vector3(x,y,0)),false,'catmullrom',.5);
    const g=new ParametricGeometry((u,v,p)=>{const c=C.getPointAt(u),t=C.getTangentAt(u),n=new THREE.Vector3(-t.y,t.x,0),tw=.75*Math.sin(u*Math.PI*3.2),w=.23*(1-.25*Math.pow(2*u-1,4)),vv=v*2-1;
      p.set(c.x+n.x*vv*w*Math.cos(tw),c.y+n.y*vv*w*Math.cos(tw),.22+.55*u+vv*w*Math.sin(tw));},260,12);
    g.computeVertexNormals();return [new THREE.Mesh(g,m)];},
  // 水鑽花：六顆小圓鑽圍一顆珍珠
  gemflower:(m,o)=>{const out=[];const pts=[[0,-.25],[.55,.12],[1,.34],[1,.42],[.66,.72],[.44,.78],[0,.78]].map(([x,y])=>new THREE.Vector2(x,y));
    for(let k=0;k<6;k++){const g=new THREE.LatheGeometry(pts,12).toNonIndexed();g.computeVertexNormals();const me=new THREE.Mesh(g,m);me.rotation.x=Math.PI/2;me.scale.setScalar(.36);const a=k/6*TAU+Math.PI/2;me.position.set(Math.cos(a)*.62,Math.sin(a)*.62,.08);out.push(me);}
    out.push(sphere(o.m2||MATS.pearl(),.3,0,0,.3));return out;},
  // 嘴唇
  lips:(m,o)=>{const up=new THREE.Shape();up.moveTo(-1,0);up.bezierCurveTo(-.7,.18,-.45,.52,-.22,.5);up.bezierCurveTo(-.1,.5,-.04,.4,0,.36);up.bezierCurveTo(.04,.4,.1,.5,.22,.5);up.bezierCurveTo(.45,.52,.7,.18,1,0);up.bezierCurveTo(.6,.05,.3,.1,0,.04);up.bezierCurveTo(-.3,.1,-.6,.05,-1,0);
    const lo=new THREE.Shape();lo.moveTo(-1,0);lo.bezierCurveTo(-.6,-.02,-.3,-.03,0,-.02);lo.bezierCurveTo(.3,-.03,.6,-.02,1,0);lo.bezierCurveTo(.7,-.42,.35,-.6,0,-.6);lo.bezierCurveTo(-.35,-.6,-.7,-.42,-1,0);
    const F=(sh,k)=>o.flat?flatS(sh):puff(sh,k);return [mesh(F(up,.75),m,0,.03),mesh(F(lo,.9),m,0,-.03)];},
  // 藍眼睛（土耳其眼）：深藍底、白圈、淺藍、黑瞳；m 是外圈
  evileye:(m,o)=>{const L=(r,mat,z)=>{const me=mesh(o.flat?flatS(SH.ellipse(r,r)):puff(SH.ellipse(r,r),.35),mat,0,0,z);return me;};
    return [L(1,m,0),L(.68,MATS.gel(0xFFFFFF),o.flat?.03:.07),L(.46,MATS.gel(0x5FB3E8),o.flat?.06:.13),L(.22,MATS.gel(0x15161C),o.flat?.09:.19),sphere(MATS.gel(0xFFFFFF),.06,-.08,.1,o.flat?.12:.3)];},
  // 兔子頭
  bunny:(m,o)=>{const F=(sh,k)=>o.flat?flatS(sh):puff(sh,k);const out=[mesh(F(SH.ellipse(.62,.52),.9),m,0,-.35)];
    [[-.27,.12],[.27,-.12]].forEach(([x,r])=>out.push(mesh(F(SH.ellipse(.17,.5),.55),m,x,.42,-.02,{r})));
    if(!o.flat){const k=MATS.gel(0x2A2A30),Z=.52,fl=me=>{me.scale.z=.45;return me;};out.push(fl(sphere(k,.06,-.2,-.28,Z)),fl(sphere(k,.06,.2,-.28,Z)));const pk=MATS.matte(0xF4B6C6);out.push(fl(sphere(pk,.1,-.36,-.46,Z-.04)),fl(sphere(pk,.1,.36,-.46,Z-.04)));}return out;},
  // 貓咪頭
  cat:(m,o)=>{const sh=new THREE.Shape();sh.moveTo(-.72,.05);sh.lineTo(-.66,.72);sh.lineTo(-.3,.45);sh.bezierCurveTo(-.1,.5,.1,.5,.3,.45);sh.lineTo(.66,.72);sh.lineTo(.72,.05);sh.bezierCurveTo(.75,-.45,.4,-.62,0,-.62);sh.bezierCurveTo(-.4,-.62,-.75,-.45,-.72,.05);
    const out=[mesh(o.flat?flatS(sh):puff(sh,.8),m)];if(!o.flat){const k=MATS.gel(0x2A2A30),Z=.47,fl=me=>{me.scale.z=.45;return me;};out.push(fl(sphere(k,.07,-.25,0,Z)),fl(sphere(k,.07,.25,0,Z)),fl(sphere(MATS.matte(0xF4B6C6),.055,0,-.15,Z)));}return out;},
  // 一串珍珠（垂墜弧線，中間大）
  pearlstrand:(m)=>{const out=[];const cy=x=>-.42+.62*x*x;let x=-.98;const rad=x=>.052+.07*Math.pow(1-x*x,1.5);
    while(x<=.99){const r=rad(x);out.push(sphere(m,r,x,cy(x),r*.85));const d=Math.sqrt(1+Math.pow(1.24*x,2));let nx=x+(r+rad(x+r*2/d))*.97/d;x=nx;}return out;},
  // 鉚釘（方底＋四角錐，倒角）
  stud:(m)=>{const base=ext(roundPoly([[-.74,-.74],[.74,-.74],[.74,.74],[-.74,.74]],.1),{depth:.06,bevel:.05,seg:4});const out=[mesh(base,m)];
    const g=new THREE.ConeGeometry(1.02,.62,4,1);g.rotateX(Math.PI/2);g.translate(0,0,.31);const c=new THREE.Mesh(g.toNonIndexed(),m);c.geometry.computeVertexNormals();c.rotation.z=Math.PI/4;c.position.z=.13;c.scale.set(.96,.96,1.1);out.push(c);return out;},
  // 鏈條：沿弧線排列，平放與側立交錯
  chain:(m,o)=>{const out=[];const N=7;for(let i=0;i<N;i++){const t=i/(N-1)*2-1;const x=t*.2+Math.sin(t*1.6)*.12,y=t*1.15;const a=Math.atan2(1.02,.2+1.6*.12*Math.cos(t*1.6))-Math.PI/2;
      const k=new THREE.Mesh(new THREE.TorusGeometry(.2,.065,24,64),m);k.scale.set(1,1.55,1);
      if(i%2){k.rotation.set(0,Math.PI/2,a,'ZYX');k.position.set(x,y,.12);}else{k.rotation.z=a;k.position.set(x,y,.07);}out.push(k);}return squash(out,o);},
  // 安全別針：彈簧圈＋雙桿＋扣頭
  safetypin:(m)=>{const out=[];const L=-.72,R=.78;
    out.push(tube([[L+.05,.14,.1],[0,.15,.1],[R-.05,.16,.1]],.042,m));
    out.push(tube([[L+.05,-.12,.1],[0,-.08,.1],[.5,-.02,.1],[R-.02,.06,.11]],.042,m));
    const pts=[];for(let i=0;i<=120;i++){const a=i/120*Math.PI*2*2.25-Math.PI/2;pts.push(new THREE.Vector3(L-.1+.13*Math.cos(a)-.015*i/120,.01+.13*Math.sin(a),.1+.04*(i/120-.5)));}
    out.push(new THREE.Mesh(new THREE.TubeGeometry(new THREE.CatmullRomCurve3(pts),240,.038,12,false),m));
    const hs=new THREE.Shape();hs.moveTo(R-.14,-.2);hs.lineTo(R+.08,-.2);hs.bezierCurveTo(R+.22,-.2,R+.24,.28,R+.08,.28);hs.lineTo(R-.14,.28);hs.bezierCurveTo(R-.2,.28,R-.2,-.2,R-.14,-.2);
    out.push(mesh(ext(hs,{depth:.1,bevel:.06,seg:6}),m,0,0,.02));return out;},
  // 有翅膀的愛心
  wingheart:(m,o)=>{const F=(s,k)=>o.flat?flatS(s):puff(s,k);const out=[mesh(F(SH.heart(),1.1),m,0,0,o.flat?.02:.08,{s:[.55,.55,o.flat?1:.8]})];
    [1,-1].forEach(sg=>{const w=mesh(F(SH.wing(),.5),m,sg*.32,-.02,0,{s:[sg*.85,.85,1]});out.push(w);});return out;},
};
}
