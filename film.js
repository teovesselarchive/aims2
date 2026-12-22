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
  let currentReview=0, rotation=0, inFrame=false, overText=false, touching=false;
  quotes.forEach((item,i)=>{
    item.hidden=false;
    item.setAttribute('aria-hidden',String(i!==0));
  });
  const paused = () => motionPaused() || document.hidden || !inFrame ||
    overText || touching || carousel.contains(document.activeElement) || !!one('dialog[open]');
  function scheduleReview(){
    clearTimeout(rotation);
    reader.setAttribute('aria-live',paused()?'polite':'off');
    if (paused() || quotes.length<2) return;
    rotation=setTimeout(()=>{ if(!paused()) turn(1); },9000);
  }
  function turn(direction){
    quotes[currentReview].setAttribute('aria-hidden','true');
    currentReview=(currentReview+direction+quotes.length)%quotes.length;
    quotes[currentReview].setAttribute('aria-hidden','false');
    one('.counter',carousel).textContent=String(currentReview+1).padStart(2,'0');
    scheduleReview();
  }
  all('.turn button',carousel).forEach((button,i)=>button.addEventListener('click',()=>turn(i?1:-1)));
  carousel.addEventListener('keydown',e=>{
    if(!['ArrowRight','ArrowLeft'].includes(e.key))return;
    e.preventDefault();
    turn(e.key==='ArrowRight'?1:-1);
  });
  carousel.addEventListener('pointerenter',e=>{
    if(e.pointerType==='mouse'){overText=true;scheduleReview()}
  });
  carousel.addEventListener('pointerleave',()=>{overText=false;scheduleReview()});
  carousel.addEventListener('focusin',scheduleReview);
  carousel.addEventListener('focusout',()=>queueMicrotask(scheduleReview));
  let start;
  reader.addEventListener('touchstart',e=>{
    start=e.touches[0];touching=true;scheduleReview();
  },{passive:true});
  reader.addEventListener('touchend',e=>{
    if(!start)return;
    const dx=e.changedTouches[0].clientX-start.clientX;
    const dy=e.changedTouches[0].clientY-start.clientY;
    if(Math.abs(dx)>45 && Math.abs(dx)>Math.abs(dy)*1.5)turn(dx<0?1:-1);
    start=null;touching=false;scheduleReview();
  });
  reader.addEventListener('touchcancel',()=>{start=null;touching=false;scheduleReview()});
  motion.addEventListener('change',scheduleReview);
  document.addEventListener('aimsmotion',scheduleReview);
  document.addEventListener('visibilitychange',scheduleReview);
  window.addEventListener('pagehide',()=>clearTimeout(rotation));
  window.addEventListener('pageshow',scheduleReview);
  const modalObserver = new MutationObserver(scheduleReview);
  all('dialog').forEach(el=>modalObserver.observe(el,{attributes:true,attributeFilter:['open']}));
  if('IntersectionObserver' in window){
    new IntersectionObserver(([entry])=>{
      inFrame=entry.intersectionRatio>=.45;
      scheduleReview();
    },{threshold:[0,.45]}).observe(carousel);
  }else{inFrame=true;scheduleReview()}

  // First visit. The whole story is readable from the first paint.
  // Only run one shot at a time and leave each poster in place on slow connections.
  const takes=all('.take video'), inView=new Set();
  let current=null;
  function playVisible(index=0) {
    const stop=motionPaused() || document.hidden || navigator.connection?.saveData;
    if(!stop && current && inView.has(current))return;
    let active=null;
    if(!stop){
      for(let k=0;k<takes.length;k++){
        const candidate=takes[(k+index)%takes.length];
        if(inView.has(candidate) && !candidate.error){active=candidate;break}
      }
    }
    if(current && current!==active){
      current.pause();
      current.classList.remove('playing');
    }
    current=active;
    if(!active)return;
    if(!active.hasAttribute('src')) active.src=active.dataset.loop;
    active.muted=true;
    active.play().catch(()=>{ if(active===current)active.classList.remove('playing') });
  }
  if('IntersectionObserver' in window){
    const frames=new IntersectionObserver(entries=>{
      for(const {target,isIntersecting,intersectionRatio} of entries){
        if(isIntersecting)target.closest('.moment').classList.add('arrived');
        if(intersectionRatio>.3)inView.add(target);
        else inView.delete(target);
      }
      playVisible();
    },{threshold:[0,.31,.65]});
    takes.forEach((take,i)=>{
      frames.observe(take);
      take.addEventListener('playing',()=>{if(current===take)take.classList.add('playing')});
      for(const event of ['ended','error'])take.addEventListener(event,()=>{
        if(current!==take)return;
        current=null;
        if(inView.size>1||event==='error')take.classList.remove('playing');
        playVisible(i+1);
      });
    });
    document.addEventListener('visibilitychange',()=>playVisible());
    document.addEventListener('aimsmotion',()=>playVisible());
    motion.addEventListener('change',()=>playVisible());
  }

  // Three category buttons, with native disclosures and deep links from any page.
  const guide = one('#treatments'), categories=one('.categories',guide);
  const groups=all('.method-set',guide), tabs=all('button',categories);
  const wide=matchMedia('(min-width:901px)');
  const pointer=matchMedia('(hover:hover) and (pointer:fine)');
  function show(row){
    for(const sibling of all('details',row.parentElement)){
      if(sibling!==row && sibling.open)sibling.open=false;
    }
    row.open=true;
  }
  function category(index){
    groups.forEach((set,i)=>{
      set.hidden=i!==index;
      tabs[i].setAttribute('aria-pressed',String(i===index));
      if(i===index && !one('details[open]',set))show(one('details',set));
    });
    categories.style.setProperty('--shift',index*100+'%');
  }
  function focusMethod(hash,move){
    const target=document.getElementById(hash.slice(1));
    if(!target?.matches('.method'))return;
    category(groups.indexOf(target.parentElement));
    show(target);
    if(!move)return;
    const copy=one('.guide-copy');
    const top=Math.min(copy.getBoundingClientRect().top, target.getBoundingClientRect().top);
    const enough=target.getBoundingClientRect().bottom-top+125 < innerHeight;
    (enough?copy:target).scrollIntoView({behavior:'instant',block:'start'});
    one('summary',target).focus({preventScroll:true});
  }
  categories.hidden=false;
  category(0);
  guide.classList.add('ready');
  const replace=(hash)=>history.replaceState(history.state,'',hash);
  tabs.forEach((action,i)=>action.addEventListener('click',()=>{
    category(i);
    const selected=one('details[open]',groups[i])||one('details',groups[i]);
    selected.open=true;
    replace('#'+selected.id);
  }));
  let hoverTimer;
  all('details',guide).forEach(row=>{
    const summary=one('summary',row);
    summary.addEventListener('pointerenter',e=>{
      if(wide.matches && pointer.matches && e.pointerType==='mouse'){
        clearTimeout(hoverTimer);
        hoverTimer=setTimeout(()=>show(row),95);
      }
    });
    summary.addEventListener('pointerleave',()=>clearTimeout(hoverTimer));
    summary.addEventListener('focus',()=>{
      if(wide.matches && summary.matches(':focus-visible'))show(row);
    });
    summary.addEventListener('click',e=>{
      e.preventDefault();
      clearTimeout(hoverTimer);
      if(!wide.matches && row.open){
        row.open=false;
        replace('#treatments');
        return;
      }
      show(row);
      replace('#'+row.id);
      if(!wide.matches && summary.getBoundingClientRect().top<95){
        row.scrollIntoView({block:'start',behavior:'instant'});
      }
    });
  });
  wide.addEventListener('change',()=>{
    if(wide.matches)category(groups.findIndex(g=>!g.hidden));
  });
  document.addEventListener('click',e=>{
    const a=e.target.closest('a[href^="#tech-"]');
    if(!a||e.defaultPrevented||e.metaKey||e.shiftKey||e.ctrlKey||e.altKey||e.button!==0)return;
    e.preventDefault();
    if(location.hash!==a.hash)history.pushState(history.state,'',a.hash);
    focusMethod(a.hash,true);
  });
  window.addEventListener('hashchange',()=>focusMethod(location.hash,true));
  if(location.hash.startsWith('#tech-')){
    focusMethod(location.hash,false);
    document.fonts.ready.then(()=>requestAnimationFrame(()=>focusMethod(location.hash,true)));
  }
  if(!window.gsap || !window.ScrollTrigger)return;
  gsap.registerPlugin(ScrollTrigger);
  gsap.matchMedia().add('(prefers-reduced-motion: no-preference)',()=>{
    gsap.from('.hero-body > *',{y:12,opacity:.8,duration:.5,ease:'power3.out',stagger:.08,clearProps:'transform,opacity'});
    // Spyker Cars' native-scroll frame recession, with the rounded crop
    // from Scout Motors. The hero keeps its full height in document flow.
    gsap.fromTo('#treatment',{yPercent:0},{yPercent:16,ease:'none',
      scrollTrigger:{trigger:'.opening',start:'top top',end:'bottom top',scrub:.15}});
    gsap.fromTo('.opening',{scale:1,borderRadius:0},{scale:.8,borderRadius:24,
      ease:'none',transformOrigin:'center center',
      scrollTrigger:{trigger:'.opening',start:'40% top',end:'bottom top',scrub:.15}});
    all('.interview').forEach((shot,i)=>{
      gsap.fromTo(shot,{yPercent:i?9:4},{yPercent:i?-6:-2,ease:'none',
        scrollTrigger:{trigger:shot,start:'top bottom',end:'bottom top',scrub:true}});
    });
    gsap.fromTo('.detail-shot',{yPercent:10},{yPercent:-9,ease:'none',
      scrollTrigger:{trigger:'.help',start:'top bottom',end:'bottom top',scrub:true}});
    gsap.fromTo('.photo-team img',{yPercent:-4},{yPercent:4,ease:'none',scrollTrigger:{trigger:'.photo-team',start:'top bottom',end:'bottom top',scrub:true}});

    // Let the pricing scene widen within natural scroll. The cream sheet
    // arrives over the photo independently, with both links in normal flow.
    const price=gsap.timeline({defaults:{ease:'none'},
      scrollTrigger:{trigger:'.new-rate',start:'top bottom',end:'top 48%',scrub:.18}});
    price.fromTo('.new-rate',{clipPath:'inset(0% 8% 0% 8% round 24px)'},
      {clipPath:'inset(0% 0% 0% 0% round 0px)'},0)
      .fromTo('.price-scene img',{scale:1.09},{scale:1},0);
    gsap.fromTo('.followup',{y:0},{y:-26,ease:'none',scrollTrigger:{trigger:'.followup',start:'top bottom',end:'top 72%',scrub:.18}});
    gsap.from('.accordion .item',{y:20,opacity:0,duration:.62,stagger:.075,clearProps:'transform,opacity',ease:'power3.out',scrollTrigger:{trigger:'.accordion',start:'top 94%',once:true}});
    gsap.fromTo('.last-frame img',{scale:1.1},{scale:1,ease:'none',
      scrollTrigger:{trigger:'.closer',start:'top bottom',end:'center center',scrub:.25}});
    gsap.from('.closer .wrap > *',{opacity:.3,y:26,duration:.82,stagger:.095,ease:'power3.out',
      clearProps:'opacity,transform',scrollTrigger:{trigger:'.closer h2',start:'top 96%',once:true}});
  });
  document.fonts.ready.then(()=>{
    gsap.matchMedia().add('(prefers-reduced-motion: no-preference)',()=>{
    // The Rejouice pricing title and line reveals, retimed for short AIMS headings.
    if(window.SplitText){
      all('#rates-title,#treatment-title,.faq-heading h2').forEach(title=>{
        if(title.getBoundingClientRect().bottom<0)return;
        const split=SplitText.create(title,{type:'lines,chars',linesClass:'rate-line',charsClass:'rate-char',mask:'lines'});
        const timeline=gsap.timeline({
          defaults:{ease:'expo.out',duration:1.05},
          scrollTrigger:{trigger:title,start:'top 92%',once:true},
          onComplete:()=>split.revert()
        });
        timeline.set(split.chars,{rotateX:90,rotateY:-5,yPercent:100,transformOrigin:'bottom'})
          .to(split.chars,{rotateX:0,rotateY:0,stagger:.024},0)
          .to(split.chars,{yPercent:0,stagger:.016},0);
      });
    }

    });
    ScrollTrigger.refresh();
  });
  const transitions=gsap.matchMedia();
  transitions.add({desktop:'(min-width:821px)',mobile:'(max-width:820px)',motionOK:'(prefers-reduced-motion:no-preference)'},ctx=>{
    if (!ctx.conditions.motionOK)return;
    // Keep natural document flow on phones, with a shorter distance and no pins.
    for (const section of all('[data-st-01]')) {
      const wide=Number(section.dataset.stWide||section.dataset.stY);
      section.dataset.stWide=wide;
      section.dataset.stY=String(ctx.conditions.mobile?Math.round(wide*.3):wide);
    }
    sectionTransition01();
  });
  if('ResizeObserver' in window){
    let scheduled;
    const resize=new ResizeObserver(()=>{
      clearTimeout(scheduled);
      scheduled=setTimeout(()=>ScrollTrigger.refresh(),140);
    });
    all('.concerns,.accordion,.methods,.social-proof,.process').forEach(el=>resize.observe(el));
  }

  // Details Parallax Transition. AIMS uses adjacent parallax sections
  // with no overlay or pinned scrolling.
  function sectionTransition01() {
    all('[data-st-01="parallax"]').forEach(section=>{
      const nextSection=section.nextElementSibling;
      if(!nextSection)return;
      const scrollTrigger={
        trigger:nextSection,
        start:'top bottom',
        end:'top top',
        scrub:true,
        invalidateOnRefresh:true
      };
      gsap.fromTo(section,{y:0},{y:Number(section.dataset.stY),ease:'none',force3D:true,scrollTrigger});
    });
  }
})();
