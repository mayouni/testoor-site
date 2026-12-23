// The clock of Testour: it turns the other way round, and is right. Drawn once, when the page opens.
(function(){var s=document.getElementById("clock");if(!s)return;var d=new Date(),ns="http://www.w3.org/2000/svg";
function e(t,a,x){var o=document.createElementNS(ns,t);for(var k in a)o.setAttribute(k,a[k]);if(x)o.textContent=x;s.appendChild(o)}
function p(f,r){var a=-f*2*Math.PI-Math.PI/2;return[200+r*Math.cos(a),200+r*Math.sin(a)]}
function hand(f,r,c,w){var a=p(f,r);e("line",{x1:200,y1:200,x2:a[0],y2:a[1],stroke:c,"stroke-width":w,"stroke-linecap":"round"})}
e("circle",{cx:200,cy:200,r:192,fill:"#f8f2e8",stroke:"#0a5aa3","stroke-width":10});
for(var i=0;i<60;i++){var a=p(i/60,176),b=p(i/60,i%5?168:160);e("line",{x1:a[0],y1:a[1],x2:b[0],y2:b[1],stroke:"#1c2630","stroke-width":i%5?1.5:4})}
for(i=1;i<=12;i++){a=p(i/12,134);e("text",{x:a[0],y:a[1]+13,"text-anchor":"middle","font-family":"Garamond,serif","font-size":38,fill:"#1c2630"},String(i))}
hand((d.getHours()%12+d.getMinutes()/60)/12,84,"#1c2630",11);hand(d.getMinutes()/60,126,"#b72a1a",6);e("circle",{cx:200,cy:200,r:11,fill:"#1c2630"});
document.getElementById("now").textContent=d.toLocaleTimeString("en",{hour:"numeric",minute:"2-digit"})})();
// The map. The calls are those of Testoor's graph of its Python example, and the functions those that each test file runs.
// What to run after a change is Testoor's own answer for each function, written to map-data.js when the site is built.
(function(){var svg=document.getElementById("map");if(!svg)return;
var N={post:["Client.post",130,90],route:["post_order",410,90],create:["create_order",700,90],total:["total",1010,50],eta1:["orders.estimate_eta",1010,170],eta2:["routes.estimate_eta",700,230],set:["load_settings",130,350],app:["make_app",410,350],allow:["Limiter.allow",700,370]},
E=[["post","route"],["route","create"],["create","total"],["create","eta1"],["route","eta2"]],R=[["post",0],["route",1],["create",2],["total",3],["eta1",3],["eta2",2],["set",0],["app",0],["allow",0]],
T={"test_orders.py":["app","total","create","eta1","eta2","route","post"],"test_settings.py":["app","set"],"test_limiter.py":["app","allow"]},
say=document.getElementById("say"),ask=document.getElementById("ask"),ns="http://www.w3.org/2000/svg",mode=["t","test_orders.py"];
Object.keys(T).forEach(function(t){var b=document.createElement("button");b.textContent=t;b.onclick=function(){mode=["t",t];draw()};ask.appendChild(b)});
function el(t,a,p,x){var o=document.createElementNS(ns,t);for(var k in a)o.setAttribute(k,a[k]);if(x)o.textContent=x;(p||svg).appendChild(o);return o}
function list(a){a=a.map(function(x){return"<b>"+x+"</b>"});return a.length<2?a.join(""):a.slice(0,-1).join(", ")+" and "+a[a.length-1]}
function node(k,P,small,on,ch){var lit=on.indexOf(k)>=0,s=small?8:12,g=el("g",{"class":"n",tabindex:0,role:"button","aria-label":"Change "+N[k][0],transform:"translate("+P[k]+")"});
el("circle",{r:small?20:30,fill:"#f8f2e8"},g);[0,45].forEach(function(r){el("rect",{x:-s,y:-s,width:2*s,height:2*s,fill:ch==k?"#b72a1a":lit?"#0a5aa3":"#c9b996",transform:"rotate("+r+")"},g)});
el("text",small?{x:17,y:6,style:"font-size:17.5px"}:{x:0,y:46,"text-anchor":"middle"},g,N[k][0]);
function go(){mode=["f",k];draw()}g.onclick=go;g.onkeydown=function(e){if(e.key=="Enter"||e.key==" "){e.preventDefault();go()}}}
function draw(){svg.textContent="";var small=svg.parentNode.clientWidth<820,P={},k;
if(small)R.forEach(function(r,i){P[r[0]]=[13+r[1]*17,24+i*46]});else for(k in N)P[k]=[N[k][1],N[k][2]];
svg.setAttribute("viewBox",small?"0 0 "+(svg.parentNode.clientWidth-36)+" 420":"0 0 1180 430");
var on=mode[0]=="t"?T[mode[1]]:[],ch=mode[0]=="f"?mode[1]:null;
E.forEach(function(e){var a=P[e[0]],b=P[e[1]],lit=on.indexOf(e[0])>=0&&on.indexOf(e[1])>=0;el("path",{d:small?"M"+a[0]+","+a[1]+"V"+b[1]+"H"+b[0]:"M"+a[0]+","+a[1]+"C"+(a[0]+140)+","+a[1]+" "+(b[0]-140)+","+b[1]+" "+b[0]+","+b[1],fill:"none",stroke:lit?"#0a5aa3":"#c9b996","stroke-width":lit?5:2.5})});
for(k in P)node(k,P,small,on,ch);
[].forEach.call(ask.querySelectorAll("button"),function(b){b.setAttribute("aria-pressed",mode[0]=="t"&&b.textContent==mode[1])});
if(ch){var w=RUNS[ch],rest=Object.keys(T).filter(function(t){return w.indexOf(t)<0}),also=T["test_limiter.py"].indexOf(ch)<0;
say.innerHTML="You change <b>"+N[ch][0]+"</b>. Run "+list(w)+" again. "+(rest.length?list(rest)+" can wait.":"All three visit it.")+(also?" (<b>test_limiter.py</b> measures time, so Testoor does not watch it while it runs. To be safe, it runs again at every change.)":"")}
else say.innerHTML="<b>"+mode[1]+"</b> visits "+on.length+" of the 9 functions, in blue. Now click any function to change it, and see which tests to run."}
draw();var tm;addEventListener("resize",function(){clearTimeout(tm);tm=setTimeout(draw,150)})})();
