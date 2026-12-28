import re, sys
s=open(sys.argv[1] if len(sys.argv)>1 else 'index.html',encoding='utf-8').read()
def rep(a,b):
    # metin değiştiyse sessizce bozuk demo üretmek yerine dur
    global s
    if a not in s: sys.exit('index.html değişmiş, şu metin bulunamadı: '+a[:80])
    s=s.replace(a,b,1)
# title + search meta
rep('<title>Poz Ver</title>','<title>Poz Ver demo</title>\n<meta name="claude:search" content="Poz Ver parti oyununun tek ekranda çalışan demosu. Bir sekmede TV ekranı, diğerinde oyuncunun telefonu görünür; sahte oyuncular otomatik fotoğraf gönderip oy verir. Ekrandaki pozu, emojiyi ya da resmi taklit edip en iyisine oy verilen, Jackbox benzeri bir yılbaşı oyunu.">')
# host css: vh/vw -> px for a 1280x720 stage
a=s.index('<style>\n#host'); b=s.index('</style>',a)
blk=s[a:b]
blk=blk.replace('height:100vh;height:100dvh','height:720px')
blk=re.sub(r'(\d+(?:\.\d+)?)d?vh',lambda m:f'{float(m.group(1))*7.2:.0f}px',blk)
blk=re.sub(r'(\d+(?:\.\d+)?)vw',lambda m:f'{float(m.group(1))*12.8:.0f}px',blk)
s=s[:a]+blk+s[b:]
rep('calc((100dvh - 230px)','calc((720px - 230px)')
# show(): never hide other views
rep("const show=id=>{for(const v of document.querySelectorAll('.view'))v.classList.toggle('hide',v.id!==id)};","const show=id=>{$(id).classList.remove('hide')};")
# drop real peerjs, add fake network
fake=r'''<script>
{const NET={};
class FakeConn{constructor(peer,rid){this.peer=peer;this.remoteId=rid;this.open=false;this.h={};this.other=null}
 on(e,f){(this.h[e]=this.h[e]||[]).push(f);return this}
 emit(e,...a){(this.h[e]||[]).forEach(f=>f(...a))}
 send(d){const o=this.other;if(o&&o.open){const c=JSON.parse(JSON.stringify(d));setTimeout(()=>o.emit('data',c),40)}}
 close(){if(!this.open)return;this.open=false;this.emit('close');if(this.other)this.other.close()}}
class FakePeer{constructor(id){this.id=typeof id==='string'?id:'p'+Math.random().toString(36).slice(2);this.h={};this.open=false;this.destroyed=false;this.disconnected=false;
  setTimeout(()=>{if(NET[this.id]){this.emit('error',{type:'unavailable-id'});return}NET[this.id]=this;this.open=true;this.emit('open',this.id)},60)}
 on(e,f){(this.h[e]=this.h[e]||[]).push(f);return this}
 emit(e,...a){(this.h[e]||[]).forEach(f=>f(...a))}
 connect(rid){const c=new FakeConn(this,rid);setTimeout(()=>{const r=NET[rid];if(!r){this.emit('error',{type:'peer-unavailable'});return}
   const c2=new FakeConn(r,this.id);c.other=c2;c2.other=c;c.open=c2.open=true;r.emit('connection',c2);c2.emit('open');c.emit('open')},90);return c}
 destroy(){this.destroyed=true;delete NET[this.id]}reconnect(){}}
window.Peer=FakePeer;window.POZ_DEMO=true;}
</script>
'''
rep('<script src="https://cdn.jsdelivr.net/npm/peerjs@1.5.4/dist/peerjs.min.js"></script>\n',fake)
# demo button in camera screen
rep('<label class="filebtn">Telefonun kendi kamerasıyla çek:','<button id="pDemo" class="ghost">Örnek fotoğraf kullan (demo)</button>\n    <label class="filebtn">Ya da galeriden bir selfie seç:')
# tabs + stage markup
rep('<body>\n','''<body class="demo tv">
<style>
.dtabs{position:sticky;top:0;z-index:9;display:flex;gap:8px;padding:8px 10px;background:var(--bg);border-bottom:1px solid var(--line)}
.dtabs button{flex:1;min-height:44px;padding:8px 10px;font-size:15px;background:var(--bg2)}
.dtabs button.on{background:var(--gold);color:#24102b}
.dnote{margin:6px 12px 10px;font-size:14px;color:var(--mute)}
.dstage{overflow:hidden;margin:0 auto}
.dstage #host{width:1280px;transform-origin:0 0}
body.demo .view{min-height:0}
@media (max-height:520px){.dnote{display:none}}
body.tv #player,body.ph .dstage{display:none!important}
</style>
<div class="dtabs"><button id="tTv" class="on">TV ekranı</button><button id="tPh">Senin telefonun</button></div>
<p class="dnote" id="dNote">Demo: 14 sahte oyuncu kendi kendine fotoğraf gönderip oy veriyorlar. Önce "Senin telefonun" sekmesinden adını yazıp katıl. Telefonu yan çevirirsen TV ekranı büyür. Gerçek oyunda kamera açılır, burada açılmaz.</p>
<div class="dstage" id="dStage"></div>
''')
# startup replaced by demo glue
a=s.index("const oda=(params.get('oda')");b=s.index("if(typeof Peer==='undefined')")
glue=r'''/* ---------- DEMO ---------- */
$('dStage').appendChild($('host'));
function fit(){const st=$('dStage'),k=Math.min(innerWidth/1280,(innerHeight-st.getBoundingClientRect().top-scrollY-6)/720,1);$('host').style.transform=`scale(${k})`;st.style.width=1280*k+'px';st.style.height=720*k+'px'}
addEventListener('resize',fit);fit();
const tab=t=>{document.body.classList.toggle('tv',t==='tv');document.body.classList.toggle('ph',t==='ph');$('tTv').classList.toggle('on',t==='tv');$('tPh').classList.toggle('on',t==='ph');unlockAudio()};
$('tTv').onclick=()=>tab('tv');$('tPh').onclick=()=>tab('ph');
const YUZ=['🤨','😬','🥴','🤪','😱','🤔','🫣','🧐','😏','🥺','🤯','🤓','😎','😇','🤠','🙄','😜','🤑','🥶','😒'];
function doodle(yuz,name,alt='örnek fotoğraf'){
  const c=document.createElement('canvas');c.width=480;c.height=640;const x=c.getContext('2d');
  x.fillStyle=`hsl(${Math.floor(Math.random()*360)} 55% 50%)`;x.fillRect(0,0,480,640);
  x.textAlign='center';x.textBaseline='middle';
  const face=yuz||YUZ[Math.floor(Math.random()*YUZ.length)];
  x.font='260px "Apple Color Emoji","Segoe UI Emoji","Noto Color Emoji",sans-serif';x.fillText(face,240,290);
  x.fillStyle='#fff';x.font='bold 40px Nunito,sans-serif';x.fillText(name,240,540);
  x.font='24px Nunito,sans-serif';x.fillText(alt,240,590);
  return c.toDataURL('image/jpeg',.8);
}
$('pDemo').onclick=()=>{P.shot=doodle('',P.name);P.forceCam=true;renderPlayer()};
function bot(name){
  const p=new Peer();let done=null,voted=null;
  p.on('open',()=>{const c=p.connect(PREFIX+H.code);
    c.on('open',()=>c.send({t:'join',id:'bot-'+name,name}));
    c.on('data',d=>{if(!d||d.t!=='state')return;
      if(d.phase==='pose'&&d.prompt){const k=d.prompt.key+'|'+d.round;if(done!==k){done=k;setTimeout(()=>{if(done===k)c.send({t:'photo',img:doodle('',name)})},3000+Math.random()*8000)}}
      if(d.phase==='vote'&&!d.voted&&voted!==d.round){voted=d.round;setTimeout(()=>{const o=d.options||[];if(o.length)c.send({t:'vote',target:o[Math.floor(Math.random()*o.length)].id})},2500+Math.random()*6000)}
    })});
}
startHost().then(()=>{H.images=YUZ.slice(0,10).map((y,i)=>({id:'demo'+i,src:doodle(y,'Örnek '+(i+1),'taklit edilecek')}));renderCtl()});
const w=setInterval(()=>{if(H.peer&&H.peer.open){clearInterval(w);startPlayer(H.code);['Ayşe','Mert','Deniz','Ece','Can','Selin','Emre','Zeynep','Kaan','Elif','Onur','Derya','Barış','İpek'].forEach((n,i)=>setTimeout(()=>bot(n),600+i*150))}},100);
'''
s=s[:a]+glue+s[b:]
open(sys.argv[2] if len(sys.argv)>2 else 'demo.html','w',encoding='utf-8').write(s)
