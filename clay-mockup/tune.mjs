const hx=h=>[1,3,5].map(i=>parseInt(h.slice(i,i+2),16));
const lin=c=>{c/=255;return c<=.04045?c/12.92:((c+.055)/1.055)**2.4};
const L=h=>{const[r,g,b]=hx(h).map(lin);return .2126*r+.7152*g+.0722*b};
const cr=(a,b)=>{const x=L(a),y=L(b);return (Math.max(x,y)+.05)/(Math.min(x,y)+.05)};
const mix=(a,b,t)=>'#'+hx(a).map((v,i)=>Math.round(v*(1-t)+hx(b)[i]*t).toString(16).padStart(2,'0')).join('');
const M={
 ember:{bg:'#262421',sb:'#1e1c1a',rs:'#302d29',sk:'#1b1917',sel:'#3a3630',ln:'#3b3732',ln2:'#544e46',tx:'#efe9e0',tx2:'#c2b9ad',tx3:'#a59c8f',hu:'#38332d',ok:'#9dc79b',wn:'#e6b562',dg:'#f0907f',g:['#ddb173','#a3c79e','#aebce0']},
 paper:{bg:'#f8f5ee',sb:'#f0ece3',rs:'#fffdf9',sk:'#f0ebe1',sel:'#e5dfd2',ln:'#e1dacd',ln2:'#c9c0b1',tx:'#29251f',tx2:'#58514a',tx3:'#6a6258',hu:'#ebe4d7',ok:'#356b3a',wn:'#865800',dg:'#ad3626',g:['#7a5615','#386235','#48588f']}};
const A={clay:{ember:['#b1552f','#fffaf5','#e8957a'],paper:['#ac502a','#fffaf5','#9a4521']},
 sage:{ember:['#a6c2a0','#14200f','#a9c6a2'],paper:['#4d6d48','#f8fbf5','#46663f']},
 slate:{ember:['#a7b6d0','#121a28','#adbdd8'],paper:['#4a5f7e','#f7f9fc','#43597a']},
 ink:{ember:['#ece5da','#25211c','#f0e9de'],paper:['#2b2723','#fbf8f2','#2b2723']}};
let bad=0;
for(const m of ['ember','paper']){const p=M[m];
 const rows=[['tx/bg',p.tx,p.bg],['tx2/bg',p.tx2,p.bg],['tx3/bg',p.tx3,p.bg],['tx3/rs',p.tx3,p.rs],['tx3/sb',p.tx3,p.sb],['tx3/sk',p.tx3,p.sk],['tx2/sb',p.tx2,p.sb],['tx2/sel',p.tx2,p.sel],['tx/sel',p.tx,p.sel],['tx/hu',p.tx,p.hu],['tx2/hu',p.tx2,p.hu],['tx/sk',p.tx,p.sk],['ok/bg',p.ok,p.bg],['wn/bg',p.wn,p.bg],['dg/bg',p.dg,p.bg],['ok/rs',p.ok,p.rs],['wn/rs',p.wn,p.rs],['dg/rs',p.dg,p.rs]];
 const soft=c=>mix(p.bg,c,.16);
 rows.push(['ok/soft',p.ok,soft(p.ok)],['wn/soft',p.wn,soft(p.wn)],['dg/soft',p.dg,soft(p.dg)]);
 p.g.forEach((g,i)=>rows.push(['g'+i+'/bg',g,p.bg],['g'+i+'/sb',g,p.sb],['g'+i+'/soft',g,mix(p.bg,g,.18)]));
 for(const[k,a]of Object.entries(A)){const[f,on,t]=a[m];rows.push([k+' on/fill',on,f],[k+' act/bg',t,p.bg],[k+' act/rs',t,p.rs],[k+' act/sb',t,p.sb],[k+' act/soft',t,mix(p.bg,f,.16)],[k+' fill/bg(3)',f,p.bg,3])}
 console.log('==',m);for(const[n,a,b,min=4.5]of rows){const r=cr(a,b);if(r<min)bad++;console.log((r<min?'FAIL ':'ok   ')+n.padEnd(16)+r.toFixed(2))}}
console.log('fails',bad);
