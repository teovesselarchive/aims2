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


  // The banner and on-page index share the same deep-linked descriptions.
  const guide=one('#treatments');
  const methods=all('[data-method]');
  const notes=all('.method-note');
  function choose(key){
    const target=notes.find(n=>n.id===key);
    if(!target) return;
    for(const a of methods){
      if (a.getAttribute('aria-controls')===key) a.setAttribute('aria-current','true');
      else a.removeAttribute('aria-current');
    }
    for(const note of notes){
      note.classList.toggle('active',note===target);
      note.setAttribute('aria-hidden',String(note!==target));
    }
  }
  function showMethod(key,scroll){
    choose(key);
    if (scroll) guide.scrollIntoView({block:guide.offsetHeight>innerHeight-85?'start':'center',behavior:motion.matches?'instant':'smooth'});
  }
  const methodHash=()=>location.hash.startsWith('#tech-')&&notes.some(n=>location.hash==='#'+n.id);
  choose(methodHash()?location.hash.slice(1):notes[0].id);
  guide.classList.add('ready');
  document.addEventListener('click',e=>{
    const link=e.target.closest('a[href^="#tech-"]');
    if(!link||e.defaultPrevented||e.metaKey||e.shiftKey||e.ctrlKey||e.altKey||e.button!==0)return;
    e.preventDefault();
    const fromBanner=!!link.closest('.announce');
    const key=link.hash.slice(1);
    if (location.hash!==link.hash) history[fromBanner?'pushState':'replaceState'](history.state,'',link.hash);
    if(fromBanner && e.detail===0) one('.method-index a[aria-controls="'+key+'"]').focus({preventScroll:true});
    showMethod(key,fromBanner || one('.notes').getBoundingClientRect().bottom>innerHeight);
  });
  window.addEventListener('hashchange',()=>{if(methodHash())showMethod(location.hash.slice(1),true)});
  if(methodHash())window.addEventListener('load',()=>{
    guide.scrollIntoView({behavior:'instant',block:guide.offsetHeight>innerHeight-85?'start':'center'});
  },{once:true});
  // Changing length should update both the quote and the guide. The calendar
  // takes its own selection, so no guessed provider parameters are passed to it.
  const controls=all('[data-length]');
  const total=one('[data-total]');
  const length=one('[data-duration]');
  const returnLink=one('.return-rate .button-01');
  controls.forEach((control,i)=>control.addEventListener('click',()=>{
    if(control.getAttribute('aria-pressed')==='true')return;
    controls.forEach(btn=>btn.setAttribute('aria-pressed',String(btn===control)));
    const minutes=control.dataset.length;
    returnLink.setAttribute('href','appointments/?visit=returning&minutes='+minutes);
    const oldPrice=total.textContent;
    const newPrice='$'+control.dataset.amount;
    total.textContent=newPrice;
    length.textContent=minutes+' minutes';
    if(motion.matches || !window.gsap)return;
    const dir=i?1:-1;
    const currency=document.createTextNode('$');
    total.replaceChildren(currency);
    for(let j=1;j<newPrice.length;j++){
      if(newPrice[j]===oldPrice[j]){
        total.append(newPrice[j]);continue;
      }
      const wheel=document.createElement('span');
      wheel.className='wheel';
      const digit=document.createElement('b');
      digit.textContent=newPrice[j];
      wheel.appendChild(digit);
      total.appendChild(wheel);
      gsap.fromTo(digit,{yPercent:65*dir,opacity:0},{yPercent:0,opacity:1,duration:.49,ease:'power3.out',delay:.045*(j-2)});
    }
    gsap.fromTo(length,{opacity:0,y:8*dir},{opacity:1,y:0,duration:.36,ease:'power2.out',overwrite:true});
  }));
  if(!window.gsap || !window.ScrollTrigger)return;
  gsap.registerPlugin(ScrollTrigger);
  gsap.matchMedia().add('(prefers-reduced-motion: no-preference)',()=>{
    gsap.from('.hero-body > *',{y:16,opacity:0,duration:.68,ease:'power3.out',stagger:.08,clearProps:'transform,opacity'});
    gsap.from('.interview',{y:36,clipPath:'inset(10% 0 0 0 round 12px)',duration:1.05,stagger:.12,ease:'power3.out',clearProps:'transform,clipPath',scrollTrigger:{trigger:'.voices',start:'top 92%',once:true}});
    gsap.fromTo('.sequence',{clipPath:'inset(0% 9% 0% 0%)'},{clipPath:'inset(0% 0% 0% 0%)',ease:'none',scrollTrigger:{trigger:'.process',start:'top 96%',end:'top 40%',scrub:.35}});
    gsap.fromTo('.photo-team img',{yPercent:-4},{yPercent:4,ease:'none',scrollTrigger:{trigger:'.photo-team',start:'top bottom',end:'bottom top',scrub:true}});

    // The Rejouice pricing title and line reveals, retimed for short AIMS headings.
    if(window.SplitText){
      all('#rates-title,#treatment-title,.faq-heading h2').forEach(title=>{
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
    all('.rule').forEach(rule=>ScrollTrigger.create({trigger:rule,start:'top 96%',once:true,onEnter:()=>rule.classList.add('drawn')}));
    all('.rate').forEach((card,i)=>{
      gsap.from(card.children,{y:18,opacity:0,duration:.7,stagger:.055,delay:i*.065,clearProps:'transform,opacity',ease:'power3.out',scrollTrigger:{trigger:card,start:'top 93%',once:true}});
    });
    gsap.from('.accordion .item',{y:20,opacity:0,duration:.62,stagger:.075,clearProps:'transform,opacity',ease:'power3.out',scrollTrigger:{trigger:'.accordion',start:'top 94%',once:true}});
    gsap.from('.closer .wrap',{y:36,duration:.9,opacity:0,ease:'power3.out',clearProps:'transform,opacity',scrollTrigger:{trigger:'.closer',start:'top 91%',once:true}});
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
    sectionTransition01({mobile:{strategy:'same'}});
  });
  if('ResizeObserver' in window){
    let scheduled;
    const resize=new ResizeObserver(()=>{
      clearTimeout(scheduled);
      scheduled=setTimeout(()=>ScrollTrigger.refresh(),140);
    });
    all('.steps,.concerns,.accordion,.methods,.social-proof').forEach(el=>resize.observe(el));
  }

  // Details Parallax Transition. AIMS uses adjacent parallax sections
  // with no overlay or pinned scrolling.
  function sectionTransition01(scopeOrConfig = document, maybeConfig = {}) {
  const DEFAULT_CONFIG = {
    parallaxY: 400,
    revealY: 0,
    overlayColor: "black",
    mobile: {
      breakpoint: 768,
      strategy: "simplify",
    },
  };

  const isScope = (value) => value instanceof Element || value instanceof Document;

  const getConfig = (overrides = {}) => ({
    ...DEFAULT_CONFIG,
    ...overrides,
    mobile: {
      ...DEFAULT_CONFIG.mobile,
      ...(overrides.mobile || {}),
    },
  });

  const getYValue = (section, fallback) => {
    const yValue = parseFloat(section.dataset.stY || String(fallback));
    return Number.isNaN(yValue) ? fallback : yValue;
  };

  const getOpacityValue = (section) => {
    const opacityValue = parseFloat(section.dataset.stOpacity || "");
    if (Number.isNaN(opacityValue)) return null;
    return Math.max(0, Math.min(1, opacityValue));
  };

  const getOverlayColor = (section, fallback) => section.dataset.stOverlay || fallback;

  const getOverlayElement = (section, color) => {
    let overlay = section.querySelector("[data-st-overlay-el]");

    if (!overlay) {
      overlay = document.createElement("div");
      overlay.setAttribute("data-st-overlay-el", "");
      overlay.setAttribute("aria-hidden", "true");
      section.append(overlay);
    }

    if (getComputedStyle(section).position === "static") {
      section.style.position = "relative";
    }

    section.style.isolation = "isolate";

    Object.assign(overlay.style, {
      position: "absolute",
      inset: "0",
      zIndex: "2",
      pointerEvents: "none",
      background: color,
      opacity: "0",
      willChange: "opacity",
    });

    return overlay;
  };

  const resetOverlay = (section) => {
    const existingOverlay = section.querySelector("[data-st-overlay-el]");
    if (existingOverlay) {
      gsap.set(existingOverlay, { opacity: 0 });
    }
  };

  const getConfiguredYValue = (section, mode, config) => {
    if (mode === "reveal") {
      return getYValue(section, config.revealY);
    }

    if (mode === "parallax") {
      return getYValue(section, config.parallaxY);
    }

    return 0;
  };

  const isMobileViewport = (config) => (
    window.matchMedia(`(max-width: ${config.mobile.breakpoint}px)`).matches
  );

  const getMobileStrategy = (config) => {
    const allowed = new Set(["same", "disable", "simplify"]);
    return allowed.has(config.mobile.strategy)
      ? config.mobile.strategy
      : DEFAULT_CONFIG.mobile.strategy;
  };

  const hasYMotion = (mode, y) => mode === "parallax" || (mode === "reveal" && y !== 0);

  const resolveTransition = (mode, y, strategy, isMobile) => {
    if (!isMobile || strategy === "same" || !hasYMotion(mode, y)) {
      return { mode, y };
    }

    if (strategy === "disable") {
      return { mode: "none", y: 0 };
    }

    if (mode === "parallax") {
      return { mode: "pin", y: 0 };
    }

    return { mode, y: 0 };
  };

  const scope = isScope(scopeOrConfig) ? scopeOrConfig : document;
  const config = getConfig(isScope(scopeOrConfig) ? maybeConfig : scopeOrConfig);
  const mobileStrategy = getMobileStrategy(config);
  const isMobile = isMobileViewport(config);
  const sections = scope.querySelectorAll("[data-st-01]");

  sections.forEach((section) => {
    const configuredMode = section.getAttribute("data-st-01") || "parallax";
    const configuredY = getConfiguredYValue(section, configuredMode, config);
    const opacity = getOpacityValue(section);
    const { mode, y } = resolveTransition(
      configuredMode,
      configuredY,
      mobileStrategy,
      isMobile,
    );

    if (mode === "none") {
      resetOverlay(section);
      return;
    }

    if (mode === "reveal") {
      const previousSection = section.previousElementSibling;
      if (!previousSection) return;

      gsap.set(previousSection, { zIndex: 1 });
      gsap.set(section, {
        position: "sticky",
        bottom: 0,
        zIndex: 0,
      });

      if (opacity === null) resetOverlay(section);

      if (y === 0 && opacity === null) return;

      const timeline = gsap.timeline({
        scrollTrigger: {
          trigger: previousSection,
          start: "bottom bottom",
          end: () => `+=${section.offsetHeight}`,
          scrub: true,
        },
      });

      if (y !== 0) {
        timeline.fromTo(section, {
          y,
        }, {
          y: 0,
          ease: "none",
          force3D: true,
        }, 0);
      }

      if (opacity !== null) {
        const overlay = getOverlayElement(section, getOverlayColor(section, config.overlayColor));
        gsap.set(overlay, { opacity });
        timeline.to(overlay, { opacity: 0, ease: "none" }, 0);
      }

      return;
    }

    const nextSection = section.nextElementSibling;
    if (!nextSection) return;

    if (mode === "pin") {
      ScrollTrigger.create({
        trigger: nextSection,
        start: "top bottom",
        end: "top top",
        pin: section,
        pinSpacing: false,
      });

      if (configuredMode === "parallax" && opacity !== null) {
        const overlay = getOverlayElement(section, getOverlayColor(section, config.overlayColor));

        gsap.timeline({
          scrollTrigger: {
            trigger: nextSection,
            start: "top bottom",
            end: "top top",
            scrub: true,
          },
        }).to(overlay, { opacity, ease: "none" }, 0);
        return;
      }

      resetOverlay(section);
      return;
    }

    const scrollTrigger = {
      trigger: nextSection,
      start: "top bottom",
      end: "top top",
      scrub: true,
    };

    const tween = {
      y,
      ease: "none",
      force3D: true,
    };

    if (opacity === null) {
      resetOverlay(section);
      gsap.to(section, { ...tween, scrollTrigger });
      return;
    }

    const overlay = getOverlayElement(section, getOverlayColor(section, config.overlayColor));

    gsap.timeline({ scrollTrigger })
      .to(section, tween, 0)
      .to(overlay, { opacity, ease: "none" }, 0);
  });
}
})();
