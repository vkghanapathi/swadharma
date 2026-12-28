# -*- coding: utf-8 -*-
"""Builds the Atyagnishtoma Soma Yaga pages on swadharmaservices.in (Event Manager
Protocol, VKG 2026-12-28):

  atyagnishtoma.html           /events/atyagnishtoma            hub, four tabs
  atyagnishtoma-dakshina.html  /events/atyagnishtoma/dakshina   Yaga Dakshina, to circulate
  atyagnishtoma-flyer.html     /events/atyagnishtoma/flyer      the A4 flyers
  atyagnishtoma-card.html      /events/atyagnishtoma/card       one-page WhatsApp card

Text comes from VKG's pamphlet v6 (Telugu) and the v5 addendum A.1-A.10 (English).
Seva and Dakshina ids are live Swadharma booking services (seed-yaga-sevas.ts).
Usage: python hub_build.py <swadharmaservices.in folder>
"""
import sys, html, os, re, json
from urllib.parse import quote

ROOT = sys.argv[1]
sys.path.insert(0, os.path.join(ROOT, 'tools'))
from atyagnishtoma_procedure import PROC_DAYS, RTVIK_TABLE, STOTRA_TABLE  # noqa: E402
SITE = "https://swadharmaservices.in"
HUB = f"{SITE}/events/atyagnishtoma"
PORTAL = "https://swadharma.dharmaposhanam.in"
EVENT = "atyagnishtoma-soma-yaga-2027"
DAKSHINA_ID = "782c9f91-334f-42fa-8d96-8e758a1a3c7a"
ORGANISER = ("Sanatana Guru Sampradaya Pratishthanam", "సనాతన గురు సంప్రదాయ ప్రతిష్ఠానం")
CREDIT = "Designed by VKG Foundation; Facilitated by Dharma Poshanam"
# Quick Dakshina without registering (VKG 2026-12-28): India by UPI straight to the
# Dharma Poshanam account; from abroad by Zelle, or card through the $108 Stripe
# donation link used for the Chandi Homa (VKG: "Use Chandi Homa payment Link 108$").
UPI_ID = "47403100012955@cnrb"
UPI_NAME = "Dharma Poshanam"
ZELLE = ("+12245395120", "+1 224 539 5120")
STRIPE_108 = "https://donate.stripe.com/aFa14panDcwW3wF1FP7ok08"

SEVAS = [
    ("Dīkṣaṇīyeṣṭi", "దీక్షణీయేష్టి", "6 Feb", "ఫిబ్రవరి 6", "15,000", 4, [("", "", "29203642-49a9-4c05-96c9-3c0720587039")]),
    ("Dīkṣā-vastra", "దీక్షా వస్త్రం", "6 Feb", "ఫిబ్రవరి 6", "11,000", 4, [("", "", "bb501a22-1ff6-447c-8064-12d1deddd6fd")]),
    ("Ātithyeṣṭi", "ఆతిథ్యేష్టి", "7 Feb", "ఫిబ్రవరి 7", "15,000", 4, [("", "", "d3f26929-42f7-4642-b2ab-99b28696f0c7")]),
    ("Pravargya", "ప్రవర్గ్యం", "7, 8, 9 Feb", "ఫిబ్రవరి 7, 8, 9", "15,000", 24, [("Morning", "ఉదయం", "7ce1f86c-13bb-4acf-8437-2512452d7ff5"), ("Afternoon", "సాయంత్రం", "87ca0a60-7de8-459a-83e0-d8e5f431a4ba")]),
    ("Upasad", "ఉపసత్తు", "7, 8, 9 Feb", "ఫిబ్రవరి 7, 8, 9", "10,000", 24, [("Morning", "ఉదయం", "a9f9d651-31a8-4521-bdec-a054187ea3d6"), ("Afternoon", "సాయంత్రం", "6bf459c5-86b4-46c7-8ec5-9e022fe21c31")]),
    ("Subrahmaṇyāhvāna", "సుబ్రహ్మణ్యాహ్వానం", "7 to 10 Feb", "ఫిబ్రవరి 7 నుండి 10", "5,000", 16, [("", "", "65572f90-e1ad-4f69-85b4-55183f870b50")]),
    ("Savana", "సవనం", "10 Feb", "ఫిబ్రవరి 10", "51,000", 12, [("Prātaḥ", "ప్రాతః", "4439d848-c925-4514-8208-05287107a2eb"), ("Mādhyandina", "మాధ్యందిన", "476ba232-4abd-4a13-b625-ef8f3d52ab00"), ("Tṛtīya", "తృతీయ", "20ec63ef-cbba-4d8f-8d6b-5fa9ee739f1d")]),
    ("Stotra and śastra", "స్తోత్ర శస్త్రం", "10 Feb", "ఫిబ్రవరి 10", "15,000", 48, [("", "", "79329ab7-23e1-4321-bba8-e638148a413e")]),
    ("Ṣoḍaśin stotra and śastra", "షోడశి స్తోత్ర శస్త్రం", "10 Feb", "ఫిబ్రవరి 10", "51,000", 4, [("", "", "2b1d29e8-d510-4e6f-b425-04ead05e1f31")]),
    ("Varuṇeṣṭi (Avabhṛtha)", "వరుణేష్టి (అవభృథం)", "11 Feb", "ఫిబ్రవరి 11", "15,000", 4, [("", "", "b7606f6d-59b3-4833-919c-b0461f9d693b")]),
    ("Maitrāvaruṇeṣṭi", "మైత్రావరుణేష్టి", "11 Feb", "ఫిబ్రవరి 11", "15,000", 4, [("", "", "3f814d04-c207-4e9c-b122-4cfdaeb63541")]),
]

# Deep links: /events/atyagnishtoma#seva-<slug> and #day-<date>. These are sent out
# in messages, so a slug must not change once published. Same order as SEVAS.
SEVA_SLUGS = ["dikshaniyeshti", "diksha-vastra", "atithyeshti", "pravargya", "upasad", "subrahmanyahvana",
              "savana", "stotra-shastra", "shodashi", "varuneshti", "maitravaruneshti"]
assert len(SEVA_SLUGS) == len(SEVAS) == len(set(SEVA_SLUGS))

DAYS = [
    ("6 Sat", "6 శని", "Agnyadhanam, Ritvig-varanam, Dikshaniyeshti, Diksha", "అగ్న్యాధానం, ఋత్విగ్వరణం, దీక్షణీయేష్టి, దీక్ష"),
    ("7 Sun", "7 ఆది", "Prayaniyeshti, Somakrayam, Atithyeshti, Pravargyam, Upasad", "ప్రాయణీయేష్టి, సోమక్రయం, ఆతిథ్యేష్టి, ప్రవర్గ్యం, ఉపసత్తు"),
    ("8 Mon", "8 సోమ", "Pravargyam, Upasad, building of the Mahavedi", "ప్రవర్గ్యం, ఉపసత్తు, మహావేది నిర్మాణం"),
    ("9 Tue", "9 మంగళ", "Pravargyam, Upasad, Agnipranayanam, Agnishomiyam", "ప్రవర్గ్యం, ఉపసత్తు, అగ్నిప్రణయనం, అగ్నీషోమీయం"),
    ("10 Wed · Sutya day", "10 బుధ · సుత్యా దినం", "Three Savanas, 13 Stotras, 13 Shastras; Shodashi at sunset", "మూడు సవనాలు, 13 స్తోత్రాలు, 13 శస్త్రాలు; సూర్యాస్తమయ వేళ షోడశి"),
    ("11 Thu", "11 గురు", "Avabhritha Snanam, Udayaniyeshti, conclusion of the Yaga", "అవభృథ స్నానం, ఉదయనీయేష్టి, యాగ సమాప్తి"),
]

# The Kshetram's number is off every page for now (VKG 2026-12-28).
CONTACTS = [("D Srikant", "డి. శ్రీకాంత్", "+916281415422", "+91 62814 15422"),
            ("T Rama Krishna", "టి. రామకృష్ణ", "+918125725557", "+91 81257 25557")]


def two(en, te):
    return f'<span class="en">{en}</span><span class="te">{te}</span>'


def wa(text):
    return "https://wa.me/?text=" + quote(text)


CSS = """
@font-face{font-family:"Rozha One";font-display:swap;src:url(/chandihoma-rozha-one.woff2) format("woff2")}
@font-face{font-family:"Mukta";font-weight:400;font-display:swap;src:url(/chandihoma-mukta-400.woff2) format("woff2")}
@font-face{font-family:"Mukta";font-weight:700;font-display:swap;src:url(/chandihoma-mukta-700.woff2) format("woff2")}
@font-face{font-family:"VijayaDV";font-display:swap;src:url(/vijayadv.woff2) format("woff2");unicode-range:U+0900-097F,U+1CD0-1CFF,U+A8E0-A8FF,U+E000-F8FF}
@font-face{font-family:"Anek Telugu";font-weight:100 800;font-display:swap;src:url(/anek-telugu.woff2) format("woff2");unicode-range:U+0951-0952,U+0964-0965,U+0C00-0C7F,U+200C-200D,U+25CC}
:root{--g:#1C4A37;--gold:#F2B632;--fl:#C93F17;--ink:#17271F;--line:#B9C7BF;--hi:#FCEBC0;--link:#1d5a9e;--mut:#3D5247}
*{box-sizing:border-box}
html{-webkit-text-size-adjust:100%;scroll-padding-top:80px}
body{margin:0;background:#EEF2EF;color:var(--ink);font:20px/1.55 "VijayaDV","Mukta","Anek Telugu",system-ui,sans-serif}
a{color:var(--link)}
.te{display:none} html[lang=te] .te{display:revert} html[lang=te] .en{display:none}
.btn.te,.bk.te{display:none} html[lang=te] .btn.te,html[lang=te] .bk.te{display:inline-flex}
html[lang=te] body{font-family:"VijayaDV","Anek Telugu","Mukta",system-ui,sans-serif}
.wrap{max-width:860px;margin:0 auto;background:#fff;min-height:100vh;box-shadow:0 0 0 1px var(--line)}
.narrow{max-width:560px}
.top{display:flex;justify-content:space-between;align-items:center;gap:8px;padding:10px 14px;background:var(--g)}
.top a.home{color:#fff;font-weight:700;text-decoration:none;display:inline-flex;align-items:center;min-height:56px}
.langs{display:flex;gap:8px;align-items:center}
.top a.give{display:inline-flex;align-items:center;min-height:56px;padding:0 14px;border-radius:12px;background:var(--fl);color:#fff;font-weight:700;font-size:19px;text-decoration:none;white-space:nowrap}
.lang .short{display:none}
.top a.give[aria-current=page]{background:var(--gold);color:var(--ink)}
@media (max-width:430px){.top{padding:8px 10px;gap:6px}.langs{gap:6px}.lang{min-width:0;padding:0 10px}.top a.give{padding:0 10px}.top a.home{font-size:18px}.lang .full{display:none}.lang .short{display:inline}.lang{min-width:48px}}
.lang{min-height:56px;min-width:64px;padding:0 16px;border:2px solid var(--gold);background:transparent;color:#fff;font:inherit;font-size:19px;border-radius:12px;cursor:pointer}
.lang[aria-pressed=true]{background:var(--gold);color:var(--ink)}
header.hero{background:var(--g);color:#fff;text-align:center;padding:8px 20px 28px}
.inv{color:var(--gold);font-size:19px;margin:0}
.org{margin:8px 0 0;font-size:22px;font-weight:700;color:var(--gold)}
h1{font-family:"VijayaDV","Rozha One","Anek Telugu",serif;font-weight:400;font-size:42px;line-height:1.1;margin:10px 0 6px;color:#fff}
html[lang=te] h1{font-family:"VijayaDV","Anek Telugu",serif;font-weight:700}
.tag{margin:0;font-size:20px;color:#E6EFE9}
.when{display:inline-block;background:var(--gold);color:var(--ink);font-weight:700;font-size:22px;padding:6px 16px;border-radius:10px;margin:12px 0 6px}
.at{margin:6px 0 0;font-size:20px}
.occ{margin:10px auto 0;font-size:18px;color:#E6EFE9;max-width:640px}
nav.tabs{position:sticky;top:0;z-index:5;display:grid;grid-template-columns:repeat(4,1fr);background:#fff;border-bottom:3px solid var(--g)}
nav.tabs a{display:flex;align-items:center;justify-content:center;min-height:60px;padding:4px 6px;text-align:center;font-weight:700;font-size:19px;color:var(--g);text-decoration:none;border-bottom:4px solid transparent}
nav.tabs a[aria-current=true]{background:var(--g);color:#fff;border-bottom-color:var(--gold)}
main{padding:18px 20px 8px}
.panel>h2:first-child{margin-top:6px}
.js .panel{display:none} .js .panel.on{display:block}
h2{font-size:28px;margin:22px 0 10px;color:var(--g);line-height:1.2}
h3{font-size:22px;margin:18px 0 6px;color:var(--fl)}
p{margin:8px 0}
.quote{font-family:"VijayaDV","Mukta",serif;background:var(--hi);border-left:5px solid var(--gold);padding:10px 14px;border-radius:8px;margin:10px 0}
.quote small{display:block;font-size:18px;color:var(--mut)}
.btns{display:grid;gap:12px;margin:12px 0 18px}
.btn{display:inline-flex;align-items:center;justify-content:center;min-height:60px;padding:10px 18px;border-radius:14px;text-decoration:none;font-weight:700;font-size:21px;text-align:center}
.b1{background:var(--fl);color:#fff} .b2{background:var(--g);color:#fff} .b3{background:#fff;color:var(--g);border:2px solid var(--g)} .wa{background:#1B7F4B;color:#fff}
section{border-top:1px solid var(--line);padding:14px 0}
dl{margin:0} dt{font-size:18px;color:var(--mut);margin-top:10px} dd{margin:0;font-weight:700}
ol.days{list-style:none;padding:0;margin:0} ol.days li{padding:8px 0;border-bottom:1px dashed var(--line)} ol.days b{color:var(--fl)}
ol.num{padding-left:28px} ol.num li{margin:6px 0}
ul.sevas{list-style:none;padding:0;margin:0} ul.sevas li{padding:12px 0;border-bottom:1px solid var(--line)}
.sv b{display:block;font-size:21px} .meta{display:block;font-size:18px;color:var(--mut)}
.bks{display:flex;flex-wrap:wrap;gap:8px;margin-top:8px}
.bk{display:inline-flex;align-items:center;min-height:56px;padding:0 18px;border-radius:12px;background:var(--hi);color:var(--ink);font-weight:700;text-decoration:none;border:2px solid var(--gold)}
.cp{background:#fff;border-color:var(--line);color:var(--g);font:inherit;font-weight:700;cursor:pointer} .sr{position:absolute;width:1px;height:1px;overflow:hidden;clip-path:inset(50%)}
.js li:target,.js details:target,.js #dakshina:target{outline:3px solid var(--gold);outline-offset:4px;border-radius:12px}
.note{font-size:18px;background:var(--hi);padding:10px 12px;border-radius:10px;margin:10px 0 0}
.dak{border:3px solid var(--gold);border-radius:16px;padding:16px;margin:10px 0;background:#FFFBF0}
.amt{display:grid;grid-template-columns:1fr 1fr;gap:12px;margin-top:10px}
.amt>div{background:#fff;border:2px solid var(--line);border-radius:14px;padding:12px;display:grid;gap:8px;align-content:start}
.amt strong{font-size:30px;color:var(--g)}
ul.contacts{list-style:none;padding:0;margin:6px 0} ul.contacts li{display:flex;flex-wrap:wrap;align-items:center;gap:4px 14px;border-bottom:1px solid var(--line)}
ul.contacts li span{min-width:150px} ul.contacts a{display:inline-flex;align-items:center;min-height:56px;font-weight:700;font-size:21px}
.share{border:2px solid var(--line);border-radius:14px;padding:14px;margin:12px 0}
.share h3{margin-top:0}
.share p a{overflow-wrap:anywhere;word-break:break-word}
.flyers{display:grid;grid-template-columns:1fr 1fr;gap:14px} .flyers img{width:100%;height:auto;border:1px solid var(--line);border-radius:8px}
details.day{border:2px solid var(--line);border-radius:14px;margin:12px 0;background:#fff}
details.day>summary{list-style:none;cursor:pointer;padding:12px 14px;min-height:56px}
details.day>summary::-webkit-details-marker{display:none}
details.day>summary b{display:block;color:var(--fl);font-size:21px}
details.day>summary::after{content:"＋";float:right;font-weight:700;color:var(--g)}
details.day[open]>summary::after{content:"－"}
details.day .body{padding:0 16px 12px}
details.day h4{font-size:20px;color:var(--g);margin:14px 0 4px}
ol.proc{padding-left:24px;margin:6px 0} ol.proc li{margin:8px 0}
details.sub{margin:10px 0;border-top:1px dashed var(--line)} details.sub>summary{cursor:pointer;min-height:56px;display:flex;align-items:center;font-weight:700;color:var(--link)}
.tw{overflow-x:auto;margin:10px 0} table.t{border-collapse:collapse;font-size:18px;min-width:100%} table.t th,table.t td{border:1px solid var(--line);padding:6px 8px;text-align:left;vertical-align:top} table.t th{background:var(--hi)}
footer{padding:18px 20px 28px;border-top:1px solid var(--line)}
footer .org{color:var(--g);font-size:24px;margin:0}
footer hr{border:0;border-top:2px solid var(--line);margin:14px 0}
footer .credit{font-size:18px;color:var(--mut);margin:0}
@media (max-width:640px){table.t,table.t tbody,table.t tr,table.t td{display:block} table.t thead{display:none} table.t tr{border:1px solid var(--line);border-radius:10px;margin:8px 0;padding:6px 8px} table.t td{border:0;padding:3px 0} table.t td::before{content:attr(data-label);display:block;font-size:18px;font-weight:700;color:var(--mut)} h1{font-size:36px} .amt,.flyers{grid-template-columns:1fr} nav.tabs a{font-size:18px}}
"""

LANG_JS = """
(function(){
var q=new URLSearchParams(location.search).get('lang');var s=null;try{s=localStorage.getItem('swadharma.lang')}catch(e){}
var l=q==='te'||q==='en'?q:(s||'en');
function set(x){document.documentElement.lang=x;try{localStorage.setItem('swadharma.lang',x)}catch(e){}
document.querySelectorAll('.lang').forEach(function(b){b.setAttribute('aria-pressed',b.dataset.l===x?'true':'false')})}
document.querySelectorAll('.lang').forEach(function(b){b.addEventListener('click',function(){set(b.dataset.l)})});
set(l==='te'?'te':'en');
})();
"""

TABS_JS = """
(function(){
var tabs=['invitation','attend','support','share'];document.documentElement.classList.add('js');
function show(id,scroll){if(tabs.indexOf(id)<0)id='invitation';
tabs.forEach(function(t){var p=document.getElementById(t);if(p)p.classList.toggle('on',t===id);
var a=document.querySelector('nav.tabs a[href="#'+t+'"]');if(a){if(t===id)a.setAttribute('aria-current','true');else a.removeAttribute('aria-current')}});
if(scroll){var h=document.querySelector('header.hero');var top=h?h.offsetTop+h.offsetHeight:0;if(window.scrollY>top)window.scrollTo({top:top,behavior:'instant'})}}
function fromHash(scroll){var h=location.hash.slice(1);var el=h?document.getElementById(h):null;
var panel=el?(el.classList.contains('panel')?el:el.closest('.panel')):null;show(panel?panel.id:'invitation',false);
if(el&&el.tagName==='DETAILS')el.open=true;
if(el&&!el.classList.contains('panel'))el.scrollIntoView();else if(scroll&&panel)show(panel.id,true)}
document.querySelectorAll('nav.tabs a').forEach(function(a){a.addEventListener('click',function(e){e.preventDefault();var id=a.getAttribute('href').slice(1);
history.replaceState(null,'','#'+id);show(id,true)})});
document.querySelectorAll('a[data-tab]').forEach(function(a){a.addEventListener('click',function(e){e.preventDefault();var id=a.dataset.tab;history.replaceState(null,'','#'+id);show(id,true)})});
window.addEventListener('hashchange',function(){fromHash(true)});fromHash(false);
/* The page grows when its fonts arrive: go to the linked place again, unless the reader has moved. */
var moved=false;['wheel','touchstart','keydown','pointerdown'].forEach(function(t){window.addEventListener(t,function(){moved=true},{once:true,passive:true})});
if(location.hash&&document.fonts&&document.fonts.ready)document.fonts.ready.then(function(){if(!moved)fromHash(false)});
})();
"""

LINK_JS = """
(function(){
document.querySelectorAll('button[data-link]').forEach(function(b){b.addEventListener('click',function(){
var te=document.documentElement.lang==='te';var u=b.dataset.link;if(te)u=u.replace('#','?lang=te#');
var l=b.querySelector('.lbl');if(!b.dataset.t)b.dataset.t=l.innerHTML;
function say(x){l.textContent=x;clearTimeout(b._t);b._t=setTimeout(function(){l.innerHTML=b.dataset.t},2500)}
function old(){var i=document.createElement('input');i.value=u;document.body.appendChild(i);i.select();var ok=false;try{ok=document.execCommand('copy')}catch(e){}i.remove();b.focus({preventScroll:true});say(ok?(te?'కాపీ అయింది':'Copied'):u)}
if(navigator.clipboard&&navigator.clipboard.writeText)navigator.clipboard.writeText(u).then(function(){say(te?'కాపీ అయింది':'Copied')},old);else old();
})})})();
"""


def head(title, desc, url, image=f"{SITE}/images/atyagnishtoma-card.jpg", extra=""):
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{html.escape(title)}</title>
<meta name="description" content="{html.escape(desc)}">
<link rel="canonical" href="{url}">
<meta property="og:title" content="{html.escape(title)}">
<meta property="og:description" content="{html.escape(desc)}">
<meta property="og:type" content="website">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{image}">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta name="twitter:card" content="summary_large_image">
<meta name="theme-color" content="#1C4A37">
<link rel="icon" href="https://dharmaposhanam.in/favicon.ico">
{extra}<style>{CSS}</style>
</head>
<body>
"""


def topbar(home=True, here=""):
    h = f'<a class="home" href="/events/atyagnishtoma">{two("← The Yaga", "← యాగం")}</a>' if home else '<a class="home" href="/events">' + two("← Events", "← కార్యక్రమాలు") + '</a>'
    cur = ' aria-current="page"' if here == "give" else ""
    give = f'<a class="give" href="/events/atyagnishtoma/give"{cur}>{two("Dakshina", "దక్షిణ")}</a>'
    return f'<div class="top">{h}<div class="langs">{give}<button class="lang" data-l="en" aria-pressed="true" aria-label="English"><span class="full">English</span><span class="short" aria-hidden="true">EN</span></button><button class="lang" data-l="te" aria-pressed="false" aria-label="తెలుగు"><span class="full">తెలుగు</span><span class="short" aria-hidden="true">తె</span></button></div></div>\n'


def hero(small=False):
    occ = "" if small else f'<p class="occ">{two("On the Silver Jubilee of the Kshetram and the Sri Ganapathy Sachchidananda Veda Pathashala, with the Shiva temple Pratishtha and Kumbhabhishekam", "క్షేత్రం, శ్రీ గణపతి సచ్చిదానంద వేద పాఠశాలల రజతోత్సవం, శివాలయ ప్రతిష్ఠ, కుంభాభిషేకాల సందర్భంగా")}</p>'
    return f"""<header class="hero">
<p class="inv">॥ శ్రీ గురుభ్యో నమః ॥</p>
<p class="org">{two(*ORGANISER)}</p>
<h1>{two("Atyagnishtoma Soma Yaga", "అత్యగ్నిష్టోమ సోమయాగం")}</h1>
<p class="tag">{two("Jyotishtoma, the archetype of every Soma Yaga", "జ్యోతిష్టోమం - అన్ని సోమయాగాలకు మూలరూపం")}</p>
<div class="when">{two("Saturday 6 – Thursday 11 February 2027", "2027 ఫిబ్రవరి 6 (శనివారం) – 11 (గురువారం)")}</div>
<p class="at">{two("Sripadavallabha Anagha Datta Kshetram, Pithapuram", "శ్రీపాదవల్లభ అనఘదత్త క్షేత్రం, పిఠాపురం")}</p>
{occ}
</header>
"""


def footer():
    return f"""<footer>
<p class="org">{two("Organised by " + ORGANISER[0], "నిర్వాహకులు - " + ORGANISER[1])}</p>
<hr>
<p class="credit">{CREDIT}</p>
</footer>
"""


def tail(*scripts):
    js = "".join(scripts)
    return f"<script>{js}</script>\n</body>\n</html>\n"


def presence():
    return f"""<dl>
<dt>{two("In the divine presence of", "దివ్య సన్నిధి")}</dt>
<dd>{two("His Holiness Sri Ganapathy Sachchidananda Swamiji", "పరమపూజ్య శ్రీ గణపతి సచ్చిదానంద స్వామివారు")}</dd>
<dd>{two("Pujya Sri Datta Vijayananda Teertha Swamiji", "పూజ్య శ్రీ దత్త విజయానంద తీర్థ స్వామివారు")}</dd>
<dt>{two("Yajamana", "యజమాని")}</dt>
<dd>{two("Sri Dwibhashyam Hanumat Prasanna Ghanapathi Somayaji", "శ్రీ ద్విభాష్యం హనుమత్ ప్రసన్న ఘనపాఠి సోమయాజి")}</dd>
<dt>{two("Conducted for the Kshetram by", "యాగ నిర్వహణ (క్షేత్రం తరఫున)")}</dt>
<dd>{two("Dr. Vamshi Krishna Ghanapathi, D.Litt.", "డా. వంశీకృష్ణ ఘనపాఠి, డి.లిట్.")}</dd>
<dt>{two("With the support of", "సహకారం")}</dt>
<dd>{two("Endowments Department, Government of Andhra Pradesh, and Tirumala Tirupati Devasthanams", "ఆంధ్రప్రదేశ్ ప్రభుత్వ దేవాదాయ ధర్మాదాయ శాఖ, తిరుమల తిరుపతి దేవస్థానములు")}</dd>
<dt>{two("Organised by", "నిర్వాహకులు")}</dt>
<dd>{two(*ORGANISER)}</dd>
</dl>"""


def days():
    return '<ol class="days">' + "".join(f'<li><b>{two(a, b)}</b> · {two(c, d)}</li>' for a, b, c, d in DAYS) + "</ol>"


def copy_link(anchor, name_en, name_te):
    """A button that copies the deep link; the hub's LINK_JS adds ?lang=te for a Telugu reader."""
    return (f'<button type="button" class="bk cp" data-link="{HUB}#{anchor}">'
            f'<span class="lbl">{two("Copy link", "లింక్ కాపీ చేయండి")}</span><span class="sr">{two(": " + name_en, ": " + name_te)}</span></button>')


def seva_rows(links_on=False):
    out = []
    for slug, (en, te, den, dte, price, places, books) in zip(SEVA_SLUGS, SEVAS):
        links = []
        for len_, lte, sid in books:
            lab_en = f"Book {len_}" if len_ else "Book"
            lab_te = f"{lte} బుక్ చేయండి" if lte else "బుక్ చేయండి"
            links.append(f'<a class="bk en" href="{PORTAL}/book/{sid}">{html.escape(lab_en)}</a>'
                         f'<a class="bk te" href="{PORTAL}/te/book/{sid}">{html.escape(lab_te)}</a>')
        if links_on:
            links.append(copy_link(f"seva-{slug}", en, te))
        out.append(f'<li id="seva-{slug}"><div class="sv"><b>{two(en, te)}</b><span class="meta">{two(den, dte)} · ₹{price} · {two(f"{places} places", f"{places} స్థానాలు")}</span></div>'
                   f'<div class="bks">{"".join(links)}</div></li>')
    return '<ul class="sevas">' + "\n".join(out) + "</ul>"


def sevas_block(links_on=False):
    return f"""<p>{two("Each session takes up to four sponsors; one place is one family. Sign in or sign up, choose the date, and pay securely online.", "ఒక్కో సేవలో గరిష్ఠంగా నలుగురు దాతలు పాల్గొనవచ్చు. ఒక దాత స్థానం ఒక కుటుంబానికి వర్తిస్తుంది. సైన్ ఇన్ లేదా సైన్ అప్ చేసి, తేదీ ఎంచుకుని, ఆన్‌లైన్‌లో సురక్షితంగా చెల్లించండి.")}</p>
{seva_rows(links_on)}
<p class="note">{two("To book a Seva, please have the name, gotra, nakshatra, postal address and phone number ready.", "సేవ నమోదుకు పేరు, గోత్రం, నక్షత్రం, చిరునామా, ఫోన్ నంబరు సిద్ధంగా ఉంచుకోండి.")}</p>"""


def dakshina_block():
    return f"""<div class="dak">
<h3>{two("Yaga Dakshina - one time", "యాగ దక్షిణ - ఒకేసారి")}</h3>
<p>{two("A single offering towards the whole Yaga. Two ways to offer it.", "యాగానికి ఒకేసారి సమర్పించే దక్షిణ. రెండు విధాలుగా సమర్పించవచ్చు.")}</p>
<div class="quick"><h4>{two("1. Quick, without registering", "1. నమోదు లేకుండా, త్వరగా")}</h4>
<p>{two("Name and place, then UPI in India, or Zelle or card from abroad.", "పేరు, ఊరు రాసి - భారతదేశంలో UPI, విదేశాల నుండి Zelle లేదా కార్డ్.")}</p>
<a class="btn b1" href="/events/atyagnishtoma/give">{two("Offer without registering", "నమోదు లేకుండా సమర్పించండి")}</a></div>
<h4>{two("2. With registration, for an emailed receipt", "2. నమోదుతో - ఈమెయిల్ రసీదుతో")}</h4>
<div class="amt">
<div><strong>₹10,251</strong><span>{two("In India: UPI, card or net banking", "భారతదేశంలో - UPI, కార్డ్ లేదా నెట్ బ్యాంకింగ్")}</span>
<a class="btn b1 en" href="{PORTAL}/book/{DAKSHINA_ID}">Offer ₹10,251</a><a class="btn b1 te" href="{PORTAL}/te/book/{DAKSHINA_ID}">₹10,251 సమర్పించండి</a></div>
<div><strong>$108</strong><span>{two("From abroad: card, through Stripe", "విదేశాల నుండి - కార్డ్, Stripe ద్వారా")}</span>
<a class="btn b2 en" href="{PORTAL}/book/{DAKSHINA_ID}?pay=usd">Offer $108</a><a class="btn b2 te" href="{PORTAL}/te/book/{DAKSHINA_ID}?pay=usd">$108 సమర్పించండి</a></div>
</div>
<p class="note">{two("You sign in or sign up once, so that your receipt is emailed to you and kept in your account.", "మీ రసీదు ఈమెయిల్‌లో రావడానికి, మీ ఖాతాలో భద్రంగా ఉండడానికి ఒకసారి సైన్ ఇన్ లేదా సైన్ అప్ చేయండి.")}</p>
</div>"""


def contacts():
    return '<ul class="contacts">' + "".join(f'<li><span>{two(a, b)}</span><a href="tel:{t}">{n}</a></li>' for a, b, t, n in CONTACTS) + "</ul>"


def venue():
    return f"""<p>{two("Sri Datta Nagar, Agraharam, Pithapuram 533450, Kakinada District, Andhra Pradesh", "శ్రీ దత్త నగర్, అగ్రహారం, పిఠాపురం 533450, కాకినాడ జిల్లా, ఆంధ్రప్రదేశ్")}<br>
<a href="https://www.google.com/maps/search/?api=1&amp;query=Sripadavallabha+Anagha+Datta+Kshetram+Pithapuram">{two("Find it on the map", "మ్యాప్‌లో చూడండి")}</a> · <a href="https://www.anaghadattakshetram.org">www.anaghadattakshetram.org</a></p>"""


def q(text, src):
    return f'<div class="quote">{text}<small>{src}</small></div>'


INV_EN = f"""
<p>On the occasion of the Silver Jubilee of Śrīpādavallabha Anagha Datta Kṣetram, Pīṭhāpuram, and of its Sri Ganapathy Sachchidananda Veda Pāṭhaśālā, and of the Pratiṣṭhā of the Śiva Temple and the Kumbhābhiṣekam, an Atyagniṣṭoma Soma Yāga will be performed from Saturday 6 February to Thursday 11 February 2027.</p>
<p>It is conducted for the Kṣetram by Dr. Vamshi Krishna Ghanapathi, D.Litt., a founding member of both the Kṣetram and the Pāṭhaśālā. The yajamāna is Sri Dwibhashyam Hanumat Prasanna Ghanapathi Somayaji, an alumnus of the Pāṭhaśālā. The yāga has the support of the Endowments Department, Government of Andhra Pradesh, and Tirumala Tirupati Devasthanams.</p>
<h3>The Kṣetram and its founder</h3>
<p>Śrīpādavallabha Anagha Datta Kṣetram was founded by His Holiness Sri Ganapathy Sachchidananda Swamiji of Avadhoota Datta Peetham, Mysuru. For decades Swamiji has worked to keep the Vedic tradition alive. He has set up Veda pāṭhaśālās, supported Śrauta yajñas and spread Datta worship and devotional music (Nāda) in India and abroad.</p>
<p>Pujya Sri Datta Vijayananda Teertha Swamiji, Swamiji’s successor, carries this work forward and guides the institutions of the Peetham. He completes his fiftieth year on 15 January 2027, so the yāga also falls in this year of celebration.</p>
<h3>Why it matters</h3>
<p>It is a Jyotiṣṭoma, the archetype of every Soma sacrifice, which the Veda enjoins every spring.</p>
{q("स्वर्गकामो ज्योतिष्टोमेन यजेत। … वसन्ते ज्योतिष्टोमेन यजेत। अग्निष्टोमः प्रथमयज्ञः।", "Āpastamba Śrauta Sūtra 10.2.1–3")}
{q("अग्निष्टोमोऽत्यग्निष्टोम उक्थः षोडशी वाजपेयोऽतिरात्रोऽप्तोर्याम इति संस्थाः", "Āśvalāyana Śrauta Sūtra 6.11.1 - the seven saṃsthās")}
<p>It goes beyond the Agniṣṭoma: the Ṣoḍaśin, Indra’s cup, is offered at sunset on the pressing day, making thirteen stotras and thirteen śastras in place of twelve.</p>
{q("समयाविषिते सूर्ये हिरण्येन षोडशिनः स्तोत्रमुपाकरोति", "Āpastamba Śrauta Sūtra 14.3.1")}
<p>All three Vedas are heard together: the Yajus of the Adhvaryus, the śastras of the Hotṛs and the Sāman chant of the Udgātṛs, by sixteen ṛtviks.</p>
<p>Soma sacrifices are seldom performed today. Witnessing the full rite (dīkṣā, Soma-kraya, Pravargya, the three pressings and the Avabhṛtha) is a rare opportunity.</p>
<h3>Benefits, as the texts state them</h3>
<ol class="num">
<li>Svarga and the fulfilment of desires for the yajamāna (ĀpŚS 10.2.1) and donors and participants (चत्वारस्समभागिनः).</li>
<li>Vīrya, strength and valour, through the Ṣoḍaśin (ĀpŚS 14.1.2). The Ṣoḍaśin is a stotra and a śastra (types of hymns uttered by the Pundits), followed by the graha-pracāra by the Adhvaryu (the offering of Soma rasa), after the twelve stotras (Sāmaveda) and śastras (Ṛgveda).</li>
<li>Rain and food for the land (BhG 3.14).</li>
<li>For all who attend: the Avabhṛtha bath, held to bring great merit and remove disease, with the yajamāna sprinkling the heads of all who come (YTP).</li>
</ol>
{q("षोडशिना वीर्यकामः", "Āpastamba Śrauta Sūtra 14.1.2")}
{q("अन्नाद्भवन्ति भूतानि पर्जन्यादन्नसम्भवः । यज्ञाद्भवति पर्जन्यो यज्ञः कर्मसमुद्भवः ॥", "Bhagavad Gītā 3.14")}
<h3>For the welfare of all (Loka-kalyāṇa)</h3>
<p>A Soma yāga is never for the yajamāna alone. The Gītā describes the yajña as a bond between gods and people that brings rain, food and prosperity to all (BhG 3.11, 3.14). The Veda is recited, the fires are kept and the offerings are made for the land’s rain and harvest, the health of its people, peace in society and goodwill among all beings.</p>
<h3>For supporters and sponsors</h3>
<p>Those who help a yajña with materials, food, service or funds share in its merit, as the tradition holds. Sponsors are named in the saṅkalpa and receive the yajña prasāda. They also take part in the Avabhṛtha, the closing bath held to bring merit and remove disease. Supporting the yāga also sustains the ṛtviks, the Veda students and a tradition seldom seen today.</p>
<h3>Invitation</h3>
<p><strong>Devotees and students of the Veda are invited to attend, witness the yajña and take part in the Avabhṛtha, and receive the grace of Sri Dattatreya.</strong></p>
"""

INV_TE = f"""
<p>క్షేత్రానికి, వేద పాఠశాలకు వ్యవస్థాపక సభ్యులైన డా. వంశీకృష్ణ ఘనపాఠి, డి.లిట్. క్షేత్రం తరఫున ఈ యాగాన్ని నిర్వహిస్తున్నారు. ఈ వేద పాఠశాల పూర్వ విద్యార్థి శ్రీ ద్విభాష్యం హనుమత్ ప్రసన్న ఘనపాఠి సోమయాజి గారు యజమానులుగా యాగం చేస్తున్నారు. ఆంధ్రప్రదేశ్ ప్రభుత్వ దేవాదాయ ధర్మాదాయ శాఖ, తిరుమల తిరుపతి దేవస్థానముల సహకారంతో ఈ యాగం నిర్వహించబడుతోంది.</p>
<h3>శ్రీపాదవల్లభ అనఘదత్త క్షేత్రం</h3>
<p>పిఠాపురంలోని శ్రీపాదవల్లభ అనఘదత్త క్షేత్రాన్ని మైసూరు అవధూత దత్త పీఠాధిపతులు పరమపూజ్య శ్రీ గణపతి సచ్చిదానంద స్వామివారు స్థాపించారు. దశాబ్దాలుగా స్వామివారు వేద పాఠశాలలను నెలకొల్పుతూ, శ్రౌత యజ్ఞాలకు అండగా నిలుస్తూ, దత్తోపాసనను, నాద సంగీతాన్ని దేశవిదేశాల్లో వ్యాప్తి చేస్తూ వైదిక సంప్రదాయాన్ని సజీవంగా నిలుపుతున్నారు.</p>
<p>స్వామివారి ఉత్తరాధికారులైన పూజ్య శ్రీ దత్త విజయానంద తీర్థ స్వామివారు ఈ సేవను కొనసాగిస్తూ పీఠ సంస్థలకు మార్గదర్శనం చేస్తున్నారు. 2027 జనవరి 15న వారు యాభయ్యవ సంవత్సరాన్ని పూర్తి చేసుకుంటున్నారు. ఈ వేడుకల సంవత్సరంలోనే ఈ యాగం జరగడం విశేషం.</p>
<p>శివాలయ ప్రతిష్ఠ, కుంభాభిషేకాలతో కూడిన క్షేత్రం, శ్రీ గణపతి సచ్చిదానంద వేద పాఠశాలల రజతోత్సవ సందర్భంగా ఈ యాగం జరుగుతోంది.</p>
<h3>సోమయాగం అంటే</h3>
<p>సోమలతను కొని, రాళ్ళతో దంచి రసం తీసి, ఆ రసాన్ని దేవతలకు హవిస్సుగా సమర్పించి, మిగిలినదాన్ని యజమానితో కలిసి ఋత్విక్కులు స్వీకరించే యజ్ఞమే సోమయాగం.</p>
<p>సోమలత ఇప్పుడు మన దేశంలో దొరకదు. దానికి బదులుగా పూతీకలతను తీసుకుని యాజ్ఞికులు సోమయాగాన్ని శాస్త్రోక్తంగా నిర్వహిస్తున్నారు (యజ్ఞతత్త్వప్రకాశం).</p>
<p>మూడు వేదాలూ కలిసి నడిపే యజ్ఞం ఇది. యజుర్వేదం యజ్ఞానికి శరీరాన్ని, ఋగ్వేదం శస్త్రాలను, సామవేదం స్తోత్రగానాన్ని సమకూరుస్తాయి. నాలుగు గణాలుగా పదహారు మంది ఋత్విక్కులు ఇందులో పాల్గొంటారు.</p>
<h3>జ్యోతిష్టోమం</h3>
<p>అన్ని సోమయాగాలకూ ఇది ప్రకృతి (మూలరూపం). ప్రతి వసంత ఋతువులో దీన్ని చేయాలని వేదం విధించింది.</p>
{q("स्वर्गकामो ज्योतिष्टोमेन यजेत। … वसन्ते ज्योतिष्टोमेन यजेत। अग्निष्टोमः प्रथमयज्ञः।", "ఆపస్తంబ శ్రౌతసూత్రం 10.2.1–3")}
<p>త్రివృత్, పంచదశ, సప్తదశ, ఏకవింశ అనే స్తోమాలే జ్యోతిస్సులు; అవి ఉండే సోమయాగమే జ్యోతిష్టోమం (శబరస్వామి, మీమాంసాభాష్యం 4.4.40).</p>
<p>దీనికి ఏడు సంస్థలు (రూపాలు) ఉన్నాయి.</p>
{q("अग्निष्टोमोऽत्यग्निष्टोम उक्थः षोडशी वाजपेयोऽतिरात्रोऽप्तोर्याम इति संस्थाः", "ఆశ్వలాయన శ్రౌతసూత్రం 6.11.1")}
<h3>అత్యగ్నిష్టోమ విశేషం</h3>
<p>అగ్నిష్టోమంలో పన్నెండు స్తోత్రాలు, పన్నెండు శస్త్రాలు ఉంటాయి. వాటి తర్వాత ఉక్థ్య స్తోత్రాలు చేయకుండా, ఇంద్రుడు దేవతగా గల షోడశి గ్రహం, స్తోత్రం, శస్త్రం చేస్తే అది అత్యగ్నిష్టోమం (యజ్ఞతత్త్వప్రకాశం). అందువల్ల ఇందులో పదమూడు స్తోత్రాలు, పదమూడు శస్త్రాలు.</p>
<p>సుత్యా దినాన సూర్యుడు సగం అస్తమించే వేళ బంగారంతో షోడశి స్తోత్రం ప్రారంభమవుతుంది.</p>
{q("समयाविषिते सूर्ये हिरण्येन षोडशिनः स्तोत्रमुपाकरोति", "ఆపస్తంబ శ్రౌతసూత్రం 14.3.1")}
<h3>యాగక్రమం (శాస్త్ర ప్రకారం)</h3>
<ol class="num">
<li>దీక్ష - దీక్షణీయేష్టి, యజమాని, పత్ని దీక్ష స్వీకరించడం, పయోవ్రతం.</li>
<li>ప్రాయణీయేష్టి, సోమక్రయం, సోమరాజుకు ఆతిథ్యేష్టి.</li>
<li>ప్రవర్గ్యం, ఉపసత్తులు - మూడు రోజులు, ఉదయం, సాయంత్రం; మహావేది నిర్మాణం.</li>
<li>ఉత్తరవేదికి అగ్నిప్రణయనం, అగ్నీషోమీయం, వసతీవరీ జలగ్రహణం.</li>
<li>సుత్యా దినం - ప్రాతఃసవనం, మాధ్యందినసవనం (దక్షిణాదానం), తృతీయసవనం; సూర్యాస్తమయ వేళ షోడశి.</li>
<li>అవభృథ స్నానం, ఉదయనీయేష్టి, ఉదవసానీయేష్టి.</li>
</ol>
<h3>ఫలం - ప్రయోజనాలు</h3>
<ol class="num">
<li>యజమానికి స్వర్గప్రాప్తి, కోరిన కోరికలు నెరవేరడం (ఆపస్తంబ శ్రౌతసూత్రం 10.2.1); దాతలకు, పాల్గొనేవారికి కూడా (चत्वारस्समभागिनः).</li>
<li>షోడశి వల్ల వీర్యం - బలం, పరాక్రమం. పన్నెండు స్తోత్రాలు (సామవేదం), శస్త్రాలు (ఋగ్వేదం) తర్వాత పండితులు పఠించే స్తోత్రం, శస్త్రం (మంత్రాల రకాలు), వాటి తర్వాత అధ్వర్యువు చేసే గ్రహప్రచారం (సోమరస సమర్పణ) - ఇదే షోడశి.</li>
<li>లోకానికి వర్షం, వర్షం వల్ల అన్నం.</li>
<li>దర్శనానికి వచ్చిన అందరికీ - అవభృథ స్నానం ఎంతో పుణ్యప్రదమని, వ్యాధులను పోగొడుతుందని శిష్టులు చెబుతారు. అవభృథానికి వచ్చిన అందరి తలలపై యజమాని దోసిలితో నీళ్ళు చల్లుతారు (యజ్ఞతత్త్వప్రకాశం).</li>
<li>సోమయాగాలు ఈ రోజుల్లో అరుదుగా జరుగుతున్నాయి. దీక్ష నుండి అవభృథం వరకు సంపూర్ణ యాగాన్ని దర్శించడం అపూర్వ అవకాశం.</li>
</ol>
{q("षोडशिना वीर्यकामः", "ఆపస్తంబ శ్రౌతసూత్రం 14.1.2")}
{q("अन्नाद्भवन्ति भूतानि पर्जन्यादन्नसम्भवः । यज्ञाद्भवति पर्जन्यो यज्ञः कर्मसमुद्भवः ॥", "భగవద్గీత 3.14")}
<h3>లోకకల్యాణం</h3>
<p>సోమయాగం యజమాని ఒక్కరి కోసం కాదు. యజ్ఞం దేవతలకు, మానవులకు మధ్య వారధి అని, అదే వర్షానికి, అన్నానికి, సమృద్ధికి మూలమని గీత చెబుతోంది (భగవద్గీత 3.11, 3.14).</p>
<p>దేశానికి సకాలవృష్టి, పంటలు, ప్రజలకు ఆరోగ్యం, సమాజంలో శాంతి, సర్వప్రాణుల సౌహార్దం కోసమే వేదఘోష, అగ్నిహోత్రం, ఆహుతులు.</p>
<h3>దాతలకు, సహాయకులకు</h3>
<p>ద్రవ్యం, సామగ్రి, అన్నదానం లేదా సేవ ద్వారా యజ్ఞానికి తోడ్పడేవారు దాని పుణ్యంలో భాగస్వాములవుతారని సంప్రదాయం. దాతల పేర్లు సంకల్పంలో చెప్పబడతాయి. వారికి యజ్ఞ ప్రసాదం అందుతుంది. పుణ్యప్రదమైన, వ్యాధినివారకమైన అవభృథ స్నానంలోనూ వారు పాల్గొనవచ్చు. ఈ సహాయం ఋత్విక్కులకు, వేద విద్యార్థులకు, అరుదైపోతున్న ఈ సంప్రదాయానికి కూడా అండ.</p>
<h3>ఆహ్వానం</h3>
<p><strong>భక్తులు, వేద విద్యార్థులు, ధర్మాభిమానులు అందరూ విచ్చేసి, ఈ అత్యగ్నిష్టోమ సోమయాగాన్ని దర్శించి, అవభృథ స్నానంలో పాల్గొని, శ్రీ దత్తాత్రేయుని అనుగ్రహానికి పాత్రులు కావాలని సాదర ఆహ్వానం.</strong></p>
"""

DAY_HEAD = [("Day 1 · Saturday 6 February", "ఫిబ్రవరి 6, శనివారం"), ("Day 2 · Sunday 7 February", "ఫిబ్రవరి 7, ఆదివారం"),
            ("Day 3 · Monday 8 February", "ఫిబ్రవరి 8, సోమవారం"), ("Day 4 · Tuesday 9 February", "ఫిబ్రవరి 9, మంగళవారం"),
            ("Day 5 · Wednesday 10 February · Sutya day", "ఫిబ్రవరి 10, బుధవారం - సుత్యా దినం"), ("Day 6 · Thursday 11 February", "ఫిబ్రవరి 11, గురువారం")]
# The pamphlet's own Telugu (section 5, యాగక్రమం, and 4.2), grouped by day.
DAY_TE = [
    ["దీక్ష - దీక్షణీయేష్టి, యజమాని, పత్ని దీక్ష స్వీకరించడం, పయోవ్రతం."],
    ["ప్రాయణీయేష్టి, సోమక్రయం, సోమరాజుకు ఆతిథ్యేష్టి.", "ప్రవర్గ్యం, ఉపసత్తులు - మూడు రోజులు, ఉదయం, సాయంత్రం."],
    ["ప్రవర్గ్యం, ఉపసత్తులు - ఉదయం, సాయంత్రం; మహావేది నిర్మాణం."],
    ["ప్రవర్గ్యం, ఉపసత్తులు - ఉదయం, సాయంత్రం.", "ఉత్తరవేదికి అగ్నిప్రణయనం, అగ్నీషోమీయం, వసతీవరీ జలగ్రహణం."],
    ["సుత్యా దినం - ప్రాతఃసవనం, మాధ్యందినసవనం (దక్షిణాదానం), తృతీయసవనం; సూర్యాస్తమయ వేళ షోడశి.", "సుత్యా దినాన సూర్యుడు సగం అస్తమించే వేళ బంగారంతో షోడశి స్తోత్రం ప్రారంభమవుతుంది."],
    ["అవభృథ స్నానం, ఉదయనీయేష్టి, ఉదవసానీయేష్టి."],
]


def table(rows):
    head = "".join(f"<th>{html.escape(c)}</th>" for c in rows[0])
    body = "".join("<tr>" + "".join(f'<td data-label="{html.escape(h)}">{html.escape(c)}</td>' for h, c in zip(rows[0], r)) + "</tr>" for r in rows[1:])
    return f'<div class="tw"><table class="t"><thead><tr>{head}</tr></thead><tbody>{body}</tbody></table></div>'


def proc_en(i):
    out = []
    for s in PROC_DAYS[i]["sections"]:
        if s["h"]:
            out.append(f"<h4>{html.escape(s['h'])}</h4>")
        out.append('<ol class="proc">' + "".join(f"<li>{html.escape(p['t'])}" + "".join(q(html.escape(a), html.escape(b)) for a, b in p["q"]) + "</li>" for p in s["p"]) + "</ol>")
    if i == 0:
        out.append("<h4>The sixteen ṛtviks, in four gaṇas</h4>" + table(RTVIK_TABLE))
    if i == 4:
        out.append("<h4>The twelve stotras and śastras (the Ṣoḍaśin makes the thirteenth)</h4>" + table(STOTRA_TABLE))
    return "".join(out)


def procedure():
    days = []
    for i, ((hen, hte), (a, b, c, d)) in enumerate(zip(DAY_HEAD, DAYS)):
        te_lines = "".join(f"<li>{x}</li>" for x in DAY_TE[i])
        n = a.split()[0]
        days.append(f"""<details class="day" id="day-{n}"><summary><b>{two(hen, hte)}</b>{two(c, d)}</summary><div class="body">
<div class="en">{proc_en(i)}</div>
<div class="te"><ol class="proc">{te_lines}</ol><details class="sub"><summary>విధానం వివరంగా (ఇంగ్లీష్‌లో)</summary>{proc_en(i)}</details></div>
<div class="bks">{copy_link(f"day-{n}", hen, hte)}</div>
</div></details>""")
    return f"""<section id="procedure">
<h3>{two("Day by day, with the procedure", "రోజువారీ కార్యక్రమం, యాగ విధానం")}</h3>
<p>{two("Tap a day to see the rites in their order.", "ఆ రోజు జరిగే విధులను క్రమంగా చూడడానికి రోజుపై నొక్కండి.")}</p>
{"".join(days)}
</section>"""


SIGNUP_EN = f"{PORTAL}/events/{EVENT}/signup"
SIGNUP_TE = f"{PORTAL}/te/events/{EVENT}/signup"


def share_item(title, desc, url, text_en, text_te):
    return f"""<div class="share"><h3>{title}</h3><p>{desc}</p>
<p><a href="{url}">{url.replace('https://', '')}</a></p>
<div class="bks"><a class="bk en" href="{wa(text_en + ' ' + url)}">Send on WhatsApp</a><a class="bk te" href="{wa(text_te + ' ' + url + '?lang=te')}">వాట్సాప్‌లో పంపండి</a>
<a class="bk" href="{url}">{two("Open", "తెరవండి")}</a></div></div>"""


def hub():
    j = {"@context": "https://schema.org", "@type": "Event", "name": "Atyagnishtoma Soma Yaga",
         "startDate": "2027-02-06", "endDate": "2027-02-11", "eventStatus": "https://schema.org/EventScheduled",
         "eventAttendanceMode": "https://schema.org/OfflineEventAttendanceMode",
         "location": {"@type": "Place", "name": "Sripadavallabha Anagha Datta Kshetram",
                      "address": {"@type": "PostalAddress", "streetAddress": "Sri Datta Nagar, Agraharam", "addressLocality": "Pithapuram", "postalCode": "533450", "addressRegion": "Andhra Pradesh", "addressCountry": "IN"}},
         "organizer": {"@type": "Organization", "name": ORGANISER[0]}, "image": f"{SITE}/images/atyagnishtoma-card.jpg",
         "url": HUB, "isAccessibleForFree": True}
    import json
    ld = f'<script type="application/ld+json">{json.dumps(j, ensure_ascii=False)}</script>\n'
    p = head("Atyagnishtoma Soma Yaga - Pithapuram",
             "Atyagnishtoma Soma Yaga at Sripadavallabha Anagha Datta Kshetram, Pithapuram, 6 to 11 February 2027: the invitation, how to attend, Sevas and the Yaga Dakshina, and pages to share.",
             HUB, extra=ld)
    p += '<div class="wrap">\n' + topbar(home=False) + hero()
    p += f"""<nav class="tabs" aria-label="{html.escape('Sections')}">
<a href="#invitation" aria-current="true">{two("Invitation", "ఆహ్వానం")}</a>
<a href="#attend">{two("Attend", "హాజరు")}</a>
<a href="#support">{two("Support", "సహకారం")}</a>
<a href="#share">{two("Share", "పంచుకోండి")}</a>
</nav>
<main>
<div class="panel on" id="invitation">
<h2>{two("Invitation", "ఆహ్వానం")}</h2>
<section style="border:0;padding-top:0">{presence()}</section>
<section><div class="en">{INV_EN}</div><div class="te">{INV_TE}</div></section>
{procedure()}
<div class="btns"><a class="btn b1" href="#attend" data-tab="attend">{two("Attend the Yaga", "యాగానికి హాజరవ్వండి")}</a><a class="btn b2" href="#support" data-tab="support">{two("Support the Yaga", "యాగానికి సహకరించండి")}</a></div>
</div>

<div class="panel" id="attend">
<h2>{two("Attend", "హాజరు")}</h2>
<p>{two("All are welcome. Signing up is free and takes a minute; it helps the Kshetram plan seating, parking and prasadam.", "అందరికీ స్వాగతం. నమోదు ఉచితం, ఒక్క నిమిషం పడుతుంది; కూర్చునే ఏర్పాట్లు, వాహనాల నిలుపుదల, ప్రసాదం ప్రణాళికకు ఇది క్షేత్రానికి సహాయపడుతుంది.")}</p>
<div class="btns"><a class="btn b1 en" href="{SIGNUP_EN}">Register to attend (free)</a><a class="btn b1 te" href="{SIGNUP_TE}">హాజరు నమోదు (ఉచితం)</a></div>
<ol class="num en"><li>Give your name, and an email or mobile number.</li><li>Say how many are coming, and whether by car or two-wheeler.</li><li>You receive an email with a QR code for entry, and a link to change or cancel.</li><li>Show the QR code at the entrance.</li></ol>
<ol class="num te"><li>మీ పేరు, ఈమెయిల్ లేదా మొబైల్ నంబర్ ఇవ్వండి.</li><li>ఎంత మంది వస్తున్నారో, కారులో లేదా ద్విచక్ర వాహనంలో వస్తున్నారో తెలపండి.</li><li>ప్రవేశానికి QR కోడ్‌తో ఈమెయిల్, మార్చుకోవడానికి లేదా రద్దు చేసుకోవడానికి లింక్ మీకు వస్తాయి.</li><li>ప్రవేశ ద్వారం వద్ద QR కోడ్ చూపించండి.</li></ol>
<h3>{two("Day by day", "రోజువారీ కార్యక్రమం")}</h3>
{days()}
<p class="note">{two("Sutya day, Wednesday 10 February: the Shodashi Stotra begins as the sun is half set. On Thursday 11 February, all may take part in the Avabhritha Snanam.", "సుత్యా దినం, ఫిబ్రవరి 10 (బుధవారం) - సూర్యుడు సగం అస్తమించే వేళ షోడశి స్తోత్రం ప్రారంభమవుతుంది. ఫిబ్రవరి 11 (గురువారం) అవభృథ స్నానంలో అందరూ పాల్గొనవచ్చు.")}</p>
<h3 id="venue">{two("The venue", "వేదిక")}</h3>
<p><strong>{two("Sripadavallabha Anagha Datta Kshetram", "శ్రీపాదవల్లభ అనఘదత్త క్షేత్రం")}</strong></p>
{venue()}
<h3 id="contact">{two("Contact", "సంప్రదించండి")}</h3>
{contacts()}
</div>

<div class="panel" id="support">
<h2>{two("Support", "సహకారం")}</h2>
<p>{two("Sponsors are named in the sankalpa, receive the yajna prasada and take part in the Avabhritha. Payments are received by Dharma Poshanam, through the Swadharma booking portal; a receipt is emailed.", "దాతల పేర్లు సంకల్పంలో చెప్పబడతాయి; వారికి యజ్ఞ ప్రసాదం అందుతుంది; అవభృథ స్నానంలో పాల్గొనవచ్చు. చెల్లింపులను స్వధర్మ బుకింగ్ పోర్టల్ ద్వారా ధర్మ పోషణం స్వీకరిస్తుంది; రసీదు ఈమెయిల్‌లో వస్తుంది.")}</p>
<div id="dakshina">{dakshina_block()}</div>
<h3 id="sevas">{two("Sevas", "సేవలు")}</h3>
{sevas_block(True)}
<h3>{two("Questions", "సందేహాలకు")}</h3>
{contacts()}
</div>

<div class="panel" id="share">
<h2>{two("Share", "పంచుకోండి")}</h2>
<p>{two("Pages ready to forward. Each opens in English or Telugu.", "పంపడానికి సిద్ధంగా ఉన్న పేజీలు. ప్రతి పేజీ ఇంగ్లీష్‌లో లేదా తెలుగులో తెరుచుకుంటుంది.")}</p>
{share_item(two("The card", "కార్డు"), two("One page: the Yaga at a glance, register, book a Seva.", "ఒకే పేజీ - యాగం సంక్షిప్తంగా, నమోదు, సేవ బుకింగ్."), HUB + "/card", "Atyagnishtoma Soma Yaga, Pithapuram, 6 to 11 February 2027. Register and book a Seva:", "అత్యగ్నిష్టోమ సోమయాగం, పిఠాపురం, 2027 ఫిబ్రవరి 6 నుండి 11 వరకు. నమోదు, సేవ బుకింగ్:")}
{share_item(two("Yaga Dakshina", "యాగ దక్షిణ"), two("One time: ₹10,251 in India, or $108 from abroad.", "ఒకేసారి - భారతదేశంలో ₹10,251, విదేశాల నుండి $108."), HUB + "/dakshina", "Atyagnishtoma Soma Yaga, Pithapuram, 6 to 11 February 2027. Offer the Yaga Dakshina, Rs 10,251 or $108:", "అత్యగ్నిష్టోమ సోమయాగం, పిఠాపురం. యాగ దక్షిణ ₹10,251 లేదా $108 సమర్పించండి:")}
{share_item(two("Dakshina without registering", "నమోదు లేకుండా దక్షిణ"), two("Four taps: name, place, then UPI in India or Zelle / card from abroad.", "నాలుగు స్పర్శల్లో - పేరు, ఊరు, తర్వాత భారతదేశంలో UPI, విదేశాల నుండి Zelle / కార్డ్."), HUB + "/give", "Atyagnishtoma Soma Yaga, Pithapuram, 6 to 11 February 2027. Offer the Yaga Dakshina in four taps, no registration (Rs 10,251 by UPI, or $108):", "అత్యగ్నిష్టోమ సోమయాగం, పిఠాపురం. నమోదు లేకుండా నాలుగు స్పర్శల్లో యాగ దక్షిణ (₹10,251 UPI, లేదా $108):")}
{share_item(two("The flyer", "కరపత్రం"), two("The A4 flyer in English and Telugu, to print or forward.", "ఇంగ్లీష్, తెలుగు A4 కరపత్రం - ముద్రించుకోవడానికి లేదా పంపడానికి."), HUB + "/flyer", "Atyagnishtoma Soma Yaga, Pithapuram, 6 to 11 February 2027. The flyer:", "అత్యగ్నిష్టోమ సోమయాగం, పిఠాపురం. కరపత్రం:")}
{share_item(two("This page", "ఈ పేజీ"), two("The full invitation, with all four sections.", "పూర్తి ఆహ్వానం, నాలుగు విభాగాలతో."), HUB, "Atyagnishtoma Soma Yaga, Pithapuram, 6 to 11 February 2027:", "అత్యగ్నిష్టోమ సోమయాగం, పిఠాపురం, 2027 ఫిబ్రవరి 6 నుండి 11 వరకు:")}
</div>
</main>
"""
    p += footer() + "</div>\n" + tail(LANG_JS, TABS_JS, LINK_JS)
    return p


def dakshina_page():
    url = HUB + "/dakshina"
    p = head("Yaga Dakshina: Atyagnishtoma Soma Yaga, Pithapuram - ₹10,251 or $108",
             "A one-time Dakshina for the Atyagnishtoma Soma Yaga, Pithapuram, 6 to 11 February 2027: ₹10,251 in India, or $108 from abroad.", url)
    p += '<div class="wrap narrow">\n' + topbar() + hero(small=True)
    p += f"""<main>
<h2>{two("Yaga Dakshina", "యాగ దక్షిణ")}</h2>
{dakshina_block()}
<section>
<h3>{two("For supporters and sponsors", "దాతలకు, సహాయకులకు")}</h3>
<p class="en">Those who help a yajña with materials, food, service or funds share in its merit, as the tradition holds. Sponsors are named in the saṅkalpa and receive the yajña prasāda. They also take part in the Avabhṛtha, the closing bath held to bring merit and remove disease. Supporting the yāga also sustains the ṛtviks, the Veda students and a tradition seldom seen today.</p>
<p class="te">ద్రవ్యం, సామగ్రి, అన్నదానం లేదా సేవ ద్వారా యజ్ఞానికి తోడ్పడేవారు దాని పుణ్యంలో భాగస్వాములవుతారని సంప్రదాయం. దాతల పేర్లు సంకల్పంలో చెప్పబడతాయి. వారికి యజ్ఞ ప్రసాదం అందుతుంది. పుణ్యప్రదమైన, వ్యాధినివారకమైన అవభృథ స్నానంలోనూ వారు పాల్గొనవచ్చు. ఈ సహాయం ఋత్విక్కులకు, వేద విద్యార్థులకు, అరుదైపోతున్న ఈ సంప్రదాయానికి కూడా అండ.</p>
</section>
<section>{presence()}</section>
<section>
<div class="btns">
<a class="btn wa en" href="{wa('Atyagnishtoma Soma Yaga, Pithapuram, 6 to 11 February 2027. Offer the Yaga Dakshina, Rs 10,251 or $108: ' + url)}">Share on WhatsApp</a><a class="btn wa te" href="{wa('అత్యగ్నిష్టోమ సోమయాగం, పిఠాపురం. యాగ దక్షిణ ₹10,251 లేదా $108 సమర్పించండి: ' + url + '?lang=te')}">వాట్సాప్‌లో పంపండి</a>
<a class="btn b3" href="/events/atyagnishtoma#support">{two("Sevas of the Yaga", "యాగ సేవలు")}</a>
</div>
<h3>{two("Questions", "సందేహాలకు")}</h3>
{contacts()}
</section>
</main>
"""
    p += footer() + "</div>\n" + tail(LANG_JS)
    return p


GIVE_CSS = """
.give button{font:inherit;font-size:19px;cursor:pointer}
.give label{display:block;font-weight:700;margin:16px 0 6px}
.give input{display:block;width:100%;box-sizing:border-box;min-height:56px;font:inherit;font-size:22px;padding:8px 14px;border:2px solid #9AA9A1;border-radius:12px;background:#fff;color:var(--ink)}
.give input:focus{outline:3px solid var(--gold);border-color:var(--g)}
.give .where{display:grid;grid-template-columns:1fr 1fr;gap:12px;margin-top:18px}
.give .where button{min-height:72px;font:inherit;font-size:20px;font-weight:700;border-radius:14px;border:2px solid var(--g);background:#fff;color:var(--g);cursor:pointer;padding:8px}
.give .where button small{display:block;font-weight:400;font-size:18px}
.give .where button[aria-pressed=true]{background:var(--g);color:#fff}
.give .pay{margin-top:20px;padding:18px;border-radius:14px;background:var(--hi)}
.give .pay[hidden]{display:none}
.give .big{font-size:34px;font-weight:700;margin:0 0 8px}
.give .qr{background:#fff;padding:12px;border-radius:12px;width:max-content;max-width:100%;margin:12px auto}
.give .qr svg{display:block;width:240px;height:240px}
.give .line{display:flex;flex-wrap:wrap;gap:10px;align-items:center;margin:10px 0}
.give .line code{font-family:inherit;font-size:20px;background:#fff;padding:6px 10px;border-radius:8px;overflow-wrap:anywhere}
.give .err{color:#9B1C1C;font-weight:700;margin-top:12px}
.give .or{margin:18px 0 6px;font-weight:700}
"""

GIVE_JS = """
(function(){
var UPI=%(upi)s, PN=%(pn)s, ZELLE=%(zelle)s;
var nm=document.getElementById('nm'), pl=document.getElementById('pl'), err=document.getElementById('err');
var te=function(){return document.documentElement.lang==='te'};
function note(){return ('Yaga Dakshina - '+nm.value.trim()+', '+pl.value.trim()).slice(0,70)}
function ok(){
  if(nm.value.trim().length<2||pl.value.trim().length<2){
    err.textContent=te()?'దయచేసి మీ పేరు, ఊరు రాయండి.':'Please write your name and place.';
    (nm.value.trim().length<2?nm:pl).focus();return false}
  err.textContent='';return true}
function show(where){
  if(!ok())return;
  document.querySelectorAll('.where button').forEach(function(b){b.setAttribute('aria-pressed',String(b.dataset.w===where))});
  var india=document.getElementById('india'), abroad=document.getElementById('abroad');
  india.hidden=where!=='in'; abroad.hidden=where!=='out';
  if(where==='in'){
    var uri='upi://pay?pa='+UPI+'&pn='+encodeURIComponent(PN)+'&am=10251&cu=INR&tn='+encodeURIComponent(note());
    document.getElementById('upi').href=uri;
    try{var q=qrcode(0,'M');q.addData(uri);q.make();document.getElementById('qr').innerHTML=q.createSvgTag({cellSize:4,margin:2,scalable:true,alt:'UPI QR'})}catch(e){}
  }
  document.querySelectorAll('.memo').forEach(function(m){m.textContent=note()});
  var box=where==='in'?india:abroad; box.scrollIntoView({behavior:'smooth',block:'start'});
  var first=box.querySelector('a.btn,button'); if(first)first.focus({preventScroll:true});
}
document.querySelectorAll('.where button').forEach(function(b){b.addEventListener('click',function(){show(b.dataset.w)})});
function copy(text,btn){
  var done=function(){var o=btn.textContent;btn.textContent=te()?'కాపీ అయింది':'Copied';setTimeout(function(){btn.textContent=o},2000)};
  if(navigator.clipboard){navigator.clipboard.writeText(text).then(done,function(){prompt('',text)})}else{prompt('',text)}}
document.querySelectorAll('[data-copy]').forEach(function(b){b.addEventListener('click',function(){
  var k=b.dataset.copy; copy(k==='upi'?UPI:k==='zelle'?ZELLE:note(),b)})});
})();
"""


def give_page():
    url = HUB + "/give"
    js = GIVE_JS % {"upi": json.dumps(UPI_ID), "pn": json.dumps(UPI_NAME), "zelle": json.dumps(ZELLE[0])}
    p = head("Yaga Dakshina without registering: Atyagnishtoma Soma Yaga, Pithapuram",
             "Offer the Yaga Dakshina in four taps, without registering: ₹10,251 by UPI in India, or $108 by Zelle or card from abroad.",
             url, extra=f'<style>{GIVE_CSS}</style>\n<script src="/qrcode.js" defer></script>\n')
    p += '<div class="wrap narrow">\n' + topbar(here="give") + hero(small=True)
    p += f"""<main class="give">
<h2>{two("Yaga Dakshina", "యాగ దక్షిణ")}</h2>
<p>{two("No registration. Write your name and place, choose India or abroad, and pay.", "నమోదు అవసరం లేదు. మీ పేరు, ఊరు రాసి, భారతదేశం లేదా విదేశం ఎంచుకుని, చెల్లించండి.")}</p>
<label for="nm">{two("Your name", "మీ పేరు")}</label>
<input id="nm" autocomplete="name" maxlength="40" required>
<label for="pl">{two("Your place (town or city)", "మీ ఊరు")}</label>
<input id="pl" autocomplete="address-level2" maxlength="30" required>
<div class="where" role="group" aria-label="{html.escape('Where are you paying from?')}">
<button type="button" data-w="in" aria-pressed="false">{two("In India", "భారతదేశంలో")}<small>₹10,251 · UPI</small></button>
<button type="button" data-w="out" aria-pressed="false">{two("Outside India", "విదేశాల నుండి")}<small>$108 · Zelle / {two("card", "కార్డ్")}</small></button>
</div>
<p class="err" id="err" role="alert"></p>

<section class="pay" id="india" hidden aria-label="{html.escape('Pay in India')}">
<p class="big">₹10,251</p>
<a class="btn b1" id="upi" href="#">{two("Pay by UPI (GPay, PhonePe, Paytm, BHIM)", "UPI ద్వారా చెల్లించండి (GPay, PhonePe, Paytm, BHIM)")}</a>
<p class="note">{two("On a phone this opens your UPI app with the amount and your name already filled in. On a computer, scan the code with your phone.", "ఫోన్‌లో మీ UPI యాప్ మొత్తం, మీ పేరుతో సహా తెరుచుకుంటుంది. కంప్యూటర్‌లో అయితే ఈ కోడ్‌ను ఫోన్‌తో స్కాన్ చేయండి.")}</p>
<div class="qr" id="qr" aria-label="UPI QR"></div>
<div class="line"><span>{two("UPI ID", "UPI ID")}</span><code>{UPI_ID}</code><button class="bk" type="button" data-copy="upi">{two("Copy", "కాపీ")}</button></div>
<div class="line"><span>{two("Note", "వివరణ")}</span><code class="memo"></code></div>
<p class="note">{two("Received by Dharma Poshanam.", "ధర్మ పోషణం స్వీకరిస్తుంది.")}</p>
</section>

<section class="pay" id="abroad" hidden aria-label="{html.escape('Pay from abroad')}">
<p class="big">$108</p>
<h3>{two("Zelle, from the USA", "Zelle (అమెరికా నుండి)")}</h3>
<div class="line"><code>{ZELLE[1]}</code><button class="bk" type="button" data-copy="zelle">{two("Copy Zelle number", "Zelle నంబరు కాపీ")}</button></div>
<div class="line"><span>{two("Write in the memo", "మెమోలో రాయండి")}</span><code class="memo"></code><button class="bk" type="button" data-copy="memo">{two("Copy", "కాపీ")}</button></div>
<p class="or">{two("Or by card, on Stripe's secure page", "లేదా కార్డ్‌తో, Stripe సురక్షిత పేజీలో")}</p>
<a class="btn b2" href="{STRIPE_108}">{two("Pay $108 by card", "$108 కార్డ్‌తో చెల్లించండి")}</a>
<p class="note">{two("Received by Dharma Poshanam.", "ధర్మ పోషణం స్వీకరిస్తుంది.")}</p>
</section>

<section>
<p class="note">{two("For an emailed receipt kept in your account, use the registered route instead:", "ఈమెయిల్ రసీదు, ఖాతాలో భద్రపరచడం కావాలంటే నమోదుతో చెల్లించండి -")} <a href="/events/atyagnishtoma/dakshina">{two("Yaga Dakshina with registration", "నమోదుతో యాగ దక్షిణ")}</a></p>
<h3>{two("Questions", "సందేహాలకు")}</h3>
{contacts()}
</section>
</main>
"""
    p += footer() + "</div>\n" + tail(LANG_JS, js)
    return p


def flyer_page():
    url = HUB + "/flyer"
    p = head("Flyer: Atyagnishtoma Soma Yaga, Pithapuram, 6 to 11 February 2027",
             "The A4 flyer of the Atyagnishtoma Soma Yaga in English and Telugu, to print or forward.", url,
             image=f"{SITE}/images/atyagnishtoma-card.jpg")
    p += '<div class="wrap">\n' + topbar() + hero(small=True)

    def one(l, name_en, name_te):
        return f"""<div><img src="/images/atyagnishtoma-flyer-{l}.jpg" width="1588" height="2246" alt="{name_en}" loading="lazy">
<div class="bks"><a class="bk" href="/flyers/Atyagnishtoma-flyer-{l}.pdf" download>{two("PDF to print (A4)", "ముద్రణకు PDF (A4)")}</a>
<a class="bk" href="/images/atyagnishtoma-flyer-{l}.jpg" download>{two("Picture for WhatsApp", "వాట్సాప్‌కు చిత్రం")}</a></div>
<p class="meta">{two(name_en, name_te)}</p></div>"""
    p += f"""<main>
<h2>{two("The flyer", "కరపత్రం")}</h2>
<p>{two("Print the PDF on A4, or forward the picture.", "PDF‌ను A4 పై ముద్రించండి, లేదా చిత్రాన్ని పంపండి.")}</p>
<div class="flyers">{one("te", "Telugu flyer", "తెలుగు కరపత్రం")}{one("en", "English flyer", "ఇంగ్లీష్ కరపత్రం")}</div>
<div class="btns" style="margin-top:20px">
<a class="btn wa en" href="{wa('Atyagnishtoma Soma Yaga, Pithapuram, 6 to 11 February 2027. The flyer: ' + url)}">Share on WhatsApp</a><a class="btn wa te" href="{wa('అత్యగ్నిష్టోమ సోమయాగం, పిఠాపురం. కరపత్రం: ' + url + '?lang=te')}">వాట్సాప్‌లో పంపండి</a>
<a class="btn b3" href="/events/atyagnishtoma">{two("The full invitation", "పూర్తి ఆహ్వానం")}</a>
</div>
</main>
"""
    p += footer() + "</div>\n" + tail(LANG_JS)
    return p


def card_page():
    url = HUB + "/card"
    p = head("Atyagnishtoma Soma Yaga, Pithapuram: 6 to 11 February 2027",
             "Pithapuram, 6 to 11 February 2027. Register to attend (free) and book a Seva.", url)
    p += '<div class="wrap narrow">\n' + topbar() + hero()
    p += f"""<main>
<div class="btns">
<a class="btn b1 en" href="{SIGNUP_EN}">Register to attend (free)</a><a class="btn b1 te" href="{SIGNUP_TE}">హాజరు నమోదు (ఉచితం)</a>
<a class="btn b2" href="#sevas">{two("Book a Seva", "సేవ బుక్ చేయండి")}</a>
<a class="btn b2" href="/events/atyagnishtoma/dakshina">{two("Yaga Dakshina: ₹10,251 / $108", "యాగ దక్షిణ - ₹10,251 / $108")}</a>
<a class="btn wa en" href="{wa('Atyagnishtoma Soma Yaga, Pithapuram, 6 to 11 February 2027. Register and book a Seva: ' + url)}">Share on WhatsApp</a><a class="btn wa te" href="{wa('అత్యగ్నిష్టోమ సోమయాగం, పిఠాపురం, 2027 ఫిబ్రవరి 6 నుండి 11 వరకు. నమోదు, సేవ బుకింగ్: ' + url + '?lang=te')}">వాట్సాప్‌లో పంపండి</a>
<a class="btn b3" href="/events/atyagnishtoma">{two("Full details of the Yaga", "యాగ పూర్తి వివరాలు")}</a>
</div>
<section>{presence()}</section>
<section><h2>{two("Day by day", "రోజువారీ కార్యక్రమం")}</h2>{days()}</section>
<section id="sevas"><h2>{two("Sevas", "సేవలు")}</h2>{sevas_block()}</section>
<section id="flyer"><h2>{two("The flyer", "కరపత్రం")}</h2>
<div class="bks">
<a class="bk" href="/flyers/Atyagnishtoma-flyer-en.pdf" download>{two("English PDF (A4)", "ఇంగ్లీష్ PDF (A4)")}</a>
<a class="bk" href="/flyers/Atyagnishtoma-flyer-te.pdf" download>{two("Telugu PDF (A4)", "తెలుగు PDF (A4)")}</a>
<a class="bk" href="/events/atyagnishtoma/flyer">{two("See the flyer", "కరపత్రం చూడండి")}</a>
</div></section>
<section>
<p><strong>{two("All are welcome. Witness the Yaga, take part in the Avabhritha Snanam, and receive the grace of Sri Dattatreya.", "అందరూ విచ్చేసి యాగాన్ని దర్శించి, అవభృథ స్నానంలో పాల్గొని, శ్రీ దత్తాత్రేయుని అనుగ్రహానికి పాత్రులు కండి.")}</strong></p>
{venue()}
{contacts()}
</section>
</main>
"""
    p += footer() + "</div>\n" + tail(LANG_JS)
    return p


for name, fn in [("atyagnishtoma.html", hub), ("atyagnishtoma-dakshina.html", dakshina_page),
                 ("atyagnishtoma-flyer.html", flyer_page), ("atyagnishtoma-card.html", card_page),
                 ("atyagnishtoma-give.html", give_page)]:
    out = fn()
    with open(os.path.join(ROOT, name), "w", encoding="utf-8", newline="\n") as f:
        f.write(out)
    print("wrote", name, len(out))
