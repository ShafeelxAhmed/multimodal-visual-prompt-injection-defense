import {
  motion,
  useMotionValue,
  useSpring,
  useTransform,
} from "framer-motion";
import { FiArrowUpRight } from "react-icons/fi";

import Container from "../common/Container";
import Button from "../common/Button";
import { EASE } from "../common/Reveal";
import ParticleField from "./ParticleField";

function HeroBackground() {
  const mx = useMotionValue(0);
  const my = useMotionValue(0);
  const sx = useSpring(mx, { stiffness: 50, damping: 22 });
  const sy = useSpring(my, { stiffness: 50, damping: 22 });

  const glowX = useTransform(sx, [-0.5, 0.5], [18, -18]);
  const glowY = useTransform(sy, [-0.5, 0.5], [12, -12]);

  function handleMouse(e) {
    const r = e.currentTarget.getBoundingClientRect();
    mx.set((e.clientX - r.left) / r.width - 0.5);
    my.set((e.clientY - r.top) / r.height - 0.5);
  }

  return (
    <div
      onMouseMove={handleMouse}
      className="pointer-events-none absolute inset-0 overflow-hidden"
      aria-hidden="true"
    >
      <motion.div
        style={{ x: glowX, y: glowY }}
        className="absolute -top-40 left-1/2 h-[46rem] w-[46rem] -translate-x-1/2 rounded-full bg-primary/10 blur-[120px]"
      />
      <ParticleField />
    </div>
  );
}

export default function Hero() {
  return (
    <section className="relative flex min-h-[88svh] flex-col items-center justify-center overflow-hidden">
      <HeroBackground />

      <Container className="relative flex flex-col items-center pt-10 text-center sm:pt-14">
        <motion.div
          initial={{ opacity: 0, y: 16 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.8, ease: EASE }}
          className="inline-flex items-center gap-2 rounded-full border border-border/80 bg-surface/70 px-4 py-1.5 text-xs font-medium text-muted backdrop-blur-sm"
        >
          <span className="h-1.5 w-1.5 rounded-full bg-primary" />
          Multimodal prompt injection defense
        </motion.div>

        <motion.h1
          initial={{ opacity: 0, y: 26 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.9, delay: 0.08, ease: EASE }}
          className="mt-10 leading-none"
        >
          <span className="block text-[clamp(4rem,13vw,11.5rem)] font-bold tracking-tighter text-content">
            DeepSight
          </span>
          <span className="mt-4 block whitespace-nowrap text-[clamp(1.4rem,3.6vw,3.2rem)] font-semibold tracking-tight text-primary sm:mt-5">
            Protect AI Before It Thinks
          </span>
        </motion.h1>

        <motion.p
          initial={{ opacity: 0, y: 24 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.9, delay: 0.18, ease: EASE }}
          className="mt-8 max-w-xl text-pretty text-base leading-relaxed text-muted sm:text-lg"
        >
          DeepSight scans the text, images, and documents your models receive —
          and silently blocks hidden prompt injection before it ever reaches
          them.
        </motion.p>

        <motion.div
          initial={{ opacity: 0, y: 24 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.9, delay: 0.26, ease: EASE }}
          className="mt-11 flex flex-col items-center gap-3 sm:flex-row"
        >
          <Button to="/playground" size="lg">
            Open Playground
            <FiArrowUpRight className="h-4 w-4" />
          </Button>
          <Button to="/about" variant="secondary" size="lg">
            How it works
          </Button>
        </motion.div>
      </Container>
    </section>
  );
}