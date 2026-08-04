import PageLayout from "../components/layout/PageLayout";
import Container from "../components/common/Container";
import Section from "../components/common/Section";

export default function About() {
  return (
    <PageLayout>
      <Section>
        <Container>
          <h1>About Promptectify</h1>

          <h2>Project Overview</h2>
          <p>
            Promptectify is a multimodal visual prompt injection defense system
            that detects and prevents malicious instructions hidden inside text,
            images, and documents before they reach an AI model.
          </p>

          <h2>Problem Statement</h2>
          <p>
            Modern AI systems can be manipulated using prompt injection attacks.
            These attacks may cause AI models to ignore instructions, leak
            sensitive information, or perform unintended actions.
          </p>

          <h2>Our Solution</h2>
          <p>
            Our system combines OCR, rule-based detection, risk scoring,
            decision making, and LLM analysis to identify suspicious prompts
            before they are processed.
          </p>

          <h2>Technology Stack</h2>

          <ul>
            <li>React</li>
            <li>FastAPI</li>
            <li>Python</li>
            <li>EasyOCR</li>
            <li>Gemini API</li>
            <li>Tailwind CSS</li>
          </ul>

          <h2>Future Scope</h2>

          <ul>
            <li>Support more LLM providers</li>
            <li>Cloud deployment</li>
            <li>Real-time monitoring dashboard</li>
            <li>Enterprise security integrations</li>
          </ul>
        </Container>
      </Section>
    </PageLayout>
  );
}