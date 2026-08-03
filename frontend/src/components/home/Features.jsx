import Container from "../common/Container";
import Section from "../common/Section";

export default function Features() {
  return (
    <Section>
      <Container>
        <h2>Why Promptectify?</h2>

        <ul>
          <li>OCR & Document Processing</li>
          <li>Rule-Based Prompt Injection Detection</li>
          <li>Risk Scoring Engine</li>
          <li>LLM Security Layer</li>
        </ul>
      </Container>
    </Section>
  );
}