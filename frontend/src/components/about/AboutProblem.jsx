import { Type, Image, FileText, QrCode } from "lucide-react";

import Container from "../common/Container";
import Section from "../common/Section";
import { Reveal } from "../common/Reveal";
import AboutSectionHead from "./AboutSectionHead";

const vectors = [
  {
    title: "Text",
    detail: "A command hidden inside a harmless-looking prompt.",
    icon: Type,
  },
  {
    title: "Images",
    detail: "Malicious text rendered into pixels the model unwittingly reads.",
    icon: Image,
  },
  {
    title: "PDFs & documents",
    detail: "Payloads buried in layers and metadata.",
    icon: FileText,
  },
  {
    title: "QR & encoded content",
    detail: "Base64, URL and zero-width tricks that mask intent.",
    icon: QrCode,
  },
];

export default function AboutProblem() {
  return (
    <Section className="py-24 sm:py-28">
      <div id="problem">
        <Container className="max-w-3xl">
          <Reveal>
            <AboutSectionHead
              label="Problem"
              title="Prompt injection turns the model into the attacker's tool."
            />
          </Reveal>

          <Reveal className="mt-8 space-y-5">
            <p className="text-base leading-relaxed text-muted">
              Modern AI systems are driven by natural-language instructions,
              and that affordance is the vulnerability. A prompt injection
              hides a command inside content the model itself reads, such as an
              image, a PDF layer, a QR code, or an encoded string, so the
              instruction appears to come from the model&apos;s own context
              rather than from an untrusted source.
            </p>
            <p className="text-base leading-relaxed text-muted">
              The consequences are operational, not theoretical: the model
              ignores the operator&apos;s instructions, leaks private context,
              or performs actions nobody authorized.
            </p>
          </Reveal>

          <Reveal className="mt-10 rounded-2xl border-l-4 border-primary bg-surface p-6 sm:p-7">
            <p className="text-lg italic leading-relaxed text-content">
              Because the payload rides inside otherwise benign media, most
              input filters never see it and the compromise is silent.
            </p>
          </Reveal>

          <Reveal className="mt-12">
            <p className="font-mono text-[11px] uppercase tracking-[0.25em] text-faint">
              Attack surface
            </p>
            <div className="mt-5 grid gap-4 sm:grid-cols-2">
              {vectors.map((v) => (
                <div
                  key={v.title}
                  className="flex gap-4 rounded-2xl border border-border/70 bg-surface p-5"
                >
                  <span className="flex h-11 w-11 shrink-0 items-center justify-center rounded-xl bg-primary-subtle text-primary">
                    <v.icon className="h-5 w-5" />
                  </span>
                  <div>
                    <h3 className="text-base font-semibold text-content">
                      {v.title}
                    </h3>
                    <p className="mt-1 text-sm leading-relaxed text-muted">
                      {v.detail}
                    </p>
                  </div>
                </div>
              ))}
            </div>
          </Reveal>
        </Container>
      </div>
    </Section>
  );
}