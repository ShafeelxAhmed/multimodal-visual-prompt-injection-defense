import Container from "../common/Container";
import Section from "../common/Section";

export default function Architecture() {
  return (
    <Section>
      <Container>
        <h2>How It Works</h2>

        <p>
          Upload → OCR → Rule Engine → Risk Engine → Decision Engine → AI
        </p>
      </Container>
    </Section>
  );
}