(() => {
  'use strict';
  // A progress line tied to the cut, as in the Electra Filmworks reel.
  const progress = one('.timeline span');
  function updateTime() {
    if (!film.duration || motion.matches) return;
    const amount = film.currentTime / film.duration;
    if (window.gsap) gsap.to(progress, { scaleX:amount, duration:amount < .04 ? 0 : .75, ease:'power2.out', overwrite:true });
    else progress.style.transform = 'scaleX('+amount+')';
  }
  film.addEventListener('timeupdate',updateTime);

  const feed = one('#all-reviews');
  let started = false;
  function openFeed() {
    feed.showModal();
    if (started) return;
    started = true;
    const widget = one('[data-elfsight-app-lazy]');
    const observer = new MutationObserver(()=>{
      const score = one('[aria-label^="Rating:"]',widget)?.getAttribute('aria-label')?.match(/^Rating: ([0-5](?:\.\d)?) out of 5/);
      const count = widget.textContent.match(/\((\d+)\)/);
      if (!score || !count) return;
      all('[data-score]').forEach(el=>el.textContent=score[1]+' on Google');
      all('[data-count]').forEach(el=>el.textContent=count[1]+' reviews');
      all('[data-score]').forEach(el=>{
        all('.stars svg',el.parentElement).forEach((star,i)=>{
          star.style.setProperty('--unfilled',Math.min(100,Math.max(0,(i+1-Number(score[1]))*100))+'%');
        });
      });
      observer.disconnect();
    });
    observer.observe(widget,{childList:true,subtree:true});
    addScript('https://elfsightcdn.com/platform.js');
  }
  all('[data-all-reviews]').forEach(button=>button.addEventListener('click',openFeed));
  one('.review-head button').addEventListener('click',()=>feed.close());
  feed.addEventListener('click',e=>{
    if (e.target!==feed) return;
    const rect = feed.getBoundingClientRect();
    if(e.clientX<rect.left || e.clientX>rect.right || e.clientY<rect.top || e.clientY>rect.bottom) feed.close();
  });

  // Directional masked lines adapted from Fluid Glass. Keep the quote
  // readable until someone steps through it, including on touch screens.
  const quotes = all('.quote');
  const reader = one('.quotes');
  let active = 0, change;
  function turn(direction){
    change?.progress(1);
    const previous = quotes[active];
    active = (active+direction+quotes.length)%quotes.length;
    const next = quotes[active];
    const height = reader.offsetHeight;
    previous.hidden = true;
    next.hidden = false;
    one('.counter').textContent = String(active+1).padStart(2,'0');
    if (motion.matches || !window.gsap || !window.SplitText) return;
    const newHeight = next.offsetHeight;
    const lines = SplitText.create(one('blockquote',next),{type:'lines', mask:'lines'});
    previous.setAttribute('aria-hidden','true');
    Object.assign(previous.style,{position:'absolute',inset:'0 0 auto',pointerEvents:'none'});
    previous.hidden = false;
    change = gsap.timeline({onComplete(){
      previous.hidden = true;
      previous.removeAttribute('aria-hidden');
      previous.removeAttribute('style');
      reader.style.height = '';
      lines.revert();
      one('figcaption',next).removeAttribute('style');
    }});
    change.to(previous,{opacity:0,duration:.26,ease:'power3.inOut'},0)
      .fromTo(reader,{height},{height:newHeight,duration:.52,ease:'power3.inOut'},0)
      .fromTo(lines.lines,{yPercent:direction*160},{yPercent:0,duration:.72,ease:'power3.out',stagger:direction*.065},.15)
      .fromTo(one('figcaption',next),{opacity:0,y:8},{opacity:1,y:0,duration:.42,ease:'power2.out'},.3);
  }
  all('.turn button').forEach((button,i)=>button.addEventListener('click',()=>turn(i?1:-1)));
  one('.reviews').addEventListener('keydown',e=>{
    if(!['ArrowRight','ArrowLeft'].includes(e.key))return;
    e.preventDefault();
    turn(e.key==='ArrowRight'?1:-1);
  });
  let start;
  reader.addEventListener('touchstart',e=>{start = e.touches[0]},{passive:true});
  reader.addEventListener('touchend',e=>{
    if(!start)return;
    const dx = e.changedTouches[0].clientX-start.clientX;
    const dy = e.changedTouches[0].clientY-start.clientY;
    if(Math.abs(dx)>45 && Math.abs(dx)>Math.abs(dy)*1.5)turn(dx<0?1:-1);
    start=null;
  });

  const pictures=all('[data-picture]');
  const panels=all('[data-step]');
  panels.forEach(panel=>panel.addEventListener('toggle',()=>{
    if (!panel.open) return;
    panels.forEach(other=>{ if(panel!==other) other.open=false; });
    pictures.forEach(p=>{
      const current=p.dataset.picture===panel.dataset.step;
      p.classList.toggle('current',current);
      p.setAttribute('aria-hidden',!current);
    });
  }));

  if(!window.gsap || !window.ScrollTrigger)return;
  gsap.registerPlugin(ScrollTrigger);
  gsap.matchMedia().add('(prefers-reduced-motion: no-preference)',()=>{
    gsap.from('.hero-body > *',{y:16,opacity:0,duration:.68,ease:'power3.out',stagger:.08,clearProps:'transform,opacity'});
    gsap.from('.interview',{y:36,clipPath:'inset(10% 0 0 0 round 12px)',duration:1.05,stagger:.12,ease:'power3.out',clearProps:'transform,clipPath',scrollTrigger:{trigger:'.voices',start:'top 92%',once:true}});
    gsap.fromTo('.sequence',{clipPath:'inset(0% 9% 0% 0%)'},{clipPath:'inset(0% 0% 0% 0%)',ease:'none',scrollTrigger:{trigger:'.process',start:'top 96%',end:'top 40%',scrub:.35}});
    gsap.fromTo('.photo-team img',{yPercent:-4},{yPercent:4,ease:'none',scrollTrigger:{trigger:'.photo-team',start:'top bottom',end:'bottom top',scrub:true}});
  });
})();
