import { useEffect, useRef } from "react";

function debounce(fn, ms) {
  let id;
  return (...args) => {
    clearTimeout(id);
    id = setTimeout(() => fn(...args), ms);
  };
}

function resolvePrimaryColor() {
  const isDark = document.documentElement.classList.contains("dark");
  if (!isDark) return "#0a1226";
  const color = getComputedStyle(document.documentElement)
    .getPropertyValue("--color-primary")
    .trim();
  return color || "#4f8cff";
}

function hexToRgb(hex) {
  const h = hex.replace("#", "");
  const value =
    h.length === 3
      ? h
          .split("")
          .map((c) => c + c)
          .join("")
      : h;
  return {
    r: parseInt(value.slice(0, 2), 16),
    g: parseInt(value.slice(2, 4), 16),
    b: parseInt(value.slice(4, 6), 16),
  };
}

export default function ParticleField({
  className = "",
  maxParticles = 240,
  radius = 170,
  power = 0.8,
}) {
  const canvasRef = useRef(null);

  useEffect(() => {
    const canvas = canvasRef.current;
    if (!canvas) return;
    const ctx = canvas.getContext("2d");
    if (!ctx) return;

    let width = 0;
    let height = 0;
    let dpr = 1;
    let particles = [];
    let rafId = 0;
    let running = false;
    let lastT = 0;
    let spawnAccum = 0;
    let rgb = hexToRgb(resolvePrimaryColor());
    const pointer = { x: -9999, y: -9999, tx: -9999, ty: -9999 };

    const reducedMotion = window.matchMedia(
      "(prefers-reduced-motion: reduce)",
    ).matches;

    function makeParticle() {
      return {
        x: Math.random() * width,
        y: Math.random() * height,
        vx: (Math.random() - 0.5) * 0.3,
        vy: (Math.random() - 0.5) * 0.3,
        r: 1.5 + Math.random() * 2.2,
        baseAlpha: 0.25 + Math.random() * 0.4,
        phase: Math.random() * Math.PI * 2,
        sway: 0.4 + Math.random() * 0.8,
        age: Math.random() * 1000,
      };
    }

    function targetCount(w, h) {
      let n = Math.round((w * h) / 6500);
      n = Math.max(36, Math.min(maxParticles, n));
      if (w < 640) n = Math.min(n, 130);
      return n;
    }

    function resize() {
      dpr = window.devicePixelRatio || 1;
      const w = canvas.clientWidth;
      const h = canvas.clientHeight;
      if (!w || !h) return;
      width = w;
      height = h;
      canvas.width = Math.round(w * dpr);
      canvas.height = Math.round(h * dpr);
      ctx.setTransform(dpr, 0, 0, dpr, 0, 0);

      const target = targetCount(w, h);
      while (particles.length < target) particles.push(makeParticle());
      if (particles.length > target) particles.length = target;
      for (const p of particles) {
        p.x = Math.min(Math.max(p.x, 0), width);
        p.y = Math.min(Math.max(p.y, 0), height);
      }
    }

    function maybeSpawn(dt) {
      spawnAccum += dt;
      if (spawnAccum < 450) return;
      spawnAccum = 0;
      const softCap = Math.min(
        Math.floor(targetCount(width, height) * 1.5),
        maxParticles,
      );
      if (particles.length >= softCap) return;
      const n = Math.min(2, softCap - particles.length);
      for (let i = 0; i < n; i += 1) particles.push(makeParticle());
    }

    function drawFrame(t, dt) {
      ctx.clearRect(0, 0, width, height);

      pointer.x += (pointer.tx - pointer.x) * 0.06;
      pointer.y += (pointer.ty - pointer.y) * 0.06;

      const time = t / 1000;

      for (const p of particles) {
        p.age += dt;
        p.x += p.vx + Math.sin(time * p.sway + p.phase) * 0.08;
        p.y += p.vy + Math.cos(time * p.sway * 0.8 + p.phase) * 0.08;

        const dx = p.x - pointer.x;
        const dy = p.y - pointer.y;
        const dist = Math.hypot(dx, dy);
        if (dist < radius && dist > 0.001) {
          const force = (1 - dist / radius) * power;
          p.vx += (dx / dist) * force;
          p.vy += (dy / dist) * force;
        }

        const speed = Math.hypot(p.vx, p.vy);
        const maxSpeed = 1.6;
        if (speed > maxSpeed) {
          p.vx = (p.vx / speed) * maxSpeed;
          p.vy = (p.vy / speed) * maxSpeed;
        }
        p.vx *= 0.985;
        p.vy *= 0.985;

        if (p.x < -p.r) p.x = width + p.r;
        else if (p.x > width + p.r) p.x = -p.r;
        if (p.y < -p.r) p.y = height + p.r;
        else if (p.y > height + p.r) p.y = -p.r;

        const fadeIn = Math.min(1, p.age / 700);

        ctx.globalAlpha = p.baseAlpha * fadeIn;
        ctx.fillStyle = `rgba(${rgb.r}, ${rgb.g}, ${rgb.b}, ${p.baseAlpha * fadeIn})`;
        ctx.beginPath();
        ctx.arc(p.x, p.y, p.r, 0, Math.PI * 2);
        ctx.fill();
      }

      ctx.globalAlpha = 1;
    }

    function step(t) {
      if (!running) return;
      const dt = lastT ? t - lastT : 16;
      lastT = t;
      maybeSpawn(dt);
      drawFrame(t, dt);
      rafId = requestAnimationFrame(step);
    }

    function start() {
      if (running) return;
      running = true;
      rafId = requestAnimationFrame(step);
    }

    function stop() {
      if (!running) return;
      running = false;
      cancelAnimationFrame(rafId);
    }

    function onPointerMove(e) {
      const rect = canvas.getBoundingClientRect();
      pointer.tx = e.clientX - rect.left;
      pointer.ty = e.clientY - rect.top;
    }

    function onPointerLeave() {
      pointer.tx = -9999;
      pointer.ty = -9999;
    }

    function onVisibilityChange() {
      if (document.hidden) stop();
      else if (!reducedMotion) start();
    }

    const io = new IntersectionObserver((entries) => {
      const visible = entries.some((entry) => entry.isIntersecting);
      if (visible && !reducedMotion) start();
      else stop();
    });

    const colorObserver = new MutationObserver(() => {
      rgb = hexToRgb(resolvePrimaryColor());
    });

    const onResize = debounce(resize, 150);

    io.observe(canvas);
    colorObserver.observe(document.documentElement, {
      attributes: true,
      attributeFilter: ["class"],
    });
    window.addEventListener("pointermove", onPointerMove, { passive: true });
    window.addEventListener("pointerleave", onPointerLeave);
    window.addEventListener("resize", onResize);
    document.addEventListener("visibilitychange", onVisibilityChange);

    resize();

    if (reducedMotion) {
      drawFrame(0, 0);
    } else {
      start();
    }

    return () => {
      stop();
      io.disconnect();
      colorObserver.disconnect();
      window.removeEventListener("pointermove", onPointerMove);
      window.removeEventListener("pointerleave", onPointerLeave);
      window.removeEventListener("resize", onResize);
      document.removeEventListener("visibilitychange", onVisibilityChange);
    };
  }, [maxParticles, radius, power]);

  return (
    <canvas
      ref={canvasRef}
      aria-hidden="true"
      className={`pointer-events-none absolute inset-0 h-full w-full ${className}`}
    />
  );
}