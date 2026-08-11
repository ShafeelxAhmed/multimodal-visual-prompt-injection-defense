import { ScanText } from "lucide-react";

import Container from "../common/Container";
import Section from "../common/Section";
import { Reveal } from "../common/Reveal";
import { InfiniteSlider } from "../ui/LogoMarquee";
import AboutSectionHead from "./AboutSectionHead";

const techLogos = [
  { name: "React", src: "https://svgl.app/library/react_dark.svg" },
  { name: "Tailwind", src: "https://svgl.app/library/tailwindcss.svg" },
  { name: "FastAPI", src: "https://svgl.app/library/fastapi.svg" },
  { name: "Python", src: "https://svgl.app/library/python.svg" },
  { name: "Gemini", src: "https://svgl.app/library/gemini.svg" },
  { name: "OpenCV", src: "https://cdn.simpleicons.org/opencv/384354" },
  { name: "PostgreSQL", src: "https://svgl.app/library/postgresql.svg" },
  { name: "EasyOCR", icon: ScanText },
];

export default function AboutStack() {
  return (
    <Section className="bg-surface py-24 sm:py-28">
      <div id="stack">
        <Container className="max-w-3xl">
          <Reveal>
            <AboutSectionHead
              label="Stack"
              title="No black boxes in the stack."
              lead="A FastAPI security core, an EasyOCR and OpenCV extraction layer, a Gemini-powered judge, and a React frontend that only ever talks to the API."
            />
          </Reveal>

          <Reveal className="mt-12">
            <InfiniteSlider
              gap={24}
              reverse
              duration={55}
              durationOnHover={20}
              className="[mask-image:linear-gradient(to_right,transparent,black_10%,black_90%,transparent)]"
            >
              {techLogos.map((t) => (
                <div
                  key={t.name}
                  className="flex items-center gap-3 whitespace-nowrap rounded-full border border-border/70 bg-surface px-6 py-3 shadow-card transition-colors hover:border-border-strong"
                >
                  {t.src ? (
                    <img
                      src={t.src}
                      alt={t.name}
                      loading="lazy"
                      className="h-5 w-auto select-none"
                    />
                  ) : (
                    <t.icon className="h-5 w-5 text-muted" />
                  )}
                  <span className="text-sm font-medium text-content">
                    {t.name}
                  </span>
                </div>
              ))}
            </InfiniteSlider>
          </Reveal>
        </Container>
      </div>
    </Section>
  );
}