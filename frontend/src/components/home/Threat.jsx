import {
  FiType,
  FiImage,
  FiFile,
  FiSmartphone,
} from "react-icons/fi";

import Container from "../common/Container";
import Section from "../common/Section";
import { Reveal, RevealGroup, RevealItem } from "../common/Reveal";

const vectors = [
  {
    title: "Text",
    detail: "An instruction hidden inside a harmless-looking prompt.",
    icon: FiType,
  },
  {
    title: "Images",
    detail: "Malicious text rendered into pixels the model unwittingly reads.",
    icon: FiImage,
  },
  {
    title: "PDFs & Documents",
    detail: "Payloads buried inside document layers and metadata.",
    icon: FiFile,
  },
  {
    title: "QR & Encoded Content",
    detail: "Base64, URL and zero-width tricks that mask intent.",
    icon: FiSmartphone,
  },
];

export default function Threat() {
  return (
    <Section className="py-28 sm:py-40">
      <Container>
        <Reveal className="mx-auto max-w-3xl text-center">
          <p className="text-sm font-semibold uppercase tracking-[0.2em] text-primary">
            The threat
          </p>
          <h2 className="mt-7 text-4xl font-bold tracking-tight text-content sm:text-5xl lg:text-6xl">
            AI can be manipulated{" "}
            <span className="text-primary">without anyone noticing.</span>
          </h2>
          <p className="mx-auto mt-6 max-w-xl text-base leading-relaxed text-muted sm:text-lg">
            Prompt injection hides malicious instructions inside the content
            your AI unknowingly reads. A model obeys commands its operator
            never approved — and nobody sees it happen.
          </p>
        </Reveal>

        <RevealGroup className="mt-20 grid gap-6 sm:grid-cols-2 lg:grid-cols-4">
          {vectors.map((v) => (
            <RevealItem key={v.title}>
              <div className="group flex h-full flex-col rounded-[28px] border border-border/70 bg-surface p-8 transition-all duration-300 hover:-translate-y-2 hover:shadow-lift">
                <span className="flex h-14 w-14 items-center justify-center rounded-2xl bg-primary-subtle text-primary transition-transform duration-300 group-hover:scale-105">
                  <v.icon className="h-6 w-6" />
                </span>
                <h3 className="mt-8 text-lg font-semibold text-content">
                  {v.title}
                </h3>
                <p className="mt-3 text-sm leading-relaxed text-muted">
                  {v.detail}
                </p>
              </div>
            </RevealItem>
          ))}
        </RevealGroup>
      </Container>
    </Section>
  );
}