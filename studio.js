'use strict';
const one = (q, parent = document) => parent.querySelector(q);
const all = (q, parent = document) => [...parent.querySelectorAll(q)];
const motion = matchMedia('(prefers-reduced-motion: reduce)');
const shortFooter=matchMedia('(max-width:767px)');
function fitFooter(){
  all('.foot-links').forEach(item=>item.open=!shortFooter.matches);
}
fitFooter();
shortFooter.addEventListener('change',fitFooter);
// Keep the header's place in layout. Bring it back when the reader scrolls up.
const mast=one('.mast');
const compactHeader=matchMedia('(max-width:1050px)');
let edge=0, tucked=false, onPage=false;
function headerSurface(y){
  const past=y>100;
  if(onPage===past)return;
  onPage=past;
  mast.classList.toggle('on-page',past);
}
function tuckHeader(){
  const y=Math.max(0,window.scrollY);
  const hide=y>100 && (tucked?y>edge-26:y>edge+18);
  // Keep the film treatment during the exit. Change it before re-entry.
  if(!hide)headerSurface(y);
  if(hide!==tucked){
    tucked=hide;
    edge=y;
    mast.classList.toggle('out-of-way',hide);
  } else edge=hide?Math.max(edge,y):Math.min(edge,y);
}
function trackHeader(){
  window.removeEventListener('scroll',tuckHeader);
  edge=Math.max(0,window.scrollY);
  tucked=false;
  headerSurface(edge);
  mast.classList.remove('out-of-way');
  if(compactHeader.matches)window.addEventListener('scroll',tuckHeader,{passive:true});
}
trackHeader();
compactHeader.addEventListener('change',trackHeader);
window.addEventListener('pageshow',trackHeader);
const film = one('#treatment');
const news = one('.announce');
const motionControl = one('.ribbon-control');
const motionPaused = () => motion.matches || news.classList.contains('paused');
function syncMotionControl(){
  const name = motionPaused() ? 'Resume page motion' : 'Pause page motion';
  motionControl.hidden = motion.matches;
  motionControl.title = name;
  motionControl.setAttribute('aria-label',name);
}
motionControl.addEventListener('click',()=>{
  news.classList.toggle('paused');
  syncMotionControl();
  document.dispatchEvent(new Event('aimsmotion'));
});
motion.addEventListener('change',syncMotionControl);
syncMotionControl();
const economyMode = () => navigator.connection?.saveData ||
  ['slow-2g','2g'].includes(navigator.connection?.effectiveType);
// Reveal only content that enters from below. Deep links and restored scroll
// positions remain readable from first paint.
if (matchMedia('(min-width:821px) and (pointer:fine)').matches && 'IntersectionObserver' in window) {
  const observer=new IntersectionObserver((entries,obs)=>{
    for(const {target,isIntersecting,boundingClientRect,rootBounds} of entries){
      if(!isIntersecting)continue;
      obs.unobserve(target);
      if(motionPaused() || economyMode() || boundingClientRect.top<(rootBounds?.height||0)*.6)continue;
      target.classList.add('reveal');
    }
  });
  all('.profile,.studio,.help-copy,.allfaq .questions,.directory-head,.social-proof,#rates-title,.faq-heading h2,.page-home .accordion,.closer .wrap').forEach(el=>observer.observe(el));
}

const mediaBlocked=()=>document.hidden || economyMode() || motionPaused() ||
  !!one('dialog[open],[data-navigation-03][data-open=true]');
if (film) {
  // Stop decoding decorative footage behind open menus and dialogs.
  const overlay=new MutationObserver(()=>document.dispatchEvent(new Event('aimsvisibility')));
  all('dialog,[data-navigation-03]').forEach(el=>overlay.observe(el,{
    attributes:true,attributeFilter:['open','data-open']
  }));
  let visible = !('IntersectionObserver' in window);
  function playback(){
    if (visible && !mediaBlocked()) film.play().catch(()=>{});
    else film.pause();
  }
  // The source loop is square. On wide screens, follow the point of
  // contact at the four cuts, without panning or grading the footage.
  let crop = null;
  function frameShot(t) {
    const frame = Math.round(t * 24);
    const focus = frame < 55 ? '70%' : frame < 131 ? '53%' : frame < 178 ? '87%' : '81%';
    if (focus === crop) return;
    crop = focus;
    film.style.setProperty('--contact', focus);
  }
  // Portrait view crops the sides, so vertical re-framing has no effect.
  const landscape=matchMedia('(orientation:landscape)');
  let handle;
  function reframe(_,frame){
    frameShot(frame.mediaTime);
    handle=film.requestVideoFrameCallback(reframe);
  }
  function trackCuts(){
    if(handle!==undefined)film.cancelVideoFrameCallback(handle);
    handle=undefined;
    if(!landscape.matches)return;
    frameShot(film.currentTime);
    if(!film.paused && film.requestVideoFrameCallback && film.cancelVideoFrameCallback)
      handle=film.requestVideoFrameCallback(reframe);
  }
  if(!film.requestVideoFrameCallback || !film.cancelVideoFrameCallback){
    film.addEventListener('timeupdate',()=>{if(landscape.matches)frameShot(film.currentTime)});
  }
  landscape.addEventListener('change',trackCuts);
  film.addEventListener('playing',trackCuts);
  film.addEventListener('pause',trackCuts);
  trackCuts();
  film.muted = true;
  film.autoplay = false;
  navigator.connection?.addEventListener?.('change',playback);
  motion.addEventListener('change',playback);
  document.addEventListener('aimsmotion',playback);
  document.addEventListener('aimsvisibility',playback);
  document.addEventListener('visibilitychange',playback);
  if ('IntersectionObserver' in window) new IntersectionObserver(([entry])=>{
    visible = entry.isIntersecting && entry.intersectionRatio>=.03;
    playback();
  },{threshold:.03}).observe(film);
  playback();
}
function addScript(url){
  const s=document.createElement('script');
  s.async=true;
  s.src=url;
  document.head.appendChild(s);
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


// One accessible set of links, repeated visually to keep the loop continuous.
const strip = one('.ribbon');
const segment = one('.ribbon-part');
const clone = segment.cloneNode(true);
clone.setAttribute('aria-hidden','true');
all('a',clone).forEach(el=>el.tabIndex=-1);
strip.appendChild(clone);
const windowEl=one('.ribbon-window');
windowEl.addEventListener('focusout',e=>{
  if(!windowEl.contains(e.relatedTarget)) windowEl.scrollLeft=0;
});
function tickerSpeed(){
  const pxPerSecond=compactHeader.matches?34:44;
  strip.style.setProperty('--speed',segment.offsetWidth/pxPerSecond+'s');
}
document.fonts.ready.then(tickerSpeed);
compactHeader.addEventListener('change',tickerSpeed);
if('IntersectionObserver' in window){
  new IntersectionObserver(([entry])=>{
    strip.style.animationPlayState=entry.isIntersecting?'':'paused';
  }).observe(news);
}
all('.liquid nav a').forEach(a=>{
  if (a.pathname.replace(/\/$/,'')===location.pathname.replace(/\/$/,'') && !a.hash)
    a.setAttribute('aria-current','page');
  else if (document.body.classList.contains('page-blog') && a.getAttribute('href')==='blog/') a.setAttribute('aria-current','location');
});

// Open the same first choice used on /appointments, without navigating
// away from the page until the visitor has chosen their visit type.
(() => {
  const picker = one('#quick-visit');
  const launch = one('.nav-actions .compact');
  if (!picker?.showModal || !launch) return;
  launch.setAttribute('aria-haspopup','dialog');
  launch.setAttribute('aria-controls',picker.id);
  function position(){
    const rect = one('.mast').getBoundingClientRect();
    picker.style.setProperty('--q-right',Math.max(14,document.documentElement.clientWidth-rect.right)+'px');
    picker.style.setProperty('--q-top',rect.bottom+10+'px');
  }
  function showPicker(e){
    if(e.altKey || e.metaKey || e.ctrlKey || e.shiftKey || e.button!==0)return;
    e.preventDefault();
    position();
    picker.showModal();
  }
  launch.addEventListener('click',showPicker);
  picker.addEventListener('click',e=>{
    if(e.target===picker || e.target.closest('button')) picker.close();
  });
  window.addEventListener('resize',()=>{if (picker.open)position()});
  window.addEventListener('pagehide',()=>{if(picker.open)picker.close()});
})();

// Details Slide Text button. Keep one complete accessible name as characters roll.
function button01(scope = document) {
    const staggerDelay = 0.01;

    scope.querySelectorAll('[data-btn-01="stagger"]').forEach((el) => {
        const text = el.textContent.trim();
        const control = el.closest('a,button');
        if (!control.hasAttribute('aria-label')) control.setAttribute('aria-label',text);
        el.setAttribute('aria-hidden','true');
        control.addEventListener('pointerenter', e=>{
            const bounds = control.getBoundingClientRect();
            control.style.setProperty('--bx',(e.clientX-bounds.left)+'px');
            control.style.setProperty('--by',(e.clientY-bounds.top)+'px');
        });
        el.innerHTML = "";
        let charIndex = 0;

        text.split(/\s+/).forEach((word, i) => {
            if (i > 0) {
                const spaceEl = document.createElement("span");
                spaceEl.className = "word-space";
                spaceEl.textContent = " ";
                spaceEl.setAttribute("aria-hidden", "true");
                el.appendChild(spaceEl);
            }
            const wordEl = document.createElement("span");
            wordEl.className = "span-wrapper";

            [...word].forEach((char) => {
                const charEl = document.createElement("span");
                charEl.className = "span-text";
                charEl.textContent = char;
                charEl.style.transitionDelay = `${charIndex * staggerDelay}s`;
                wordEl.appendChild(charEl);
                charIndex++;
            });

            el.appendChild(wordEl);
        });
    });
}


if (!motion.matches && matchMedia('(min-width:821px) and (hover:hover) and (pointer:fine)').matches) button01();
all('.accordion input.toggle').forEach(input=>{
  const state=()=>input.setAttribute('aria-expanded',String(input.checked));
  state();
  input.addEventListener('change',state);
  input.addEventListener('keydown',event=>{
    if (event.key==='Enter') {event.preventDefault();input.click()}
  });
});

// A one-pixel observation band tracks the active section without reading
// layout on scroll. The header has no section links on smaller screens.
if(film && 'IntersectionObserver' in window){
  const links=all('.liquid nav a[href^="#"]');
  const sections=all('#process,#google-reviews,#treatments,#pricing,#faq');
  const desktop=matchMedia('(min-width:1051px)');
  let marker,height,previous;
  function highlight(key){
    if(key===previous)return;
    previous=key;
    links.forEach(a=>{
      if(a.hash==='#'+key)a.setAttribute('aria-current','location');
      else a.removeAttribute('aria-current');
    });
  }
  function followSection(){
    const next=desktop.matches ? innerHeight : 0;
    if(next===height)return;
    height=next;
    marker?.disconnect();
    if(!height){highlight();return}
    const y=Math.floor(height*.35);
    const active=new Set();
    marker=new IntersectionObserver((entries,observer)=>{
      if(observer!==marker)return;
      for(const entry of entries){
        if(entry.isIntersecting)active.add(entry.target);
        else active.delete(entry.target);
      }
      highlight(sections.find(section=>active.has(section))?.id);
    },{rootMargin:`-${y}px 0px -${height-y-1}px 0px`});
    sections.forEach(section=>marker.observe(section));
  }
  followSection();
  window.addEventListener('resize',followSection);
}

// A touch press is visual feedback only. Scrolling, following links and opening
// dialogs remain native, and a cancelled gesture always releases the control.
(() => {
  const useTouch=matchMedia('(max-width:820px), (any-pointer:coarse)');
  let button, pointer, release, start;
  const clear=()=>{
    clearTimeout(release);
    button?.classList.remove('pressing');
    button=null;
  };
  document.addEventListener('pointerdown',e=>{
    if(!useTouch.matches || !e.isPrimary || e.button!==0)return;
    clear();
    button=e.target.closest('.button-01,.quick-options a,.vr-options a,.turn,.score,.method-family button,.header-menu,.vr-watch,.interview,.movie');
    if(!button)return;
    pointer=e.pointerId;
    start=performance.now();
    button.classList.add('pressing');
  },{passive:true});
  window.addEventListener('pointerup',e=>{
    if(button && e.pointerId===pointer)release=setTimeout(clear,Math.max(0,125-(performance.now()-start)));
  },{passive:true});
  window.addEventListener('pointercancel',clear,{passive:true});
  window.addEventListener('blur',clear);
  window.addEventListener('pagehide',clear);
})();
