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
  all('.profile,.studio,.help-copy,.allfaq .questions,.directory-head,.voices-print').forEach(el=>observer.observe(el));
}
const shortFooter=matchMedia('(max-width:767px)');
function fitFooter(){
  all('.foot-links').forEach(item=>item.open=!shortFooter.matches);
}
fitFooter();
shortFooter.addEventListener('change',fitFooter);
const floating=one('[data-navigation-03]');
function syncDock(){
  floating.classList.toggle('await-header',floating.dataset.open!=='true');
}
syncDock();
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
if (film) {
  let visible = !('IntersectionObserver' in window);
  function playback(){
    if (visible && !economyMode() && !motionPaused() && !document.hidden) film.play().catch(()=>{});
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
  navigator.connection?.addEventListener?.('change',playback);
  motion.addEventListener('change',playback);
  document.addEventListener('aimsmotion',playback);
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
document.fonts.ready.then(()=>strip.style.setProperty('--speed',segment.offsetWidth/44+'s'));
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


if (!motion.matches && matchMedia('(hover:hover) and (pointer:fine)').matches) button01();
all('.accordion input.toggle').forEach(input=>{
  const state=()=>input.setAttribute('aria-expanded',String(input.checked));
  state();
  input.addEventListener('change',state);
  input.addEventListener('keydown',event=>{
    if (event.key==='Enter') {event.preventDefault();input.click()}
  });
});
// Ink follows the current section, including the longer treatment area.
if (film) {
  const links=all('.liquid nav a[href^="#"]');
  const sections=all('#process,#treatments,#google-reviews,#pricing,#faq');
  let previousSection;
  const desktopNav=matchMedia("(min-width:1051px)");
  const updateCurrent=()=>{
    if(!desktopNav.matches)return;
    const here=sections.find(s=>{
      const r=s.getBoundingClientRect();
      return r.top<=innerHeight*.35 && r.bottom>=innerHeight*.35;
    });
    const key=here?.id;
    if(previousSection===key)return;
    previousSection=key;
    links.forEach(a=>{
      if(a.hash==='#'+key) a.setAttribute('aria-current','location');
      else a.removeAttribute('aria-current');
    });
  };
  let frame;
  const schedule=()=>{
    if (frame) return;
    frame=requestAnimationFrame(()=>{updateCurrent();frame=null});
  };
  updateCurrent();
  window.addEventListener('scroll',schedule,{passive:true});
  window.addEventListener('resize',schedule);
}
