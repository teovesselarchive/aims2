'use strict';
// Details Center Expand Scroll, adapted for native scrolling and the studio film.
gsap.registerPlugin(ScrollTrigger, SplitText);

function centerExpandScroll(scope = document) {
  const sections = [...scope.querySelectorAll("[data-expand-scroll]:not([data-ready])")];
  if (!sections.length) return () => {};
  sections.forEach((section) => section.setAttribute("data-ready", ""));

  // How far a line waits below (or leaves above) its clip box, in percent of its height.
  const travel = 125;

  // ScrollTrigger listens to the native scroll position. AIMS does not override scrolling.
  let context;
  let splits = [];
  let width = window.innerWidth;
  let timer;
  let alive = true;

  const build = () => {
    sections.forEach((section) => {
      const q = gsap.utils.selector(section);
      const stage = q(".stage")[0];
      const picture = q("[data-picture]")[0];

      const [first, second] = q("[data-text]").map((text) => {
        const split = SplitText.create(text, { type: "lines", mask: "lines", linesClass: "line" });
        splits.push(split);
        gsap.set(text, { visibility: "visible" });
        return split;
      });

      // The side photos arrive low and catch up while the section scrolls in.
      gsap.fromTo(
        q("[data-rise]"),
        { y: 160 },
        {
          y: 0,
          ease: "none",
          scrollTrigger: { trigger: section, start: "top bottom", end: "top top", scrub: true },
        },
      );

      // The middle photo drifts down and grows for the whole visit.
      gsap.fromTo(
        picture,
        { scale: 1, y: () => stage.offsetHeight - picture.offsetHeight },
        {
          scale: 1.2,
          y: 0,
          ease: "none",
          scrollTrigger: {
            trigger: section,
            start: "top bottom",
            end: "bottom top-=100%",
            scrub: true,
            invalidateOnRefresh: true,
          },
        },
      );

      // Everything that happens while the stage stays put. Durations are
      // shares of that scroll distance, not seconds.
      gsap
        .timeline({
          defaults: { ease: "none" },
          scrollTrigger: { trigger: section, start: "top top", end: "bottom bottom", scrub: true },
        })
        .to(q("[data-center]"), { width: stage.offsetWidth, duration: 4 }, 0)

        .fromTo(
          first.lines,
          { yPercent: travel },
          { yPercent: 0, stagger: 0.15, duration: 1.5, ease: "power2.out" },
          4,
        )
        .fromTo(
          first.lines,
          { yPercent: 0 },
          { yPercent: -travel, duration: 0.8, ease: "power2.in", immediateRender: false },
        )
        .fromTo(
          second.lines,
          { yPercent: travel },
          { yPercent: 0, stagger: 0.15, duration: 1.5, ease: "power2.out" },
        )
        .to({}, { duration: 0.5 });
    });
  };

  // Line breaks depend on the final font and on the width, so the section is
  // built once the fonts are in and rebuilt when the width changes.
  const run = () => {
    if (!alive) return;
    context?.revert();
    splits.forEach((split) => split.revert());
    splits = [];
    context = gsap.context(build);
    ScrollTrigger.refresh();
  };

  const onResize = () => {
    if (window.innerWidth === width) return;
    width = window.innerWidth;
    window.clearTimeout(timer);
    timer = window.setTimeout(run, 150);
  };

  document.fonts.ready.then(run);
  window.addEventListener("resize", onResize);

  return () => {
    alive = false;
    window.clearTimeout(timer);
    window.removeEventListener("resize", onResize);
    context?.revert();
    splits.forEach((split) => split.revert());

    sections.forEach((section) => section.removeAttribute("data-ready"));
  };
}

const preferences = gsap.matchMedia();
preferences.add("(prefers-reduced-motion: no-preference)", () => centerExpandScroll());

// Details Parallax Transition on the studio photograph into client stories.
gsap.registerPlugin(ScrollTrigger);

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

preferences.add('(prefers-reduced-motion: no-preference) and (min-width: 769px)', () => {
  sectionTransition01(document);
});

// AIMS interpretation of Phive's paired letter layers and 21 TSI's scroll focus.
document.fonts.ready.then(() => preferences.add('(prefers-reduced-motion: no-preference)', () => {
  const splits = [], layers = [];
  if (scrollY < 10 && !location.hash) {
    const originals=[], finals=[];
    document.querySelectorAll('.pulse').forEach(word=>{
      const copy=word.textContent;
      const echo=document.createElement('span'), solid=document.createElement('span');
      echo.className='echo'; solid.className='solid';
      echo.setAttribute('aria-hidden','true');
      echo.textContent=solid.textContent=copy;
      word.replaceChildren(echo,solid);
      layers.push(()=>word.textContent=copy);
      const a=SplitText.create(echo,{type:'chars',aria:'none'});
      const b=SplitText.create(solid,{type:'chars',aria:'none'});
      splits.push(a,b);
      originals.push(...a.chars); finals.push(...b.chars);
    });
    gsap.timeline().fromTo(originals,{scaleY:1,transformOrigin:'bottom'},
      {scaleY:0,stagger:0.029,duration:.54,ease:'power2.inOut'},0)
      .fromTo(finals,{scaleY:0,transformOrigin:'top'},
      {scaleY:1,stagger:0.029,duration:.54,ease:'power2.inOut'},0);
  }
  const frame=document.querySelector('.step figure');
  const lens=document.createElement('div');
  lens.className='focus-glass';
  frame.append(lens);
  gsap.fromTo(lens,{opacity:1},{opacity:0,ease:'none',scrollTrigger:{
    trigger:frame,start:'top bottom',end:'top 60%',scrub:true
  }});
  return ()=>{lens.remove();splits.forEach(split=>split.revert());layers.forEach(restore=>restore());};
}));
