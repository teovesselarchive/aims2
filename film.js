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
  let currentReview=0, rotation=0, inFrame=false, touching=false;
  quotes.forEach((item,i)=>{
    item.hidden=false;
    item.setAttribute('aria-hidden',String(i!==0));
  });
  const paused = () => motionPaused() || document.hidden || !inFrame ||
    touching || carousel.querySelector(':focus-visible') || !!one('dialog[open]');
  function scheduleReview(){
    clearTimeout(rotation);
    reader.setAttribute('aria-live',paused()?'polite':'off');
    if (paused() || quotes.length<2) return;
    rotation=setTimeout(()=>{ if(!paused()) turn(1); },6000);
  }
  function turn(direction){
    quotes[currentReview].setAttribute('aria-hidden','true');
    currentReview=(currentReview+direction+quotes.length)%quotes.length;
    quotes[currentReview].setAttribute('aria-hidden','false');
    scheduleReview();
  }
  all('.turn',carousel).forEach((button,i)=>button.addEventListener('click',()=>turn(i?1:-1)));
  carousel.addEventListener('keydown',e=>{
    if(!['ArrowRight','ArrowLeft'].includes(e.key))return;
    e.preventDefault();
    turn(e.key==='ArrowRight'?1:-1);
  });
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
      const visible=entry.intersectionRatio>=.25;
      if(visible===inFrame)return;
      inFrame=visible;
      scheduleReview();
    },{threshold:[0,.25]}).observe(carousel);
  }else{inFrame=true;scheduleReview()}

  // First visit. The whole story is readable from the first paint.
  // Only run one shot at a time and leave each poster in place on slow connections.
  const takes=all('.take video'), inView=new Set();
  let current=null;
  function playVisible(index=0) {
    const stop=motionPaused() || document.hidden || economyMode();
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
    navigator.connection?.addEventListener?.('change',()=>playVisible());
    document.addEventListener('visibilitychange',()=>playVisible());
    document.addEventListener('aimsmotion',()=>playVisible());
    motion.addEventListener('change',()=>playVisible());
  }

  // Ticker links still land on the specific treatment, even from another page.
  function showTreatment(){
    if(!location.hash.startsWith('#tech-'))return;
    const target=document.getElementById(location.hash.slice(1));
    if(!target?.matches('#treatments details.method'))return;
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
  // Keep the phone layout light. Load only wide-screen parallax dependencies
  // in execution order, without delaying booking, videos or reviews.
  const wide=matchMedia('(min-width:821px) and (prefers-reduced-motion:no-preference)');
  const scripts=document.currentScript.dataset.wideMotion.split(' ');
  let startedWide=false;
  function enableWide(){
    if(!wide.matches||startedWide||economyMode())return;
    startedWide=true;
    Promise.all(scripts.map(url=>new Promise(resolve=>{
      const s=document.createElement('script');
      s.async=false;s.src=url;s.onload=s.onerror=resolve;document.head.appendChild(s);
    }))).then(animateWide);
  }
  wide.addEventListener('change',enableWide);
  enableWide();
  function animateWide(){
    if(!window.gsap || !window.ScrollTrigger)return;
    gsap.registerPlugin(ScrollTrigger);
    gsap.matchMedia().add(wide.media,()=>{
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
      gsap.fromTo('.followup',{y:26},{y:0,ease:'none',scrollTrigger:{trigger:'.followup',start:'top bottom',end:'top 72%',scrub:.18}});
      gsap.from('.accordion .item',{y:20,opacity:0,duration:.62,stagger:.075,clearProps:'transform,opacity',ease:'power3.out',scrollTrigger:{trigger:'.accordion',start:'top 94%',once:true}});
      gsap.fromTo('.last-frame img',{scale:1.1},{scale:1,ease:'none',
        scrollTrigger:{trigger:'.closer',start:'top bottom',end:'center center',scrub:.25}});
      gsap.from('.closer .wrap > *',{opacity:.3,y:26,duration:.82,stagger:.095,ease:'power3.out',
        clearProps:'opacity,transform',scrollTrigger:{trigger:'.closer h2',start:'top 96%',once:true}});
    });
    document.fonts.ready.then(()=>{
      gsap.matchMedia().add(wide.media,()=>{
      // The Rejouice pricing title and line reveals, retimed for short AIMS headings.
      if(window.SplitText){
        all('#rates-title,.faq-heading h2').forEach(title=>{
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
    gsap.matchMedia().add(wide.media,sectionTransition01);
    if('ResizeObserver' in window){
      let scheduled;
      const resize=new ResizeObserver(()=>{
        if(!wide.matches)return;
        clearTimeout(scheduled);
        scheduled=setTimeout(()=>ScrollTrigger.refresh(),140);
      });
      all('.concerns,.accordion,.methods,.social-proof,.process').forEach(el=>resize.observe(el));
    }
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
