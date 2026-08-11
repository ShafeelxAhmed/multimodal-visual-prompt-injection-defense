import { useEffect, useRef, useState } from "react";
import { animate, useInView, useMotionValue } from "framer-motion";

import { EASE } from "../common/Reveal";

export default function CountUp({ to, className }) {
  const ref = useRef(null);
  const inView = useInView(ref, { once: true, margin: "-40px" });
  const mv = useMotionValue(0);
  const [display, setDisplay] = useState(0);

  useEffect(() => {
    if (!inView) return;
    const controls = animate(mv, to, {
      duration: 1.2,
      ease: EASE,
      onUpdate: (v) => setDisplay(Math.round(v)),
    });
    return () => controls.stop();
  }, [inView, mv, to]);

  return (
    <span ref={ref} className={className}>
      {display}
    </span>
  );
}