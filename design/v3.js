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
['System',['connections-v3.html','Connections','<path d="M2 10h4M14 10h4"/><rect x="6" y="5" width="8" height="10"/>'],['wormhole-v3.html','Wormhole','<path d="M2 4c5 0 5 4 8 4s3-4 8-4M2 16c5 0 5-4 8-4s3 4 8 4"/>'],['engine-v3.html','Engine','<path d="M3 3h14v5H3zM3 12h14v5H3zM10 8v4"/>']],
['CHG-2041',['verdict-fail-v3.html','FAIL verdict','<path d="M6 1h8l5 5v8l-5 5H6l-5-5V6z"/><path d="M7 7l6 6M13 7l-6 6"/>'],['impact-graph-v3.html','Impact graph','<circle cx="4.5" cy="10" r="2.5"/><circle cx="15" cy="4.5" r="2.5"/><circle cx="15" cy="15.5" r="2.5"/><path d="M7 9l5.5-3M7 11l5.5 3"/>']],
['CHG-2040',['verdict-risk-v3.html','RISK verdict','<path d="M10 1.5L19 18H1z"/><path d="M10 7v5M10 14v2"/>']],
['CHG-2039',['verdict-pass-v3.html','PASS verdict','<circle cx="10" cy="10" r="8.5"/><path d="M5.5 10.5l3 3 6-7"/>']]];
var nav=GROUPS.map(function(g){return '<h2><span>'+g[0]+'</span></h2><ul aria-label="'+g[0]+'">'+g.slice(1).map(function(i){return '<li><a href="'+i[0]+'"'+(i[0]===page?' aria-current="page"':i[0]==='connections-v3.html'&&page==='connect-tool-v3.html'?' aria-current="true"':'')+'><svg viewBox="0 0 20 20" aria-hidden="true">'+i[2]+'</svg><span class="t">'+i[1]+'</span></a></li>'}).join('')+'</ul>'}).join('');
document.currentScript.insertAdjacentHTML('afterend','<a class="skip" href="#main">Skip to content</a><a class="skip" id="tonav" href="#nav">Skip to navigation</a><header class="bar"><span class="brand" role="img" aria-label="Tesseract ID"><svg class="mk mv in small" viewBox="0 0 14 14" width="24" height="24" aria-hidden="true"><path class="k s" d="M0 0H14V14H0Z"/><path class="ln jn s" transform="translate(5.592 2.648) scale(0.64)" d="M3.09 1.71L-10.3 -5.7"/><path class="ln jn s" transform="translate(11.352 2.648) scale(0.64)" d="M-1.71 1.71L5.7 -5.7"/><path class="ln jn s" transform="translate(5.592 8.408) scale(0.64)" d="M3.09 -3.09L-10.3 10.3"/><path class="ln jn s" transform="translate(11.352 8.408) scale(0.64)" d="M-1.71 -3.09L5.7 10.3"/><path class="w W" transform="translate(8.472,5.528) scale(3.52)" d="M-1 -1H1V1H-1Z"/><path class="k C" transform="translate(8.472,5.528) scale(2.52)" d="M-1 -1H1V1H-1Z"/><path class="ln jn i A" transform="scale(0)" d="M0 0L-10.3 -5.7"/><path class="ln jn i B" transform="scale(0)" d="M0 0L5.7 -5.7"/><path class="ln jn i E" transform="scale(0)" d="M0 0L-10.3 10.3"/><path class="ln jn i G" transform="scale(0)" d="M0 0L5.7 10.3"/><path class="w i X" transform="scale(0)" d="M-1 -1H1V1H-1Z"/><path class="k i Y" transform="scale(0)" d="M-1 -1H1V1H-1Z"/></svg><svg class="nm" viewBox="0 0 121.4 20" width="145.7" height="24" aria-hidden="true"><g fill="none" stroke="currentColor"><path stroke-width="1.8" d="M0 0.9H95.91M3.6 0V20M92.31 0V20M101.41 0V20M106.91 0.9V19.1H111.41A9 9.1 0 0 0 111.41 0.9Z"/><path stroke-width="2.727" transform="translate(8.60 5.90) scale(0.66)" d="M11 0H0V20H11M0 10H9.5"/><path stroke-width="2.727" transform="translate(19.16 5.90) scale(0.66)" d="M11.6 3.6A4.8 4.2 0 0 0 7.4 0H4.8A4.8 5 0 0 0 4.8 10H7.2A4.8 5 0 0 1 7.2 20H4.6A4.8 4.2 0 0 1 .4 16.4"/><path stroke-width="2.727" transform="translate(30.38 5.90) scale(0.66)" d="M11.6 3.6A4.8 4.2 0 0 0 7.4 0H4.8A4.8 5 0 0 0 4.8 10H7.2A4.8 5 0 0 1 7.2 20H4.6A4.8 4.2 0 0 1 .4 16.4"/><path stroke-width="2.727" transform="translate(41.60 5.90) scale(0.66)" d="M11 0H0V20H11M0 10H9.5"/><path stroke-width="2.727" transform="translate(52.16 5.90) scale(0.66)" d="M0 21.363636363636363V0H7.2A5 5.25 0 0 1 7.2 10.5H0M7 10.5L12 21.363636363636363"/><path stroke-width="2.727" transform="translate(63.71 5.90) scale(0.66)" d="M0 21.363636363636363L8 0L16 21.363636363636363M2.9 13.5H13.1"/><path stroke-width="2.727" transform="translate(77.57 5.90) scale(0.66)" d="M14 4.4A8 10 0 1 0 14 15.6"/></g></svg></span><span class="sp"></span><button id="motion" type="button"><svg viewBox="0 0 16 16" width="16" height="16" aria-hidden="true"><path class="pause" d="M3 2H6.5V14H3ZM9.5 2H13V14H9.5Z"/><path class="play" d="M3 1.5L14 8L3 14.5Z"/></svg></button><button id="theme" type="button">Theme</button><span class="acct"><button id="acct" type="button" aria-expanded="false" aria-controls="acctm" aria-label="Account: Ana Rivera"><span class="av" aria-hidden="true">AR</span><span class="o">Ana Rivera</span></button><div class="acctm" id="acctm" hidden><p><b>Ana Rivera</b><br><span class="mono">ana.rivera@halden.example</span></p><p class="meta">Signed in through Kestrel ID, Halden Freight</p><a class="btn" href="sign-in-v3.html?state=signed-out">Sign out</a></div></span><button id="menu" type="button" aria-expanded="false" aria-controls="nav">Menu</button></header><nav class="nav" id="nav" tabindex="-1" aria-label="Main">'+nav+'<button id="collapse" type="button" aria-controls="nav">Collapse</button></nav>');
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
/* account: a plain disclosure. Escape or a click outside closes it */
var ac=$('acct'),am=$('acctm');function acct(o){am.hidden=!o;ac.setAttribute('aria-expanded',o)}
ac.onclick=function(){acct(am.hidden)};
document.addEventListener('click',function(e){if(!am.hidden&&!e.target.closest('.acct'))acct(false)});
document.addEventListener('keydown',function(e){if(e.key==='Escape'&&!am.hidden){acct(false);ac.focus();e.stopImmediatePropagation()}},true);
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
/* graph motion: draws what the page already holds. Cancelling an animation leaves the plain final state. One graph moves at a time. */
(function(){var r=document.documentElement,calm=matchMedia('(prefers-reduced-motion:reduce)'),list=[],wait=[],now=null,EASE='cubic-bezier(.2,.7,.3,1)';
function still(){return calm.matches||r.hasAttribute('data-still')}
function all(q,x){return [].slice.call(x.querySelectorAll(q))}
/* each builder returns [element, keyframes, delay, duration, pseudo-element] in reading order */
function bars(t){var o=[];all('.b',t).forEach(function(b,y){all('i',b).forEach(function(i,x){o.push([i,{transform:['scaleX(0)','none']},y*90+x*160,450])})});return o}
function weeks(w){var o=[];[].forEach.call(w.children,function(d,x){all('i',d).reverse().forEach(function(i,y){o.push([i,{transform:['scaleY(0)','none']},x*60+y*110,420,'::before'])})});return o}
/* the lanes draw up to the step that breaks; the steps after it follow, and the break lands last */
function lanes(t){var o=[],rest=[],last=[],at=0,step={opacity:[0,1],transform:['translateX(-6px)','none']};
all('tbody tr',t).forEach(function(tr){var hit=false;all('td',tr).forEach(function(td){
if(!hit&&td.matches('.hot.first,.unk')){hit=true;last.push(td)}else if(hit)rest.push(td);else{o.push([td,step,at,240]);at+=160}});at+=120});
rest.forEach(function(td){o.push([td,step,at,240])});
last.forEach(function(td){o.push([td,{opacity:[0,1],transform:['translateY(-10px)','none']},at+260,340])});return o}
function edges(s){var level={},ring=[s.dataset.from],d=0,o=[],left=all('path[data-f]',s);level[ring[0]]=0;
while(ring.length){var next=[];left=left.filter(function(p){var f=p.dataset.f,t=p.dataset.t,back=ring.indexOf(t)>-1;if(!back&&ring.indexOf(f)<0)return true;
var far=back?f:t,n=p.getTotalLength();if(!(far in level)){level[far]=d+1;next.push(far)}
/* a dashed line keeps its dashes, so it fades in instead */
o.push([p,p.style.strokeDasharray?{opacity:[0,1]}:{strokeDasharray:[n+'px '+n+'px',n+'px '+n+'px'],strokeDashoffset:[(back?-n:n)+'px','0px'],markerEnd:['none','none']},d*380,360]);return false});ring=next;d++}
return o}
function dot(s){var path=s.dataset.dot.split(' '),pts=[],len=0,old,c=document.createElementNS('http://www.w3.org/2000/svg','circle');
path.slice(1).forEach(function(t,i){var p=s.querySelector('path[data-f="'+path[i]+'"][data-t="'+t+'"]'),n=p.getTotalLength()-(i===path.length-2?20:0);/* stops clear of the arrowhead */for(var k=0;k<=12;k++){var q=p.getPointAtLength(n*k/12);if(old)len+=Math.hypot(q.x-old.x,q.y-old.y);pts.push([q.x,q.y,len]);old=q}});
var kf=pts.map(function(q){return {transform:'translate('+q[0]+'px,'+q[1]+'px)',offset:.05+.65*q[2]/len,opacity:1}}),z=kf[kf.length-1].transform;
kf.unshift({transform:kf[0].transform,opacity:0,offset:0});kf.push({transform:z,opacity:1,offset:.92},{transform:z,opacity:0,offset:1});
c.setAttribute('r',7);c.setAttribute('class','dot');s.insertBefore(c,s.querySelector('a'));/* under the nodes */
return c.animate(kf,{duration:3600,iterations:3,fill:'both'})}
function arm(g){g.state='armed';g.el.classList.add('grow');g.anims=g.make(g.el).map(function(p){var a=p[0].animate(p[1],{delay:p[2],duration:p[3],easing:EASE,fill:'both',pseudoElement:p[4]});a.pause();return a})}
function finish(g){g.state='done';g.anims.forEach(function(a){a.cancel()});g.anims=[];all('.dot',g.el).forEach(function(c){c.remove()});g.el.classList.remove('grow');wait=wait.filter(function(x){return x!==g});if(now===g){now=null;run()}}
function ended(g,then){Promise.all(g.anims.map(function(a){return a.finished})).then(then,function(){})}
function run(){if(now||!wait.length)return;var g=now=wait.shift();g.state='play';g.anims.forEach(function(a){a.play()});
ended(g,function(){if(!g.el.dataset.dot||wait.length)return finish(g);g.anims.forEach(function(a){a.cancel()});g.state='dot';g.anims=[dot(g.el)];ended(g,function(){finish(g)})})}
function queue(g){g.state='wait';wait.push(g);if(now&&now.state==='dot')finish(now);run()}
function stop(){wait=[];list.forEach(function(g){if(g.state!=='done')finish(g)})}
/* pointing at or focusing a node keeps its path forward and quiets the rest */
function trace(s){var over=null,foc=null,E=all('path[data-f]',s),A=all('a[data-n]',s);
function walk(n,a,b,k){E.forEach(function(p){if(p.dataset[a]===n&&!k.has(p)){k.add(p);k.add(p.dataset[b]);walk(p.dataset[b],a,b,k)}})}
function show(){var n=over||foc,k=new Set();if(n){k.add(n);walk(n,'f','t',k);var up=new Set();walk(n,'t','f',up);up.forEach(function(x){k.add(x)})}
E.forEach(function(p){p.classList.toggle('off',!!n&&!k.has(p))});A.forEach(function(a){a.classList.toggle('off',!!n&&!k.has(a.dataset.n))})}
function node(e){var a=e.target.closest('a[data-n]');return a?a.dataset.n:null}
s.addEventListener('mouseover',function(e){over=node(e);show()});s.addEventListener('mouseleave',function(){over=null;show()});
s.addEventListener('focusin',function(e){foc=node(e);show()});s.addEventListener('focusout',function(){foc=null;show()})}
document.addEventListener('DOMContentLoaded',function(){var io=new IntersectionObserver(function(es){es.forEach(function(e){var g=list.find(function(x){return x.el===e.target});g.vis=e.isIntersecting;
if(g.vis&&g.state==='armed')queue(g);else if(!g.vis&&g.state!=='armed'&&g.state!=='done')finish(g)})},{rootMargin:'0px 0px -60px 0px'});
all('section.g',document).forEach(function(sec){var mine=[];all('table,.wk,svg.graph',sec).forEach(function(el){
var make=el.matches('.trace')?lanes:el.matches('.wk')?weeks:el.matches('svg')?edges:el.querySelector('.b i')?bars:null;if(!make)return;
var g={el:el,make:make,anims:[],state:'done'};list.push(g);mine.push(g);if(make===edges)trace(el);if(!still())arm(g);
/* a reader who goes in takes over: show everything at once */
el.addEventListener('focusin',function(){if(g.state!=='done')finish(g)});io.observe(el)});
if(!mine.length)return;var h=sec.querySelector('h2'),b=document.createElement('button');b.type='button';b.className='btn re';b.textContent='Replay';b.setAttribute('aria-label','Replay motion: '+h.firstChild.textContent.trim());h.after(b);
b.onclick=function(){wait=[];list.forEach(function(g){if(/wait|play|dot/.test(g.state))finish(g)});mine.forEach(function(g){if(g.state!=='done')finish(g);arm(g)});mine.forEach(function(g){if(g.vis)queue(g)})}});
function gate(){if(still())stop();all('.re',document).forEach(function(b){b.hidden=calm.matches;b.disabled=still();b.title=still()?'Motion is paused':''})}
gate();calm.addEventListener('change',gate);new MutationObserver(gate).observe(r,{attributes:true,attributeFilter:['data-still']});addEventListener('beforeprint',stop)})})();
