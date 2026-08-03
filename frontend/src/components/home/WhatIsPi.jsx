import Container from "../common/Container";
import Section from "../common/Section";

export default function WhatIsPI() {
  return (
    <Section>
      <Container>
        <h2>What is Prompt Injection?</h2>

        <p>
          Prompt Injection is a security attack where malicious or hidden
          instructions manipulate an AI model into ignoring its intended
          behavior, leaking information, or executing unintended actions.
        </p>

        <div>
          <div>🖼️ Images</div>
          <div>📄 PDFs</div>
          <div>💬 Text</div>
          <div>🤖 AI Models</div>
        </div>
      </Container>
    </Section>
  );
}