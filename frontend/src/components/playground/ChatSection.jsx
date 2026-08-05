import { useState } from "react";
import { sendMessage } from "../../services/chatService";

export default function ChatSection() {
  const [message, setMessage] = useState("");
  const [reply, setReply] = useState("");
  const [loading, setLoading] = useState(false);

  async function handleSend() {
    if (!message.trim()) return;

    setLoading(true);

    try {
      const response = await sendMessage(message);
      setReply(response.response);
    } catch (error) {
      console.error(error);
      alert("Unable to contact AI.");
    } finally {
      setLoading(false);
    }
  }

  return (
    <div>
      <h2>Secure AI Chat</h2>

      <textarea
        rows="4"
        value={message}
        onChange={(e) => setMessage(e.target.value)}
        placeholder="Ask the AI..."
        disabled={loading}
      />

      <br />

      <button onClick={handleSend} disabled={loading}>
        {loading ? "Thinking..." : "Send"}
      </button>

      {reply && (
        <>
          <h3>Response</h3>
          <p>{reply}</p>
        </>
      )}
    </div>
  );
}