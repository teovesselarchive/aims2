'use strict';
const one = (q, parent = document) => parent.querySelector(q);
const all = (q, parent = document) => [...parent.querySelectorAll(q)];
const motion = matchMedia('(prefers-reduced-motion: reduce)');
if ('IntersectionObserver' in window) {
  const observer = new IntersectionObserver((entries, obs) => {
    for (const {target,isIntersecting} of entries) {
      if (!isIntersecting) continue;
      target.classList.add('reveal');
      obs.unobserve(target);
    }
  },{threshold:.08});
  all('.section-head,.prices,.closer .wrap,.profile,.studio,.help-copy,.questions').forEach(el=>observer.observe(el));
}
const floating=one('[data-navigation-03]');
function syncDock(){
  floating.classList.toggle('await-header',floating.dataset.open!=='true');
}
syncDock();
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
  // The source loop is square. On wide screens, follow the point of
  // contact at the four cuts, without panning or grading the footage.
  let crop = null;
  function frameShot(t) {
    const focus = t < 2.29 ? '70%' : t < 5.5 ? '53%' : t < 7.708 ? '87%' : '81%';
    if (focus === crop) return;
    crop = focus;
    film.style.setProperty('--contact', focus);
  }
  frameShot(film.currentTime);
  if ('requestVideoFrameCallback' in film) {
    const reframe = (_,frame) => {
      frameShot(frame.mediaTime);
      film.requestVideoFrameCallback(reframe);
    };
    film.requestVideoFrameCallback(reframe);
  } else {
    film.addEventListener('timeupdate',()=>frameShot(film.currentTime));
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
const news = one('.announce');
const strip = one('.ribbon');
const segment = one('.ribbon-part');
const clone = segment.cloneNode(true);
clone.setAttribute('aria-hidden','true');
all('a',clone).forEach(el=>el.tabIndex=-1);
strip.appendChild(clone);
document.fonts.ready.then(()=>strip.style.setProperty('--speed',segment.offsetWidth/40+'s'));
one('.ribbon-control').addEventListener('click',e=>{
  const stopped = news.classList.toggle('paused');
  e.currentTarget.setAttribute('aria-label', stopped ? 'Play announcements' : 'Pause announcements');
});
all('.liquid nav a').forEach(a=>{
  if (a.pathname.replace(/\/$/,'')===location.pathname.replace(/\/$/,'') && !a.hash)
    a.setAttribute('aria-current','page');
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
  launch.addEventListener('click',e=>{
    if(e.altKey || e.metaKey || e.ctrlKey || e.shiftKey || e.button!==0)return;
    e.preventDefault();
    position();
    picker.showModal();
  });
  picker.addEventListener('click',e=>{
    if(e.target===picker || e.target.closest('button')) picker.close();
  });
  window.addEventListener('resize',()=>{if (picker.open)position()});
  window.addEventListener('pagehide',()=>{if(picker.open)picker.close()});
})();
