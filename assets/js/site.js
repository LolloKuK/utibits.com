// utibits.com: the header (hairline and folding wordmark), the current section in a document's index, the two
// small toys on the home page and, on the pages that load GSAP (home, products, about, JustOne.), the motion.
// Every page is complete without this script.
(() => {
  const root = document.documentElement;
  const io = "IntersectionObserver" in window;

  const still = matchMedia("(prefers-reduced-motion: reduce)");
  const spring = "cubic-bezier(0.34, 1.56, 0.64, 1)";

  // Header: once the page has moved, a hairline, and the wordmark folds into the symbol (site.css). The dot's
  // hop over the letters is drawn here; CSS holds where it ends. A marker at the top is watched, not scroll.
  const header = document.querySelector("[data-header]");
  if (header && io) {
    const mark = document.createElement("div");
    mark.setAttribute("aria-hidden", "true");
    mark.style.cssText = "position:absolute;top:0;left:0;width:1px;height:24px;pointer-events:none";
    document.body.prepend(mark);
    const dot = header.querySelector(".wm-dot");
    const atName = "translate(0px, 0px) scale(1)", atU = "translate(-527.9px, -0.6px) scale(1.03)";
    let folded = null;
    new IntersectionObserver(([e]) => {
      const fold = !e.isIntersecting;
      if (fold === folded) return;
      const first = folded === null;
      folded = fold;
      header.classList.toggle("scrolled", fold);
      if (first || !dot || !dot.animate || still.matches) return;
      dot.getAnimations().forEach((a) => a.cancel());
      dot.animate(
        [{ transform: fold ? atName : atU }, { transform: "translate(-264px, -46px) scale(1.015)" }, { transform: fold ? atU : atName }],
        { duration: 560, delay: fold ? 60 : 160, easing: "cubic-bezier(0.65, 0, 0.35, 1)", fill: "backwards" }
      );
    }).observe(mark);
  }

  // Home, try JustOne.: every try ends the same way, whatever started it. The feed moves towards the next
  // video, JustOne. stops it, it springs back and the count goes up. One wheel gesture (momentum included)
  // is one try; a drag follows the finger with growing resistance until the stop line takes over.
  // Hidden in the page until this script can run it.
  const demo = document.querySelector("[data-demo]");
  if (demo) {
    demo.hidden = false;
    const screen = demo.querySelector(".screen"), feed = demo.querySelector(".feed"), stop = demo.querySelector(".stop");
    const n = demo.querySelector("[data-demo-count]");
    let count = 0, pull = 0, startY = null, busy = false, wheeling = false, quiet;
    const set = (px) => {
      pull = Math.max(0, px);
      feed.style.transform = `translateY(${-96 * (1 - Math.exp(-pull / 120))}px)`; // resistance, never a hard wall
      stop.style.opacity = Math.min(1, pull / 90);
    };
    const release = () => {
      if (pull > 40) {
        n.textContent = ++count;
        if (!still.matches) n.animate([{ transform: "translateY(-12px)", opacity: 0.4 }, { transform: "none", opacity: 1 }], { duration: 450, easing: spring });
      }
      pull = 0;
      demo.classList.remove("holding");
      feed.style.transform = stop.style.opacity = "";
    };
    const attempt = () => {
      if (busy) return;
      busy = true;
      demo.classList.add("holding");
      const done = () => { release(); setTimeout(() => { busy = false; }, 500); };
      if (still.matches) { set(120); setTimeout(done, 700); return; }
      const t0 = performance.now();
      const step = (t) => {
        const k = Math.min(1, (t - t0) / 420);
        set(170 * k * k);
        k < 1 ? requestAnimationFrame(step) : done();
      };
      requestAnimationFrame(step);
    };
    screen.addEventListener("pointerdown", (e) => {
      if (busy) return;
      startY = e.clientY;
      demo.classList.add("holding");
      screen.setPointerCapture(e.pointerId);
    });
    screen.addEventListener("pointermove", (e) => {
      if (startY === null) return;
      set(startY - e.clientY);
      if (pull > 130) { startY = null; release(); } // past the stop line: JustOne. takes over, the finger no longer moves it
    });
    const up = () => { if (startY === null) return; startY = null; release(); };
    screen.addEventListener("pointerup", up);
    screen.addEventListener("pointercancel", up);
    screen.addEventListener("wheel", (e) => {
      e.preventDefault();
      clearTimeout(quiet);
      quiet = setTimeout(() => { wheeling = false; }, 250);
      if (wheeling || e.deltaY <= 0) return;
      wheeling = true;
      attempt();
    }, { passive: false });
    demo.querySelector("[data-demo-try]").addEventListener("click", attempt);
  }

  // Home, Punto.: the month of dots becomes days you can tick. Texts come from the page (data-*).
  const days = document.querySelector("[data-days]");
  if (days) {
    const cap = days.nextElementSibling;
    const tally = () => { cap.textContent = days.dataset.tally.replace("{n}", days.querySelectorAll('[aria-pressed="true"]').length); };
    [...days.children].forEach((d, i) => {
      const b = document.createElement("button");
      b.type = "button";
      b.setAttribute("aria-label", days.dataset.day.replace("{n}", i + 1));
      b.setAttribute("aria-pressed", String(d.classList.contains("on")));
      d.replaceWith(b);
    });
    days.removeAttribute("aria-hidden");
    days.setAttribute("role", "group");
    days.setAttribute("aria-label", days.dataset.label);
    days.addEventListener("click", (e) => {
      const b = e.target.closest("button");
      if (!b) return;
      b.setAttribute("aria-pressed", String(b.getAttribute("aria-pressed") !== "true"));
      tally();
      if (!still.matches) b.animate([{ transform: "scale(0.6)" }, { transform: "scale(1)" }], { duration: 450, easing: spring });
    });
    tally();
    cap.setAttribute("aria-live", "polite");
  }

  // Home, JustOne.: the next clips are buttons. Each try pushes them toward the stop, which holds them back.
  const reel = document.querySelector("[data-reel]");
  if (reel) {
    const cap = reel.nextElementSibling, bar = reel.querySelector(".stopbar");
    let tries = 0;
    reel.querySelectorAll(".rclip:not(.now)").forEach((c, i) => {
      const b = document.createElement("button");
      b.type = "button";
      b.className = "rclip";
      b.setAttribute("aria-label", reel.dataset.clip.replace("{n}", i + 1));
      c.replaceWith(b);
    });
    reel.removeAttribute("aria-hidden");
    reel.setAttribute("role", "group");
    reel.setAttribute("aria-label", reel.dataset.label);
    reel.addEventListener("click", (e) => {
      const b = e.target.closest("button");
      if (!b) return;
      cap.textContent = reel.dataset.tally.replace("{n}", ++tries);
      if (still.matches) return;
      reel.querySelectorAll("button").forEach((c) => c.animate([{ transform: "none" }, { transform: "translateX(-18px)", offset: 0.35 }, { transform: "none" }], { duration: 650, easing: spring }));
      b.animate([{ transform: "none" }, { transform: "translateX(-26px) rotate(-4deg)", offset: 0.35 }, { transform: "none" }], { duration: 650, easing: spring });
      bar.animate([{ transform: "none" }, { transform: "scaleY(1.12) scaleX(1.8)", offset: 0.35 }, { transform: "none" }], { duration: 650, easing: spring });
    });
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
    const center = { transformOrigin: "50% 50%" };
    const once = (el, start = "top 85%") => ({ trigger: el, start, once: true });

    // Products: the marks of the family assemble, the orange piece last.
    document.querySelectorAll(".trio .fam").forEach((svg, i) => {
      gsap.timeline({ delay: 0.15 + i * 0.25 })
        .fromTo(svg.querySelectorAll(".fk, .fg"), { ...center, scale: 0, rotation: -45, opacity: 0 }, { scale: 1, rotation: 0, opacity: 1, duration: 0.5, stagger: 0.07, ease: "back.out(2)" })
        .fromTo(svg.querySelectorAll(".fo"), { ...center, y: -60, scale: 0, opacity: 0 }, { y: 0, scale: 1, opacity: 1, duration: 0.6, ease: "bounce.out" }, "-=0.1");
    });

    // About: the symbol draws itself, then the dot drops in. Strokes are measured in real units (pathLength
    // is unreliable in Safari); the hidden start sits past the round cap, so no dot shows before the line.
    document.querySelectorAll(".sym").forEach((svg) => {
      const tl = gsap.timeline({ delay: 0.2 });
      svg.querySelectorAll(".sym-stroke").forEach((path, i) => {
        const len = path.getTotalLength(), cap = parseFloat(getComputedStyle(path).strokeWidth);
        tl.fromTo(path, { strokeDasharray: `${len} ${len + cap * 2}`, strokeDashoffset: len + cap }, { strokeDashoffset: 0, duration: i ? 0.6 : 1, ease: "power2.inOut" }, i ? "-=0.15" : 0);
      });
      tl.fromTo(svg.querySelector(".sym-dot"), { ...center, scale: 0, opacity: 0 }, { scale: 1, opacity: 1, duration: 0.6, ease: "back.out(3)" }, "-=0.05");
    });

    // About: the parts of the name rise in, and the lines under them grow from the left.
    document.querySelectorAll(".name-part").forEach((part, i) => {
      gsap.timeline({ scrollTrigger: once(part, "top 88%"), delay: i * 0.16 })
        .from(part.querySelector(".name-word"), { yPercent: 40, opacity: 0, duration: 0.8, ease: "expo.out" })
        .from(part.querySelector(".rule-line"), { scaleX: 0, transformOrigin: "0 50%", duration: 0.9, ease: "expo.out" }, 0.1);
    });

    // Sentences that light up word by word as you read them (home manifesto, about idea). Dimmed words stay
    // at --dim (0.6 by default), above 3:1 for text this large.
    document.querySelectorAll("[data-words]").forEach((el) => {
      const split = (node) => [...node.childNodes].forEach((c) => {
        if (c.nodeType !== 3) return split(c);
        const f = document.createDocumentFragment();
        c.textContent.split(/(\s+)/).forEach((w) => {
          if (!w) return;
          if (/^\s+$/.test(w)) return f.append(w);
          const s = document.createElement("span");
          s.className = "w";
          s.textContent = w;
          f.append(s);
        });
        c.replaceWith(f);
      });
      split(el);
      const dim = parseFloat(getComputedStyle(el).getPropertyValue("--dim")) || 0.6;
      gsap.fromTo(el.querySelectorAll(":scope > .w"), { opacity: dim }, { opacity: 1, stagger: 0.1, ease: "none", scrollTrigger: { trigger: el, start: "top 75%", end: "bottom 45%", scrub: true } });
    });

    // The seven rules (home, about): on wide screens the row slides sideways while the section is pinned.
    if (matchMedia("(min-width: 60.0625rem)").matches) {
      document.querySelectorAll(".rules-run").forEach((sec) => {
        const track = sec.querySelector(".track");
        track.style.overflow = "visible";
        const run = () => track.lastElementChild.getBoundingClientRect().right - track.getBoundingClientRect().left + parseFloat(getComputedStyle(track).paddingLeft) - innerWidth;
        gsap.to(track, { x: () => -run(), ease: "none", scrollTrigger: { trigger: sec, start: "bottom bottom", end: () => "+=" + run(), pin: true, scrub: 0.5, invalidateOnRefresh: true } });
      });
    }

    // Product lead: with the first scroll the feed tries to move on, the stop line flashes, it springs back.
    const lead = document.querySelector(".plead .phone");
    if (lead) {
      const feed = lead.querySelector(".feed"), stop = lead.querySelector(".stop");
      gsap.timeline({ scrollTrigger: { start: 0, end: "+=360", scrub: 0.6 } })
        .fromTo(feed, { yPercent: 0 }, { yPercent: -10, ease: "power1.in", duration: 1 })
        .fromTo(stop, { opacity: 0.25 }, { opacity: 1, duration: 0.25 }, 0.75)
        .fromTo(stop.querySelector(".line"), { scaleX: 0.3 }, { scaleX: 1, duration: 0.3 }, 0.75)
        .to(feed, { yPercent: 0, ease: "back.out(2)", duration: 1 }, 1.05);
    }

    // The closing band: symbol C writes itself, three bits and then the full stop.
    document.querySelectorAll(".end-band .cmark").forEach((svg) => {
      gsap.timeline({ scrollTrigger: once(svg, "top 90%") })
        .from(svg.querySelectorAll(".cb"), { scaleY: 0, transformOrigin: "50% 100%", duration: 0.4, stagger: 0.14, ease: "back.out(2.4)" })
        .from(svg.querySelector(".cd"), { ...center, scale: 0, y: -20, duration: 0.5, ease: "back.out(3)" }, "+=0.1");
    });

    if (document.querySelector(".lead")) home(gsap);

    // Blocks below the first screen rise in once. Nothing in the first screen waits.
    const later = [...document.querySelectorAll("[data-reveal]")].filter((el) => el.getBoundingClientRect().top > innerHeight);
    gsap.set(later, { opacity: 0, y: 22 });
    ScrollTrigger.batch(later, { start: "top 92%", once: true, onEnter: (batch) => gsap.to(batch, { opacity: 1, y: 0, duration: 0.8, stagger: 0.09, ease: "expo.out", overwrite: true }) });

    // Triggers were made out of page order (home pins come later): measure them again top to bottom, so each
    // one counts the pinned space above it. Without this the rules pinned over JustOne.
    ScrollTrigger.sort();
    ScrollTrigger.refresh();
    root.classList.remove("motion");
  }

  // The home page: one scroll story per section.
  function home(gsap) {
    const top = () => "top " + (header ? header.offsetHeight : 0); // pin below the sticky logo row
    const wide = matchMedia("(min-width: 60.0625rem)").matches;
    const ink = getComputedStyle(root).getPropertyValue("--color-text").trim();

    // 1 · Lead: the bits start scattered and come together as you scroll; the dot drops in last.
    const bits = gsap.utils.toArray(".mark .b"), dot = document.querySelector(".mark .dot");
    const loose = bits.filter((b) => b !== dot), spare = bits.filter((b) => !b.matches(".ink, .dot"));
    const caps = gsap.utils.toArray(".caps span");
    gsap.set(caps, { opacity: 0 });
    gsap.set(caps[0], { opacity: 1 });
    gsap.timeline({ scrollTrigger: { trigger: ".lead", start: top, end: "+=130%", pin: true, scrub: 0.8 } })
      .from(loose, {
        x: () => gsap.utils.random(-innerWidth * (wide ? 0.06 : 0.05), innerWidth * (wide ? 0.16 : 0.45)), // wide: clear of the headline
        y: () => gsap.utils.random(-innerHeight * (wide ? 0.32 : 0.04), innerHeight * (wide ? 0.32 : 0.1)), // phones: clear of the headline below
        rotation: () => gsap.utils.random(-120, 120), scale: () => gsap.utils.random(0.6, 1.3),
        duration: 1, ease: "power2.inOut", stagger: { each: 0.012, from: "random" },
      }, 0)
      .from(spare.map((b) => b.firstChild), { backgroundColor: ink, boxShadow: "inset 0 0 0 0px rgba(0,0,0,0)", duration: 0.3 }, 0.95)
      .from(dot.firstChild, { backgroundColor: ink, duration: 0.2 }, 1.1)
      .from(dot, { y: () => -innerHeight * 0.7, rotation: 90, duration: 0.35, ease: "bounce.out" }, 1)
      .to(caps[0], { opacity: 0, duration: 0.1 }, 0.45).to(caps[1], { opacity: 1, duration: 0.1 }, 0.5)
      .to(caps[1], { opacity: 0, duration: 0.1 }, 1.2).to(caps[2], { opacity: 1, duration: 0.1 }, 1.25)
      .to(".scroll-hint", { opacity: 0, duration: 0.2 }, 0);
    gsap.fromTo(bits, { opacity: 0 }, { opacity: 1, duration: 0.6, stagger: { each: 0.012, from: "random" } });

    // The bits shy away from the pointer (mouse only).
    if (matchMedia("(hover: hover)").matches) {
      const movers = bits.map((b) => ({ b, x: gsap.quickTo(b.firstChild, "x", { duration: 0.6, ease: "power3" }), y: gsap.quickTo(b.firstChild, "y", { duration: 0.6, ease: "power3" }) }));
      addEventListener("pointermove", (e) => {
        if (scrollY > innerHeight * 2.5) return;
        for (const m of movers) {
          const r = m.b.getBoundingClientRect(), dx = r.left + r.width / 2 - e.clientX, dy = r.top + r.height / 2 - e.clientY;
          const d = Math.hypot(dx, dy) || 1, f = Math.max(0, 1 - d / 220) * 46;
          m.x((dx / d) * f);
          m.y((dy / d) * f);
        }
      }, { passive: true });
    }

    // 3 · JustOne.: pinned while the story plays on the phone.
    const pin = document.querySelector(".jo-pin"), feed = pin.querySelector(".feed"), stop = pin.querySelector(".stop");
    const steps = gsap.utils.toArray(".steps p");
    gsap.set(steps, { opacity: 0, y: 30 });
    gsap.set(steps[0], { opacity: 1, y: 0 });
    gsap.set(stop, { opacity: 0 });
    const story = gsap.timeline({ scrollTrigger: { trigger: pin, start: top, end: "+=220%", pin: true, scrub: 0.6 } });
    const show = (i, at) => story.to(steps[i - 1], { opacity: 0, y: -30, duration: 0.3 }, at).to(steps[i], { opacity: 1, y: 0, duration: 0.3 }, at + 0.1);
    show(1, 0.6);
    story.to(feed, { yPercent: -12, duration: 1, ease: "power1.in" }, 0.6);
    show(2, 1.6);
    story.to(stop, { opacity: 1, duration: 0.2 }, 1.5)
      .fromTo(stop.querySelector(".line"), { scaleX: 0 }, { scaleX: 1, duration: 0.3 }, 1.5)
      .to(feed, { yPercent: 0, duration: 0.8, ease: "back.out(1.3)" }, 1.75);
    show(3, 2.8);
    story.to({}, { duration: 0.5 });

    // 6 · Name: the two halves slide in from opposite sides and meet, then the dot drops.
    gsap.timeline({ scrollTrigger: { trigger: ".name-big", start: "top 85%", end: "center 55%", scrub: 0.6 } })
      .from(".name-row .uti", { xPercent: -60, opacity: 0 }, 0)
      .from(".name-row .bits", { xPercent: 60, opacity: 0 }, 0)
      .from(".name-row .sq", { y: -200, rotation: 90, opacity: 0, ease: "bounce.out" }, 0.5);
  }
})();
