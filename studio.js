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
  all('.section-head,.story-pair,.prices,.closer .wrap,.profile,.studio,.help-copy,.questions').forEach(el=>observer.observe(el));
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
    const focus = t < 2.29 ? '74%' : t < 5.5 ? '53%' : t < 7.708 ? '95%' : '89%';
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
const session=one('.session');
if(session){
  const steps=all('.step',session);
  const controls=one('.step-controls',session);
  const status=one('[role=status]',session);
  let current=0, startPoint;
  function moveBy(amount){
    current=(current+amount+steps.length)%steps.length;
    steps.forEach((step,i)=>step.hidden=i!==current);
    if(amount) status.textContent='Step '+(current+1)+' of '+steps.length+'. '+one('h3',steps[current]).textContent;
  }
  moveBy(0);
  controls.hidden=false;
  session.classList.add('is-ready');
  all('button',controls).forEach((button,i)=>button.addEventListener('click',()=>moveBy(i?1:-1)));
  session.addEventListener('keydown',e=>{
    if(e.key==='ArrowRight')moveBy(1);
    if(e.key==='ArrowLeft')moveBy(-1);
  });
  session.addEventListener('touchstart',e=>{startPoint=e.touches.length===1?e.touches[0]:null},{passive:true});
  session.addEventListener('touchend',e=>{
    if(!startPoint)return;
    const end=e.changedTouches[0],dx=end.clientX-startPoint.clientX;
    if(Math.abs(dx)>60 && Math.abs(dx)>Math.abs(end.clientY-startPoint.clientY)*1.6)moveBy(dx<0?1:-1);
    startPoint=null;
  },{passive:true});
}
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

// Details Liquid Arrow Button
function button06(scope = document) {
  const motion = { duration: 880, curve: [0.14, 0.9, 0.16, 1], rotation: 45 };
  const ease = (progress) => {
    if (progress <= 0 || progress >= 1) return progress;
    const [x1, y1, x2, y2] = motion.curve;
    const cubic = (t, a, b) => 3 * (1 - t) ** 2 * t * a + 3 * (1 - t) * t * t * b + t ** 3;
    let low = 0;
    let high = 1;
    for (let i = 0; i < 12; i += 1) {
      const t = (low + high) / 2;
      if (cubic(t, x1, x2) < progress) low = t;
      else high = t;
    }
    return cubic((low + high) / 2, y1, y2);
  };

  scope.querySelectorAll("[data-button-06]").forEach((button) => {
    button.button06Cleanup?.();
    const surface = button.querySelector("[data-surface]");
    const arrow = button.querySelector("[data-arrow]");
    if (!surface || !arrow) return;

    const controller = new AbortController();
    const options = { signal: controller.signal };
    let geometry;
    let value = 0;
    let from = 0;
    let target = 0;
    let started = 0;
    let duration = 0;
    let frame = 0;
    let hovered = false;
    let focused = false;
    let pressed = false;

    const format = (number) => Number(number.toFixed(3));

    const render = () => {
      if (!geometry) return;
      const { radius, left, right, travel, pillPath } = geometry;
      const offset = travel * value;
      const distance = right + offset - left;
      const remainingConnection = Math.min(1, (1 - value) / 0.1);
      const smoothness = radius * 1.05 * remainingConnection ** 2 * (3 - 2 * remainingConnection);

      const circleX = right + offset;
      const circlePath = `M ${circleX} 0 A ${radius} ${radius} 0 0 1 ${circleX} ${radius * 2} A ${radius} ${radius} 0 0 1 ${circleX} 0 Z`;
      let path = `${pillPath} ${circlePath} `;
      arrow.style.transform = `translateX(${offset}px) rotate(${value * motion.rotation}deg)`;
      if (smoothness === 0) {
        surface.style.clipPath = `path(nonzero, "${path}")`;
        return;
      }

      // The pill's right end and the circle share a radius and center line.
      // Their field is monotonic vertically, so a short binary search finds
      // the upper outline; reflection gives the lower one. Split the path
      // when the neck breaks so both detached shapes remain visible.
      const field = (x, y) => {
        const a = Math.hypot(x, y) - radius;
        const b = Math.hypot(x - distance, y) - radius;
        const blend = Math.max(smoothness - Math.abs(a - b), 0) / smoothness;
        return Math.min(a, b) - blend ** 3 * smoothness / 6;
      };

      const findTip = (insideX, outsideX) => {
        for (let step = 0; step < 16; step += 1) {
          const middleX = (insideX + outsideX) / 2;
          if (field(middleX, 0) < 0) insideX = middleX;
          else outsideX = middleX;
        }
        return (insideX + outsideX) / 2;
      };

      let upper = "";
      let lower = "";
      const samples = Math.ceil(distance) * 2;
      for (let i = 0; i <= samples; i += 1) {
        const x = distance * i / samples;
        const previousX = distance * (i - 1) / samples;
        const px = format(left + x);
        if (field(x, 0) >= 0) {
          if (upper) {
            const tipX = format(left + findTip(previousX, x));
            path += `${upper} L ${tipX} ${radius} ${lower} Z `;
          }
          upper = "";
          lower = "";
          continue;
        }
        let low = 0;
        let high = radius + smoothness / 6;
        for (let step = 0; step < 11; step += 1) {
          const y = (low + high) / 2;
          if (field(x, y) < 0) low = y;
          else high = y;
        }
        const height = (low + high) / 2;
        if (!upper) {
          const tipX = i === 0 ? px : format(left + findTip(x, previousX));
          upper = `M ${tipX} ${radius}`;
        }
        upper += ` L ${px} ${format(radius - height)}`;
        lower = `L ${px} ${format(radius + height)} ${lower}`;
      }
      if (upper) path += `${upper} ${lower} Z`;

      surface.style.clipPath = `path(nonzero, "${path}")`;
    };

    const measure = () => {
      const { width, height } = button.getBoundingClientRect();
      if (!width || !height) return;
      const styles = getComputedStyle(button);
      const overlap = parseFloat(styles.getPropertyValue("--overlap")) || 0;
      const travel = parseFloat(styles.getPropertyValue("--travel")) || 0;
      const radius = height / 2;
      const pillWidth = width - height + overlap;
      const left = pillWidth - radius;
      const pillPath = `M ${radius} 0 H ${left} A ${radius} ${radius} 0 0 1 ${left} ${height} H ${radius} A ${radius} ${radius} 0 0 1 ${radius} 0 Z`;
      geometry = { radius, left, right: width - radius, travel, pillPath };
      render();
    };

    const tick = (now) => {
      frame = 0;
      const progress = Math.min((now - started) / duration, 1);
      value = from + (target - from) * ease(progress);
      render();
      if (progress < 1) frame = requestAnimationFrame(tick);
    };

    const update = () => {
      if (matchMedia("(prefers-reduced-motion: reduce)").matches) return;
      const next = hovered || focused || pressed ? 1 : 0;
      if (next === target) return;
      cancelAnimationFrame(frame);
      frame = 0;
      from = value;
      target = next;
      duration = motion.duration * Math.abs(target - from);
      if (duration < 1) {
        value = target;
        render();
        return;
      }
      started = performance.now();
      frame = requestAnimationFrame(tick);
    };

    button.addEventListener("pointerenter", (event) => {
      if (event.pointerType === "touch") return;
      hovered = true;
      update();
    }, options);
    button.addEventListener("pointerleave", () => {
      hovered = false;
      pressed = false;
      update();
    }, options);
    button.addEventListener("focus", () => {
      focused = button.matches(":focus-visible");
      update();
    }, options);
    button.addEventListener("blur", () => {
      focused = false;
      update();
    }, options);
    button.addEventListener("pointerdown", (event) => {
      if (event.pointerType !== "touch") return;
      pressed = true;
      update();
    }, options);
    const release = () => {
      pressed = false;
      update();
    };
    window.addEventListener("pointerup", release, options);
    window.addEventListener("pointercancel", release, options);

    const observer = new ResizeObserver(measure);
    observer.observe(button);
    measure();
    button.button06Cleanup = () => {
      controller.abort();
      observer.disconnect();
      cancelAnimationFrame(frame);
    };
  });
}

document.addEventListener("DOMContentLoaded", () => button06());
