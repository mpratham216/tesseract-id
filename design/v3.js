/* Tesseract ID v3 shell: header, navigation, theme, motion, evidence dock. Load it first in <body>. */
(function(){var r=document.documentElement,page=location.pathname.split('/').pop(),$=function(i){return document.getElementById(i)},narrow=matchMedia('(max-width:720px)');
function save(x,y){try{localStorage.setItem(x,y)}catch(e){}}
function load(k){var p=new URLSearchParams(location.search).get(k);try{return p||localStorage.getItem(k)}catch(e){return p}}
/* before the first paint */
function restore(){var t=load('theme'),n=load('nav');
if(t!=='light'&&t!=='dark')t=matchMedia('(prefers-color-scheme: dark)').matches?'dark':'light';r.dataset.theme=t;
if(n!=='collapsed'&&n!=='expanded')n=matchMedia('(max-width:1180px)').matches?'collapsed':'expanded';r.dataset.nav=n;
r.toggleAttribute('data-still',load('motion')==='off')}
restore();
var GROUPS=[['All changes',['overview-v3.html','Overview','<path d="M3 3v14h14M7 14v-4M11 14V6M15 14V9"/>'],['change-list-v3.html','Changes','<path d="M3 5h2M8 5h9M3 10h2M8 10h9M3 15h2M8 15h9"/>']],
['CHG-2041',['verdict-fail-v3.html','FAIL verdict','<path d="M6 1h8l5 5v8l-5 5H6l-5-5V6z"/><path d="M7 7l6 6M13 7l-6 6"/>'],['impact-graph-v3.html','Impact graph','<circle cx="4.5" cy="10" r="2.5"/><circle cx="15" cy="4.5" r="2.5"/><circle cx="15" cy="15.5" r="2.5"/><path d="M7 9l5.5-3M7 11l5.5 3"/>']],
['CHG-2040',['verdict-risk-v3.html','RISK verdict','<path d="M10 1.5L19 18H1z"/><path d="M10 7v5M10 14v2"/>']],
['CHG-2039',['verdict-pass-v3.html','PASS verdict','<circle cx="10" cy="10" r="8.5"/><path d="M5.5 10.5l3 3 6-7"/>']]];
var nav=GROUPS.map(function(g){return '<h2><span>'+g[0]+'</span></h2><ul aria-label="'+g[0]+'">'+g.slice(1).map(function(i){return '<li><a href="'+i[0]+'"'+(i[0]===page?' aria-current="page"':'')+'><svg viewBox="0 0 20 20" aria-hidden="true">'+i[2]+'</svg><span class="t">'+i[1]+'</span></a></li>'}).join('')+'</ul>'}).join('');
document.currentScript.insertAdjacentHTML('afterend','<a class="skip" href="#main">Skip to content</a><a class="skip" id="tonav" href="#nav">Skip to navigation</a><header class="bar"><span class="brand" role="img" aria-label="Tesseract ID"><svg class="mk mv in small" viewBox="0 0 14 14" width="24" height="24" aria-hidden="true"><path class="k s" d="M0 0H14V14H0Z"/><path class="ln jn s" transform="translate(5.592 2.648) scale(0.64)" d="M3.09 1.71L-10.3 -5.7"/><path class="ln jn s" transform="translate(11.352 2.648) scale(0.64)" d="M-1.71 1.71L5.7 -5.7"/><path class="ln jn s" transform="translate(5.592 8.408) scale(0.64)" d="M3.09 -3.09L-10.3 10.3"/><path class="ln jn s" transform="translate(11.352 8.408) scale(0.64)" d="M-1.71 -3.09L5.7 10.3"/><path class="w W" transform="translate(8.472,5.528) scale(3.52)" d="M-1 -1H1V1H-1Z"/><path class="k C" transform="translate(8.472,5.528) scale(2.52)" d="M-1 -1H1V1H-1Z"/><path class="ln jn i A" transform="scale(0)" d="M0 0L-10.3 -5.7"/><path class="ln jn i B" transform="scale(0)" d="M0 0L5.7 -5.7"/><path class="ln jn i E" transform="scale(0)" d="M0 0L-10.3 10.3"/><path class="ln jn i G" transform="scale(0)" d="M0 0L5.7 10.3"/><path class="w i X" transform="scale(0)" d="M-1 -1H1V1H-1Z"/><path class="k i Y" transform="scale(0)" d="M-1 -1H1V1H-1Z"/></svg><svg class="nm" viewBox="0 0 121.4 20" width="145.7" height="24" aria-hidden="true"><g fill="none" stroke="currentColor"><path stroke-width="1.8" d="M0 0.9H95.91M3.6 0V20M92.31 0V20M101.41 0V20M106.91 0.9V19.1H111.41A9 9.1 0 0 0 111.41 0.9Z"/><path stroke-width="2.727" transform="translate(8.60 5.90) scale(0.66)" d="M11 0H0V20H11M0 10H9.5"/><path stroke-width="2.727" transform="translate(19.16 5.90) scale(0.66)" d="M11.6 3.6A4.8 4.2 0 0 0 7.4 0H4.8A4.8 5 0 0 0 4.8 10H7.2A4.8 5 0 0 1 7.2 20H4.6A4.8 4.2 0 0 1 .4 16.4"/><path stroke-width="2.727" transform="translate(30.38 5.90) scale(0.66)" d="M11.6 3.6A4.8 4.2 0 0 0 7.4 0H4.8A4.8 5 0 0 0 4.8 10H7.2A4.8 5 0 0 1 7.2 20H4.6A4.8 4.2 0 0 1 .4 16.4"/><path stroke-width="2.727" transform="translate(41.60 5.90) scale(0.66)" d="M11 0H0V20H11M0 10H9.5"/><path stroke-width="2.727" transform="translate(52.16 5.90) scale(0.66)" d="M0 21.363636363636363V0H7.2A5 5.25 0 0 1 7.2 10.5H0M7 10.5L12 21.363636363636363"/><path stroke-width="2.727" transform="translate(63.71 5.90) scale(0.66)" d="M0 21.363636363636363L8 0L16 21.363636363636363M2.9 13.5H13.1"/><path stroke-width="2.727" transform="translate(77.57 5.90) scale(0.66)" d="M14 4.4A8 10 0 1 0 14 15.6"/></g></svg></span><span class="sp"></span><button id="motion" type="button"><svg viewBox="0 0 16 16" width="16" height="16" aria-hidden="true"><path class="pause" d="M3 2H6.5V14H3ZM9.5 2H13V14H9.5Z"/><path class="play" d="M3 1.5L14 8L3 14.5Z"/></svg></button><button id="theme" type="button">Theme</button><button id="menu" type="button" aria-expanded="false" aria-controls="nav">Menu</button></header><nav class="nav" id="nav" tabindex="-1" aria-label="Main">'+nav+'<button id="collapse" type="button" aria-controls="nav">Collapse</button></nav>');
var b=$('theme'),c=$('collapse'),m=$('menu'),n=$('nav'),mo=$('motion');
function theme(t){r.dataset.theme=t;b.innerHTML=(t==='dark'?'Light':'Dark')+'<span class="o"> theme</span>';b.setAttribute('aria-label',t==='dark'?'Light theme':'Dark theme');r.dispatchEvent(new Event('themechange'))}
function setTheme(t){save('theme',t);theme(t)}
b.onclick=function(){setTheme(r.dataset.theme==='dark'?'light':'dark')};
function rail(){var e=r.dataset.nav!=='collapsed';c.setAttribute('aria-expanded',e);c.textContent=e?'Collapse':'Expand'}
c.onclick=function(){r.dataset.nav=r.dataset.nav==='collapsed'?'expanded':'collapsed';save('nav',r.dataset.nav);rail()};
function ml(){var w=r.hasAttribute('data-still')?'Play motion':'Pause motion';mo.setAttribute('aria-label',w);mo.title=w}
mo.onclick=function(){save('motion',r.toggleAttribute('data-still')?'off':'on');ml()};
function labels(){theme(r.dataset.theme);rail();ml()}labels();
/* Back can show a page kept in memory: read the choices again */
addEventListener('pageshow',function(e){if(e.persisted){restore();labels()}});
document.addEventListener('visibilitychange',function(){r.toggleAttribute('data-hidden',document.hidden)});
function menu(o){n.dataset.open=o?'yes':'no';m.setAttribute('aria-expanded',o)}
narrow.onchange=function(){menu(false)};menu(false);m.onclick=function(){menu(n.dataset.open!=='yes')};
$('tonav').onclick=function(){if(narrow.matches)menu(true)};
function tip(){delete n.dataset.tip}n.addEventListener('mouseover',tip);n.addEventListener('focusin',tip);
function copy(t,say){function no(){t.hidden=false;t.focus();t.select();say.textContent='Clipboard blocked. The text is selected.'}
if(!navigator.clipboard)return no();navigator.clipboard.writeText(t.value).then(function(){say.textContent='Copied'},no)}
window.T={setTheme:setTheme,copy:copy};
/* a printed page shows folded evidence */
var folded=[];addEventListener('beforeprint',function(){folded=[].slice.call(document.querySelectorAll('details:not([open])'));folded.forEach(function(x){x.open=true})});addEventListener('afterprint',function(){folded.forEach(function(x){x.open=false})});
document.addEventListener('DOMContentLoaded',function(){var k=$('dock'),d=k&&k.querySelector('details'),from=null;
if($('ticket'))$('ticket').onclick=function(){copy($('tk'),$('said'))};
function docked(){return getComputedStyle(k).position==='sticky'}
if(k)new ResizeObserver(function(){r.style.setProperty('--dock',(docked()?k.offsetHeight+8:12)+'px')}).observe(k);
document.addEventListener('click',function(e){var a=e.target.closest('a.ev');if(!a)return;e.preventDefault();from=a;var li=$(a.hash.slice(1)),o=k.querySelector('.on');
d.open=true;if(o)o.className='';li.className='on';li.focus({preventScroll:true});k.querySelector('.in').scrollTop=li.offsetTop-8;if(!docked())li.scrollIntoView()});
document.addEventListener('keydown',function(e){if(e.key!=='Escape')return;
if(d&&d.open&&k.contains(document.activeElement)){d.open=false;(from||d.firstChild).focus();from=null;return}
if(narrow.matches&&n.dataset.open==='yes'){menu(false);m.focus();return}n.dataset.tip='off'})})})();
