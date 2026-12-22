'use strict';
// AIMS navigation, adapted from Details Morphing Navigation.
gsap.registerPlugin(CustomEase);

function navigation03(scope = document) {
  const root = scope.querySelector("[data-navigation-03]");
  if (!root) return () => {};

  if (typeof root.navigation03Cleanup === "function") {
    root.navigation03Cleanup();
  }

  const headerMenu = scope.querySelector(".header-menu");
  const backdrop = root.querySelector("[data-nav-backdrop]");
  const panel = root.querySelector("[data-nav-panel]");
  const dock = root.querySelector(".dock");
  const surface = root.querySelector("[data-nav-surface]");
  const menuContent = root.querySelector("[data-nav-content]");
  const pageLinks = gsap.utils.toArray("[data-nav-page-word]", root);
  const socialLinks = gsap.utils.toArray("[data-nav-social-word]", root);
  const divider = root.querySelector("[data-nav-divider]");
  const labelTrack = root.querySelector(".label-track");
  const logo = root.querySelector(".logo");
  const toggle = root.querySelector("[data-nav-toggle]");

  if (
    !headerMenu ||
    !backdrop ||
    !panel ||
    !dock ||
    !surface ||
    !menuContent ||
    !divider ||
    !labelTrack ||
    !logo ||
    !toggle
  ) {
    return () => {};
  }

  const createLinearEase = (stops) => (progress) => {
    const clampedProgress = Math.min(Math.max(progress, 0), 1);

    for (let index = 1; index < stops.length; index += 1) {
      const [endProgress, endValue] = stops[index];
      if (clampedProgress > endProgress) continue;

      const [startProgress, startValue] = stops[index - 1];
      const segmentProgress =
        (clampedProgress - startProgress) / (endProgress - startProgress);

      return startValue + (endValue - startValue) * segmentProgress;
    }

    return 1;
  };

  const dockEase = CustomEase.create("navigation03DockEase", "0.2,0,0,1");
  const panelOpenEase = createLinearEase([
    [0, 0],
    [0.0105, 0.005],
    [0.021, 0.02],
    [0.047, 0.081],
    [0.157, 0.467],
    [0.189, 0.563],
    [0.221, 0.645],
    [0.253, 0.717],
    [0.285, 0.778],
    [0.32, 0.829],
    [0.358, 0.872],
    [0.401, 0.909],
    [0.449, 0.938],
    [0.503, 0.961],
    [0.565, 0.977],
    [0.636, 0.987],
    [0.723, 0.994],
    [1, 1],
  ]);
  const panelCloseEase = CustomEase.create(
    "navigation03PanelCloseEase",
    "0.645,0.045,0.355,1",
  );
  const contentFadeEase = CustomEase.create(
    "navigation03ContentEase",
    "0.25,0.46,0.45,0.94",
  );
  const linkEase = CustomEase.create(
    "navigation03LinkEase",
    "0.19,1,0.22,1",
  );
  const controlInset = 12;
  const controlRise = 12;

  const controller = new AbortController();
  const { signal } = controller;
  const originalOverflow = document.documentElement.style.overflow;
  const allLinks = [...pageLinks, ...socialLinks];
  const animatedElements = [
    dock,
    surface,
    menuContent,
    ...allLinks,
    divider,
    labelTrack,
    logo,
    toggle,
  ];
  let activeTimeline = null;
  let resizeFrame = 0;
  let isOpen = false;

  const getGeometry = () => {
    const styles = getComputedStyle(root);
    const readPixelValue = (property) =>
      Number.parseFloat(styles.getPropertyValue(property)) || 0;
    const availableWidth = window.innerWidth - readPixelValue("--dock-gutter");

    return {
      closedWidth: Math.min(readPixelValue("--closed-width"), availableWidth),
      openWidth: Math.min(readPixelValue("--open-width"), availableWidth),
      barHeight: readPixelValue("--bar-height"),
      panelHeight: panel.getBoundingClientRect().height,
    };
  };

  const setState = (open) => {
    isOpen = open;
    root.dataset.open = String(open);
    syncDock();
    if (open) {
      root.setAttribute("role", "dialog");
      root.setAttribute("aria-modal", "true");
      root.setAttribute("aria-label", "Site menu");
    } else {
      root.removeAttribute("role");
      root.removeAttribute("aria-modal");
      root.removeAttribute("aria-label");
    }
    headerMenu.setAttribute('aria-expanded',String(open));
    toggle.setAttribute("aria-expanded", String(open));
    toggle.setAttribute("aria-label", open ? "Close menu" : "Open menu");
    panel.inert = !open;
    panel.setAttribute("aria-hidden", String(!open));
    document.documentElement.style.overflow = open ? "hidden" : originalOverflow;
  };

  const setClosedVisuals = () => {
    const geometry = getGeometry();
    gsap.set(dock, { width: geometry.closedWidth });
    gsap.set(surface, { height: geometry.barHeight });
    gsap.set(menuContent, { autoAlpha: 0 });
    gsap.set(allLinks, { yPercent: 105 });
    gsap.set(divider, { scaleX: 0, transformOrigin: "left center" });
    gsap.set(labelTrack, { y: 0 });
    gsap.set([logo, toggle], { x: 0, y: 0 });
  };

  const setOpenVisuals = () => {
    const geometry = getGeometry();
    gsap.set(dock, { width: geometry.openWidth });
    gsap.set(surface, { height: geometry.panelHeight });
    gsap.set(menuContent, { autoAlpha: 1 });
    gsap.set(allLinks, { yPercent: 0 });
    gsap.set(divider, { scaleX: 1, transformOrigin: "left center" });
    gsap.set(labelTrack, { y: "-1em" });
    gsap.set(logo, { x: controlInset, y: -controlRise });
    gsap.set(toggle, { x: -controlInset, y: -controlRise });
  };

  const createOpeningAnimation = () => {
    const geometry = getGeometry();
    activeTimeline?.kill();

    const timeline = gsap.timeline({
      paused: true,
      defaults: { overwrite: "auto" },
    });

    timeline.addLabel("open", 0);
    timeline.addLabel("expand", 0.12);

    timeline.to(
      dock,
      { width: geometry.openWidth, duration: 0.65, ease: dockEase },
      "open",
    );

    timeline.to(
      surface,
      { height: geometry.panelHeight, duration: 0.65, ease: panelOpenEase },
      "expand",
    );

    timeline.set(menuContent, { autoAlpha: 1 }, "expand");

    timeline.to(
      labelTrack,
      { y: "-1em", duration: 0.6, ease: linkEase },
      "expand",
    );

    timeline.to(
      [logo, toggle],
      {
        x: (index) => (index === 0 ? controlInset : -controlInset),
        y: -controlRise,
        duration: 0.65,
        ease: panelOpenEase,
      },
      "expand",
    );

    timeline.to(
      pageLinks,
      { yPercent: 0, duration: 1, ease: linkEase, stagger: 0.06 },
      "expand+=0.25",
    );

    timeline.to(
      socialLinks,
      { yPercent: 0, duration: 1, ease: linkEase, stagger: 0.06 },
      "expand+=0.31",
    );

    timeline.to(
      divider,
      { scaleX: 1, duration: 1.2, ease: panelOpenEase },
      "expand+=0.31",
    );

    activeTimeline = timeline;
    return timeline;
  };

  const createClosingAnimation = () => {
    const geometry = getGeometry();
    activeTimeline?.kill();

    const timeline = gsap.timeline({
      paused: true,
      defaults: { overwrite: "auto" },
    });

    timeline.addLabel("close", 0);

    timeline.to(
      menuContent,
      { autoAlpha: 0, duration: 0.3, ease: contentFadeEase },
      "close",
    );

    timeline.to(
      dock,
      { width: geometry.closedWidth, duration: 0.52, ease: dockEase },
      "close",
    );

    timeline.to(
      surface,
      { height: geometry.barHeight, duration: 0.52, ease: panelCloseEase },
      "close",
    );

    timeline.to(
      labelTrack,
      { y: 0, duration: 0.6, ease: linkEase },
      "close",
    );

    timeline.to(
      [logo, toggle],
      { x: 0, y: 0, duration: 0.52, ease: panelCloseEase },
      "close",
    );

    timeline.set(allLinks, { yPercent: 105 }, "close+=0.3");
    timeline.set(divider, { scaleX: 0 }, "close+=0.3");

    activeTimeline = timeline;
    return timeline;
  };

  const reduceMotion = matchMedia('(prefers-reduced-motion: reduce)');
  const outside = [...document.querySelectorAll('body > :is(header,main,footer,.announce,.skip)')];
  let opener;
  const open = (trigger) => {
    if (isOpen) return;
    // Touch activation on Safari need not move focus to the pressed button.
    opener = trigger;
    setState(true);
    toggle.focus({preventScroll:true});
    outside.forEach(el=>el.inert=true);
    menuContent.scrollTop=0;
    if (reduceMotion.matches) syncVisuals();
    else createOpeningAnimation().play(0);
  };

  const close = () => {
    if (!isOpen) return;
    setState(false);
    outside.forEach(el=>el.inert=false);
    const returnTo = opener === headerMenu && headerMenu.offsetWidth
      ? headerMenu
      : scope.querySelector(".mast .nav-actions a");
    returnTo?.focus({preventScroll:true});
    if (reduceMotion.matches) syncVisuals();
    else createClosingAnimation().play(0);
  };

  const syncVisuals = () => {
    activeTimeline?.kill();
    activeTimeline = null;
    if (isOpen) setOpenVisuals();
    else setClosedVisuals();
  };

  const onResize = () => {
    if (!isOpen) return;
    window.cancelAnimationFrame(resizeFrame);
    resizeFrame = window.requestAnimationFrame(syncVisuals);
  };

  toggle.addEventListener("click", () => (isOpen ? close() : open(toggle)), {
    signal,
  });
  allLinks.forEach(link=>link.addEventListener("click",close,{signal}));
  logo.addEventListener("click",close,{signal});
  root.querySelector(".dock-book").addEventListener("click",close,{signal});
  headerMenu.setAttribute("aria-haspopup", "dialog");
  headerMenu.addEventListener("click",()=>open(headerMenu),{signal});
  backdrop.addEventListener("click", close, { signal });
  window.addEventListener("resize", onResize, { signal });
  window.addEventListener(
    "keydown",
    (event) => {
      if (!isOpen) return;
      if (event.key === "Escape") {
        event.preventDefault();
        close();
        return;
      }
      if (event.key === "Tab") {
        // Finish the reveal before keyboard focus can land on a clipped row.
        if (activeTimeline?.isActive()) syncVisuals();
        const focusable = [...allLinks,logo,root.querySelector(".dock-book"),toggle];
        const at = focusable.indexOf(document.activeElement);
        const next = (at + (event.shiftKey ? -1 : 1) + focusable.length) % focusable.length;
        event.preventDefault();
        focusable[next].focus();
      }
    },
    { signal },
  );

  setState(false);
  setClosedVisuals();

  const cleanup = () => {
    close();
    controller.abort();
    window.cancelAnimationFrame(resizeFrame);
    activeTimeline?.kill();
    gsap.killTweensOf(animatedElements);
    gsap.set(animatedElements, { clearProps: "all" });
    document.documentElement.style.overflow = originalOverflow;
    delete root.navigation03Cleanup;
  };

  root.navigation03Cleanup = cleanup;
  return cleanup;
}

function mountDock() {
  const cleanup = navigation03();
  window.addEventListener("pagehide", cleanup, {once:true});
}
mountDock();
window.addEventListener('pageshow',event=>{if(event.persisted) mountDock();});
