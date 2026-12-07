import { useState } from "react";
import type { MessageContent } from "../../types";

interface AIEmailGeneratorProps {
  scenarioTitle: string;
  targetRole: string;
  onEmailGenerated: (email: MessageContent) => void;
}

export default function AIEmailGenerator({
  scenarioTitle,
  targetRole,
  onEmailGenerated,
}: AIEmailGeneratorProps) {
  const [loading, setLoading] = useState(false);
  const [generatedEmail, setGeneratedEmail] = useState<MessageContent | null>(null);
  const [suspicious, setSuspicious] = useState(true);
  const [error, setError] = useState<string | null>(null);

  const generateEmail = async () => {
    setLoading(true);
    setError(null);
    setGeneratedEmail(null);

    try {
      const response = await fetch("/api/v1/ai/generate-email", {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
        },
        body: JSON.stringify({
          scenario_id: "dummy-scenario-id",
          target_role: targetRole,
          suspicious,
        }),
      });

      const data = await response.json();

      if (!response.ok) {
        throw new Error(data.error || "Failed to generate email");
      }

      if (data.success && data.email) {
        setGeneratedEmail({
          subject: data.email.subject,
          sender: data.email.sender,
          body: data.email.body,
          attachment: "",
          verification: "",
          replies: [],
          debrief: "",
          lesson: "",
        });
        onEmailGenerated({
          subject: data.email.subject,
          sender: data.email.sender,
          body: data.email.body,
          attachment: "",
          verification: "",
          replies: [],
          debrief: "",
          lesson: "",
        });
      }
    } catch (err) {
      setError(err instanceof Error ? err.message : "Unknown error occurred");
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="bg-[#1e293b] rounded-xl border border-slate-600 p-5 space-y-4">
      <div className="flex items-center justify-between">
        <h3 className="text-lg font-semibold text-teal-400">🤖 AI Email Generator</h3>
        <div className="flex gap-2">
          <button
            type="button"
            onClick={() => setSuspicious(true)}
            className={`px-3 py-1 text-xs rounded ${
              suspicious
                ? "bg-red-600 text-white"
                : "bg-slate-700 text-slate-400"
            }`}
          >
            Suspicious
          </button>
          <button
            type="button"
            onClick={() => setSuspicious(false)}
            className={`px-3 py-1 text-xs rounded ${
              !suspicious
                ? "bg-green-600 text-white"
                : "bg-slate-700 text-slate-400"
            }`}
          >
            Legitimate
          </button>
        </div>
      </div>

      {error && (
        <div className="bg-red-900/30 border border-red-500/50 text-red-200 p-3 rounded text-sm">
          {error}
        </div>
      )}

      <div className="space-y-2">
        <label className="text-sm text-slate-400">
          Generating email for: <span className="text-white font-medium">{scenarioTitle}</span>
        </label>
        <p className="text-xs text-slate-500">
          {suspicious
            ? "Generating a suspicious phishing email (simulated attack)"
            : "Generating a legitimate email (safe communication)"}
        </p>
      </div>

      <button
        type="button"
        onClick={generateEmail}
        disabled={loading}
        className={`w-full py-3 px-4 rounded-lg font-medium transition-colors ${
          loading
            ? "bg-teal-700 cursor-wait"
            : "bg-teal-600 hover:bg-teal-500 text-white"
        }`}
      >
        {loading ? (
          <span className="flex items-center justify-center gap-2">
            <svg
              className="animate-spin h-5 w-5"
              xmlns="http://www.w3.org/2000/svg"
              fill="none"
              viewBox="0 0 24 24"
            >
              <circle
                className="opacity-25"
                cx="12"
                cy="12"
                r="10"
                stroke="currentColor"
                strokeWidth="4"
              ></circle>
              <path
                className="opacity-75"
                fill="currentColor"
                d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4zm2 5.291A7.962 7.962 0 014 12H0c0 3.042 1.135 5.824 3 7.938l3-2.647z"
              ></path>
            </svg>
            Generating with AI...
          </span>
        ) : (
          <span className="flex items-center justify-center gap-2">
            <svg
              className="h-5 w-5"
              fill="none"
              viewBox="0 0 24 24"
              stroke="currentColor"
            >
              <path
                strokeLinecap="round"
                strokeLinejoin="round"
                strokeWidth={2}
                d="M19.428 15.428a2 2 0 00-1.022-.547l-2.384-.477a6 6 0 00-3.86.517l-.318.158a6 6 0 01-3.86.517L6.05 15.21a2 2 0 00-1.806.547M8 4h8l-1 1v5.172a2 2 0 00.586 1.414l5 5c1.26 1.26.367 3.414-1.415 3.414H4.828c-1.782 0-2.674-2.154-1.414-3.414l5-5A2 2 0 009 10.172V5L8 4z"
              />
            </svg>
            Generate Email with AI
          </span>
        )}
      </button>

      {generatedEmail && (
        <div className="bg-[#0f172a] rounded-lg border border-teal-500/30 p-4 space-y-3 animate-in fade-in slide-in-from-top-2">
          <h4 className="text-sm font-semibold text-teal-400">Generated Email:</h4>
          
          <div>
            <label className="text-xs text-slate-500">Subject</label>
            <p className="text-sm text-slate-300 font-mono break-words">
              {generatedEmail.subject}
            </p>
          </div>
          
          <div>
            <label className="text-xs text-slate-500">From</label>
            <p className="text-sm text-slate-300 font-mono">
              {generatedEmail.sender}
            </p>
          </div>
          
          <div>
            <label className="text-xs text-slate-500">Body</label>
            <div className="text-sm text-slate-300 whitespace-pre-wrap font-mono text-xs">
              {generatedEmail.body}
            </div>
          </div>
        </div>
      )}
    </div>
  );
}
