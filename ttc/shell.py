import json
P = json.load(open('ttc/partials.json'))
D, Q, H = P["DIRECTORY"], P["QUICKNAV"], P["HUBS"]
NC, NCI, NR, NCO = P["n_countries"], P["n_cities"], P["n_regions"], P["n_cont"]

CSS = """
.ttc-tour-guide{--g:#1f6a3a;--ink:#14301f;--mint:#b9e5c7;--paper:#f5f7f2;--white:#ffffff;--body:#23352b;--mute:#56645a;--line:#e3e9df;
font-family:-apple-system,BlinkMacSystemFont,"Segoe UI",Roboto,"Helvetica Neue",Arial,sans-serif;
color:var(--body);background:var(--white);line-height:1.65;font-size:17px;-webkit-text-size-adjust:100%;box-sizing:border-box;
max-width:100%;overflow-x:hidden}
.ttc-tour-guide *,.ttc-tour-guide *::before,.ttc-tour-guide *::after{box-sizing:border-box}
.ttc-inner{max-width:1120px;margin:0 auto;padding:0 20px}
.ttc-tour-guide p{margin:0 0 1em;color:var(--body)}
.ttc-tour-guide a{color:var(--g);text-decoration:none;border-bottom:1px solid rgba(31,106,58,.28);overflow-wrap:anywhere}
.ttc-tour-guide a:hover,.ttc-tour-guide a:focus{color:var(--ink);border-bottom-color:var(--ink)}
.ttc-tour-guide a:focus-visible{outline:2px solid var(--g);outline-offset:3px;border-radius:2px}
.ttc-skip{position:absolute;left:-9999px;top:0;background:var(--ink);color:#fff;padding:10px 16px;z-index:99}
.ttc-skip:focus{left:8px;top:8px}
/* hero */
.ttc-hero{background:linear-gradient(165deg,#14301f 0%,#1f6a3a 100%);color:#fff;padding:64px 0 56px;position:relative}
.ttc-hero::after{content:"";position:absolute;inset:0;background:radial-gradient(circle at 88% 12%,rgba(185,229,199,.22),transparent 58%);pointer-events:none}
.ttc-eyebrow{font-size:.78rem;letter-spacing:.16em;text-transform:uppercase;color:var(--mint);font-weight:700;margin:0 0 16px}
.ttc-tour-guide .ttc-h1{font-size:clamp(1.9rem,5vw,3.1rem);line-height:1.12;margin:0 0 18px;color:#fff;font-weight:800;letter-spacing:-.02em}
.ttc-hero-lede{font-size:clamp(1rem,2.1vw,1.16rem);color:#e6f3ea;max-width:63ch;margin:0 0 28px !important}
.ttc-stats{display:flex;flex-wrap:wrap;gap:12px;list-style:none;margin:0;padding:0}
.ttc-stats li{background:rgba(255,255,255,.1);border:1px solid rgba(185,229,199,.34);border-radius:999px;padding:7px 16px;font-size:.86rem;color:#eaf6ee}
.ttc-stats b{color:#fff;font-size:1rem;margin-right:5px}
/* sections */
.ttc-sec{padding:56px 0;border-bottom:1px solid var(--line)}
.ttc-sec:last-child{border-bottom:0}
.ttc-tint{background:var(--paper)}
.ttc-h2{font-size:clamp(1.35rem,3.2vw,1.9rem);line-height:1.25;color:var(--ink);margin:0 0 8px;font-weight:800;letter-spacing:-.01em;
display:flex;flex-wrap:wrap;align-items:baseline;gap:6px 14px}
.ttc-h2-c{font-size:.8rem;font-weight:600;color:var(--mute);letter-spacing:.02em;background:var(--paper);border:1px solid var(--line);
border-radius:999px;padding:4px 12px}
.ttc-sec-note{color:var(--mute);max-width:70ch;margin:0 0 30px;font-size:.98rem}
.ttc-h3{font-size:.84rem;font-weight:800;letter-spacing:.13em;text-transform:uppercase;color:var(--g);margin:34px 0 14px;
padding-bottom:8px;border-bottom:1px solid var(--line)}
.ttc-h3:first-of-type{margin-top:6px}
/* quick nav */
.ttc-chips{display:flex;flex-wrap:wrap;gap:10px;margin:0}
.ttc-chip{display:inline-flex;align-items:center;gap:8px;background:var(--white);border:1px solid var(--line);border-radius:999px;
padding:11px 18px;font-weight:700;font-size:.94rem;color:var(--ink)!important;border-bottom:1px solid var(--line)!important;min-height:44px}
.ttc-chip:hover{background:var(--mint);border-color:var(--g)!important}
.ttc-chip-n{background:var(--paper);color:var(--mute);border-radius:999px;padding:1px 9px;font-size:.78rem;font-weight:700}
/* grid */
.ttc-grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(232px,1fr));gap:14px}
.ttc-card{background:var(--white);border:1px solid var(--line);border-radius:12px;padding:16px 16px 14px;
transition:border-color .16s ease,box-shadow .16s ease,transform .16s ease;min-width:0}
.ttc-card:hover{border-color:#c3d9c8;box-shadow:0 6px 20px rgba(20,48,31,.07);transform:translateY(-1px)}
.ttc-tint .ttc-card{background:var(--white)}
.ttc-card-h{margin:0 0 2px;font-size:1.03rem;font-weight:800;line-height:1.3;color:var(--ink)}
.ttc-card-h a{border-bottom:0!important;color:var(--ink)}
.ttc-card-h a:hover{color:var(--g)}
.ttc-meta{margin:0 0 8px!important;font-size:.76rem;color:var(--mute);letter-spacing:.03em;text-transform:uppercase;font-weight:700}
.ttc-cities{list-style:none;margin:8px 0 0;padding:9px 0 0;border-top:1px dotted var(--line);
display:flex;flex-wrap:wrap;gap:3px 12px}
.ttc-cities li{font-size:.87rem;line-height:1.9;color:var(--mute)}
.ttc-cities a{border-bottom:0!important;color:var(--mute)}
.ttc-cities a:hover{color:var(--g);text-decoration:underline;text-underline-offset:2px}
/* search */
.ttc-tools{background:var(--white);border:1px solid var(--line);border-radius:14px;padding:20px;margin:0 0 26px;
box-shadow:0 2px 12px rgba(20,48,31,.04)}
.ttc-field{display:flex;flex-wrap:wrap;gap:12px;align-items:end}
.ttc-lab{display:block;font-size:.78rem;font-weight:800;letter-spacing:.09em;text-transform:uppercase;color:var(--mute);margin-bottom:7px}
.ttc-grow{flex:1 1 260px;min-width:0}
.ttc-input,.ttc-select{width:100%;font:inherit;font-size:1rem;color:var(--ink);background:var(--paper);
border:1px solid var(--line);border-radius:9px;padding:13px 14px;min-height:48px;appearance:none;-webkit-appearance:none}
.ttc-select{background-image:linear-gradient(45deg,transparent 50%,var(--g) 50%),linear-gradient(135deg,var(--g) 50%,transparent 50%);
background-position:calc(100% - 19px) 21px,calc(100% - 13px) 21px;background-size:6px 6px,6px 6px;background-repeat:no-repeat;padding-right:38px}
.ttc-input:focus,.ttc-select:focus{outline:none;border-color:var(--g);background:var(--white);box-shadow:0 0 0 3px rgba(31,106,58,.13)}
.ttc-btn{font:inherit;font-weight:700;font-size:.95rem;cursor:pointer;border-radius:9px;border:1px solid var(--line);
background:var(--white);color:var(--ink);padding:13px 20px;min-height:48px;transition:background .15s ease,border-color .15s ease}
.ttc-btn:hover{background:var(--paper);border-color:#c3d9c8}
.ttc-btn-main{background:var(--g);border-color:var(--g);color:#fff}
.ttc-btn-main:hover{background:#185531;border-color:#185531;color:#fff}
.ttc-count{margin:16px 0 0!important;font-size:.9rem;color:var(--mute)}
.ttc-count b{color:var(--ink)}
.ttc-empty{display:none;background:var(--paper);border:1px dashed #c3d9c8;border-radius:12px;padding:26px;text-align:center;margin:0 0 26px}
.ttc-empty.on{display:block}
.ttc-empty h3{margin:0 0 8px;font-size:1.05rem;color:var(--ink);font-weight:800;letter-spacing:0;text-transform:none}
.ttc-empty p{margin:0;color:var(--mute);font-size:.94rem}
.ttc-hide{display:none!important}
.ttc-cont.ttc-collapsed>.ttc-h3,.ttc-cont.ttc-collapsed>.ttc-grid{display:none}
.ttc-tog{font:inherit;font-size:.76rem;font-weight:700;letter-spacing:.02em;cursor:pointer;background:var(--white);
border:1px solid var(--line);color:var(--mute);border-radius:999px;padding:6px 13px;min-height:34px;margin-left:auto}
.ttc-tog:hover{background:var(--paper);color:var(--ink);border-color:#c3d9c8}
.ttc-toolbar{display:flex;flex-wrap:wrap;gap:10px;justify-content:flex-end;margin:0 0 18px}
.ttc-hub-list{list-style:none;margin:0;padding:0;display:grid;grid-template-columns:repeat(auto-fill,minmax(292px,1fr));gap:14px}
.ttc-hub{background:var(--white);border:1px solid var(--line);border-left:3px solid var(--g);border-radius:0 12px 12px 0;padding:18px 20px}
.ttc-hub-t{font-weight:800;font-size:1.02rem;color:var(--ink)}
.ttc-hub a{border-bottom:0!important}
.ttc-hub-d{margin:7px 0 0!important;font-size:.9rem;color:var(--mute);line-height:1.6}
.ttc-research{display:grid;grid-template-columns:repeat(auto-fit,minmax(258px,1fr));gap:20px}
.ttc-step{background:var(--white);border:1px solid var(--line);border-radius:12px;padding:20px}
.ttc-step-n{display:inline-block;width:30px;height:30px;line-height:30px;text-align:center;border-radius:50%;
background:var(--mint);color:var(--ink);font-weight:800;font-size:.9rem;margin-bottom:11px}
.ttc-step h3{margin:0 0 7px;font-size:1rem;font-weight:800;color:var(--ink);letter-spacing:0;text-transform:none;
border:0;padding:0}
.ttc-step p{margin:0!important;font-size:.92rem;color:var(--mute);line-height:1.62}
.ttc-note-box{background:var(--ink);color:#e6f3ea;border-radius:14px;padding:30px 26px}
.ttc-note-box h2{color:#fff;margin:0 0 12px;font-size:1.28rem;font-weight:800}
.ttc-note-box p{color:#d5e8dc;margin:0 0 12px!important;font-size:.95rem}
.ttc-note-box p:last-child{margin-bottom:0!important}
.ttc-note-box a{color:var(--mint);border-bottom-color:rgba(185,229,199,.45)}
.ttc-note-box a:hover{color:#fff;border-bottom-color:#fff}
.ttc-crumbs{font-size:.8rem;color:var(--mute);margin:0 0 10px!important;letter-spacing:.02em}
.ttc-tail{font-size:.82rem;color:var(--mute);margin:0}
@media(max-width:640px){
 .ttc-tour-guide{font-size:16px}
 .ttc-hero{padding:44px 0 38px}
 .ttc-sec{padding:38px 0}
 .ttc-inner{padding:0 16px}
 .ttc-grid{grid-template-columns:1fr 1fr;gap:10px}
 .ttc-card{padding:13px 12px 11px;border-radius:10px}
 .ttc-card-h{font-size:.95rem}
 .ttc-cities li{font-size:.82rem;line-height:1.8}
 .ttc-tools{padding:16px}
 .ttc-field{gap:10px}
 .ttc-grow,.ttc-btn,.ttc-btn-main{flex:1 1 100%}
 .ttc-h2-c{font-size:.72rem}
}
@media(max-width:420px){.ttc-grid{grid-template-columns:1fr}}
@media(prefers-reduced-motion:reduce){.ttc-tour-guide *{transition:none!important;animation:none!important}}
"""

JS = """
(function(){
  "use strict";
  var root=document.querySelector('.ttc-tour-guide');
  if(!root)return;
  var q=root.querySelector('#ttc-q'), sel=root.querySelector('#ttc-sel'),
      clear=root.querySelector('#ttc-clear'), countEl=root.querySelector('#ttc-count'),
      empty=root.querySelector('#ttc-empty'), sections=root.querySelectorAll('.ttc-cont'),
      cards=root.querySelectorAll('.ttc-card');
  var total=cards.length, body=document.body;

  var regionIndex={}, contIndex={};
  function addGroup(container,label){
    if(container.querySelector('optgroup[label="'+label+'"]'))return;
    var g=document.createElement('optgroup'); g.label=label; container.appendChild(g);
  }
  // build region list from existing headings so no data is duplicated
  var regSeen={};
  for(var i=0;i<sections.length;i++){
    var sec=sections[i], cont=sec.getAttribute('data-cont');
    var hs=sec.querySelectorAll('.ttc-h3');
    for(var j=0;j<hs.length;j++){
      var t=hs[j].textContent.trim();
      var k=cont+'|'+t;
      if(regSeen[k])continue; regSeen[k]=1;
      addGroup(sel,cont.charAt(0).toUpperCase()+cont.slice(1)+' \\u2014 '+t);
      var o=document.createElement('option');
      o.value=t; o.textContent=t;
      sel.querySelector('optgroup[label="'+cont.charAt(0).toUpperCase()+cont.slice(1)+' \\u2014 '+t+'"]').appendChild(o);
    }
  }
  function reflect(n){
    if(empty){empty.className=n===0?'ttc-empty on':'ttc-empty';}
    if(countEl){
      countEl.innerHTML='Showing <b>'+n+'</b> of <b>'+total+'</b> country guides \\u00b7 <b>'+CITIES.toLocaleString(\'en-US\')+'</b> destination archives';
    }
  }
  function apply(){
    var term=(q&&q.value?q.value:'').toLowerCase().replace(/^\\s+|\\s+$/g,'');
    var region=sel&&sel.value?sel.value.toLowerCase():'';
    var shown=0;
    for(var i=0;i<cards.length;i++){
      var c=cards[i];
      var hay=(c.getAttribute('data-name')||'')+' '+(c.getAttribute('data-country')||'')+' '+
              (c.getAttribute('data-region')||'')+' '+(c.getAttribute('data-cont')||'');
      var okT=!term||hay.indexOf(term)>-1;
      var okR=!region||(c.getAttribute('data-region')||'')===region;
      if(okT&&okR){c.className=c.className.replace(/\\s*ttc-hide/g,'');shown++;}
      else if(c.className.indexOf('ttc-hide')===-1){c.className+=' ttc-hide';}
    }
    for(var s=0;s<sections.length;s++){
      var vis=sections[s].querySelectorAll('.ttc-card:not(.ttc-hide)').length;
      sections[s].className=vis? sections[s].className.replace(/\\s*ttc-hide/g,'') : sections[s].className+' ttc-hide';
      if((term||region)&&vis){setOpen(sections[s],true);}
    }
    reflect(shown);
  }
  function setOpen(sec,open){
    if(open){sec.className=sec.className.replace(/\s*ttc-collapsed/g,'');}
    else if(sec.className.indexOf('ttc-collapsed')===-1){sec.className+=' ttc-collapsed';}
    var b=sec.querySelector('.ttc-tog');
    if(b){b.textContent=open?'Collapse':'Expand';b.setAttribute('aria-expanded',open?'true':'false');}
  }
  var toggleSecs=[];
  for(var t=0;t<sections.length;t++){
    (function(sec){
      var h2=sec.querySelector('.ttc-h2'); if(!h2)return;
      var b=document.createElement('button');
      b.type='button'; b.className='ttc-tog'; b.textContent='Collapse';
      b.setAttribute('aria-expanded','true');
      b.addEventListener('click',function(){
        setOpen(sec, sec.className.indexOf('ttc-collapsed')>-1);
      });
      h2.appendChild(b); toggleSecs.push(sec);
    })(sections[t]);
  }
  if(toggleSecs.length>1){
    var bar=document.createElement('div'); bar.className='ttc-toolbar';
    var all=document.createElement('button');
    all.type='button'; all.className='ttc-btn'; all.textContent='Collapse all continents';
    var opened=true;
    all.addEventListener('click',function(){
      opened=!opened;
      for(var z=0;z<toggleSecs.length;z++){setOpen(toggleSecs[z],opened);}
      all.textContent=opened?'Collapse all continents':'Expand all continents';
    });
    bar.appendChild(all);
    var tbl=root.querySelector('#ttc-directory .ttc-inner');
    var firstSec=root.querySelector('#ttc-directory .ttc-cont');
    if(tbl&&firstSec){tbl.insertBefore(bar,firstSec);}
  }
  if(q){q.addEventListener('input',apply);q.addEventListener('keyup',apply);}
  if(sel){sel.addEventListener('change',apply);}
  if(clear){clear.addEventListener('click',function(){if(q)q.value='';if(sel)sel.value='';apply();
    if(q)q.focus();});}
  apply();
})();
"""

d = dict(P); d["CSS"]=CSS; d["JS"]=JS.replace('CITIES', '('+str(NCI)+')'); d["NCI"]=f"{NCI:,}"
open('ttc/assets.json','w').write(json.dumps(d))
print("assets ok", NC, NCI, NR, NCO)
