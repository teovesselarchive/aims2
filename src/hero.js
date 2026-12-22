// Details Vault "Hero Section 5" (vault:hero-section-5), ported as delivered. Only the film source is AIMS's own.
import { gsap } from "gsap";
import { SplitText } from "gsap/SplitText";

gsap.registerPlugin(SplitText);

export function tiltedHero(scope = document) {
  const root = "[data-hero-section-5]";
  const hero = scope.matches?.(root) ? scope : scope.querySelector(root);
  if (!hero || hero.hasAttribute("data-ready")) return;
  hero.setAttribute("data-ready", "");

  const stage = hero.querySelector("[data-stage]");
  const media = hero.querySelector("[data-media]");
  const image = hero.querySelector("[data-image]");
  const title = hero.querySelector("[data-title]");
  const labels = [...hero.querySelectorAll("[data-label]")];
  const paragraph = hero.querySelector("[data-paragraph]");
  const buttons = [...hero.querySelectorAll("[data-button]")];
  const page = document.documentElement;

  const tiltX = 12;
  const tiltY = 10;
  const corner = 16;
  const openDelay = 0.3;
  const openTime = 1.1;
  const blurTime = 2.4;
  const blur = 15;
  const textDelay = 0.32;
  const textTime = 1.5;
  const textEase = "expo.out";
  const longestWait = 4;

  const faded = [...labels, paragraph];
  const pageOverflow = page.style.overflow;
  let isStopped = false;
  let split;
  let splitWidth;
  let timeline;

  if (matchMedia("(prefers-reduced-motion: reduce)").matches) { hero.dataset.intro = "done"; return; }

  window.scrollTo(0, 0);
  page.style.overflow = "hidden";

  const longest = new Promise((resolve) => setTimeout(resolve, longestWait * 1000));
  Promise.all([document.fonts.ready, Promise.race([mediaReady(), longest])]).then(play);

  function mediaReady() {
    if (!image.matches("video")) return image.decode().catch(() => {});
    if (image.readyState >= 2) return Promise.resolve();
    return new Promise((resolve) => image.addEventListener("loadeddata", resolve, { once: true }));
  }

  function play() {
    if (isStopped) return;

    split = SplitText.create(title, { type: "lines", mask: "lines", linesClass: "hero-title-line" });
    splitWidth = window.innerWidth;
    const darkScreen = getComputedStyle(hero).getPropertyValue("--hero-background").trim();

    gsap.set(stage, { filter: `blur(${blur}px)` });
    gsap.set(media, { scale: 0, skewX: tiltX, skewY: tiltY, opacity: 0, "--intro-clip": "100%", "--intro-corner": `${corner}px` });
    gsap.set(split.lines, { yPercent: 125 });
    gsap.set(faded, { autoAlpha: 0, filter: "blur(5px)" });
    gsap.set(buttons, { autoAlpha: 0, y: 16 });
    hero.dataset.intro = "playing";

    timeline = gsap.timeline({ onComplete: settle });
    timeline
      .to(media, { scale: 1, skewX: 0, skewY: 0, opacity: 1, "--intro-clip": "0%", duration: openTime, ease: "expo.out" }, openDelay)
      .to(stage, { filter: "blur(0px)", duration: blurTime, ease: "expo.out" }, openDelay)
      .to(media, { "--intro-corner": "0px", duration: 0.8, ease: "expo.out" }, openDelay + openTime)
      .to(hero, { backgroundColor: darkScreen, duration: 0.4, ease: "power2.out" }, openDelay + openTime)
      .addLabel("text", openDelay + textDelay)
      .to(split.lines, { yPercent: 0, duration: textTime, ease: textEase, stagger: 0.09 }, "text")
      .to(labels, { autoAlpha: 1, filter: "blur(0px)", duration: 1.05, ease: "power3.out", stagger: 0.07 }, "text+=0.1")
      .to(paragraph, { autoAlpha: 1, filter: "blur(0px)", duration: 1.05, ease: "power3.out" }, "text+=0.4")
      .to(buttons, { autoAlpha: 1, y: 0, duration: 1.2, ease: textEase, stagger: 0.08 }, "text+=0.5");
  }

  function settle() {
    clearIntro();
    gsap.set(split.lines, { clearProps: "transform" });
    gsap.set(split.masks, { overflow: "visible" });
    window.addEventListener("resize", joinTitle);
    joinTitle();
  }

  function clearIntro() {
    hero.dataset.intro = "done";
    gsap.set([stage, media, ...faded, ...buttons], { clearProps: "transform,filter,opacity,visibility,--intro-clip,--intro-corner" });
    gsap.set(hero, { clearProps: "backgroundColor" });
    page.style.overflow = pageOverflow;
  }

  function joinTitle() {
    if (window.innerWidth === splitWidth) return;
    window.removeEventListener("resize", joinTitle);
    split.revert();
  }

  return () => {
    isStopped = true;
    window.removeEventListener("resize", joinTitle);
    timeline?.kill();
    split?.revert();
    clearIntro();
    hero.removeAttribute("data-ready");
  };
}

// The film: /videos/hero.mp4 when it has been added, otherwise the Vimeo clip as a muted background loop over the poster.
export function heroFilm() {
  const film = document.querySelector("[data-film]");
  if (!film) return;
  const on = () => film.classList.add("is-on");
  fetch(import.meta.env.BASE_URL + "videos/hero.mp4", { method: "HEAD" }).then((r) => {
    if (!r.ok || !(r.headers.get("content-type") || "").includes("video")) throw 0;
    const v = Object.assign(document.createElement("video"), { src: import.meta.env.BASE_URL + "videos/hero.mp4", muted: true, loop: true, autoplay: true, playsInline: true });
    v.setAttribute("playsinline", ""); v.addEventListener("playing", on, { once: true }); film.appendChild(v); v.play().catch(() => {});
  }).catch(() => {
    const f = document.createElement("iframe");
    f.src = `https://player.vimeo.com/video/${film.dataset.vimeoBg}?background=1&autoplay=1&loop=1&muted=1&dnt=1`;
    f.allow = "autoplay; fullscreen"; f.title = "AIMS film"; f.tabIndex = -1;
    const fit = () => { const w = film.clientWidth, h = film.clientHeight, r = 9 / 16; const fw = Math.max(w, h * r), fh = fw / r; f.style.width = fw + "px"; f.style.height = Math.max(fh, h) + "px"; };
    fit(); addEventListener("resize", fit);
    f.addEventListener("load", () => setTimeout(on, 700), { once: true });
    film.appendChild(f);
  });
}
