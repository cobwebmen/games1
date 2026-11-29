# -*- coding: utf-8 -*-
"""En son new_games_*.csv dosyasından herkese açık paneli (dashboard) üretir: site/index.html
GitHub Pages bu klasörü yayınlar. Geliştirici e-postaları bu sayfaya KONMAZ."""
import csv, glob, html, json, os, re, shutil, sys
from datetime import datetime, timezone

# ============================== AYARLAR ==============================
BRAND        = "New Games"
LINKEDIN_URL = "https://www.linkedin.com/in/m-ert/"
LOGO_FILE    = "logo.png"
SITE_URL     = "https://cobwebmen.github.io/games1/"   # sayfanın yayınlandığı adres
# Panelde "Strategic publishers" bölümünde baştan görünecek geliştirici adları
# (ziyaretçiler ayrıca kendi tarayıcılarında yıldızlayabilir). Örn: ["Supercell", "Voodoo"]
STARRED_PUBLISHERS = []
# =====================================================================

csvs = sorted(glob.glob("new_games_*.csv"))
if not csvs:
    sys.exit("CSV bulunamadı, sayfa üretilmedi")
day = csvs[-1][len("new_games_"):-4]
with open(csvs[-1], encoding="utf-8-sig") as f:
    rows = list(csv.DictReader(f))
ios = sum(r["platform"] == "iOS" for r in rows)
android = len(rows) - ios
e = html.escape
now = datetime.now(timezone.utc)

os.makedirs("site", exist_ok=True)
has_logo = os.path.exists(LOGO_FILE)
if has_logo:
    shutil.copy(LOGO_FILE, os.path.join("site", "logo.png"))


def num(s):
    d = re.sub(r"\D", "", str(s or ""))
    return int(d) if d else 0


def big_icon(u):          # Apple ikonları 100px gelir, kartlar için 256px iste
    return re.sub(r"/\d+x\d+bb", "/256x256bb", u or "")


data = [{
    "t": r["title"], "d": r["developer"], "du": r["developer_url"],
    "p": r["platform"], "r": r["released"], "s": 1 if r.get("status") == "live" else 0,
    "g": r["genres"], "pr": r["price"], "n": num(r["ratings"]), "i": r["installs"],
    "u": r["store_url"], "ic": big_icon(r["icon"]),
} for r in rows]
data_js = json.dumps(data, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
star_js = json.dumps(STARRED_PUBLISHERS, ensure_ascii=False).replace("</", "<\\/")

title = f"{len(rows):,} new mobile games · {day}"
desc = f"{ios:,} iOS and {android:,} Android games released in the last few days. Updated daily."
logo = '<img class="logo" src="logo.png" alt="">' if has_logo else ""
og_img = f'<meta property="og:image" content="{e(SITE_URL)}logo.png">' if has_logo else ""
li = (f'<a class="li" href="{e(LINKEDIN_URL)}" target="_blank" rel="noopener">LinkedIn</a>'
      if LINKEDIN_URL else "")

TEMPLATE = r"""<!doctype html><html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>__TITLE__ | __BRAND__</title>
<meta name="description" content="__DESC__">
<meta property="og:type" content="website">
<meta property="og:title" content="__TITLE__">
<meta property="og:description" content="__DESC__">
<meta property="og:url" content="__SITE_URL__">
__OG_IMG__
<style>
:root{--bg:#050505;--panel:#0d100e;--panel2:#121613;--line:#1a201c;--acc:#1df08b;--txt:#eef3f0;--mut:#8a9a91;--amber:#ffb020}
*{box-sizing:border-box}
body{margin:0;background:var(--bg);color:var(--txt);font:14px/1.45 system-ui,-apple-system,"Segoe UI",Arial,sans-serif}
.wrap{max-width:1500px;margin:0 auto;padding:18px 16px 48px}
button,input,select{font:inherit;color:inherit}
button{cursor:pointer}
:focus-visible{outline:2px solid var(--acc);outline-offset:2px}
.top{display:flex;align-items:center;gap:14px;flex-wrap:wrap;justify-content:space-between}
.id{display:flex;align-items:center;gap:12px}
.logo{height:40px}
h1{font-size:22px;margin:0}
.sub{margin:2px 0 0;color:var(--mut);font-size:13px}
.chips{display:flex;gap:8px;align-items:center;flex-wrap:wrap}
.chip{border:1px solid var(--line);background:var(--panel);border-radius:999px;padding:4px 12px;font-size:12px;color:var(--mut)}
.chip i{display:inline-block;width:7px;height:7px;border-radius:50%;background:var(--acc);margin-right:6px}
.li{background:var(--acc);color:#050505;font-weight:600;font-size:13px;padding:6px 16px;border-radius:6px;text-decoration:none}
.pills{display:flex;gap:8px;flex-wrap:wrap;margin:18px 0 14px}
.pill{background:var(--panel);border:1px solid var(--line);border-radius:999px;padding:5px 14px;font-size:12px;color:var(--mut);letter-spacing:.5px;text-transform:uppercase}
.pill b{color:var(--txt);margin-left:6px;font-size:13px;font-variant-numeric:tabular-nums}
.pill:hover{border-color:var(--acc)}
.filters{display:flex;gap:10px;flex-wrap:wrap;margin-bottom:12px}
.search{flex:1;min-width:220px;max-width:420px;display:flex;align-items:center;gap:8px;background:var(--panel);border:1px solid var(--line);border-radius:9px;padding:0 12px}
.search input{flex:1;background:none;border:0;padding:10px 0;outline:0;min-width:0}
.search:focus-within{outline:2px solid var(--acc);outline-offset:1px}
select{background:var(--panel);border:1px solid var(--line);border-radius:9px;padding:10px 12px;min-width:140px}
.rows{display:flex;flex-wrap:wrap;gap:10px 28px;margin-bottom:12px}
.row{display:flex;align-items:center;gap:8px;flex-wrap:wrap}
.lbl{font-size:11px;color:var(--mut);text-transform:uppercase;letter-spacing:1px}
.seg{display:flex;gap:6px;flex-wrap:wrap}
.seg button{background:var(--panel);border:1px solid var(--line);border-radius:999px;padding:5px 12px;font-size:12px;color:var(--mut)}
.seg button em{font-style:normal;margin-left:6px;opacity:.75;font-variant-numeric:tabular-nums}
.seg button[aria-pressed=true]{border-color:var(--acc);color:var(--acc);background:#0a1a12}
.seg button:hover{border-color:var(--acc)}
.bar2{display:flex;justify-content:space-between;align-items:center;margin:14px 0}
#count{color:var(--mut)}
.view{display:flex;border:1px solid var(--line);border-radius:9px;overflow:hidden}
.view button{background:var(--panel);border:0;padding:7px 12px;color:var(--mut)}
.view button[aria-pressed=true]{background:#0a1a12;color:var(--acc)}
.strat{background:var(--panel);border:1px solid var(--line);border-radius:12px;padding:14px;margin-bottom:22px}
.sh{display:flex;justify-content:space-between;gap:10px;align-items:flex-start;flex-wrap:wrap}
.sh h2{margin:0;font-size:16px}
.sh p{margin:2px 0 12px;color:var(--mut);font-size:12px}
.only{background:none;border:1px solid var(--line);border-radius:8px;padding:5px 12px;font-size:12px;color:var(--acc)}
.only[aria-pressed=true]{background:#0a1a12;border-color:var(--acc)}
.pubs{display:flex;gap:10px;overflow-x:auto;padding-bottom:6px}
.pub{flex:0 0 190px;background:var(--panel2);border:1px solid var(--line);border-radius:10px;padding:10px;min-width:0}
.pub.on{border-color:#1df08b66}
.ph{display:flex;align-items:center;gap:8px}
.av{width:24px;height:24px;border-radius:50%;background:#1a201c;display:grid;place-items:center;font-size:12px;color:var(--acc);flex:none}
.pn{font-weight:600;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;flex:1}
.big{font-size:22px;font-weight:700;margin-top:6px;font-variant-numeric:tabular-nums}
.big small,.pub .none{font-size:12px;color:var(--mut);font-weight:400}
.pub .thumbs{display:flex;gap:4px;margin:8px 0 6px}
.pub .thumbs img{width:34px;height:34px;border-radius:8px;object-fit:cover;background:#161a17}
.pub .lnk{background:none;border:0;padding:0;color:var(--acc);font-size:12px;text-decoration:underline}
.hint{color:var(--mut);font-size:13px;border:1px dashed var(--line);border-radius:10px;padding:14px}
.day{margin-bottom:26px}
.dh{display:flex;align-items:center;gap:10px;flex-wrap:wrap;background:var(--panel);border:1px solid var(--line);border-radius:10px;padding:10px 14px;margin-bottom:12px}
.dh .ac{width:3px;height:20px;background:var(--acc);border-radius:2px}
.dh h2{margin:0;font-size:16px}
.dh .lab{font-size:11px;color:var(--mut);letter-spacing:1px;text-transform:uppercase}
.dh .dt{color:var(--mut)}
.dh .sp{flex:1}
.prog{width:90px;height:4px;background:#1a201c;border-radius:3px;overflow:hidden}
.prog i{display:block;height:100%;background:var(--acc)}
.dc{font-size:12px;color:var(--mut);font-variant-numeric:tabular-nums}
.dc.t{color:var(--txt);font-weight:700}
.grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(150px,1fr));gap:12px}
.card{background:var(--panel);border:1px solid var(--line);border-radius:12px;padding:10px;display:flex;flex-direction:column;gap:6px;min-width:0}
.card:hover{border-color:#2a352e}
.ico{display:block;aspect-ratio:1;border-radius:14px;overflow:hidden;background:#161a17}
.ico img{width:100%;height:100%;object-fit:cover;display:block}
.ttl{font-weight:600;font-size:13px;line-height:1.3;color:var(--txt);text-decoration:none;display:-webkit-box;-webkit-line-clamp:2;-webkit-box-orient:vertical;overflow:hidden;overflow-wrap:anywhere}
.ttl:hover{color:var(--acc)}
.dev{color:var(--mut);font-size:12px;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;text-decoration:none}
a.dev:hover{color:var(--acc)}
.tags{display:flex;gap:4px;flex-wrap:wrap}
.tg{font-size:10.5px;border:1px solid var(--line);border-radius:8px;padding:1px 6px;color:var(--mut);white-space:nowrap}
.tg.free{border-color:#1df08b66;color:var(--acc)}
.tg.paid,.tg.pre{border-color:#ffb02088;color:var(--amber)}
.foot{margin-top:auto;display:flex;align-items:center;justify-content:space-between;gap:6px;color:var(--mut);font-size:12px;padding-top:6px;border-top:1px solid var(--line)}
.star{background:none;border:0;color:var(--mut);font-size:17px;line-height:1;padding:3px 6px;border-radius:6px}
.star:hover{color:var(--txt)}
.star[aria-pressed=true]{color:var(--acc)}
.list{display:flex;flex-direction:column;border:1px solid var(--line);border-radius:12px;overflow:hidden}
.lr{display:grid;grid-template-columns:44px minmax(0,1fr) 80px 150px 90px 150px 40px;gap:12px;align-items:center;padding:8px 12px;background:var(--panel);border-bottom:1px solid var(--line)}
.lr:last-child{border-bottom:0}
.lr:hover{background:var(--panel2)}
.lr img{width:44px;height:44px;border-radius:10px;object-fit:cover;background:#161a17;display:block}
.lr .x{font-size:12px;color:var(--mut);white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.more{margin-top:12px;background:var(--panel);border:1px solid var(--line);border-radius:9px;padding:8px 18px;color:var(--acc)}
.more:hover{border-color:var(--acc)}
.empty{padding:40px;text-align:center;color:var(--mut);border:1px dashed var(--line);border-radius:12px}
footer{color:var(--mut);font-size:12px;margin-top:24px}
@media(max-width:760px){
 .lr{grid-template-columns:44px minmax(0,1fr) 40px}.lr .x{display:none}
 .grid{grid-template-columns:repeat(auto-fill,minmax(130px,1fr));gap:10px}
 .prog,.dc.o{display:none}
}
</style></head><body><div class="wrap">
<header class="top">
 <div class="id">__LOGO__<div><h1>New releases</h1><p class="sub">Mobile games the stores released, one panel per day (UTC).</p></div></div>
 <div class="chips"><span class="chip"><i></i>Updated __UPDATED__</span>__LI__</div>
</header>
<div class="pills" id="pills"></div>
<div class="filters">
 <label class="search"><svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true"><circle cx="11" cy="11" r="7"/><path d="m20 20-3.5-3.5"/></svg>
 <input id="q" type="search" placeholder="Search games or publishers" aria-label="Search games or publishers"></label>
 <select id="genre" aria-label="Genre"><option value="">Genre</option></select>
 <select id="sort" aria-label="Sort"><option value="pop">Most popular first</option><option value="az">A–Z</option></select>
</div>
<div class="rows" id="segs"></div>
<div class="bar2"><span id="count"></span>
 <div class="view" role="group" aria-label="View"><button id="vg" aria-pressed="true" title="Grid">Grid</button><button id="vl" aria-pressed="false" title="List">List</button></div></div>
<section class="strat" id="strat"></section>
<div id="days"></div>
<footer>Data from public App Store and Google Play listings. Dates are the release dates the stores report (UTC). Stars are saved in your browser only.</footer>
</div>
<script>
const D=__DATA__, GEN="__GEN__", STAR0=__STAR__;
const $=s=>document.querySelector(s);
const esc=s=>String(s==null?"":s).replace(/[&<>"']/g,c=>({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c]));
const fmt=n=>Number(n).toLocaleString("en-US");
let starred=[...STAR0];
try{const x=JSON.parse(localStorage.getItem("np_starred")||"[]");if(Array.isArray(x))x.forEach(n=>{if(!starred.includes(n))starred.push(n)})}catch(e){}
const saveStars=()=>{try{localStorage.setItem("np_starred",JSON.stringify(starred))}catch(e){}};
D.forEach(g=>{g.h=(g.t+" "+g.d+" "+g.g).toLowerCase();g.gs=g.g?g.g.split(", "):[];g.free=/^(free|0(\.0+)?)?$/i.test(String(g.pr).trim());});
const S={q:"",genre:"",sort:"pop",store:"all",price:"all",stage:"all",pub:"all",view:"grid",open:{}};
const SEG=[["store","Store",[["all","All stores"],["iOS","iOS"],["Android","Android"]]],
 ["price","Price",[["all","All prices"],["free","Free"],["paid","Paid"]]],
 ["stage","Stage",[["all","All stages"],["released","Released"],["pre","Pre-order"]]],
 ["pub","Publishers",[["all","All publishers"],["starred","Starred publishers"]]]];
function pass(g,s){
 if(s.store!=="all"&&g.p!==s.store)return false;
 if(s.price==="free"&&!g.free)return false;
 if(s.price==="paid"&&g.free)return false;
 if(s.stage==="released"&&!g.s)return false;
 if(s.stage==="pre"&&g.s)return false;
 if(s.pub==="starred"&&!starred.includes(g.d))return false;
 if(s.genre&&!g.gs.includes(s.genre))return false;
 if(s.q&&!g.h.includes(s.q))return false;
 return true}
const dFmt=new Intl.DateTimeFormat("en-GB",{weekday:"short",day:"numeric",month:"short",year:"numeric",timeZone:"UTC"});
const today=GEN.slice(0,10), yest=new Date(Date.parse(today)-864e5).toISOString().slice(0,10);
const sorter=()=>S.sort==="az"?(a,b)=>a.t.localeCompare(b.t):(a,b)=>b.n-a.n||a.t.localeCompare(b.t);
function tags(g){
 let h=`<span class="tg">${g.p}</span>`;
 g.gs.slice(0,2).forEach(x=>h+=`<span class="tg">${esc(x)}</span>`);
 if(!g.s)h+=`<span class="tg pre">Pre-order</span>`;
 h+=g.free?`<span class="tg free">Free</span>`:`<span class="tg paid">${esc(g.pr)}</span>`;
 return h}
const pop=g=>g.i?esc(g.i)+" installs":(g.n?fmt(g.n)+" ratings":"New");
const starBtn=g=>{const on=starred.includes(g.d);return `<button class="star" data-star="${esc(g.d)}" aria-pressed="${on}" aria-label="${on?"Unstar":"Star"} publisher ${esc(g.d)}" title="${on?"Unstar":"Star"} publisher">${on?"★":"☆"}</button>`};
const img=g=>`<img loading="lazy" alt="" src="${esc(g.ic)}" onerror="this.style.visibility='hidden'">`;
function card(g){return `<article class="card"><a class="ico" href="${esc(g.u)}" target="_blank" rel="noopener" tabindex="-1" aria-hidden="true">${img(g)}</a>
 <div><a class="ttl" href="${esc(g.u)}" target="_blank" rel="noopener">${esc(g.t)}</a><a class="dev" style="display:block" href="${esc(g.du)}" target="_blank" rel="noopener">${esc(g.d)}</a></div>
 <div class="tags">${tags(g)}</div><div class="foot"><span>${pop(g)}</span>${starBtn(g)}</div></article>`}
function lrow(g){return `<div class="lr"><a href="${esc(g.u)}" target="_blank" rel="noopener" tabindex="-1" aria-hidden="true">${img(g)}</a>
 <div style="min-width:0"><a class="ttl" style="-webkit-line-clamp:1" href="${esc(g.u)}" target="_blank" rel="noopener">${esc(g.t)}</a><a class="dev" style="display:block" href="${esc(g.du)}" target="_blank" rel="noopener">${esc(g.d)}</a></div>
 <span class="x">${g.p}</span><span class="x">${esc(g.g)}</span><span class="x">${g.free?"Free":esc(g.pr)}</span><span class="x">${pop(g)}</span>${starBtn(g)}</div>`}
function renderDays(list){
 const el=$("#days");
 if(!list.length){el.innerHTML='<div class="empty">No games match these filters.</div>';return}
 const groups={};list.forEach(g=>{const k=g.s?g.r:"up";(groups[k]=groups[k]||[]).push(g)});
 const keys=Object.keys(groups).filter(k=>k!=="up").sort().reverse();if(groups.up)keys.push("up");
 const grid=S.view==="grid",lim=grid?24:30,srt=sorter();
 el.innerHTML=keys.map(k=>{
  const arr=groups[k].sort(srt),n=arr.length,i=arr.filter(g=>g.p==="iOS").length;
  let name,lab,dt;
  if(k==="up"){name="Upcoming";lab="PRE-ORDER";dt="Release date still ahead"}
  else{name=k===today?"Today":k===yest?"Yesterday":dFmt.format(new Date(k+"T00:00:00Z")).split(",")[0];lab="RELEASED";dt=dFmt.format(new Date(k+"T00:00:00Z"))}
  const shown=S.open[k]?arr:arr.slice(0,lim),body=shown.map(grid?card:lrow).join("");
  return `<section class="day"><div class="dh"><span class="ac"></span><h2>${esc(name)}</h2><span class="lab">${lab}</span><span class="dt">${esc(dt)}</span><span class="sp"></span>
  <div class="prog" title="iOS share"><i style="width:${Math.round(i/n*100)}%"></i></div><span class="dc o">iOS ${fmt(i)}</span><span class="dc o">Android ${fmt(n-i)}</span><span class="dc t">Total ${fmt(n)}</span></div>
  <div class="${grid?"grid":"list"}">${body}</div>${n>shown.length?`<button class="more" data-more="${k}">Show all ${fmt(n)} games</button>`:""}</section>`}).join("")}
function renderStrat(list){
 const el=$("#strat"),head=`<div class="sh"><div><h2>Strategic publishers</h2><p>Your list, in its order: their new games in this view. Star a publisher (☆) to add it here.</p></div>
 <button class="only" id="only" aria-pressed="${S.pub==="starred"}">Only these</button></div>`;
 if(!starred.length){el.innerHTML=head+'<div class="hint">No starred publishers yet. Click the ☆ on any game to follow its publisher.</div>';return}
 el.innerHTML=head+'<div class="pubs">'+starred.map((name,idx)=>{
  const gs=list.filter(g=>g.d===name).sort(sorter()),n=gs.length,i=gs.filter(g=>g.p==="iOS").length;
  const latest=gs.map(g=>g.r).sort().pop();
  return `<div class="pub ${n?"on":""}"><div class="ph"><span class="av">${esc(name.charAt(0).toUpperCase())}</span><span class="pn" title="${esc(name)}">${esc(name)}</span>
  <button class="star" data-star="${esc(name)}" aria-pressed="true" aria-label="Unstar publisher ${esc(name)}">★</button></div>
  <div class="big">${n} <small>new games</small></div>
  ${n?`<div class="dc">iOS ${i} · Android ${n-i}</div><div class="thumbs">${gs.slice(0,4).map(g=>img(g)).join("")}</div><div class="dc">Latest ${esc(latest)}</div>
  <button class="lnk" data-dev="${esc(name)}">Its games →</button>`:'<div class="none">Nothing new in this view</div>'}</div>`}).join("")+"</div>"}
function renderPills(){
 const P=[["Games",{},D.length],["iOS",{store:"iOS"}],["Android",{store:"Android"}],["Free",{price:"free"}],["Paid",{price:"paid"}],["Pre-order",{stage:"pre"}]];
 $("#pills").innerHTML=P.map(([l,f,c],i)=>`<button class="pill" data-pill="${i}">${l}<b>${fmt(c!=null?c:D.filter(g=>pass(g,{store:"all",price:"all",stage:"all",pub:"all",genre:"",q:"",...f})).length)}</b></button>`).join("");
 renderPills.P=P}
function render(){
 const list=D.filter(g=>pass(g,S));
 $("#segs").innerHTML=SEG.map(([k,l,opts])=>`<div class="row"><span class="lbl">${l}</span><div class="seg">`+opts.map(([v,t])=>
  `<button data-k="${k}" data-v="${v}" aria-pressed="${S[k]===v}">${t}<em>${fmt(D.filter(g=>pass(g,{...S,[k]:v})).length)}</em></button>`).join("")+"</div></div>").join("");
 $("#count").textContent=fmt(list.length)+" games";
 $("#vg").setAttribute("aria-pressed",S.view==="grid");$("#vl").setAttribute("aria-pressed",S.view==="list");
 renderStrat(list);renderDays(list)}
(function init(){
 const gc={};D.forEach(g=>g.gs.forEach(x=>gc[x]=(gc[x]||0)+1));
 Object.entries(gc).sort((a,b)=>b[1]-a[1]).slice(0,40).forEach(([x,c])=>{const o=document.createElement("option");o.value=x;o.textContent=x+" ("+c+")";$("#genre").appendChild(o)});
 renderPills();render();
 let t;$("#q").addEventListener("input",e=>{clearTimeout(t);t=setTimeout(()=>{S.q=e.target.value.trim().toLowerCase();S.open={};render()},120)});
 $("#genre").onchange=e=>{S.genre=e.target.value;S.open={};render()};
 $("#sort").onchange=e=>{S.sort=e.target.value;render()};
 $("#vg").onclick=()=>{S.view="grid";render()};$("#vl").onclick=()=>{S.view="list";render()};
 document.addEventListener("click",e=>{
  const b=e.target.closest("button");if(!b)return;
  if(b.dataset.k){S[b.dataset.k]=b.dataset.v;S.open={};render()}
  else if(b.dataset.pill!==undefined){Object.assign(S,{store:"all",price:"all",stage:"all",pub:"all",genre:"",q:"",open:{}},renderPills.P[b.dataset.pill][1]);$("#q").value="";$("#genre").value="";render()}
  else if(b.dataset.more){S.open[b.dataset.more]=true;render()}
  else if(b.dataset.star!==undefined){const n=b.dataset.star,i=starred.indexOf(n);i<0?starred.push(n):starred.splice(i,1);saveStars();render()}
  else if(b.id==="only"){S.pub=S.pub==="starred"?"all":"starred";render()}
  else if(b.dataset.dev){$("#q").value=b.dataset.dev;S.q=b.dataset.dev.toLowerCase();S.open={};render();$("#days").scrollIntoView({behavior:"smooth"})}
 })})();
</script></body></html>"""

page = (TEMPLATE
        .replace("__TITLE__", e(title)).replace("__BRAND__", e(BRAND)).replace("__DESC__", e(desc))
        .replace("__SITE_URL__", e(SITE_URL)).replace("__OG_IMG__", og_img)
        .replace("__LOGO__", logo).replace("__LI__", li)
        .replace("__UPDATED__", e(now.strftime("%Y-%m-%d %H:%M UTC")))
        .replace("__GEN__", now.strftime("%Y-%m-%dT%H:%M:%SZ"))
        .replace("__DATA__", data_js).replace("__STAR__", star_js))

with open(os.path.join("site", "index.html"), "w", encoding="utf-8") as f:
    f.write(page)
print(f"Panel üretildi: site/index.html ({len(rows)} oyun, {day})")
