'use strict';
const one = (q, parent = document) => parent.querySelector(q);
const all = (q, parent = document) => [...parent.querySelectorAll(q)];
const motion = matchMedia('(prefers-reduced-motion: reduce)');
const header = one('.header');
const menu = one('.menu');
const nav = one('#navigation');
const bar = one('.announce');
function setMenu(open) {
  menu.setAttribute('aria-expanded', String(open));
  menu.setAttribute('aria-label', open ? 'Close menu' : 'Open menu');
  nav.classList.toggle('open',open);
}
menu.addEventListener('click', () => setMenu(!nav.classList.contains('open')));
document.addEventListener('click', e => { if (!menu.contains(e.target)) setMenu(false); });
document.addEventListener('keydown', e => {
  if (e.key === 'Escape' && nav.classList.contains('open')) {
    setMenu(false);
    menu.focus();
  }
});
header.addEventListener('focusout', e => {
  if (!header.contains(e.relatedTarget)) setMenu(false);
});
matchMedia('(min-width:901px)').addEventListener('change', () => setMenu(false));
if ('IntersectionObserver' in window) {
  new IntersectionObserver(([entry]) => header.classList.toggle('scrolled',!entry.isIntersecting)).observe(bar);
  const observer = new IntersectionObserver((entries, obs) => {
    for (const {target,isIntersecting} of entries) {
      if (!isIntersecting) continue;
      target.classList.add('reveal');
      obs.unobserve(target);
    }
  },{threshold:.08});
  all('.process-copy, .story-pair, .rates, .help-pic, .closer, .profile, .studio').forEach(el=>observer.observe(el));
}
const film = one('#treatment');
if (film) {
  const control = one('.film-toggle');
  let wantsPlay = !motion.matches;
  let visible = true;
  function sync() {
    control.classList.toggle('paused',film.paused);
    control.setAttribute('aria-label', film.paused ? 'Play video' : 'Pause video');
    if (film.error) control.hidden=true;
  }
  function playback() {
    if (visible && wantsPlay && !document.hidden) film.play().catch(sync);
    else film.pause();
    sync();
  }
  film.muted = true;
  film.autoplay = false;
  ['play','pause','error','playing'].forEach(event => film.addEventListener(event,sync));
  control.addEventListener('click',()=>{wantsPlay = film.paused;playback();});
  motion.addEventListener('change',()=>{wantsPlay = !motion.matches;playback();});
  document.addEventListener('visibilitychange',playback);
  if ('IntersectionObserver' in window) new IntersectionObserver(([entry])=>{
    visible = entry.isIntersecting;
    playback();
  }).observe(film);
  playback();
}
const stages=all('.steps details');
const photo=one('.process-frame img');
stages.forEach(step => {
  step.addEventListener('toggle', () => {
    if (!step.open) return;
    stages.forEach(other => {if(other !== step) other.open=false;});
    const source = one('img',step);
    if(photo.src===source.src) return;
    photo.src=source.src;
    photo.alt=source.alt;
    photo.classList.remove('swap');
    requestAnimationFrame(()=>requestAnimationFrame(()=>photo.classList.add('swap')));
  });
});
const player=one('#player');
all('[data-film]').forEach(link=>link.addEventListener('click',e=>{
  if(e.metaKey || e.ctrlKey || !player.showModal) return;
  e.preventDefault();
  const frame = document.createElement('iframe');
  frame.title=link.getAttribute('aria-label');
  frame.allow='autoplay; fullscreen; picture-in-picture';
  frame.allowFullscreen=true;
  frame.src='https://player.vimeo.com/video/'+link.dataset.film+'?autoplay=1&dnt=1&playsinline=1';
  one('.watch a',player).href=link.href;
  one('.screen',player).replaceChildren(frame);
  player.showModal();
  one('.watch button',player).focus();
}));
one('.watch button',player).addEventListener('click',()=>player.close());
player.addEventListener('click',e=>{if(e.target===player)player.close();});
player.addEventListener('close',()=>one('.screen',player).replaceChildren());
const choice=one('#visit-choice');
if(choice){
  function showVisit(shiftFocus){
    const visit = new URL(location.href).searchParams.get('visit');
    const selected=['intro','returning'].includes(visit)?one('#'+visit):null;
    choice.hidden=!!selected;
    all('.visit').forEach(el=>el.hidden=el!==selected);
    if (shiftFocus) {
      (selected?one('h2',selected):one('a',choice)).focus({preventScroll:true});
      if (one('.book-view').getBoundingClientRect().top < 70) one('.book-view').scrollIntoView({block:'start'});
    }
  }
  all('[data-choice]').forEach(el=>el.addEventListener('click',e=>{
    if(e.metaKey||e.ctrlKey)return;
    e.preventDefault();
    const url=new URL(location.href);
    if(el.dataset.choice)url.searchParams.set('visit',el.dataset.choice);
    else url.searchParams.delete('visit');
    history.pushState({},'',url);
    showVisit(true);
  }));
  showVisit(false);
  window.addEventListener('popstate',()=>showVisit(true));
}
function addScript(url){
  const s=document.createElement('script');
  s.async=true;
  s.src=url;
  document.head.appendChild(s);
}
const reviews=one('[data-elfsight-app-lazy]');
if(reviews){
  const start=()=>addScript('https://elfsightcdn.com/platform.js');
  if('IntersectionObserver' in window){
    new IntersectionObserver(([entry],observer)=>{
      if(entry.isIntersecting){observer.disconnect();start();}
    },{rootMargin:'600px'}).observe(one('.reviews'));
  }else start();
}
// Keep staging and local test traffic out of AIMS Google Ads.
if (['www.aimssportsrecovery.com','aimssportsrecovery.com'].includes(location.hostname)) {
  const loadAds=()=>{
    const tag='AW-18249313975';
    window.dataLayer=window.dataLayer||[];
    function gtag(){window.dataLayer.push(arguments);}
    window.gtag=gtag;
    gtag('js',new Date());
    gtag('config',tag);
    addScript('https://www.googletagmanager.com/gtag/js?id='+tag);
  };
  if ('requestIdleCallback' in window) requestIdleCallback(loadAds,{timeout:3500});
  else setTimeout(loadAds,1800);
}
