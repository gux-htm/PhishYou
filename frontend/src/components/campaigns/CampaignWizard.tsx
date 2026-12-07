import { FormEvent, useId, useState, useEffect } from "react";
import { Link, useNavigate } from "react-router-dom";
import { api } from "../../services/api";
import type { Campaign, Scenario, User, MessageContent } from "../../types";
import {
  Button,
  Card,
  ErrorNotice,
  Field,
  inputClass,
  ResourceState,
  useMutation,
  useResource,
} from "../common/TrainingUI";
import AIEmailGenerator from "../ai/AIEmailGenerator";

export default function CampaignWizard({ initial }: { initial?: Campaign }) {
  const navigate = useNavigate();
  const mutation = useMutation();
  const scenarios = useResource<Scenario[]>("/scenarios?limit=200");
  const users = useResource<User[]>("/organizations/me/users?limit=200");

  const [step, setStep] = useState(1);
  const [showPreview, setShowPreview] = useState(false);
  const [showAIEmail, setShowAIEmail] = useState(false);
  const [generatedEmail, setGeneratedEmail] = useState<MessageContent | null>(null);
  const [previewScenarioId, setPreviewScenarioId] = useState<string>("");
  const [emailPreview, setEmailPreview] = useState<MessageContent | null>(null);

  const [name, setName] = useState(initial?.name || "");
  const [due, setDue] = useState(() => {
    if (!initial?.due_at) return "";
    const date = new Date(initial.due_at);
    return new Date(date.getTime() - date.getTimezoneOffset() * 60000)
      .toISOString()
      .slice(0, 16);
  });
  const [selected, setSelected] = useState<string[]>(
    initial?.scenario_ids || [],
  );
  const [participants, setParticipants] = useState<string[]>(
    initial?.assignments?.map((a) => a.user_id) || [],
  );
  const [authorized, setAuthorized] = useState(initial?.authorized || false);

  const toggle = (list: string[], id: string) =>
    list.includes(id) ? list.filter((i) => i !== id) : [...list, id];

  const guidanceId = useId();

  // Add debug logging
  console.log('Scenarios:', scenarios.data, 'Loading:', scenarios.loading, 'Error:', scenarios.error);
  console.log('Users:', users.data, 'Loading:', users.loading, 'Error:', users.error);

  const approved = scenarios.data?.filter((s) => s.status === "approved") || [];
  const eligible =
    users.data?.filter((u) => u.active && u.role === "participant") || [];

  const selectedScenarios = approved.filter((s) => selected.includes(s.id));

  const unavailableScenarios =
    !scenarios.loading &&
    !scenarios.error &&
    selected.some((id) => !approved.some((s) => s.id === id));

  const unavailableParticipants =
    !users.loading &&
    !users.error &&
    participants.some((id) => !eligible.some((u) => u.id === id));

  // Email preview logic
  useEffect(() => {
    if (previewScenarioId && approved.length > 0) {
      const scenario = approved.find(s => s.id === previewScenarioId);
      if (scenario && scenario.variants?.en?.baseline) {
        setEmailPreview(scenario.variants.en.baseline);
      }
    }
  }, [previewScenarioId, approved]);

  const blockers: string[] = [];
  if (!name.trim()) blockers.push("Enter a campaign name.");
  if (
    !due ||
    !Number.isFinite(Date.parse(due)) ||
    Date.parse(due) <= Date.now()
  ) {
    blockers.push("Choose a due date in the future.");
  }
  if (scenarios.loading || users.loading)
    blockers.push("Wait for scenarios and participants to finish loading.");
  if (scenarios.error)
    blockers.push("Scenario records could not be loaded. Use Retry above.");
  if (users.error)
    blockers.push("Participant records could not be loaded. Use Retry above.");
  if (!scenarios.loading && !scenarios.error) {
    if (!approved.length)
      blockers.push(
        "No approved scenarios are available. Review a policy, link it to scenario drafts, and complete independent approval in the scenario library.",
      );
    if (selected.length < 2 || selected.length > 12)
      blockers.push(
        `Select 2–12 approved scenarios (${selected.length} selected).`,
      );
    if (unavailableScenarios)
      blockers.push(
        "Some selected scenarios are no longer approved. Clear unavailable selections and choose approved replacements.",
      );
    if (
      selected.length >= 2 &&
      (!selectedScenarios.some((s) => s.suspicious) ||
        !selectedScenarios.some((s) => !s.suspicious))
    ) {
      blockers.push(
        "Include at least one suspicious and one legitimate scenario.",
      );
    }
  }
  if (!users.loading && !users.error) {
    if (!eligible.length)
      blockers.push(
        "No active participant accounts are available. Ask an administrator to create or activate them.",
      );
    if (!participants.length)
      blockers.push("Select at least one active participant.");
    if (unavailableParticipants)
      blockers.push(
        "Some selected participants are no longer available. Clear unavailable selections and choose active participants.",
      );
  }

  // Handle Save Draft
  function handleSaveDraft(e: FormEvent) {
    e.preventDefault();
    if (blockers.length > 0) {
      alert("Please fix the issues below before saving.");
      return;
    }

    void mutation.run(async () => {
      const result = await api<Campaign>(
        initial ? `/campaigns/${initial.id}` : "/campaigns",
        initial ? "PUT" : "POST",
        {
          name,
          due_at: new Date(due).toISOString(),
          scenario_ids: selected,
          participant_ids: participants,
          authorized,
        },
      );
      navigate(`/campaigns/${result.id}`);
    });
  }

  return (
    <form onSubmit={handleSaveDraft} className="space-y-5">
      <ErrorNotice message={mutation.error} />
      <ResourceState {...scenarios} retry={scenarios.reload} />
      <ResourceState {...users} retry={users.reload} />
      <Card>
        <div className="grid md:grid-cols-2 gap-5">
          <Field label="Campaign name">
            <input
              className={inputClass}
              value={name}
              onChange={(e) => setName(e.target.value)}
              maxLength={160}
              required
            />
          </Field>
          <Field label="Due date (your local time)">
            <input
              type="datetime-local"
              className={inputClass}
              value={due}
              onChange={(e) => setDue(e.target.value)}
              required
            />
          </Field>
        </div>
      </Card>
      <div className="grid lg:grid-cols-2 gap-5">
        <Card>
          <h2 className="font-semibold mb-2">Approved scenarios</h2>
          <p className="text-xs text-slate-500 mb-4">
            Choose 2–12, including suspicious and legitimate messages. Each
            includes a baseline and a follow-up form.
          </p>
          {approved.map((s) => (
            <label
              key={s.id}
              className="flex gap-3 py-3 border-t border-slate-800 text-sm"
            >
              <input
                type="checkbox"
                checked={selected.includes(s.id)}
                onChange={() => setSelected(toggle(selected, s.id))}
              />
              <span>
                {s.title}
                <small className="block text-slate-500">
                  Version {s.version} ·{" "}
                  {s.suspicious ? "Suspicious" : "Legitimate"} · {s.objective}
                </small>
              </span>
            </label>
          ))}
          {!scenarios.loading && !scenarios.error && !approved.length && (
            <p className="text-sm text-amber-200">
              Approve scenarios in the scenario library first.
            </p>
          )}
        </Card>
        <Card>
          <h2 className="font-semibold mb-2">Participants</h2>
          <p className="text-xs text-slate-500 mb-4">
            Each learner must give consent after launch. Selection is not
            consent.
          </p>
          {eligible.map((u) => (
            <label
              key={u.id}
              className="flex gap-3 py-3 border-t border-slate-800 text-sm"
            >
              <input
                type="checkbox"
                checked={participants.includes(u.id)}
                onChange={() => setParticipants(toggle(participants, u.id))}
              />
              <span>
                {u.name}
                <small className="block text-slate-500">{u.email}</small>
              </span>
            </label>
          ))}
        </Card>
      </div>
      <Card>
        <label className="flex gap-3 text-sm">
          <input
            type="checkbox"
            checked={authorized}
            onChange={(e) => setAuthorized(e.target.checked)}
          />
          <span>
            I have documented authorization to run this controlled training for
            these participants. No external messages, real credentials, or real
            transactions will be used.
          </span>
        </label>
      </Card>
      <section
        id={guidanceId}
        aria-live="polite"
        aria-atomic="true"
        className="rounded-xl border border-slate-700 bg-[#141c27] p-4 space-y-3 text-sm"
      >
        <h2 className="font-semibold text-white">
          {mutation.busy
            ? "Saving draft…"
            : blockers.length
              ? "Before you can save this draft"
              : "Ready to save draft"}
        </h2>
        {blockers.length > 0 && (
          <ul className="list-disc pl-5 space-y-2 text-amber-200">
            {blockers.map((reason) => (
              <li key={reason}>{reason}</li>
            ))}
          </ul>
        )}
        <div className="flex flex-wrap gap-x-5 gap-y-2">
          <Link className="text-teal-200 underline" to="/policies">
            Review policies
          </Link>
          <Link className="text-teal-200 underline" to="/scenarios">
            Review scenarios
          </Link>
          <Link className="text-teal-200 underline" to="/targets">
            Review participants
          </Link>
        </div>
        {(unavailableScenarios || unavailableParticipants) && (
          <Button
            tone="secondary"
            disabled={mutation.busy}
            onClick={() => {
              if (unavailableScenarios)
                setSelected(
                  selected.filter((id) => approved.some((s) => s.id === id)),
                );
              if (unavailableParticipants)
                setParticipants(
                  participants.filter((id) =>
                    eligible.some((u) => u.id === id),
                  ),
                );
            }}
          >
            Clear unavailable selections
          </Button>
        )}
        <p className="text-slate-400">
          Saving a draft does not launch training. Documented authorization is
          required before submitting for review; a different administrator must
          approve before launch.
        </p>
      </section>

      <div className="flex flex-wrap gap-3">
        {/* Save Draft Button */}
        <Button
          type="button"
          onClick={handleSaveDraft}
          disabled={mutation.busy || blockers.length > 0}
        >
          {mutation.busy ? "Saving draft…" : "💾 Save Draft"}
        </Button>

        {/* Email Preview Button (if scenarios selected) */}
        {selected.length > 0 && (
          <Button
            type="button"
            tone="secondary"
            onClick={() => setShowPreview(!showPreview)}
            disabled={mutation.busy}
          >
            📧 Preview Email
          </Button>
        )}

        {/* Next Step Button */}
        <Button
          type="button"
          tone="primary"
          onClick={() => setStep(2)}
          disabled={mutation.busy || blockers.length > 0}
        >
          Next Step ➡
        </Button>
      </div>

      {/* Email Preview Modal/Section */}
      {showPreview && selected.length > 0 && (
        <Card className="mt-5 bg-[#1e293b] border-slate-600">
          <div className="flex justify-between items-center mb-3">
            <h3 className="font-semibold text-white">📧 Email Preview</h3>
            <button
              onClick={() => setShowPreview(false)}
              className="text-slate-400 hover:text-white"
            >
              ✕ Close
            </button>
          </div>

          {/* Scenario Selector for Preview */}
          <div className="mb-4">
            <label className="text-sm text-slate-300 mb-2 block">
              Select a scenario to preview:
            </label>
            <select
              className={inputClass}
              value={previewScenarioId}
              onChange={(e) => setPreviewScenarioId(e.target.value)}
            >
              <option value="">-- Select a scenario --</option>
              {selectedScenarios.map((s) => (
                <option key={s.id} value={s.id}>
                  {s.title} ({s.suspicious ? "Suspicious" : "Legitimate"})
                </option>
              ))}
            </select>
          </div>

          {/* Email Preview Display */}
          {emailPreview && (
            <div className="space-y-4">
              <div className="bg-[#0f172a] p-4 rounded border border-slate-700">
                <h4 className="font-semibold text-teal-400 mb-2">📧 Subject:</h4>
                <p className="text-slate-300 font-mono">{emailPreview.subject}</p>
              </div>

              <div className="bg-[#0f172a] p-4 rounded border border-slate-700">
                <h4 className="font-semibold text-teal-400 mb-2">👤 From:</h4>
                <p className="text-slate-300">{emailPreview.sender}</p>
              </div>

              <div className="bg-[#0f172a] p-4 rounded border border-slate-700">
                <h4 className="font-semibold text-teal-400 mb-2">📝 Body:</h4>
                <div className="text-slate-300 whitespace-pre-wrap font-mono text-sm">
                  {emailPreview.body}
                </div>
              </div>
            </div>
          )}
        </Card>
      )}

      {/* AI Email Generator */}
      {selected.length > 0 && (
        <Card className="mt-5">
          <div className="flex items-center justify-between mb-3">
            <h2 className="font-semibold text-white">🤖 AI Email Generator</h2>
            <button
              type="button"
              onClick={() => setShowAIEmail(!showAIEmail)}
              className="text-teal-400 hover:text-teal-300 text-sm"
            >
              {showAIEmail ? "Hide" : "Show"}
            </button>
          </div>

          {showAIEmail && (
            <div className="mt-3">
              {selected.length === 1 ? (
                <AIEmailGenerator
                  scenarioTitle={approved.find((s) => s.id === selected[0])?.title || ""}
                  targetRole="Employee"
                  onEmailGenerated={(email) => setGeneratedEmail(email)}
                />
              ) : (
                <p className="text-sm text-slate-400">
                  Select exactly 1 scenario to use AI email generator
                </p>
              )}
            </div>
          )}
        </Card>
      )}

      {/* Step 2 - Campaign Launch */}
      {step === 2 && (
        <Card className="mt-5 bg-[#1e293b] border-slate-600">
          <h2 className="font-semibold text-white mb-4">🚀 Campaign Launch</h2>
          <p className="text-slate-300 mb-4">
            Review your campaign before launching. Participants will receive
            phishing simulation emails after you launch.
          </p>

          <div className="bg-[#0f172a] p-4 rounded mb-4">
            <h3 className="font-semibold text-teal-400 mb-2">Campaign Summary:</h3>
            <ul className="text-slate-300 space-y-2">
              <li>📋 <strong>Campaign Name:</strong> {name}</li>
              <li>📅 <strong>Due Date:</strong> {due}</li>
              <li>🎯 <strong>Scenarios:</strong> {selected.length} selected</li>
              <li>👥 <strong>Participants:</strong> {participants.length}</li>
              <li>🔒 <strong>Authorization:</strong> {authorized ? "Confirmed" : "Not confirmed"}</li>
            </ul>
          </div>

          <div className="flex gap-3">
            <Button
              type="button"
              tone="secondary"
              onClick={() => setStep(1)}
            >
              ← Back
            </Button>

            <Button
              type="button"
              tone="primary"
              onClick={() => navigate("/campaigns")}
            >
              🚀 Launch Campaign
            </Button>
          </div>
        </Card>
      )}
    </form>
  );
}
