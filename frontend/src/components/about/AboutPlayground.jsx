import { ArrowUpRight } from "lucide-react";

import Container from "../common/Container";
import Section from "../common/Section";
import Button from "../common/Button";
import { Reveal } from "../common/Reveal";

export default function AboutPlayground() {
  return (
    <Section className="py-24 sm:py-28">
      <Container className="max-w-3xl">
        <Reveal>
          <div className="relative overflow-hidden rounded-3xl border border-primary/20 bg-gradient-to-br from-primary-subtle via-surface to-surface p-8 text-center sm:p-12">
            <div
              aria-hidden="true"
              className="pointer-events-none absolute -right-16 -top-16 h-56 w-56 rounded-full bg-primary/10 blur-3xl"
            />
            <h2 className="text-3xl font-bold tracking-tight text-content">
              Test it yourself.
            </h2>
            <p className="mx-auto mt-3 max-w-md text-base leading-relaxed text-muted">
              Drop an image, paste a prompt, and watch DeepSight intercept an
              injection before it reaches the model.
            </p>
            <div className="mt-8 flex justify-center">
              <Button to="/playground" size="lg">
                Open Playground
                <ArrowUpRight className="h-4 w-4" />
              </Button>
            </div>
          </div>
        </Reveal>
      </Container>
    </Section>
  );
}