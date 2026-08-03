import Container from "../common/Container";
import Section from "../common/Section";
import Button from "../common/Button";

export default function Hero() {
  return (
    <Section>
      <Container>
        <h1>Promptectify</h1>
        <p>Multimodal Visual Prompt Injection Defense</p>
        <Button>Get Started</Button>
        <Button>Learn More</Button>
        <div>Animation here</div>
      </Container>
    </Section>
  );
}