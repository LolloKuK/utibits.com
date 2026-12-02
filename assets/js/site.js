// utibits.com: the header hairline, the current section in a document's index and, on the pages that load
// GSAP (home, products, about, JustOne.), a few motions. Every page is complete without this script.
(() => {
  const root = document.documentElement;
  const io = "IntersectionObserver" in window;

  // Header hairline once the page has moved: watch a marker at the very top instead of every scroll event.
  const header = document.querySelector("[data-header]");
  if (header && io) {
    const mark = document.createElement("div");
    mark.setAttribute("aria-hidden", "true");
    mark.style.cssText = "position:absolute;top:0;left:0;width:1px;height:8px;pointer-events:none";
    document.body.prepend(mark);
    new IntersectionObserver(([e]) => header.classList.toggle("scrolled", !e.isIntersecting)).observe(mark);
  }

  // Document index: the current section is the last heading above a line at a quarter of the screen.
  const toc = document.querySelector("[data-toc]");
  if (toc && io) {
    const heads = [...document.querySelectorAll(".doc-body h2[id]")];
    const links = [...toc.querySelectorAll("a")];
    const update = () => {
      let cur = "";
      for (const h of heads) if (h.getBoundingClientRect().top <= innerHeight * 0.25) cur = h.id;
      for (const a of links) a.hash.slice(1) === cur ? a.setAttribute("aria-current", "true") : a.removeAttribute("aria-current");
    };
    const spy = new IntersectionObserver(update, { rootMargin: "0px 0px -75% 0px" });
    heads.forEach((h) => spy.observe(h));
  }

  // Motion: only on pages marked .motion (by the inline script in <head>, which also checks reduced motion).
  // GSAP is loaded after the page has loaded, so it never delays the first paint. If it fails, nothing moves.
  if (!root.classList.contains("motion")) return;
  const base = document.currentScript.src;
  const start = () => {
    let left = 2;
    for (const name of ["gsap-3.13.0.min.js", "ScrollTrigger-3.13.0.min.js"]) {
      const s = document.createElement("script");
      s.src = new URL("vendor/" + name, base).href;
      s.async = false; // keep the order: ScrollTrigger needs gsap
      s.onload = () => --left || motion();
      s.onerror = () => root.classList.remove("motion");
      document.head.append(s);
    }
  };
  document.readyState === "complete" ? start() : addEventListener("load", start, { once: true });

  function motion() {
    const { gsap, ScrollTrigger } = window;
    gsap.registerPlugin(ScrollTrigger);
    const prop = (el, name) => parseFloat(el.style.getPropertyValue(name)) || 0;
    const center = { transformOrigin: "50% 50%" };

    // Home and products: the bits settle into place once, the orange dot last.
    document.querySelectorAll(".hero .bits").forEach((svg) => {
      svg.querySelectorAll(":scope > rect, :scope > image").forEach((el) => {
        const delay = prop(el, "--d") / 1000;
        if (el.classList.contains("bit-dot")) {
          gsap.from(el, { ...center, y: -160, rotation: 45, opacity: 0, duration: 0.8, delay, ease: "back.out(1.4)" });
        } else {
          gsap.from(el, { ...center, x: prop(el, "--x"), y: prop(el, "--y"), rotation: prop(el, "--r"), scale: 0.6, opacity: 0, duration: 0.95, delay, ease: "expo.out" });
        }
      });
    });

    // JustOne.: as the page scrolls, the feed tries to move to the next video, the stop line appears,
    // and the feed springs back. Without motion the still picture shows the stop line.
    const jo = document.querySelector(".hero .jo-art");
    if (jo) {
      const feed = jo.querySelector(".jo-feed");
      gsap.timeline({ scrollTrigger: { start: 0, end: "+=320", scrub: 0.6 } }) // the first scroll, while the phone is in view
        .fromTo(feed, { y: 0 }, { y: -40, ease: "power1.in", duration: 1 })
        .fromTo(jo.querySelector(".jo-hint"), { opacity: 1 }, { opacity: 0, duration: 0.5 }, 0)
        .fromTo(jo.querySelector(".jo-stop"), { opacity: 0 }, { opacity: 1, duration: 0.25 }, 0.75)
        .to(feed, { y: 0, ease: "back.out(2.2)", duration: 1 }, 1.05);
    }

    // Punto.: the days light up one by one, once, when the picture comes into view.
    document.querySelectorAll(".pt-art").forEach((svg) => {
      gsap.from(svg.querySelectorAll(".pt-day"), { ...center, scale: 0.2, opacity: 0, duration: 0.42, stagger: 0.05, ease: "expo.out", scrollTrigger: { trigger: svg, start: "top 85%", once: true } });
    });

    // About: the symbol draws itself, then the dot drops in.
    document.querySelectorAll(".sym").forEach((svg) => {
      gsap.timeline({ scrollTrigger: { trigger: svg, start: "top 90%", once: true } })
        .from(svg.querySelectorAll(".sym-stroke"), { strokeDashoffset: 1, duration: 1.2, stagger: 0.6, ease: "power2.inOut" })
        .from(svg.querySelector(".sym-dot"), { ...center, y: -80, rotation: 45, opacity: 0, duration: 0.8, ease: "back.out(1.4)" }, "-=0.3");
    });

    // About: the lines under the parts of the name grow from the left.
    document.querySelectorAll(".name-part .rule-line").forEach((el, i) => {
      gsap.from(el, { scaleX: 0, transformOrigin: "0 50%", duration: 0.9, delay: i * 0.16, ease: "expo.out", scrollTrigger: { trigger: el, start: "top 92%", once: true } });
    });

    // Section openings below the first screen rise in once. Nothing in the first screen waits.
    const later = [...document.querySelectorAll("[data-reveal]")].filter((el) => el.getBoundingClientRect().top > innerHeight);
    gsap.set(later, { opacity: 0, y: 22 });
    ScrollTrigger.batch(later, { start: "top 92%", once: true, onEnter: (batch) => gsap.to(batch, { opacity: 1, y: 0, duration: 0.8, stagger: 0.09, ease: "expo.out", overwrite: true }) });

    root.classList.remove("motion");
  }
})();
