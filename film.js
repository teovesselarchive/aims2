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

  // Adapted from Good Fella's process sequence. The photos, copy and
  // indicator use one index and the same boundaries in both directions.
  const process=one('#process'), walk=one('.walkthrough');
  const panels=all('[data-step]'), pictures=all('[data-picture]'), bars=all('.phase-meter i');
  const wide=matchMedia('(min-width:901px) and (min-height:660px) and (prefers-reduced-motion:no-preference)');
  const stageControls=panels.map(row=>one('button',row));
  const labels=stageControls.map(control=>{
    const label=document.createElement('span');
    label.className='phase-label';
    label.innerHTML=control.innerHTML;
    return label;
  });
  let activeStep=-1, frame=0, inView=false, seeking=null, settle;
  const stops=[0,1/6,.64,1];
  function showStep(index){
    if(activeStep===index)return;
    activeStep=index;
    panels.forEach((row,i)=>{
      const selected=i===index;
      row.classList.toggle('active',selected);
      const heading=stageControls[i];
      if(wide.matches) heading.setAttribute('aria-expanded',String(selected));
      else heading.removeAttribute('aria-expanded');
      one('p',row).setAttribute('aria-hidden',String(wide.matches&&!selected));
      pictures[i].setAttribute('aria-hidden',String(!selected));
      pictures[i].classList.toggle('current',selected);
      bars[i].classList.toggle('passed',i<=index);
    });
  }
  function position(){
    frame=0;
    if(!wide.matches)return;
    const rect=process.getBoundingClientRect();
    const distance=Math.max(1,rect.height-walk.offsetHeight);
    const amount=Math.min(1,Math.max(0,-rect.top/distance));
    if(seeking!==null){
      if(Math.abs(amount-seeking)>2/distance)return;
      seeking=null;
    }
    // A small buffer absorbs trackpad jitter at each changeover.
    if(activeStep>=0 && amount>=stops[activeStep]-.016 && amount<=stops[activeStep+1]+.016)return;
    showStep(amount<stops[1]?0:amount<stops[2]?1:2);
  }
  function queue(){if(wide.matches&&inView&&!frame)frame=requestAnimationFrame(position)}
  function cancelSeek(){
    if(seeking===null)return;
    clearTimeout(settle);
    seeking=null;
    queue();
  }
  function setMode(){
    cancelSeek();
    activeStep=-1;
    process.classList.toggle('tracking',wide.matches);
    panels.forEach((p,i)=>one('h3',p).replaceChildren(wide.matches?stageControls[i]:labels[i]));
    if(wide.matches)position();else showStep(0);
  }
  stageControls.forEach((control,i)=>control.addEventListener('click',()=>{
    if(!wide.matches || i===activeStep)return;
    const rect=process.getBoundingClientRect();
    const distance=rect.height-walk.offsetHeight;
    seeking=(stops[i]+stops[i+1])/2;
    showStep(i);
    clearTimeout(settle);
    settle=setTimeout(cancelSeek,950);
    // Inside the sticky interval there is no visible displacement. Move
    // straight to the chosen stage without playing the ones in between.
    const pinned=rect.top<=0 && rect.top>=-distance;
    window.scrollTo({top:scrollY+rect.top+seeking*distance,behavior:pinned?'instant':'smooth'});
    queue();
  }));
  if ('IntersectionObserver' in window){
    new IntersectionObserver(([hit])=>{inView=hit.isIntersecting;queue()},{rootMargin:'250px'}).observe(process);
  }else inView=true;
  setMode();
  wide.addEventListener('change',setMode);
  window.addEventListener('resize',queue);
  window.addEventListener('scroll',queue,{passive:true});
  for(const event of ['wheel','touchstart','keydown','pointerdown'])window.addEventListener(event,cancelSeek,{passive:true});
  window.addEventListener('pageshow',queue);

  // Three category buttons, with native disclosures and deep links from any page.
  const guide = one('#treatments'), categories=one('.categories',guide);
  const groups=all('.method-set',guide), tabs=all('button',categories);
  const stills=all('.guide-photo img',guide);
  function category(index){
    groups.forEach((set,i)=>{
      set.hidden=i!==index;
      tabs[i].setAttribute('aria-pressed',String(i===index));
      stills[i].classList.toggle('active',i===index);
      stills[i].setAttribute('aria-hidden',String(i!==index));
    });
    categories.style.setProperty('--shift',index*100+'%');
  }
  function focusMethod(hash,move){
    const target=document.getElementById(hash.slice(1));
    if(!target?.matches('.method'))return;
    category(groups.indexOf(target.parentElement));
    target.open=true;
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
  all('details',guide).forEach(row=>{
    one('summary',row).addEventListener('click',()=>{
      replace(row.open?'#treatments':'#'+row.id);
    });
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

    all('.guide-photo').forEach(image=>gsap.fromTo(image,{clipPath:'inset(13% 0% 0% 0% round 18px)'},{clipPath:'inset(0% 0% 0% 0% round 14px)',scrollTrigger:{trigger:image,start:'top 98%',end:'top 55%',scrub:.3}}));
    all('.rule').forEach(rule=>ScrollTrigger.create({trigger:rule,start:'top 96%',once:true,onEnter:()=>rule.classList.add('drawn')}));
    all('.rate').forEach((card,i)=>{
      gsap.from(card.children,{y:18,opacity:0,duration:.7,stagger:.055,delay:i*.065,clearProps:'transform,opacity',ease:'power3.out',scrollTrigger:{trigger:card,start:'top 93%',once:true}});
    });
    gsap.from('.accordion .item',{y:20,opacity:0,duration:.62,stagger:.075,clearProps:'transform,opacity',ease:'power3.out',scrollTrigger:{trigger:'.accordion',start:'top 94%',once:true}});
    // Open the last frame as the visitor reaches the booking link.
    const finish=gsap.timeline({defaults:{ease:'sine.inOut'},
      scrollTrigger:{trigger:'.closer',start:'top bottom',end:'center 61%',scrub:true}});
    finish.fromTo('.last-frame',{clipPath:'polygon(26% 0%, 85% 0%, 78% 100%, 19% 100%)'},
      {clipPath:'polygon(0% 0%, 100% 0%, 100% 100%, 0% 100%)'},0)
      .fromTo('.last-frame img',{scale:1.12},{scale:1},0)
      .fromTo('.closer .wrap',{y:24,opacity:0},{y:0,opacity:1,duration:.25},.17);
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
    // Use one reveal for the entire stage so the photos and panel move together.
    all('.process').forEach(panel=>{
      const gutter=ctx.conditions.mobile?3:5.2;
      gsap.fromTo(panel,{clipPath:'inset(30px '+gutter+'% 0px '+gutter+'% round 24px)'},
        {clipPath:'inset(0px 0% 0px 0% round 0px)',ease:'none',
        scrollTrigger:{trigger:panel,start:'top bottom',end:'top 64%',scrub:true}});
    });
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
