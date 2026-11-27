const $=(s,r=document)=>r.querySelector(s),$$=(s,r=document)=>[...r.querySelectorAll(s)];
const root=$('#clay'),win=$('#win'),msg=$('#msg'),NL=String.fromCharCode(10);
const mq=q=>matchMedia(q).matches;
const DEF={mode:'ember',acc:'clay',font:'serif',den:'roomy',rad:10,snd:'id',hc:mq('(prefers-contrast: more)'),rm:mq('(prefers-reduced-motion: reduce)'),tex:true,texc:'acc',shape:'diamond'};
let S={...DEF},T={};
const P={ember:{bg:'#262421',sb:'#1e1c1a',rs:'#302d29',sk:'#1b1917',sel:'#3a3630',ln:'#3b3732',ln2:'#544e46',tx:'#efe9e0',tx2:'#c2b9ad',tx3:'#a59c8f',hu:'#38332d',ok:'#9dc79b',wn:'#e6b562',dg:'#f0907f',g:['#ddb173','#a3c79e','#aebce0']},
paper:{bg:'#f8f5ee',sb:'#f0ece3',rs:'#fffdf9',sk:'#f0ebe1',sel:'#e5dfd2',ln:'#e1dacd',ln2:'#c9c0b1',tx:'#29251f',tx2:'#58514a',tx3:'#6a6258',hu:'#ebe4d7',ok:'#356b3a',wn:'#865800',dg:'#ad3626',g:['#7a5615','#386235','#48588f']}};
const A={clay:{ember:['#b1552f','#fffaf5','#e8957a'],paper:['#ac502a','#fffaf5','#9a4521']},
sage:{ember:['#a6c2a0','#14200f','#a9c6a2'],paper:['#4d6d48','#f8fbf5','#46663f']},
slate:{ember:['#a7b6d0','#121a28','#adbdd8'],paper:['#4a5f7e','#f7f9fc','#43597a']},
ink:{ember:['#ece5da','#25211c','#f0e9de'],paper:['#2b2723','#fbf8f2','#2b2723']}};
const AN={clay:'Terracotta',sage:'Sage',slate:'Slate',ink:'Ink'};
const hx=h=>[1,3,5].map(i=>parseInt(h.slice(i,i+2),16));
const mix=(a,b,t)=>'#'+hx(a).map((v,i)=>Math.round(v+(hx(b)[i]-v)*t).toString(16).padStart(2,'0')).join('');
const lum=h=>{const c=hx(h).map(v=>(v/=255)<=.04045?v/12.92:((v+.055)/1.055)**2.4);return .2126*c[0]+.7152*c[1]+.0722*c[2]};
const ratio=(a,b)=>{const x=lum(a),y=lum(b);return(Math.max(x,y)+.05)/(Math.min(x,y)+.05)};

function tokens(){
const p=P[S.mode],[ac,on,act]=A[S.acc][S.mode];
const t={bg:p.bg,sb:p.sb,rs:p.rs,sk:p.sk,sel:p.sel,ln:p.ln,ln2:p.ln2,tx:p.tx,tx2:p.tx2,tx3:p.tx3,hu:p.hu,ok:p.ok,wn:p.wn,dg:p.dg,ac,on,act,g0:p.g[0],g1:p.g[1],g2:p.g[2]};
if(S.hc){const k=S.mode==='ember'?'#fffbf5':'#14110c';t.tx=k;t.tx2=mix(p.tx2,k,.55);t.tx3=mix(p.tx3,k,.45);t.ln=p.ln2;t.ln2=mix(p.ln2,k,.4);for(const n of['act','ok','wn','dg','g0','g1','g2'])t[n]=mix(t[n],k,.3);}
const dk=lum(on)>.4?'#000000':'#ffffff';
t.fc=t.act;t.acs=mix(t.bg,ac,.16);t.ach=mix(ac,dk,.12);t.hul=mix(t.hu,t.tx,S.hc?.3:.08);
for(const n of['ok','wn','dg'])t[n+'s']=mix(t.bg,t[n],.16);
t.dgh=mix(t.bg,t.dg,.26);
for(const n of['g0','g1','g2'])t[n+'s']=mix(t.bg,t[n],.18);
return t;}

const IC={rail:"<rect x='2' y='3' width='12' height='10' rx='2'/><path d='M6.5 3v10'/>",panel:"<rect x='2' y='3' width='12' height='10' rx='2'/><path d='M9.5 3v10'/>",plus:"<path d='M8 3v10M3 8h10'/>",up:"<path d='M8 13V3M4 7l4-4 4 4'/>",stop:"<rect x='4.5' y='4.5' width='7' height='7' rx='1.5'/>",more:"<path d='M3.5 8h.01M8 8h.01M12.5 8h.01' stroke-width='2.4'/>",moon:"<path d='M13.5 9.6A5.6 5.6 0 1 1 6.4 2.5a4.6 4.6 0 0 0 7.1 7.1z'/>",gear:"<circle cx='8' cy='8' r='2.2'/><path d='M8 1.5v2.2M8 12.3v2.2M1.5 8h2.2M12.3 8h2.2M3.4 3.4 5 5M11 11l1.6 1.6M3.4 12.6 5 11M11 5l1.6-1.6'/>",x:"<path d='M4.5 4.5l7 7M11.5 4.5l-7 7'/>",ok:"<path d='M3.5 8.5l3 3 6-7'/>",no:"<path d='M4.5 4.5l7 7M11.5 4.5l-7 7'/>",spin:"<path d='M8 2.5a5.5 5.5 0 1 1-5.5 5.5'/>"};
const ico=n=>`<svg class='i ${n}' viewBox='0 0 16 16' aria-hidden='true'>${IC[n]}</svg>`;
const DOTS="<span class='dots' aria-hidden='true'><i></i><i></i><i></i></span>";
const BOTS=[{n:'Muck',m:'Thread default',r:3,sp:'Default',ctx:62},{n:'Jigga',m:'claude-opus-5-5',r:5,sp:'Default',ctx:41},{n:'Qwen3.5 9B · 4-bit',m:'qwen3.5-9b, 4-bit, local',r:0,sp:'Fast',ctx:88}];
const HANDLE=['@muck','@jigga','@qwen'],EFF=['Default','Low','Medium','High','xHigh','Max'];
function idn(n){let h=2166136261,s='';for(const c of n)h=Math.imul(h^c.charCodeAt(0),16777619);for(let y=0;y<5;y++)for(let x=0;x<3;x++)if((h>>>(y*3+x))&1){s+=`<rect x='${x}' y='${y}' width='1' height='1'/>`;if(x<2)s+=`<rect x='${4-x}' y='${y}' width='1' height='1'/>`;}return`<svg viewBox='0 0 5 5' aria-hidden='true'>${s}</svg>`;}
function who(i,fix){const b=BOTS[i],m=fix==='id'?`<span class='fav'>${idn(b.n)}</span>`:fix==='dot'?`<span class='fdt'></span>`:fix==='ini'?`<span class='fin'>${b.n[0]}</span>`:`<span class='av'>${idn(b.n)}</span><span class='dt'></span><span class='in'>${b.n[0]}</span>`;return`<span class='who' style='--c:var(--g${i});--cs:var(--g${i}s)'>${m}<b class='nm'>${b.n}</b></span>`;}
const AQ=[['Wants to run a command','git worktree add ../apex-deck-worktrees/clay-theme -b feat/clay-theme','Running: '],0,['Wants to change a file','src/clay-theme.css','Editing ']];
const apvHTML=q=>`<div class='apv' data-pre='${q[2]}'><div class='ah'><span>Runs on This Mac</span><span>${q[0]}</span></div><div class='at'>${q[1]}</div><p class='an'>Nothing happens until you choose.</p><div class='ab'><button type='button' class='btn p sm' data-act='allow1'>Allow once</button><button type='button' class='btn sm' data-act='always'>Always allow</button><button type='button' class='btn q sm' data-act='deny'>Deny</button></div></div>`;
const TH=[{id:'clay',t:'Clay theme review',s:'needs',pin:1},{id:'lt',t:'Landing texture',s:'done',u:1},{id:'ph',t:'Phone tokens',s:'working'},{id:'bm',t:'BridgeMind pass',s:'failed'},{id:'rea',t:'REA — Claude.app',s:'idle'},{id:'room',t:'Empty room',s:'idle'},{id:'dmg',t:'DMG rebuild',s:'done',arc:1},{id:'qw',t:'Qwen write test',s:'idle',arc:1}];
const MINI={lt:[0,'Muck, ship phase 1 on feat/landing-texture.',"<p>Committed <code>e2584af</code> on <code>feat/landing-texture</code>: 12 files. <code>tsc</code> is clean and the landing tests pass, 14 of 14.</p>"],
ph:[2,'@qwen3.5-9b--4-bit map the phone tokens to Clay.',''],
bm:[2,'@qwen3.5-9b--4-bit summarize BridgeMind-inspection.md.','err'],
rea:[0,'Static REA of /Applications/Claude.app. Read-only, no launch.',"<p>Electron app <code>com.anthropic.claudefordesktop</code> 2.42304.0. The UI ships in a 47 MB <code>app.asar</code>; the binary is a 53 KB shim.</p>"]};
const RE=['Clay keeps this on the raised surface with one hairline border, so it reads as one object without a shadow stack.','In Paper the accent darkens to hold 4.5 to 1 on cream. Ember lifts it instead.','The serif only covers replies. Labels, chips and the composer stay in the system sans.'];
const FL={needs:'Needs you',failed:'Failed',done:'Ready'},ORD=['needs','working','failed','done','idle'];
const RES={allow1:'Allowed once',always:'Always allowed',deny:'Denied'};
const TS=[['Skin saved as Clay.','ok'],['Couldn’t export: the folder is read-only.','err'],['Muck joined the room.','info']];
const FILES=[['src',''],['clay-theme.css','A',1],['themes.ts','M',1],['ChatPane.tsx','M',1],['glass-theme.css','',1],['tests',''],['clay-theme.test.mjs','A',1]];
const SK=[['Classic','Today’s Deck, no glass'],['Smoked','Quiet glass'],['Tide','Cool and deep'],['Dusk','Violet evening'],['Rose','Warm and soft'],['Frost','Light glass'],['Liquid','Full glass'],['Clay','Paper or ember, serif replies']];
const SW=[['Surfaces',[['bg','Canvas','--deck-bg'],['sb','Rail and panels','--deck-panel'],['rs','Raised','--deck-panel-raised'],['sk','Code and wells','--deck-code'],['sel','Selected row'],['hu','Your message']]],['Text',[['tx','Text','--deck-text'],['tx2','Secondary','--deck-muted'],['tx3','Tertiary']]],['Lines',[['ln','Line','--line'],['ln2','Strong line','--deck-edge']]],['Accent',[['ac','Accent fill','--deck-accent'],['on','On accent','--deck-accent-ink'],['act','Accent text, focus'],['acs','Accent soft']]],['Status',[['ok','Success'],['wn','Warning','--deck-warning'],['dg','Danger','--deck-danger']]],['Senders',[['g0','Muck'],['g1','Jigga'],['g2','Qwen']]]];
const CP=[['Text on canvas','tx','bg'],['Secondary on canvas','tx2','bg'],['Tertiary on raised','tx3','rs'],['Rail text','tx2','sb'],['Selected thread','tx','sel'],['Your message','tx','hu'],['Code','tx','sk'],['Accent text','act','bg'],['Accent chip','act','acs'],['Button on accent','on','ac'],['Success','ok','bg'],['Warning on banner','wn','wns'],['Danger button','dg','dgs'],['Muck name','g0','bg'],['Jigga name','g1','bg'],['Qwen name','g2','bg'],['Focus ring','fc','rs',3]];
let cur='clay',arch=false,dash='all',om=null,run=null,off=false,rot=0,nb=0,ts=0,nn=0,cb=0,back=null;
const th=id=>TH.find(t=>t.id===id);
const li=e=>{const l=document.createElement('li');l.append(e);return l;};
const end=()=>{const s=$('#scroll');s.scrollTop=s.scrollHeight;};

$$('.seg[data-o]').forEach(g=>{g.setAttribute('role','group');g.dataset.o.split(',').forEach(o=>{let[v,l]=o.split(':');const b=document.createElement('button');b.type='button';b.dataset.v=v;b.setAttribute('aria-pressed','false');if(l[0]==='!'){l=l.slice(1);b.disabled=true;}if(g.classList.contains('sw'))b.append(document.createElement('i'));b.append(l);g.append(b);});});
$$('.who[data-s]').forEach(e=>e.outerHTML=who(+e.dataset.s));
$$('[data-apv]').forEach(e=>e.outerHTML=apvHTML(AQ[+e.dataset.apv]));
$$('i[data-i]').forEach(e=>e.outerHTML=ico(e.dataset.i));
$('#skins').innerHTML=SK.map(([n,d])=>n==='Clay'?`<li class='skin' aria-current='true'><i></i><b>${n}</b>${d}</li>`:`<li class='skin'><b>${n}</b>${d}</li>`).join('');
$('#tree').innerHTML=FILES.map(([n,g,f])=>f?`<li><span class='row'${n==='clay-theme.css'?" aria-current='true'":''} style='padding-left:24px'><span class='tt'>${n}</span><span class='gs' data-g='${g}'>${g}</span></span></li>`:`<li class='row'>${n}/</li>`).join('');
$('#bmx').innerHTML='<span></span>'+['Rest','Hover','Focus','Pressed','Disabled'].map(s=>`<span>${s}</span>`).join('')+[['p','Primary','Allow once'],['','Secondary','Always allow'],['q','Quiet','Cancel'],['d','Danger','Delete thread']].map(([c,n,l])=>`<span>${n}</span>`+['','h','fr','a','dis'].map(s=>`<span class='btn sm ${c} ${s}'>${l}</span>`).join('')).join('');
$('#sp-snd').innerHTML=[['id','Identicon'],['dot','Dot'],['ini','Initial']].map(([f,n])=>`<div><p class='lb'>${n}</p><div class='ex l'>${[0,1,2].map(i=>who(i,f)).join('')}</div></div>`).join('');

function rowEl(t,tag){tag=tag||(t.arc?'div':'button');const e=document.createElement(tag);e.className='row'+(t.u?' un':'')+(t.arc?' arc':'');if(tag==='button'){e.type='button';e.dataset.th=t.id;if(t.id===cur)e.setAttribute('aria-current','true');}e.innerHTML=`<span class='sd' data-s='${t.s}'></span><span class='tt'></span>${t.u?"<span class='um'></span><span class='sr'>, unread</span>":''}${FL[t.s]?`<span class='flag' data-s='${t.s}'>${FL[t.s]}</span>`:''}`;$('.tt',e).textContent=t.t;e.title=t.t;return e;}
const SR=[{s:'idle',t:'Idle'},{s:'working',t:'Working'},{s:'needs',t:'Waiting for approval'},{s:'failed',t:'Failed'},{s:'done',t:'Done'},{s:'idle',t:'Unread',u:1}];
$('#sp-rows').replaceChildren(...SR.map(t=>li(rowEl(t,'div'))));
const hv=rowEl({s:'idle',t:'Hovered'},'div');hv.classList.add('h');const sl=rowEl({s:'idle',t:'Selected'},'div');sl.setAttribute('aria-current','true');$('#sp-rows').append(li(hv),li(sl));

function rows(){
const vis=TH.filter(t=>!t.del&&(!t.arc||arch)),pin=vis.filter(t=>t.pin).map(t=>li(rowEl(t)));
if(pin.length)$('#r-pin').replaceChildren(...pin);else $('#r-pin').innerHTML="<li class='none'>Nothing pinned</li>";
$('#r-rec').replaceChildren(...vis.filter(t=>!t.pin).map(t=>li(rowEl(t))));
const ds=TH.filter(t=>!t.del&&!t.arc&&(dash==='all'||t.s===dash)).sort((a,b)=>ORD.indexOf(a.s)-ORD.indexOf(b.s));
if(ds.length)$('#dash').replaceChildren(...ds.map(t=>li(rowEl(t))));else $('#dash').innerHTML="<li class='none'>No threads match.</li>";
hdr();}
const CT=$('#c-t');
function hdr(){const t=th(cur)||{t:'Thread',s:'idle'},n=3,f=$('#c-fl');CT.textContent=t.t;$('#c-st').textContent=`${n} bot${n===1?'':'s'} · ${run?'replying':t.s==='needs'?'waiting for you':t.s==='working'?'working':'idle'}`;f.hidden=!FL[t.s];f.dataset.s=t.s;f.textContent=FL[t.s]||'';}
function setS(id,s){const t=th(id);if(t&&t.s!==s){t.s=s;rows();}else hdr();}
const pending=id=>!!$(`[data-tx='${id}'] .apv:not([data-done])`);
function view(v){$('#scroll').hidden=v!=='thread';$('#empty').hidden=v!=='empty';$('#settings').hidden=v!=='settings';$('#cmp').hidden=v==='settings';$('#ch').hidden=v==='settings';field.paint();}
function hm(text){const d=document.createElement('div');d.className='hm';d.textContent=text;return d;}
function bm(i){const d=document.createElement('div');d.className='bm';d.innerHTML=who(i);return d;}
function col(){let c=$(`[data-tx='${cur}']`);if(!c){c=document.createElement('div');c.className='col';c.dataset.tx=cur;$('#scroll').append(c);}return c;}
function mini(id){const[i,h,body]=MINI[id],c=col(),m=bm(i);c.append(hm(h));
if(body==='err')m.insertAdjacentHTML('beforeend',"<div class='errbox'><p>Request failed: the local model host closed the connection.</p><button type='button' class='btn sm' data-act='retry'>Try again</button></div>");
else if(body)m.insertAdjacentHTML('beforeend',`<div class='md'>${body}</div>`);
else m.insertAdjacentHTML('beforeend',`<div class='work'>${DOTS}<span>Working</span><span class='el'>2m 10s</span></div><ul class='steps'><li>${ico('ok')}Reading <code>src/phone/phone-themes.css</code></li><li>${ico('spin')}Editing <code>src/phone/phone-themes.css</code></li></ul>`);
c.append(m);return c;}
function openThread(id,top){const t=th(id);if(!t)return;cur=id;t.u=0;closeAll();let c=$(`[data-tx='${id}']`);if(!c&&MINI[id])c=mini(id);
if(c){view('thread');$$('[data-tx]').forEach(x=>x.hidden=x!==c);if(!top)end();}else view('empty');rows();}

function apply(){T=tokens();for(const k in T)root.style.setProperty('--'+k,T[k]);
const e=S.mode==='ember';root.style.setProperty('--hov',e?'rgba(255,240,222,.06)':'rgba(70,45,20,.06)');root.style.setProperty('--sh',e?'rgba(0,0,0,.5)':'rgba(70,45,20,.2)');root.style.setProperty('--r',S.rad+'px');root.style.colorScheme=e?'dark':'light';
Object.assign(root.dataset,{mode:S.mode,font:S.font,den:S.den,snd:S.snd});root.toggleAttribute('data-hc',S.hc);root.toggleAttribute('data-rm',S.rm);
$$('[data-k]').forEach(el=>{const v=S[el.dataset.k];if(el.classList.contains('seg'))$$('button',el).forEach(b=>b.setAttribute('aria-pressed',b.dataset.v===String(v)));else if(el.type==='checkbox')el.checked=!!v;else el.value=v;});
$$('[data-out=rad]').forEach(o=>o.value=S.rad+' px');
$$('.seg.sw button').forEach(b=>b.firstChild.style.background=A[b.dataset.v][S.mode][0]);
$('#fnote').textContent=S.tex?(S.texc==='rb'?'The field cycles through the rainbow. ':'The field follows the accent. ')+(S.shape==='diamond'?'Every third tap ripples as a diamond.':'Taps ripple as circles.'):'The field is off. Turn it on in Settings, Appearance.';
renderTokens();field.paint();}
function set(k,v){if(k==='rad'&&!(Number.isFinite(v)&&v>=0&&v<=20))return;S[k]=v;apply();}

function css(){const t=T,tr=h=>hx(h).join(' '),pp=S.mode==='paper';
const L=[['--bg',t.bg],['--panel',t.sb],['--panel-2',t.rs],['--line',t.ln],['--text',t.tx],['--muted',t.tx2],['--accent',t.ac],['--accent-ink',t.on],['--warn',t.wn],['--danger',t.dg],['--radius',S.rad+'px'],['--deck-bg',t.bg],['--deck-panel',tr(t.sb)],['--deck-panel-raised',tr(t.rs)],['--deck-code',t.sk],['--deck-line',tr(t.tx)],['--deck-edge',t.ln2],['--deck-text',t.tx],['--deck-muted',t.tx2],['--deck-warning',t.wn],['--deck-danger',t.dg],['--deck-accent',t.ac],['--deck-accent-ink',t.on],['--deck-glow','0'],['--deck-blur','0px'],['/* New for Clay */'],['--deck-muted-2',t.tx3],['--deck-accent-text',t.act],['--deck-accent-soft',t.acs],['--deck-selected',t.sel],['--deck-human-fill',t.hu],['--deck-human-line',t.hul],['--deck-success',t.ok],['--deck-agent-1',t.g0],['--deck-agent-2',t.g1],['--deck-agent-3',t.g2],['--deck-font-ui',"system-ui, -apple-system, 'Segoe UI', sans-serif"],['--deck-font-reading',S.font==='serif'?"'Iowan Old Style', Charter, 'Source Serif 4', Georgia, serif":'var(--deck-font-ui)'],['--deck-reading-size',(S.den==='roomy'?16:15)+'px'],['--deck-message-width','44rem']];
return`/* Clay, ${pp?'Paper':'Ember'}, ${AN[S.acc]}${S.hc?', high contrast':''}, ${S.font} replies, ${{id:'identicon',dot:'dot',ini:'initial'}[S.snd]} senders. Generated by the mock. */`+NL+`:root[data-deck-theme='clay']${pp?"[data-deck-light='true']":''} {`+NL+L.map(([k,v])=>v===undefined?'  '+k:`  ${k}: ${v};`).join(NL)+NL+'}';}
function renderTokens(){
$('#tk-sum').textContent=`${S.mode==='ember'?'Ember':'Paper'}, ${AN[S.acc]}${S.hc?', high contrast':''}. Names without a token are new; Apex Deck doesn’t have them yet.`;
$('#sw').innerHTML=SW.map(([g,l])=>`<h4>${g}</h4><div class='swg'>${l.map(([k,n,v])=>`<div class='swc'><i style='background:${T[k]}'></i><div><b>${n}</b><small>${T[k]}</small><small>${v||'new'}</small></div></div>`).join('')}</div>`).join('');
$('#ct').innerHTML=CP.map(([n,f,b,min])=>{min=min||4.5;const r=ratio(T[f],T[b]),ok=r>=min;return`<tr><td>${n}</td><td>${r.toFixed(2)}:1</td><td class='${ok?'ok':'no'}'>${ok?(r>=7&&min>3?'✓ AAA':'✓ AA'):'✕ Fails'}</td></tr>`;}).join('');
const r1=Math.round(S.rad*.6),r2=Math.round(S.rad*1.6);
$('#shp').innerHTML=`<div style='border-radius:${r1}px'>Small, ${r1} px<br>rows and chips</div><div style='border-radius:${S.rad}px'>Base, ${S.rad} px<br>cards and code</div><div style='border-radius:${r2}px'>Large, ${r2} px<br>composer, bubbles</div>`;
$('#stab').innerHTML=[['Canvas','--deck-bg','bg'],['Rail','--deck-panel','sb'],['Composer','--deck-panel-raised','rs'],['Code','--deck-code','sk']].map(([n,v,k])=>`<tr><td>${n}</td><td><code>${v}</code></td><td><i style='background:${P.ember[k]}'></i>${P.ember[k]}</td><td><i style='background:${P.paper[k]}'></i>${P.paper[k]}</td></tr>`).join('');
$('#css').textContent=css();$('#fprev').textContent=css().split(NL).slice(1,10).join(NL)+NL+'  …';}
function stage(text,out){const g=window.generatedUI;if(g&&typeof g.discuss==='function'&&text.length<=4000){g.discuss(text);out(`Asked Deck to stage ${text.length} characters for Discuss. Nothing is sent until you press Send.`);}else out('The Discuss bridge isn’t available here.');}

function tst(m,k,undo){const t=document.createElement('div');t.className='toast enter';t.innerHTML=`<span class='sd' data-s='${k==='ok'?'done':k==='err'?'failed':'idle'}'></span><span></span>`;t.children[1].textContent=m;
if(undo){const b=document.createElement('button');b.type='button';b.className='btn q sm';b.textContent='Undo';b.onclick=()=>{undo();t.remove();};t.append(b);}
const x=document.createElement('button');x.type='button';x.className='ic xs';x.setAttribute('aria-label','Dismiss');x.innerHTML=ico('x');x.onclick=()=>t.remove();t.append(x);
$('#toasts').append(t);setTimeout(()=>t.remove(),undo?7000:4500);}
function openM(id,btn){closeAll();const m=$('#'+id);m.hidden=false;const w=win.getBoundingClientRect(),r=btn.getBoundingClientRect();let top=r.bottom-w.top+4,left=r.left-w.left;
if(left+m.offsetWidth>w.width-8)left=r.right-w.left-m.offsetWidth;if(top+m.offsetHeight>w.height-8)top=r.top-w.top-m.offsetHeight-4;
m.style.top=Math.max(8,top)+'px';m.style.left=Math.max(8,left)+'px';btn.setAttribute('aria-expanded','true');om={m,btn};const f=$('input,button:not(:disabled)',m);if(f)f.focus();}
function closeAll(ret){if(!om)return;om.m.hidden=true;om.btn.setAttribute('aria-expanded','false');if(ret&&om.btn.isConnected)om.btn.focus();om=null;}
function toggleM(id,b,prep){if(om&&om.btn===b){closeAll();return;}if(prep)prep();openM(id,b);}
function dlg(o,from){const d=$('#dlg');if(o){back=from||document.activeElement;const t=th(cur);$('#dlg-h').textContent=`Delete ${t?t.t:'this thread'}?`;d.hidden=false;$('[data-act=dlgc]',d).focus();}else{d.hidden=true;if(back&&back.isConnected)back.focus();}}
function net(on){off=!on;$('#ban').hidden=on;const b=$('[data-act=net]');b.setAttribute('aria-pressed',String(off));b.textContent=off?'Reconnect':'Drop connection';$('#ban-h').textContent='Reconnecting to This Mac… next try in 5 s.';updSend();}
function updSend(){const b=$('#b-send'),s=!!run;b.innerHTML=ico(s?'stop':'up');b.setAttribute('aria-label',s?'Stop every bot (Esc)':'Send (↵)');b.disabled=!s&&(off||!msg.value.trim());}
function grow(){msg.style.height='auto';msg.style.height=Math.min(130,msg.scrollHeight)+'px';}
function bots(){$('#bots').innerHTML=BOTS.map((b,i)=>`<button type='button' class='bb' data-act='bot' data-b='${i}' aria-haspopup='dialog' aria-expanded='false'>${who(i)}<small class='ef'>${EFF[b.r].toLowerCase()} · asks first</small><small>ctx ${b.ctx}%</small></button>`).join('');}
function att(v){const s=document.createElement('span'),x=document.createElement('button');s.className='att';s.append(v);x.type='button';x.className='ic xs';x.dataset.act='attx';x.setAttribute('aria-label','Remove '+v);x.innerHTML=ico('x');s.append(x);$('#atts').append(s);closeAll();msg.focus();}
function addWt(){if(!$('#wt [data-w]'))$('#wt').insertAdjacentHTML('beforeend',"<li data-w><span><b>clay-theme</b><span class='badge'>New</span></span><small>feat/clay-theme</small></li>");}
function resolve(a,b){const c=b.closest('.apv'),r=document.createElement('p'),cmd=$('.at',c).textContent,tx=c.closest('[data-tx]');c.dataset.done='';r.className='res';r.dataset.s=a==='deny'?'failed':'done';r.textContent=RES[a];$('.ab',c).replaceWith(r);
if(a!=='deny'&&tx){const u=document.createElement('ul');u.className='steps';const step=k=>{u.innerHTML=`<li>${ico(k)}<span></span></li>`;$('span',u).textContent=c.dataset.pre+cmd;};step('spin');c.append(u);
setTimeout(()=>{step('ok');if(cmd.includes('worktree')){addWt();tst('Worktree clay-theme is ready.','ok');}},S.rm?0:1100);}
if(tx)setS(tx.dataset.tx,pending(tx.dataset.tx)?'needs':'idle');}

function reply(q,c,id){run={q:[...q],c,id};next();}
function next(){const r=run;if(!r)return;const i=r.q.shift();if(i===undefined){run=null;idle(r.id);return;}
const m=bm(i);m.classList.add('enter');m.insertAdjacentHTML('beforeend',`<div class='work'>${DOTS}<span class='wl'>Thinking</span><span class='el'>0s</span><button type='button' class='btn q sm' data-act='stop'>Stop</button></div><div class='md'><p></p></div>`);r.c.append(m);
const words=RE[rot++%RE.length].split(' '),p=$('.md p',m),caret=document.createElement('span'),t0=performance.now();let k=0;caret.className='cur';
r.m=m;r.w=$('.work',m);setS(r.id,'working');updSend();hdr();if(!r.c.hidden)end();
const fin=()=>{clearInterval(r.iv);r.w.remove();p.textContent=words.join(' ');next();};
if(S.rm){fin();return;}
r.iv=setInterval(()=>{const e=performance.now()-t0;$('.el',m).textContent=Math.floor(e/1000)+'s';if(e<900)return;if(!k){$('.wl',m).textContent='Writing';p.append(caret);}if(k<words.length){caret.before((k?' ':'')+words[k++]);if(!r.c.hidden)end();}else fin();},45);}
function stop(){const r=run;if(!r)return;clearInterval(r.iv);run=null;if(r.w&&r.w.isConnected){r.w.remove();const n=document.createElement('p');n.className='note';n.textContent='Stopped.';r.m.append(n);}const c=$('.cur',r.m);if(c)c.remove();idle(r.id);}
function idle(id){setS(id,pending(id)?'needs':'idle');updSend();hdr();}
function send(){if(run){stop();return;}const v=msg.value.trim();if(!v||off)return;const p=[0,1,2];
const t=th(cur);if(t&&t.t==='New thread')t.t=v.slice(0,40);const c=col();view('thread');$$('[data-tx]').forEach(x=>x.hidden=x!==c);
c.append(hm(v));msg.value='';$('#atts').replaceChildren();grow();
const lv=v.toLowerCase(),to=lv.includes('@all')?p:p.filter(i=>lv.includes(HANDLE[i]));reply(to.length?to:[p[nb++%p.length]],c,cur);rows();}

const field=(()=>{const cv=$('#fld'),x=cv.getContext('2d'),G='.·:+*x#',host=$('#empty');let W=0,H=0,c=17,cols=0,rws=0,sd=[],wk=[],rp=[],taps=0,raf=0,last=0,act=0;
const on=()=>!host.hidden&&!$('#p-pv').hidden&&document.visibilityState==='visible';
function size(){const r=cv.getBoundingClientRect(),cc=S.den==='compact'?14:17;if(r.width<10||r.height<10)return 0;if(r.width!==W||r.height!==H||cc!==c){const d=Math.min(2,devicePixelRatio||1);W=r.width;H=r.height;c=cc;cv.width=Math.round(W*d);cv.height=Math.round(H*d);x.setTransform(d,0,0,d,0,0);cols=Math.ceil(W/c);rws=Math.ceil(H/c);sd=Array.from({length:cols*rws},()=>Math.random());}return 1;}
function draw(t){x.clearRect(0,0,W,H);if(!S.tex)return;x.font=Math.round(c*.7)+'px ui-monospace,Menlo,monospace';x.textAlign='center';x.textBaseline='middle';
wk=wk.filter(w=>t-w.t<1600);rp=rp.filter(r=>t-r.t<2400);const mx=W/2,my=H/2,amb=S.rm?0:t/1700,rb=S.texc==='rb';
for(let j=0;j<rws;j++)for(let i=0;i<cols;i++){const px=i*c+c/2,py=j*c+c/2,s=sd[j*cols+i];let a=.08+.06*Math.sin(amb+s*6.283+i*.33-j*.21);
for(const w of wk){const dx=px-w.x,dy=py-w.y;a+=.55*(1-(t-w.t)/1600)*Math.exp(-(dx*dx+dy*dy)/2600);}
a*=Math.min(1,Math.max(.12,Math.hypot((px-mx)/(W*.3),(py-my)/(H*.28))-.45));
for(const r of rp){const dx=px-r.x,dy=py-r.y,e=(t-r.t)/1000,d=r.d?Math.abs(dx)+Math.abs(dy):Math.hypot(dx,dy),f=d-e*320;a+=.95*(1-e/2.4)*Math.exp(-f*f/520);}
if(a<.035)continue;a=Math.min(1,a);x.globalAlpha=a;x.fillStyle=rb?`hsl(${(px/W*300+t/30)%360} 65% ${S.mode==='ember'?66:40}%)`:T.act;x.fillText(G[Math.min(G.length-1,(a*G.length+s)|0)],px,py);}
x.globalAlpha=1;}
function loop(t){raf=0;if(!on())return;if(t-last>=33){last=t;draw(t);}if(wk.length||rp.length||t-act<20000)raf=requestAnimationFrame(loop);}
function go(){if(!on()||!size())return;if(S.rm){draw(performance.now());return;}if(!raf)raf=requestAnimationFrame(loop);}
const pt=e=>{const r=cv.getBoundingClientRect();return{x:e.clientX-r.left,y:e.clientY-r.top,t:performance.now()};};
host.addEventListener('pointermove',e=>{if(S.rm||!S.tex)return;const p=pt(e),l=wk[wk.length-1];if(!l||Math.hypot(p.x-l.x,p.y-l.y)>16){wk.push(p);if(wk.length>24)wk.shift();}act=p.t;go();});
host.addEventListener('pointerdown',e=>{if(S.rm||!S.tex)return;const p=pt(e);p.d=S.shape==='diamond'&&++taps%3===0;rp.push(p);if(rp.length>5)rp.shift();act=p.t;go();},true);
document.addEventListener('visibilitychange',()=>{act=performance.now();go();});
new ResizeObserver(()=>go()).observe(host);
return{paint(){act=performance.now();last=0;go();}};})();

const ACT={
reset(){S={...DEF};apply();},
exp(){stage(css(),m=>{$('#exp-s').textContent=m;});},
stream(){if(run)return;if(cur!=='clay'||$('#scroll').hidden)openThread('clay');reply([nb++%3],col(),cur);},
net(){net(off);},
toast(){const s=TS[ts++%TS.length];tst(s[0],s[1]);},
del(b){const from=om?om.btn:b;closeAll();dlg(1,from);},
dlgc(){dlg(0);},
dlgok(){const t=th(cur);dlg(0);if(!t)return;t.del=1;const was=cur;openThread(TH.find(x=>!x.del&&!x.arc).id);tst(`${t.t} deleted.`,'info',()=>{t.del=0;openThread(was);});},
blank(){const t={id:'n'+(++nn),t:'New thread',s:'idle'};TH.splice(1,0,t);openThread(t.id);msg.focus();},
gear(){closeAll();view('settings');},
moon(){set('mode',S.mode==='ember'?'paper':'ember');},
side(b){const o=win.dataset.side!=='off';win.dataset.side=o?'off':'on';b.setAttribute('aria-pressed',String(!o));},
rp(){const r=$('#rp'),o=r.hidden;r.hidden=!o;$('#b-rp').setAttribute('aria-pressed',String(o));},
files(){$('#rp').hidden=false;$('#b-rp').setAttribute('aria-pressed','true');$('.rpt').sel($('#rt-f'));},
tm(b){toggleM('m-th',b,()=>{const t=th(cur);$('[data-act=pin]').textContent=t&&t.pin?'Unpin':'Pin';});},
plus(b){toggleM('m-plus',b);},
bot(b){toggleM('pop-bot',b,()=>{cb=+b.dataset.b;const o=BOTS[cb];$('#pb-h').textContent=o.n;$('#pb-m').textContent=o.m;$('#pb-r').value=o.r;$('#pb-ro').value=EFF[o.r];});},
att(b){att(b.dataset.v);},
attx(b){b.parentElement.remove();msg.focus();},
tldr(b){const p=b.getAttribute('aria-pressed')!=='true';b.setAttribute('aria-pressed',String(p));msg.placeholder=p?'TL;DR mode: short answers':'Message the room…';},
send(){send();},
stop(){stop();},
arch(b){arch=!arch;b.setAttribute('aria-expanded',String(arch));b.textContent=`Archived (${TH.filter(t=>t.arc&&!t.del).length}) · ${arch?'Hide':'Show'}`;rows();},
copy(){tst('Copy is off inside cards. In Deck this button changes to Copied.','info');},
allow1(b){resolve('allow1',b);},always(b){resolve('always',b);},deny(b){resolve('deny',b);},
trynow(){$('#ban-h').textContent='Reconnecting to This Mac…';setTimeout(()=>{if(off){net(true);tst('Reconnected to This Mac.','ok');}},S.rm?0:700);},
ex(b){msg.value=b.textContent.replace('e.g. ','');grow();updSend();msg.focus();},
pin(){const t=th(cur);closeAll(1);if(t){t.pin=!t.pin;rows();tst(t.pin?'Pinned.':'Unpinned.','ok');}},
retry(b){b.closest('.errbox').remove();reply([2],col(),cur);},
};

document.addEventListener('pointerdown',e=>{if(om&&!om.m.contains(e.target)&&!om.btn.contains(e.target))closeAll();},true);
root.addEventListener('click',e=>{const b=e.target.closest('button');if(!b||b.disabled)return;const g=b.closest('.seg');
if(g&&g.dataset.k){set(g.dataset.k,b.dataset.v);return;}
if(b.dataset.th){openThread(b.dataset.th);if(win.clientWidth<=640&&win.dataset.side!=='off')ACT.side($('#b-side'));return;}
if(b.dataset.f){dash=b.dataset.f;$$('.fchips button').forEach(x=>x.setAttribute('aria-pressed',String(x===b)));rows();return;}
const a=b.dataset.act;if(a&&ACT[a])ACT[a](b);});
root.addEventListener('input',e=>{const el=e.target,k=el.dataset.k;if(k)set(k,el.type==='checkbox'?el.checked:el.valueAsNumber);});
root.addEventListener('keydown',e=>{
if(om&&e.key==='Escape'){e.preventDefault();closeAll(1);return;}
if(om&&om.m.getAttribute('role')==='menu'){if(['ArrowDown','ArrowUp','Home','End'].includes(e.key)){const it=$$('[role=menuitem]:not(:disabled)',om.m),i=it.indexOf(document.activeElement);e.preventDefault();it[e.key==='Home'?0:e.key==='End'?it.length-1:(i+(e.key==='ArrowDown'?1:-1)+it.length)%it.length].focus();}else if(e.key==='Tab')closeAll();}
if(e.key==='Escape'&&run)stop();});
$('#dlg').addEventListener('keydown',e=>{if(e.key==='Escape'){e.preventDefault();e.stopPropagation();dlg(0);}else if(e.key==='Tab'){const b=$$('button',$('#dlg')),i=b.indexOf(document.activeElement);e.preventDefault();b[(i+(e.shiftKey?-1:1)+b.length)%b.length].focus();}});
msg.addEventListener('keydown',e=>{if(e.key==='Enter'&&!e.shiftKey&&!e.isComposing){e.preventDefault();send();}});
msg.addEventListener('input',()=>{grow();updSend();});
$('#pb-r').addEventListener('input',e=>{const v=e.target.valueAsNumber;if(!Number.isFinite(v)||v<0||v>5)return;BOTS[cb].r=v;$('#pb-ro').value=EFF[v];const s=$(`[data-act=bot][data-b='${cb}'] .ef`);if(s)s.textContent=EFF[v].toLowerCase()+' · asks first';});

$$('[role=tablist]').forEach(tl=>{const tabs=$$('[role=tab]',tl);tl.sel=t=>{tabs.forEach(x=>{const o=x===t;x.setAttribute('aria-selected',String(o));x.tabIndex=o?0:-1;$('#'+x.getAttribute('aria-controls')).hidden=!o;});if(t.id==='t-pv')field.paint();};
tl.addEventListener('click',e=>{const t=e.target.closest('[role=tab]');if(t)tl.sel(t);});
tl.addEventListener('keydown',e=>{const i=tabs.indexOf(document.activeElement);if(i<0)return;const k={ArrowRight:i+1,ArrowLeft:i-1,Home:0,End:tabs.length-1}[e.key];if(k===undefined)return;e.preventDefault();const t=tabs[(k+tabs.length)%tabs.length];t.focus();tl.sel(t);});
tl.sel(tabs[0]);});
if(win.clientWidth<=640){win.dataset.side='off';$('#b-side').setAttribute('aria-pressed','false');}
bots();apply();openThread('clay',1);updSend();
