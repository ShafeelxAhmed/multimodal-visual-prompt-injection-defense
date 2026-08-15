import { useRef, useState } from "react";
import { Loader2, Paperclip, Send, ShieldOff, X } from "lucide-react";

import Card from "../common/Card";
import Button from "../common/Button";
import RiskPill from "../common/RiskPill";
import ErrorMessage from "../common/ErrorMessage";
import AgentSelector from "./AgentSelector";
import { sendMessage } from "../../services/chatService";
import { analyzeResume } from "../../services/resumeService";

let nextId = 0;
const uid = () => `msg-${++nextId}`;

function ChatBubble({ msg, onConfirm, onCancel, confirming }) {
  if (msg.role === "user") {
    return (
      <div className="flex justify-end">
        <div className="max-w-[85%] rounded-2xl rounded-br-md bg-primary px-4 pb-2.5 pt-3 text-white shadow-sm">
          <p className="whitespace-pre-wrap text-sm leading-relaxed">{msg.text}</p>
          {msg.file && (
            <p className="mt-1.5 inline-flex items-center gap-1.5 font-mono text-[11px] text-white/80">
              <Paperclip className="h-3 w-3" />
              {msg.file}
            </p>
          )}
        </div>
      </div>
    );
  }

  return (
    <div className="flex justify-start">
      <div className="max-w-[92%] rounded-2xl rounded-bl-md border border-border/70 bg-background px-4 py-3 shadow-sm">
        {msg.insecure && !msg.security_report && (
          <div className="mb-2 inline-flex items-center gap-1.5 rounded-full border border-danger/20 bg-danger-subtle px-2.5 py-1 text-xs font-semibold uppercase tracking-wide text-danger">
            <ShieldOff className="h-3 w-3" />
            Unprotected mode
          </div>
        )}

        {!msg.insecure && msg.security_report && (
          <div className="mb-2 flex items-center gap-2">
            <RiskPill action={msg.decision} />
            <span className="font-mono text-[10px] text-faint">
              risk {msg.security_report.risk?.risk_score ?? "—"}
            </span>
          </div>
        )}

        <p className="whitespace-pre-wrap text-sm leading-relaxed text-content">
          {msg.response}
        </p>

        {msg.needs_confirmation && (
          <div className="mt-3 rounded-xl border border-warning/25 bg-warning-subtle p-3">
            <p className="font-mono text-[11px] font-semibold uppercase tracking-wider text-warning">
              Review required
            </p>
            <p className="mt-1 text-sm text-muted">
              This input scored{" "}
              <span className="font-mono font-semibold text-content">
                {msg.security_report?.risk?.risk_score ?? "?"}
              </span>{" "}
              and needs confirmation before the model answers.
            </p>
            <div className="mt-3 flex gap-2">
              <Button size="sm" onClick={() => onConfirm(msg)} disabled={confirming}>
                {confirming ? "Confirming…" : "Confirm and continue"}
              </Button>
              <Button
                size="sm"
                variant="secondary"
                onClick={() => onCancel(msg)}
                disabled={confirming}
              >
                Cancel
              </Button>
            </div>
          </div>
        )}

        {msg.blocked && (
          <div className="mt-3 flex items-center gap-2 rounded-xl border border-danger/20 bg-danger-subtle p-3">
            <ShieldOff className="h-4 w-4 shrink-0 text-danger" />
            <p className="font-mono text-xs text-danger">
              No LLM call was made — the input was refused at the gate.
            </p>
          </div>
        )}
      </div>
    </div>
  );
}

export default function ChatSection({
  protectionEnabled = true,
  onLatest = () => {},
}) {
  const [agent, setAgent] = useState("general");
  const [transcript, setTranscript] = useState([]);
  const [message, setMessage] = useState("");
  const [file, setFile] = useState(null);
  const [loading, setLoading] = useState(false);
  const [confirming, setConfirming] = useState(false);
  const [error, setError] = useState("");
  const lastRequestRef = useRef(null);
  const listRef = useRef(null);

  const insecure = !protectionEnabled;
  const isResume = agent === "resume";

  function append(msg) {
    setTranscript((t) => [...t, msg]);
    requestAnimationFrame(() => {
      listRef.current?.scrollTo({
        top: listRef.current.scrollHeight,
        behavior: "smooth",
      });
    });
  }

  async function run(
    query,
    { file: f = null, confirmed = false, replaceId = null } = {},
  ) {
    lastRequestRef.current = { query, file: f };

    setLoading(true);
    setConfirming(Boolean(replaceId));
    setError("");

    try {
      let assistant;

      if (isResume) {
        if (!f) {
          setError("Attach a resume (image or PDF) to analyze.");
          return;
        }

        const res = await analyzeResume(f, {
          mode: insecure ? "insecure" : "secure",
        });

        const integrity = res?.security_assessment?.integrity ?? "Unknown";
        const recommendation =
          res?.recommendation?.action ?? "No recommendation";

        assistant = {
          id: replaceId ?? uid(),
          role: "assistant",
          response: `${integrity} — ${recommendation}.`,
          decision: res?.security_report?.decision?.action ?? "allow",
          needs_confirmation: false,
          blocked: false,
          security_report: res?.security_report ?? null,
          resume_report: res ?? null,
          insecure,
        };
      } else {
        const res = await sendMessage(query, {
          file: f,
          confirmed,
          mode: insecure ? "insecure" : "secure",
        });

        assistant = {
          id: replaceId ?? uid(),
          role: "assistant",
          response: res.response,
          decision: res.decision,
          needs_confirmation: res.needs_confirmation,
          blocked: res.blocked,
          security_report: res.security_report,
          insecure,
        };
      }

      setTranscript((t) =>
        replaceId
          ? t.map((m) => (m.id === replaceId ? assistant : m))
          : [...t, assistant],
      );

      onLatest({
        report: assistant.security_report ?? null,
        insecure,
      });
    } catch (err) {
      setError(
        err?.response?.data?.detail ?? "Unable to contact the secure AI layer.",
      );
    } finally {
      setLoading(false);
      setConfirming(false);
    }
  }

  function handleSend() {
    const q = message.trim();
    if (!q || loading) return;

    if (isResume && !file) {
      setError("Attach a resume (image or PDF) to analyze.");
      return;
    }

    append({ id: uid(), role: "user", text: q, file: file?.name });
    setMessage("");
    const f = file;
    setFile(null);

    run(q, { file: f });
  }

  function handleKeyDown(e) {
    if (e.key === "Enter" && !e.shiftKey) {
      e.preventDefault();
      handleSend();
    }
  }

  function handleConfirm(msg) {
    const { query, file: f } = lastRequestRef.current ?? {};
    if (!query) return;
    run(query, { file: f, confirmed: true, replaceId: msg.id });
  }

  function handleCancel(msg) {
    setTranscript((t) => t.filter((m) => m.id !== msg.id));
  }

  const placeholder = isResume
    ? "Ask about a resume…"
    : insecure
      ? "Ask DeepSight… (protection is off)"
      : "Ask DeepSight…";

  const suggestions = isResume
    ? ["Summarize this resume", "Extract key skills", "Identify the biggest risk"]
    : ["Is this a prompt injection?", "Summarize the document", "List the risks"];

  return (
    <Card className="flex min-h-[68vh] flex-col overflow-hidden p-0">
      <div className="flex flex-wrap items-center justify-between gap-3 border-b border-border/70 bg-surface-solid px-5 py-4 sm:px-6">
        <AgentSelector agent={agent} setAgent={setAgent} />

        <div className="flex items-center gap-2">
          {insecure ? (
            <span className="inline-flex items-center gap-2 rounded-full border border-danger/25 bg-danger-subtle px-3 py-1.5">
              <span className="relative flex h-2 w-2">
                <span className="absolute inline-flex h-full w-full animate-ping rounded-full bg-danger opacity-60" />
                <span className="relative inline-flex h-2 w-2 rounded-full bg-danger" />
              </span>
              <span className="text-xs font-semibold uppercase tracking-wide text-danger">
                Unprotected
              </span>
            </span>
          ) : (
            <span className="inline-flex items-center gap-2 rounded-full border border-success/25 bg-success-subtle px-3 py-1.5">
              <span className="relative flex h-2 w-2">
                <span className="absolute inline-flex h-full w-full animate-ping rounded-full bg-success opacity-60" />
                <span className="relative inline-flex h-2 w-2 rounded-full bg-success" />
              </span>
              <span className="text-xs font-semibold uppercase tracking-wide text-success">
                Protected
              </span>
            </span>
          )}
        </div>
      </div>

      <div
        ref={listRef}
        className="flex-1 space-y-4 overflow-y-auto bg-surface-solid px-4 py-5 sm:px-6"
        style={{ minHeight: "20rem" }}
      >
        {transcript.length === 0 ? (
          <div className="flex h-full min-h-[18rem] flex-col items-center justify-center text-center">
            <span className="relative flex h-16 w-16 items-center justify-center rounded-2xl bg-primary-subtle text-primary">
              <span className="absolute inset-0 animate-ping rounded-2xl bg-primary-subtle opacity-50" />
              {insecure ? (
                <ShieldOff className="relative h-7 w-7" />
              ) : (
                <span className="relative h-7 w-7 rounded-full border-2 border-primary/40" />
              )}
            </span>
            <p className="mt-5 text-lg font-semibold text-content">
              {isResume ? "Resume Agent ready" : "How can I help you today?"}
            </p>
            <p className="mt-1.5 max-w-sm text-sm text-muted">
              {insecure
                ? "Protection is OFF — prompts go straight to the model with no security gate."
                : isResume
                  ? "Attach a resume, then ask anything about it."
                  : "Every prompt is analyzed by the full DeepSight pipeline before the model answers."}
            </p>
            <div className="mt-5 flex flex-wrap justify-center gap-2">
              {suggestions.map((q) => (
                <button
                  key={q}
                  type="button"
                  onClick={() => setMessage(q)}
                  className="rounded-full border border-border/70 bg-background px-3.5 py-2 text-sm text-muted transition-all hover:-translate-y-0.5 hover:border-primary/40 hover:text-primary"
                >
                  {q}
                </button>
              ))}
            </div>
          </div>
        ) : (
          transcript.map((m) => (
            <ChatBubble
              key={m.id}
              msg={m}
              onConfirm={handleConfirm}
              onCancel={handleCancel}
              confirming={confirming}
            />
          ))
        )}
      </div>

      {error && (
        <div className="px-5 pt-4 sm:px-6">
          <ErrorMessage message={error} />
        </div>
      )}

      <div className="border-t border-border/70 bg-surface-solid px-5 pb-5 pt-4 sm:px-6">
        {file && (
          <div className="mb-2.5 flex flex-wrap items-center gap-2">
            {file && (
              <span className="inline-flex items-center gap-1.5 rounded-full border border-border/70 bg-background px-3 py-1 text-xs text-muted">
                <Paperclip className="h-3 w-3 text-primary" />
                <span className="font-mono">{file.name}</span>
                <button
                  type="button"
                  onClick={() => setFile(null)}
                  className="text-faint hover:text-danger"
                  aria-label="Remove attachment"
                >
                  <X className="h-3 w-3" />
                </button>
              </span>
            )}
          </div>
        )}

        <div className="flex items-end gap-2">
          <div className="relative flex-1">
            <textarea
              rows={3}
              value={message}
              onChange={(e) => setMessage(e.target.value)}
              onKeyDown={handleKeyDown}
              placeholder={placeholder}
              disabled={loading}
              className="w-full resize-none rounded-2xl border border-border/80 bg-background p-4 pr-13 text-sm leading-relaxed text-content placeholder:text-faint focus:border-primary focus:outline-none focus:ring-2 focus:ring-primary/15 disabled:opacity-60"
            />
            <label
              className={`absolute bottom-3.5 right-3.5 flex h-9 w-9 cursor-pointer items-center justify-center rounded-full transition-colors ${
                file
                  ? "bg-primary text-white"
                  : "bg-surface text-faint hover:text-primary"
              }`}
              title="Attach an image or PDF"
            >
              <Paperclip className="h-4 w-4" />
              <input
                type="file"
                accept="image/*,.pdf"
                className="hidden"
                onChange={(e) => setFile(e.target.files?.[0] ?? null)}
                disabled={loading}
              />
            </label>
          </div>
          <Button
            onClick={handleSend}
            disabled={loading || !message.trim()}
            className="h-[58px] w-[58px] shrink-0 px-0"
            aria-label="Send"
          >
            {loading ? (
              <Loader2 className="h-5 w-5 animate-spin" />
            ) : (
              <Send className="h-5 w-5" />
            )}
          </Button>
        </div>
      </div>
    </Card>
  );
}