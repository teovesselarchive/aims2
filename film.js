(() => {
  'use strict';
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

  // Keep the review footprint steady even when a longer quote comes in.
  const carousel = one('.reviews');
  const quotes = all('.quote',carousel), reader=one('.quotes',carousel);
  const reviewDelay=5000;
  let currentReview=0, rotation=0, inFrame=false, start=null;
  quotes.forEach((item,i)=>{
    item.hidden=false;
    item.setAttribute('aria-hidden',String(i!==0));
  });
  const paused = () => motionPaused() || document.hidden || !inFrame ||
    start || carousel.querySelector(':focus-visible') || !!one('dialog[open],[data-navigation-03][data-open=true]');
  function scheduleReview(){
    clearTimeout(rotation);
    const hold=paused();
    reader.setAttribute('aria-live',hold?'polite':'off');
    if (hold || quotes.length<2) return;
    rotation=setTimeout(()=>{
      if(paused())scheduleReview();
      else turn(1);
    },reviewDelay);
  }
  function turn(direction){
    // Only the outgoing quote and its replacement animate, even on rapid taps.
    one('.leaving',reader)?.classList.remove('leaving');
    if(motionPaused())delete reader.dataset.direction;
    else{
      reader.dataset.direction=direction<0?'previous':'next';
      quotes[currentReview].classList.add('leaving');
    }
    quotes[currentReview].setAttribute('aria-hidden','true');
    currentReview=(currentReview+direction+quotes.length)%quotes.length;
    quotes[currentReview].setAttribute('aria-hidden','false');
    scheduleReview();
  }
  reader.addEventListener('animationend',e=>{
    if(e.animationName==='review-out')e.target.classList.remove('leaving');
  });
  all('.turn',carousel).forEach((button,i)=>button.addEventListener('click',()=>turn(i?1:-1)));
  carousel.addEventListener('keydown',e=>{
    if(!['ArrowRight','ArrowLeft'].includes(e.key))return;
    e.preventDefault();
    turn(e.key==='ArrowRight'?1:-1);
  });
  carousel.addEventListener('focusin',scheduleReview);
  carousel.addEventListener('focusout',()=>queueMicrotask(scheduleReview));
  function resumeReviews(){
    start=null;
    scheduleReview();
  }
  reader.addEventListener('touchstart',e=>{
    start=e.touches.length===1?e.touches[0]:null;
    scheduleReview();
  },{passive:true});
  reader.addEventListener('touchend',e=>{
    const origin=start;
    start=null;
    if(!origin || !e.changedTouches.length)return scheduleReview();
    const dx=e.changedTouches[0].clientX-origin.clientX;
    const dy=e.changedTouches[0].clientY-origin.clientY;
    if(Math.abs(dx)>40 && Math.abs(dx)>Math.abs(dy)*1.5)turn(dx<0?1:-1);
    else scheduleReview();
  },{passive:true});
  reader.addEventListener('touchcancel',resumeReviews);
  motion.addEventListener('change',scheduleReview);
  document.addEventListener('aimsmotion',scheduleReview);
  document.addEventListener('visibilitychange',resumeReviews);
  window.addEventListener('pagehide',()=>clearTimeout(rotation));
  window.addEventListener('pageshow',resumeReviews);
  const modalObserver = new MutationObserver(scheduleReview);
  all('dialog,[data-navigation-03]').forEach(el=>modalObserver.observe(el,{attributes:true,attributeFilter:['open','data-open']}));
  if('IntersectionObserver' in window){
    new IntersectionObserver(entries=>{
      // Fast scrolling can batch an exit and an entry in the same callback.
      const visible=entries[entries.length-1].isIntersecting;
      if(visible===inFrame)return;
      inFrame=visible;
      resumeReviews();
    }).observe(reader);
  }else{inFrame=true;scheduleReview()}

  // First visit. Touch devices only use the matching picture for each step.
  // Install video observers and listeners only on eligible desktop layouts.
  if(!navigator.maxTouchPoints && 'IntersectionObserver' in window){
    const desktop=matchMedia('(min-width:821px) and (hover:hover) and (pointer:fine) and (prefers-reduced-motion:no-preference)');
    const coarse=matchMedia('(any-pointer:coarse)');
    const eligible=()=>desktop.matches && !coarse.matches && !economyMode();
    let cleanup;
    function configure(){
      if(!eligible()){
        cleanup?.();
        cleanup=null;
      }else if(!cleanup)cleanup=watchSteps();
    }
    function watchSteps(){
      const takes=all('.take video');
      const visible=new Set(), controller=new AbortController();
      const {signal}=controller;
      let current=null;
      function sync(index=0){
        if(signal.aborted)return;
        // Only cards with most of their footage in view participate in the
        // loop. A lone visible card repeats until another enters the frame.
        let next=null;
        if(eligible() && !mediaBlocked()){
          if(current && visible.has(current) && !current.error)return;
          for(let k=0;k<takes.length;k++){
            const take=takes[(k+index)%takes.length];
            if(visible.has(take) && !take.error){next=take;break}
          }
        }
        if(current){
          current.pause();
          if(current!==next)current.classList.remove('playing');
        }
        current=next;
        if(!next)return;
        next.muted=true;
        if(!next.hasAttribute('src'))next.src=next.dataset.loop;
        next.play().catch(()=>{if(current===next)next.classList.remove('playing')});
      }
      const frames=new IntersectionObserver(entries=>{
        if(signal.aborted)return;
        for(const {target,isIntersecting,intersectionRatio} of entries){
          if(isIntersecting && !motionPaused())target.closest('.moment').classList.add('arrived');
          if(intersectionRatio>=.5)visible.add(target);
          else visible.delete(target);
        }
        sync();
      },{threshold:[0,.5]});
      takes.forEach((take,i)=>{
        frames.observe(take);
        take.addEventListener('playing',()=>{if(current===take)take.classList.add('playing')},{signal});
        for(const event of ['ended','error'])take.addEventListener(event,()=>{
          if(current!==take)return;
          if(event==='error')visible.delete(take);
          current=null;
          if(visible.size!==1 || event==='error')take.classList.remove('playing');
          sync(i+1);
        },{signal});
      });
      for(const name of ['visibilitychange','aimsmotion','aimsvisibility']){
        document.addEventListener(name,()=>sync(),{signal});
      }
      return ()=>{
        frames.disconnect();
        controller.abort();
        for(const take of takes){
          if(!take.hasAttribute('src'))continue;
          take.pause();
          take.classList.remove('playing');
          take.removeAttribute('src');
          take.load();
        }
      };
    }
    desktop.addEventListener('change',configure);
    coarse.addEventListener('change',configure);
    navigator.connection?.addEventListener?.('change',configure);
    configure();
  }

  // Keep all methods accessible in the absence of JS. On phones use grouped disclosures.
  const smallGuide=matchMedia('(max-width:820px)');
  const families=all('.method-family').map(node=>{
    const title=one('h3 span',node);
    const button=one('h3 button',node);
    const list=document.getElementById(button.getAttribute('aria-controls'));
    function show(open){
      list.hidden=!open;
      button.setAttribute('aria-expanded',String(open));
    }
    button.addEventListener('click',()=>show(list.hidden));
    return {title,button,list,show};
  });
  function fitGuide(){
    families.forEach(({title,button,list,show})=>{
      title.hidden=smallGuide.matches;
      button.hidden=!smallGuide.matches;
      show(!smallGuide.matches || !!one('details[open]',list));
    });
  }
  smallGuide.addEventListener('change',fitGuide);
  fitGuide();

  // Ticker links still land on the specific treatment, even from another page.
  function showTreatment(){
    if(!location.hash.startsWith('#tech-'))return;
    const target=document.getElementById(location.hash.slice(1));
    if(!target?.matches('#treatments details.method'))return;
    families.find(f=>f.list.contains(target))?.show(true);
    target.open=true;
    one('summary',target).focus({preventScroll:true});
    target.scrollIntoView({block:'start',behavior:'instant'});
  }
  document.addEventListener('click',e=>{
    const a=e.target.closest('a[href^="#tech-"]');
    if(!a||e.defaultPrevented||e.metaKey||e.shiftKey||e.ctrlKey||e.altKey||e.button!==0)return;
    e.preventDefault();
    if(location.hash!==a.hash)history.pushState(history.state,'',a.hash);
    showTreatment();
  });
  window.addEventListener('hashchange',showTreatment);
  if(location.hash.startsWith('#tech-'))document.fonts.ready.then(()=>requestAnimationFrame(showTreatment));

  // Native view timelines keep the desktop depth effects tied to scroll.
  // Only move layers. No per-frame geometry reads, clip paths or image zooms.
  if (!('ViewTimeline' in window) || !Element.prototype.animate) return;
  const wide=matchMedia('(min-width:821px) and (pointer:fine) and (prefers-reduced-motion:no-preference)');
  const effects=[];
  function setDepth(){
    const enabled=wide.matches && !motionPaused() && !economyMode();
    if(!enabled){
      for(const effect of effects)effect.cancel();
      effects.length=0;
      return;
    }
    if(effects.length)return;
    function move(element,subject,from,to,rangeStart='cover 0%',rangeEnd='cover 100%'){
      if(!element || !subject)return;
      effects.push(element.animate(
        {transform:[from,to]},
        {timeline:new ViewTimeline({subject,inset:'0px'}),rangeStart,rangeEnd,duration:'auto',fill:'both'}
      ));
    }
    const hero=one('.opening');
    move(hero,hero,'scale(1)','scale(.92)','exit 38%','exit 100%');
    move(film,hero,'translateY(0)','translateY(10%)','exit 0%','exit 100%');
    all('.interview').forEach((card,i)=>{
      move(card,card,i?'translateY(6%)':'translateY(3%)',i?'translateY(-4%)':'translateY(-2%)');
    });
    move(one('.detail-shot'),one('.help'),'translateY(7%)','translateY(-6%)');
    move(one('.photo-team img'),one('.photo-team'),'translateY(-3%)','translateY(3%)');
    const price=one('.new-rate');
    move(price,price,'scale(.95)','scale(1)','entry 0%','entry 65%');
    const follow=one('.followup');
    move(follow,follow,'translateY(20px)','translateY(0)','entry 0%','entry 70%');
  }
  wide.addEventListener('change',setDepth);
  document.addEventListener('aimsmotion',setDepth);
  navigator.connection?.addEventListener?.('change',setDepth);
  setDepth();
})();
