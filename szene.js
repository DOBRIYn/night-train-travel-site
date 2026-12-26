// Die Fahrt auf der Startseite. Scrollen stellt die Uhr, der Zug fährt von selbst.
(function(){const S=window.SZENE={neu(){}};
const ZT=[['20:41','Wir verkaufen die Nacht davor.','Abends ab Stuttgart, morgens vor Venedig. Hotel und Rückfahrt sind im Preis.'],['21:30','Gegen zehn wird das Bett gemacht.','Vorher ist Zeit für den Abendkorb.'],['23:10','Licht aus, wann Sie wollen.','Das Buch liegt schon da.'],['00:48','Hier steigt niemand aus. Sie auch nicht.','Kurzer Halt, irgendwo.'],['03:20','Den Tunnel verschlafen die meisten.','Wer wach liegt, hört ihn.'],['05:52','Die ersten Berge.','Kaffee kommt gleich.'],['08:22','Venedig ist schon zu sehen.','Den Kaffee trinken Sie noch aus.']];
const ohne=()=>{document.documentElement.classList.add('standbild');const n=innerWidth<innerHeight?'hoch':'breit',w=document.getElementById('w'),t=ZT[0];document.getElementById('s').style.backgroundImage='none';document.getElementById('bilder').innerHTML=ZT.map((z,i)=>`<li class="${i===6?'hell':''}"><img src="medien/halt_${n}_${i}.jpg" alt=""${i?' loading="lazy"':''} width="${n==='hoch'?600:1600}" height="${n==='hoch'?1299:1001}"><div><b>${z[0]}</b>${i?`<strong>${z[1]}</strong><p>${z[2]}</p>`:`<h1 class="stx">${z[1]}</h1><p>${z[2]}</p><p class="kdr"><button class="knopf" data-a="abteil" data-t="venedig">Abteil wählen</button></p>`}</div></li>`).join('');K.setzeUm&&K.setzeUm(document.getElementById('bilder'))};
// Lage von Wagen und Text im Bild; der Text steht schon richtig, bevor die Szene geladen ist
const A={breit:{a:2.35/1.47,l:[.0362,.6702,.085,.8333],w:[.735,.985,.06,.94]},hoch:{a:1/2.165,l:[.045,.955,.0289,.4908],w:[.055,.945,.556,.985]}};
function platz(){const g=i=>document.getElementById(i),s=g('s'),w=g('w'),W=s.clientWidth,H=s.clientHeight,n=W/H<1?'hoch':'breit',k=A[n],bw=Math.max(W,H*k.a),bh=bw/k.a,x=(W-bw)*(n==='breit'?.55:.5),y=(H-bh)*(n==='breit'?.5:1);
 const wl=x+k.w[0]*bw,wr=Math.min(W-20,x+k.w[1]*bw),wt=Math.max(12,y+k.w[2]*bh),wb=Math.min(H-(n==='hoch'?g('v').offsetTop+50:20),y+k.w[3]*bh);w.style.left=wl+'px';w.style.width=wr-wl+'px';w.style.top=wt+'px';w.style.height=wb-wt+'px';g('rg').style.top=n==='hoch'?y+k.l[3]*bh-58+'px':'';return{n,k,bw,bh,x,y}}
S.start=async()=>{if(S.an)return;S.an=1;if(K.ruhig())return ohne();platz();try{await K.skript('tex.js');if(K.lokal)await K.skript('film.js');los()}catch(e){console.error(e);ohne()}};
function los(){
const Q=new URLSearchParams(location.search),$=i=>document.getElementById(i),c=$('c'),gl=c.getContext('webgl2',{antialias:false,alpha:false,preserveDrawingBuffer:Q.has('test')});K.haltGL(c);if(!gl)return ohne();
const N=['berge','venedig','zug','halt_a','halt_b'],FILM=['stadt','feld','alpen'];
const FS=`#version 300 es
precision highp float;uniform vec2 R;uniform float X,U,T,V,H,G[2];uniform sampler2D ${N.map(n=>'t_'+n).join(',')},t_film;out vec4 o;
// Augenhoehe 2.4 m, Brennweite 1 Fensterhoehe: Bildort = Meter / Entfernung
const float HZ=.46,EY=2.4;vec2 q;float y;
float h(float n){return fract(sin(n*127.1)*43758.5453);}float h2(vec2 p){p=fract(p*vec2(123.34,456.21));p+=dot(p,p+45.32);return fract(p.x*p.y);}
float n1(float x){float i=floor(x),f=fract(x);f=f*f*(3.-2.*f);return mix(h(i),h(i+1.),f);}
float n2(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(h2(i),h2(i+vec2(1,0)),f.x),mix(h2(i+vec2(0,1)),h2(i+vec2(1,1)),f.x),f.y);}
float f2(vec2 p){float a=.5,s=0.;for(int i=0;i<5;i++){s+=a*n2(p);p=p*2.03+7.;a*=.5;}return s;}
vec3 tab(vec3 a[7],float u){int i=int(min(u,5.));return mix(a[i],a[i+1],smoothstep(0.,1.,u-float(i)));}
vec3 sky(float y,float u){vec3 t=tab(vec3[7](vec3(.15,.27,.45),vec3(.05,.11,.22),vec3(.030,.070,.135),vec3(.020,.048,.092),vec3(.020,.044,.084),vec3(.17,.29,.47),vec3(.40,.62,.80)),u),
 m=tab(vec3[7](vec3(.55,.42,.46),vec3(.15,.22,.35),vec3(.060,.125,.200),vec3(.040,.085,.140),vec3(.042,.080,.135),vec3(.62,.46,.50),vec3(.80,.87,.90)),u),
 z=tab(vec3[7](vec3(1.,.56,.29),vec3(.42,.34,.37),vec3(.115,.190,.260),vec3(.080,.135,.190),vec3(.085,.130,.185),vec3(1.,.63,.47),vec3(1.,.88,.70)),u);
 y=clamp(y,0.,1.);return pow(y<.30?mix(z,m,smoothstep(0.,.30,y)):mix(m,t,smoothstep(.30,1.,y)),vec3(1.42));}
vec3 amb(float u){return tab(vec3[7](vec3(.40,.29,.29),vec3(.075,.092,.145),vec3(.012,.019,.031),vec3(.008,.013,.021),vec3(.008,.013,.021),vec3(.36,.28,.32),vec3(1.25,1.12,.98)),u);}
vec4 lin(vec4 t){return vec4(pow(t.rgb/max(t.a,.002),vec3(2.2))*t.a,t.a);}
vec3 col,hc,am;float nf;
void put(vec4 t,vec3 light,float d,float k){t=lin(t);vec3 r=t.rgb*light;float f=1.-exp(-d/k);col=col*(1.-t.a)+mix(r,hc*t.a,f);}
// Licht aus unseren eigenen Fenstern faellt nachts auf den Bahndamm
vec3 own(float d){float x=abs(fract(q.x*d/2.3+.5)-.5)*2.3;return vec3(1.,.62,.30)*smoothstep(.95,.35,x)*exp(-max(d-3.,0.)/3.2)*(1.-H)*smoothstep(.12,.0,am.g)*.34;}
vec3 water(vec2 sp){float d=EY/max(-y,.0025);float xw=q.x*d+X;float w1=f2(vec2(xw*.35,d*.42+T*.5)),w2=n2(vec2(xw*1.6+T*.6,d*2.1+T*1.7)),w3=n2(vec2(xw*5.+T*1.1,d*6.-T*2.));float fl=smoothstep(60.,6.,d);
 vec3 r=sky(-y*1.35+(w1-.5)*.22*fl+.02,U)*vec3(.60,.76,.82);r=mix(r,vec3(.055,.20,.22)*am,.42*fl*(.6+.8*w1));r*=.86+.26*w1+.16*(w2-.5)*fl;
 float g=exp(-pow((q.x-sp.x)/(.022+.30*-y),2.));float sp1=smoothstep(.56,.80,w2*.55+w3*.45+.10*smoothstep(30.,120.,d));r+=vec3(1.,.76,.46)*g*sp1*2.2*smoothstep(5.2,5.9,U);return mix(r,hc,1.-exp(-d/420.));}
void main(){vec2 p=gl_FragCoord.xy/R;q=vec2((p.x-.5)*R.x/R.y,p.y);float bob=V*.00011*(sin(T*7.3)+.6*sin(T*11.9+1.));y=q.y-HZ+bob;
 float ci=step(U,.62),fe=step(.62,U)*step(U,4.),al=step(4.,U)*step(U,5.5),se=step(5.5,U);
 hc=sky(.02,U);am=amb(U);nf=smoothstep(.45,.10,am.g)*.75+.25*smoothstep(1.1,.3,am.g);
 // Himmel
 col=sky(y/.60,U);float cl=f2(vec2(q.x*1.5+X*.00008+3.,y*8.+q.x*.5));float c2=f2(vec2(q.x*3.1+9.,y*17.+1.));cl=smoothstep(.42,.80,cl*.75+c2*.25)*smoothstep(.015,.14,y);vec3 cc=mix(sky(.05,U)*1.05,sky(.5,U)*1.5,smoothstep(.0,.5,y));col=mix(col,cc,cl*.62);
 vec2 sp=vec2(-.30,mix(-.02,.085,smoothstep(5.2,6.,U)));float sd=length(vec2(q.x-sp.x,y-sp.y));float su=smoothstep(4.9,5.9,U)*(1.-al*.75);col+=vec3(1.,.74,.44)*(smoothstep(.026,.022,sd)*2.2+exp(-sd*6.)*.40)*su;
 float d=EY/max(-y,.0025),xw=q.x*d+X;
 // Berge
 if(al>.5){vec3 lt=mix(vec3(.10,.13,.24),vec3(1.5,.86,.66),smoothstep(4.3,5.1,U));lt=mix(lt,vec3(1.35,1.12,1.),smoothstep(5.1,5.5,U));float v=(y*2050.+40.)/1150.,u=(q.x*2050.+X*1.2)/5000.;put(texture(t_berge,vec2(u,clamp(v,.004,.985)))*step(.004,v)*step(v,.985),lt*mix(.75,1.15,smoothstep(.2,.9,v)),mix(5200.,700.,smoothstep(.0,.42,v)),3600.);v=(y*1900.+260.)/700.;u=(q.x*1900.+X*1.2)/3100.+.37;put(texture(t_berge,vec2(1.-u,clamp(v,.004,.985)))*vec4(.34,.40,.46,1.)*step(.004,v)*step(v,.985),lt*.8,1500.,2300.);}
 if(se>.5&&y<0.)col=water(sp);
 vec3 L=am;
 // Fahrt durch die 3D-Welt (Blender), oben Farbe, unten Deckung
 if(se<.5){float A=1.352,k=max(1.,R.x/R.y/A);vec2 v=vec2(q.x/A/k+.5,HZ+(q.y+bob-HZ)/k);v=clamp(v,.001,.999);float dd=y<0.?EY/max(-y,.01):60.;float bw=V*.020/dd/A/k;vec3 f=vec3(0);float a=0.;float jt=h2(gl_FragCoord.xy)-.5;for(int i=0;i<8;i++){float vx=clamp(v.x+bw*((float(i)+.5+jt*.8)/8.-.5),.001,.999);f+=pow(texture(t_film,vec2(vx,.5+v.y*.5)).rgb,vec3(2.2));a+=texture(t_film,vec2(vx,v.y*.5)).r;}f/=8.;a=smoothstep(.04,.96,a/8.);
  float lum=max(f.r,max(f.g,f.b));vec3 li=f*smoothstep(.30,.75,lum)*smoothstep(.02,.22,f.r-f.b*.75);
  if(ci>.5)f=f*mix(vec3(1.),vec3(.62,.62,.78),U/.62);
  if(fe>.5){float n=smoothstep(.9,2.1,U);f=mix(f,(f-li)*vec3(.20,.29,.42)+li*vec3(2.1,1.6,1.0),n);}
  if(al>.5){float n=smoothstep(4.95,4.15,U);f=mix(f,(f-li)*vec3(.16,.20,.34)+li,n);f*=mix(vec3(1.),vec3(1.22,1.24,1.26),smoothstep(5.,5.5,U));}
  float dg=EY/max(-y,.0025);if(y<0.&&dg<16.)f+=pow(texture(t_film,vec2(v.x,.5+v.y*.5)).rgb,vec3(2.2))*own(dg)*3.2;
  col=col*(1.-a)+f;}
 if(se>.5){float dv=520.,sc=1.25;float xv=q.x-.10-(6.-U)*.55;float u=xv*dv/(260.*sc)+.5,v=(y*dv+EY)/(46.*sc);vec3 lv=vec3(1.15,.92,.74);put(texture(t_venedig,clamp(vec2(u,v),vec2(.002,.004),vec2(.998,.97)))*step(.002,u)*step(u,.998)*step(.004,v)*step(v,.97),lv,dv,760.);
  if(y<0.&&u>0.&&u<1.){float w=(n2(vec2(xw*.3,d*.5+T))-.5);float vv=(-y*dv*1.02)/(46.*sc);vec4 r=vec4(0);for(int i=0;i<4;i++)r+=texture(t_venedig,vec2(u+w*.012,clamp(vv+(float(i)-1.5)*.018+w*.05,.0,.99)));r=lin(r/4.);col=mix(col,mix(r.rgb*lv,hc*r.a,.55)+col*(1.-r.a),.42*smoothstep(-.10,-.0,y));}
  // Bricole: Pfahlgruppen im Wasser
  for(int j=0;j<2;j++){float db=j==0?70.:24.,ss=j==0?30.:46.;float xb=q.x*db+X*1.+float(j)*13.;float id=floor(xb/ss);float lx=(fract(xb/ss)-.5)*ss;float yb=y*db+EY;float rf=yb<0.?1.:0.;float ya=abs(yb)+rf*(n2(vec2(lx*2.,yb*2.5+T*2.))-.5)*.5;float bl=V*.012;for(int i=0;i<3;i++){float k=float(i)-1.;float dx=abs(lx-k*.62*(1.-ya*.27)+rf*sin(yb*5.+T*2.)*.09);float a=smoothstep(.17+bl,.17-min(bl,.12),dx)*step(ya,3.4+.35*h(id+k))*(.17/(.17+bl*.5));vec3 w=mix(vec3(.16,.115,.08),vec3(.05,.075,.05),smoothstep(.9,.2,ya))*L*(1.-.35*k);w=mix(w,hc,1.-exp(-db/420.));col=mix(col,w,a*(rf>.5?.42*smoothstep(3.6,.2,ya):1.));}}}
 // Halt 00:48
 if(G[1]>-60.&&G[1]<60.){float r=G[1];float dp=(2.3-.62)/max(-y,.001);float on=y<0.?step(abs(q.x*dp-r),34.):0.;float u=(q.x-r/10.)/3.+.5;float s=V*.02/30.;vec4 a=vec4(0);for(int i=0;i<4;i++){float uu=u+s*(float(i)-1.5);a+=y<-.13?texture(t_halt_a,vec2(clamp(uu,.01,.99),q.y)):(uu>.0&&uu<1.?texture(t_halt_a,vec2(uu,q.y)):vec4(0));}a/=4.;if(y<-.13)a*=on;a=lin(a);col=col*(1.-a.a)+a.rgb*1.05;
  u=(q.x-r/5.)/3.+.5;s=V*.02/15.;a=vec4(0);for(int i=0;i<4;i++){float uu=u+s*(float(i)-1.5);if(uu>0.&&uu<1.)a+=texture(t_halt_b,vec2(uu,q.y));}a=lin(a/4.);col=col*(1.-a.a)+a.rgb*1.9;}
 // Gegenzug: verdeckt den Szenenwechsel
 for(int j=0;j<2;j++){float g=G[0]-float(j)*0.;if(j==1)break;if(g>-1.3&&g<1.3){float dz=4.1;float xx=q.x*dz+g*42.;float cu=xx/27.;if(abs(xx)<27.){float v=(y*dz+EY-.12)/4.6;if(v>.0&&v<1.){float u=cu;vec2 gx=vec2(dz/27./R.y,0.),gy=vec2(0.,dz/4.6/R.y);vec4 t=vec4(0);for(int i=0;i<10;i++)t+=textureGrad(t_zug,vec2(u+.013*(float(i)/10.-.5)+h2(gl_FragCoord.xy)*.0013,v),gx,gy);t=lin(t/10.);float wm=smoothstep(.10,.40,t.r-t.b*.6);col=col*(1.-t.a)+t.rgb*mix(.30+am*1.0,vec3(1.35),wm);}else if(v<=0.)col*=.35;}}}
 // Tunnel
 if(H>.001){float w=f2(vec2(q.x*2.6+X*1.1,y*7.));vec3 t=vec3(.010,.011,.013)*(.4+1.2*w)+own(3.)*.0;t+=vec3(1.,.62,.30)*.05*smoothstep(.95,.2,abs(fract(q.x*1.1+.5)-.5)*2.)*w*smoothstep(-.5,.1,y)*0.;float lx=(fract((q.x*2.6+X)/13.)-.5)*13./2.6;t+=vec3(1.,.66,.32)*(exp(-abs(lx)*3.2)*exp(-pow((y-.24)*6.5,2.))*.55+smoothstep(.16,.02,abs(lx))*smoothstep(.016,.006,abs(y-.27))*1.6);t+=vec3(.05,.045,.04)*smoothstep(.012,.004,abs(y+.16))+vec3(.03)*smoothstep(.006,.002,abs(y+.05));
  float ed=smoothstep(-.03,.03,q.x+(R.x/R.y)*.5-(1.-H)*(R.x/R.y+.1));col=mix(col,t,ed);}
 // Glas: Lampenschein, schraege Schlieren
 float ngt=smoothstep(.16,.02,am.g)*(1.-H*.9);vec2 lp=q-vec2(-R.x/R.y*.5+.30,.10);col+=vec3(1.,.62,.28)*(exp(-dot(lp,lp)*9.)*.030+exp(-dot(lp,lp)*60.)*.022)*ngt;col+=(sky(.5,U)*.05+.0012)*smoothstep(.46,.60,n2(vec2(q.x*1.3-q.y*.9,2.)))*.7;
 vec2 e=abs(p-.5)*2.;col*=1.-.30*smoothstep(.75,1.08,max(e.x,e.y));
 col=col/(1.+max(max(col.r,col.g),col.b)*.16);col=pow(max(col,0.),vec3(1./2.2));col+=(h2(gl_FragCoord.xy+fract(T)*91.)-.5)*.018;o=vec4(col,1);}`;
const sh=(t,x)=>{const q=gl.createShader(t);gl.shaderSource(q,x);gl.compileShader(q);if(!gl.getShaderParameter(q,gl.COMPILE_STATUS))console.error(gl.getShaderInfoLog(q));return q};
const P=gl.createProgram();gl.attachShader(P,sh(gl.VERTEX_SHADER,`#version 300 es
void main(){vec2 p=vec2((gl_VertexID<<1)&2,gl_VertexID&2);gl_Position=vec4(p*2.-1.,0,1);}`));gl.attachShader(P,sh(gl.FRAGMENT_SHADER,FS));gl.linkProgram(P);if(!gl.getProgramParameter(P,gl.LINK_STATUS))console.error(gl.getProgramInfoLog(P));gl.useProgram(P);const u=n=>gl.getUniformLocation(P,n),uR=u('R'),uX=u('X'),uU=u('U'),uT=u('T'),uV=u('V'),uH=u('H'),uG=u('G');
const an=gl.getExtension('EXT_texture_filter_anisotropic');
const bild=s=>new Promise((k,e)=>{const i=new Image;i.onload=()=>k(i);i.onerror=()=>e(Error('Bild fehlt'));i.src=s});
const tex=(n,i)=>bild(TEX[n]).then(m=>{gl.activeTexture(gl.TEXTURE0+i);gl.bindTexture(gl.TEXTURE_2D,gl.createTexture());gl.pixelStorei(gl.UNPACK_FLIP_Y_WEBGL,true);gl.pixelStorei(gl.UNPACK_PREMULTIPLY_ALPHA_WEBGL,true);gl.texImage2D(gl.TEXTURE_2D,0,gl.RGBA,gl.RGBA,gl.UNSIGNED_BYTE,m);gl.generateMipmap(gl.TEXTURE_2D);gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MIN_FILTER,gl.LINEAR_MIPMAP_LINEAR);gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_WRAP_S,gl.REPEAT);gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_WRAP_T,n==='gleis'?gl.REPEAT:gl.CLAMP_TO_EDGE);if(an)gl.texParameterf(gl.TEXTURE_2D,an.TEXTURE_MAX_ANISOTROPY_EXT,4);gl.uniform1i(u('t_'+n),i)});
// Filme: am Server direkt, per Doppelklick aus film.js
const V=FILM.map((n,i)=>{const v=document.createElement('video');v.muted=v.loop=v.playsInline=true;v.setAttribute('muted','');v.setAttribute('playsinline','');v.preload=i&&!K.lokal?'none':'auto';if(K.lokal){const b=atob(VID[n]),a=new Uint8Array(b.length);for(let i=0;i<a.length;i++)a[i]=b.charCodeAt(i);v.src=URL.createObjectURL(new Blob([a],{type:'video/mp4'}))}else v.src='medien/'+n+'.mp4';if(!i||K.lokal)v.load();return v});
gl.activeTexture(gl.TEXTURE0+N.length);const ft=gl.createTexture();gl.bindTexture(gl.TEXTURE_2D,ft);for(const[k,w]of[[gl.TEXTURE_MIN_FILTER,gl.LINEAR],[gl.TEXTURE_MAG_FILTER,gl.LINEAR],[gl.TEXTURE_WRAP_S,gl.CLAMP_TO_EDGE],[gl.TEXTURE_WRAP_T,gl.CLAMP_TO_EDGE]])gl.texParameteri(gl.TEXTURE_2D,k,w);gl.uniform1i(u('t_film'),N.length);
const szene=()=>U<=.62?0:U<=4?1:U<=5.5?2:3,SP=[[0,.619],[.621,3.999],[4.001,5.499],[5.501,6]];
// Szenenwechsel: der Gegenzug faehrt immer gleich schnell durch, getauscht wird, waehrend er das Fenster verdeckt
let zeig=-1,zug=9;function wechsel(dt){const z=szene();if(hold!==null){zeig=z;return U<3?(U-.62)/.30:(U-5.5)/.28}
 if(zug<1){zug+=dt*1.07;if(zug>.3)zeig=z}else if(z!==zeig){if(zeig<0||steht||zeig+z===3&&z*zeig)zeig=z;else zug=-.76}return zug}
function film(v){const k=zeig;if(k>2){V.forEach(e=>e.pause());return}V.forEach((e,i)=>{if(i===k){const p=v/15;if(p>.08){e.playbackRate=Math.min(1.5,p);if(e.paused&&hold===null)e.play().catch(()=>{})}else if(!e.paused)e.pause()}else if(!e.paused)e.pause()});
 const e=V[k];if(e.readyState<2)return;gl.activeTexture(gl.TEXTURE0+N.length);gl.bindTexture(gl.TEXTURE_2D,ft);gl.pixelStorei(gl.UNPACK_FLIP_Y_WEBGL,true);gl.pixelStorei(gl.UNPACK_PREMULTIPLY_ALPHA_WEBGL,false);gl.texImage2D(gl.TEXTURE_2D,0,gl.RGB,gl.RGB,gl.UNSIGNED_BYTE,e)}
// Bild des Abteils: Loch = Lage des Fensters im Bild (aus Blender), Wand = Platz fuer den Text
let art='',im=[];
// U: 0=20:41 1=21:30 2=23:10 3=00:48 4=03:20 5=05:52 6=08:22
const Z=[[1241,'Wir verkaufen die Nacht davor.','Abends ab Stuttgart, morgens vor Venedig. Hotel und Rückfahrt sind im Preis.'],[1290,'Gegen zehn wird das Bett gemacht.','Vorher ist Zeit für den Abendkorb.'],[1390,'Licht aus, wann Sie wollen.','Das Buch liegt schon da.'],[1488,'Hier steigt niemand aus. Sie auch nicht.','Kurzer Halt, irgendwo.'],[1640,'Den Tunnel verschlafen die meisten.','Wer wach liegt, hört ihn.'],[1792,'Die ersten Berge.','Kaffee kommt gleich.'],[1942,'Venedig ist schon zu sehen.','5 Tage Venedig ab '+K.eur(R.ab('venedig'))+' pro Person.']].map(z=>[z[0],K.tr(z[1]),K.tr(z[2])]);
const ss=(a,b,x)=>{x=Math.min(1,Math.max(0,(x-a)/(b-a)));return x*x*(3-2*x)};
let klang=null,ac=null,X=0,U=0,last=0,hold=null,ok=false,vv=15,steht=matchMedia('(prefers-reduced-motion:reduce)').matches;const s=$('s'),w=$('w'),h=$('h');
h.onclick=()=>{steht=!steht;h.textContent=K.tr(steht?'Weiterfahren':'Anhalten')};
function size(){const{n,k,bw,bh,x,y}=platz();if(n!==art){art=n;$('a').innerHTML='';im=['nacht','tunnel','tag'].map(t=>{const i=new Image;i.alt='';i.src=TEX[n+'_'+t];$('a').append(i);return i})}
 for(const i of im)i.style.cssText+=`;left:${x}px;top:${y}px;width:${bw}px;height:${bh}px`;
 const m=bw*.006,l=x+k.l[0]*bw-m,o=y+k.l[2]*bh-m,cw=(k.l[1]-k.l[0])*bw+2*m,ch=(k.l[3]-k.l[2])*bh+2*m,d=Math.min(devicePixelRatio||1,n==='breit'?1.25:1.6);c.style.cssText=`left:${l}px;top:${o}px;width:${cw}px;height:${ch}px`;c.width=cw*d;c.height=ch*d;gl.viewport(0,0,c.width,c.height);
 const tx=$('tx'),xa=$('x').textContent,ya=$('y').textContent;tx.style.minHeight=0;let mh=0;for(const z of Z){$('x').textContent=z[1];$('y').textContent=z[2];mh=Math.max(mh,tx.offsetHeight)}tx.style.minHeight=mh+'px';$('x').textContent=xa;$('y').textContent=ya}
function draw(t,dt=0){const g=wechsel(dt);const an_=ss(2.62,2.96,U),ab=ss(3.06,3.40,U),rel=70*(1-an_)-70*ab,pl=an_*(1-ab),v=steht?0:15*(1-pl)*(1-.45*ss(5.6,6,U)),tun=ss(3.70,3.80,U)*(1-ss(4.16,4.27,U));
 film(v);gl.uniform2f(uR,c.width,c.height);gl.uniform1f(uX,X);gl.uniform1f(uU,Math.min(SP[zeig][1],Math.max(SP[zeig][0],U)));gl.uniform1f(uT,t/1000);gl.uniform1f(uV,Math.max(v,.01));gl.uniform1f(uH,tun);gl.uniform1fv(uG,[g,U>2.6&&U<3.41?rel:99]);gl.drawArrays(gl.TRIANGLES,0,3);
 const i=Math.min(5,Math.floor(U)),m=Math.round(Z[i][0]+(Z[i+1][0]-Z[i][0])*(U-i))%1440;const z=String(Math.floor(m/60)).padStart(2,'0')+':'+String(m%60).padStart(2,'0');if($('z').textContent!==z)$('z').textContent=z;const k=Z[U<.62?0:U<1.5?1:U<2.7?2:U<3.62?3:U<4.24?4:U<5.52?5:6];if($('x').textContent!==k[1]){$('x').textContent=k[1];$('y').textContent=k[2]}
 const l=.10*ss(4.4,5.1,U)+.90*ss(5.40,5.60,U);im[1].style.opacity=tun;im[2].style.opacity=l;document.documentElement.style.setProperty('--t',l>.45?'#0D2B35':'#FFE7B5');klang&&klang(v,tun,U);for(const b of $('hz').children)b.setAttribute('aria-current',b.dataset.u==i0(U)?'step':'false');return v}
const i0=U=>U<.4?0:U<1.5?1:U<2.7?2:U<3.62?3:U<4.4?4:U<5.52?5:6;
const lauf=()=>{const v=$('v'),y=scrollY-v.offsetTop;return{da:!v.hidden&&y<v.offsetHeight-20,u:Math.min(6,Math.max(0,6*y/(v.offsetHeight-innerHeight)))}};
let wach=true;function f(t){const dt=Math.min(.05,(t-last)/1000);last=t;const g=lauf();if(ok&&hold===null){if(g.da){wach=true;const ziel=g.u;U+=(ziel-U)*Math.min(1,dt*4.5);X+=dt*vv;vv=draw(t,dt)}else if(wach){wach=false;V.forEach(e=>e.pause());klang&&klang(0,0,6)}}requestAnimationFrame(f)}
size();addEventListener('resize',size);S.neu=()=>{size();U=lauf().u;zeig=-1};document.fonts&&document.fonts.ready.then(size);
// Ton: Rumpeln und Schienenstöße, alles gerechnet
const tb=$('tb');tb.onclick=()=>{if(ac){ac.close();ac=klang=null;tb.textContent=K.tr('Ton an');return}ac=new(window.AudioContext||webkitAudioContext)();const n=ac.sampleRate*3,bu=ac.createBuffer(1,n,ac.sampleRate),d=bu.getChannelData(0);let l=0;for(let i=0;i<n;i++){l=(l+.02*(Math.random()*2-1))/1.02;d[i]=l*3.5}for(let i=0;i<4000;i++){const k=i/4000;d[i]=d[i]*k+d[n-4000+i]*(1-k)}
 const q=ac.createBufferSource();q.buffer=bu;q.loop=true;q.loopEnd=(n-4000)/ac.sampleRate;const fi=ac.createBiquadFilter();fi.type='lowpass';const g=ac.createGain(),m=ac.createGain();m.gain.value=.5;g.gain.value=0;q.connect(fi).connect(g).connect(m).connect(ac.destination);q.start();let nx=ac.currentTime+.1;
 const tak=(t,st)=>{const s=ac.createBufferSource();s.buffer=bu;const b=ac.createBiquadFilter();b.type='bandpass';b.frequency.value=150;b.Q.value=1.6;const e=ac.createGain();e.gain.setValueAtTime(0,t);e.gain.linearRampToValueAtTime(st,t+.006);e.gain.exponentialRampToValueAtTime(.001,t+.13);s.connect(b).connect(e).connect(m);s.start(t,Math.random()*2,.16)};
 klang=(v,tu,u)=>{const t=ac.currentTime,k=v/15,le=1-.75*ss(5.4,6,u);g.gain.setTargetAtTime((.10+.34*k+.5*tu)*le*(v>.05?1:.25)*(lauf().da?1:0),t,.25);fi.frequency.setTargetAtTime(240+500*k-330*tu,t,.2);if(nx<t)nx=t+.05;while(k>.15&&lauf().da&&nx<t+.15){const s=(.55+.5*tu)*k*le;tak(nx,s);tak(nx+.12/k,s*.8);nx+=1.15/k}};tb.textContent=K.tr('Ton aus')};
const fertig=v=>new Promise(k=>{v.readyState>1?k():v.addEventListener('loadeddata',k,{once:true})});V[0].play().catch(()=>{});
Promise.all([...N.map(tex),Promise.race([fertig(V[0]),new Promise(k=>setTimeout(k,6000))])]).then(()=>{ok=true;U=lauf().u;$('s').classList.add('an');requestAnimationFrame(f);window.BEREIT=1;let n=1;const mehr=()=>{const v=V[n++];if(!v)return removeEventListener('scroll',mehr);v.preload='auto';v.load();v.addEventListener('canplaythrough',mehr,{once:true});removeEventListener('scroll',mehr)};lauf().u>.05?mehr():addEventListener('scroll',mehr,{passive:true})}).catch(ohne);
window.T=async(a,b)=>{while(!ok)await new Promise(r=>setTimeout(r,50));await Promise.all(im.map(i=>i.decode()));hold=1;U=a;X=b===undefined?40:b;const v=V[Math.min(2,szene())];v.pause();v.currentTime=X/15%12;await new Promise(k=>{v.addEventListener('seeked',k,{once:true});setTimeout(k,1500)});draw(3000);return null};
}})();
