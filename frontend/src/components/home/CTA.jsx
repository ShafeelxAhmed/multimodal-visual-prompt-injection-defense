import Container from "../common/Container";
import Section from "../common/Section";
import Button from "../common/Button";

export default function CTA() {
  return (
    <Section>
      <Container>
        <h2>Ready to test your prompts?</h2>

        <p>
          Try our secure AI Playground and experience prompt injection
          protection in action.
        </p>

        <Button>Open Playground</Button>
      </Container>
    </Section>
  );
}