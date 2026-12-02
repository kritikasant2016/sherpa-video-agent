/* Sherpa explainer kit: GSAP helpers shared by every scene (loaded once by index.html, after gsap).
   Every helper ADDS tweens to the scene's own paused timeline at a local time `at` (seconds from the
   scene start). All tweens are fromTo (scenes are re-seeked: see HyperFrames format.md) and deterministic:
   no Math.random, no Date, no timers. Eases follow HyperFrames motion.md: arrivals expo/power4.out,
   moves power2.inOut, exits power3.in and ~40% shorter than entrances. */
(function () {
  const q = (root, sel) => (typeof sel === "string" ? root.querySelectorAll(sel) : sel);

  const SK = {
    /* ---------- entrances ---------- */
    fadeIn(tl, el, at, d = 0.35) {
      tl.fromTo(el, { opacity: 0 }, { opacity: 1, duration: d, ease: "power2.out" }, at);
    },
    fadeOut(tl, el, at, d = 0.2) {
      tl.fromTo(el, { opacity: 1 }, { opacity: 0, duration: d, ease: "power3.in", immediateRender: false }, at);
    },
    slideUp(tl, el, at, d = 0.45, dist = 30) {
      tl.fromTo(el, { opacity: 0, y: dist }, { opacity: 1, y: 0, duration: d, ease: "expo.out" }, at);
    },
    slideIn(tl, el, at, from = "left", d = 0.4, dist = 80) {
      const x = from === "left" ? -dist : from === "right" ? dist : 0;
      const y = from === "up" ? -dist : from === "down" ? dist : 0;
      tl.fromTo(el, { opacity: 0, x, y }, { opacity: 1, x: 0, y: 0, duration: d, ease: "power4.out" }, at);
    },
    /* whole line blurs in, 8px -> 0 (motion.md "Titles") */
    blurIn(tl, el, at, d = 0.18) {
      tl.fromTo(el, { opacity: 0, filter: "blur(8px)" }, { opacity: 1, filter: "blur(0px)", duration: d, ease: "power4.out" }, at);
    },
    /* per-word blur-in; the element's words must be wrapped in <span class="w"> */
    wordsIn(tl, el, at, gap = 0.07, d = 0.14) {
      const words = el.querySelectorAll ? el.querySelectorAll(".w") : el;
      tl.fromTo(words, { opacity: 0, filter: "blur(6px)" },
        { opacity: 1, filter: "blur(0px)", duration: d, ease: "power4.out", stagger: gap }, at);
    },
    pop(tl, el, at, d = 0.25, from = 0) {
      tl.fromTo(el, { opacity: 0, scale: from }, { opacity: 1, scale: 1, duration: d, ease: "back.out(1.4)" }, at);
    },
    /* "snap on": appears in 2 frames, no tween feel (storyboard: quote cards) */
    snapOn(tl, el, at) {
      tl.fromTo(el, { opacity: 0 }, { opacity: 1, duration: 2 / 30, ease: "none" }, at);
    },
    /* card flip in on Y (grid reveals) */
    flipIn(tl, els, at, d = 0.25, stagger = 0.08) {
      tl.fromTo(els, { opacity: 0, rotationY: -90, transformPerspective: 900 },
        { opacity: 1, rotationY: 0, duration: d, ease: "power3.out", stagger }, at);
    },
    /* SVG stroke draw-on; element must have pathLength="1" and stroke-dasharray="1" */
    drawOn(tl, el, at, d = 0.6) {
      tl.fromTo(el, { strokeDashoffset: 1 }, { strokeDashoffset: 0, duration: d, ease: "power2.inOut" }, at);
    },
    /* slow camera push on a wrapper (inside a clip, never the timed element itself) */
    push(tl, el, at, d, from = 1, to = 1.06) {
      tl.fromTo(el, { scale: from }, { scale: to, duration: d, ease: "none" }, at);
    },
    pulse(tl, el, at, peak = 1.15, d = 0.6) {
      tl.fromTo(el, { scale: 1 }, { scale: peak, duration: d / 2, ease: "power2.out", yoyo: true, repeat: 1 }, at);
    },
    moveTo(tl, el, at, vars, d = 0.5) {
      tl.to(el, Object.assign({ duration: d, ease: "power2.inOut" }, vars), at);
    },
    /* show text only inside [inAt, outAt): blur in, hold dead still, quick fade out */
    textWindow(tl, el, inAt, outAt, style = "blur") {
      if (style === "words") SK.wordsIn(tl, el, inAt); else if (style === "slide") SK.slideUp(tl, el, inAt); else SK.blurIn(tl, el, inAt);
      const outD = Math.min(0.18, Math.max(0.06, (outAt - inAt) * 0.15));
      SK.fadeOut(tl, el, outAt - outD - 1 / 30, outD);
    },
    /* show/hide a full-frame shot layer at exact times (hard cuts inside a scene) */
    shotWindow(tl, el, inAt, outAt) {
      tl.set(el, { opacity: 0 }, 0);
      tl.set(el, { opacity: 1 }, inAt);
      tl.set(el, { opacity: 0 }, outAt);
    },

    /* ---------- scene transitions (played by the INCOMING scene over the outgoing one) ---------- */
    transitionIn(tl, stage, type, d = 0.4) {
      const t = (type || "cut").toLowerCase();
      if (t.includes("fade-from-black") || t.includes("fade from black")) {
        tl.fromTo(stage, { opacity: 0 }, { opacity: 1, duration: d, ease: "power1.out" }, 0);
      } else if (t.includes("push")) {
        const dir = t.includes("right") ? -1 : 1; // push-left: new scene enters from the right
        tl.fromTo(stage, { xPercent: 100 * dir }, { xPercent: 0, duration: d, ease: "power3.inOut" }, 0);
      } else if (t.includes("wipe")) {
        tl.fromTo(stage, { clipPath: "inset(0 100% 0 0)" }, { clipPath: "inset(0 0% 0 0)", duration: d, ease: "power2.inOut" }, 0);
      } else if (t.includes("cross") || t.includes("dissolve")) {
        tl.fromTo(stage, { opacity: 0 }, { opacity: 1, duration: d, ease: "power1.inOut" }, 0);
      } else if (t.includes("zoom")) {
        tl.fromTo(stage, { opacity: 0, scale: 1.15 }, { opacity: 1, scale: 1, duration: d, ease: "power3.out" }, 0);
      } else if (t.includes("match")) {
        // match cut: the shared shape carries the eye; the scene itself settles from slightly large
        tl.fromTo(stage, { opacity: 0, scale: 1.04 }, { opacity: 1, scale: 1, duration: Math.max(d, 0.1), ease: "power3.out" }, 0);
      } else if (t.includes("dip")) {
        tl.fromTo(stage, { opacity: 0 }, { opacity: 1, duration: 0.1, ease: "none" }, 0);
      } else {
        tl.set(stage, { opacity: 1 }, 0); // hard cut
      }
    },
    /* the video's final fade to black (style guide: fades only at start and end) */
    fadeToBlack(tl, stage, at, d = 0.6) {
      tl.fromTo(stage, { opacity: 1 }, { opacity: 0, duration: d, ease: "power1.in", immediateRender: false }, at);
    },
  };
  window.SK = SK;
})();
