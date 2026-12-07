import { FormEvent, useState } from "react";
import { useNavigate, useParams } from "react-router-dom";
import { api } from "../services/api";
import { useAuth } from "../context/AuthContext";
import type {
  Language,
  MessageContent,
  Phase,
  Policy,
  Scenario,
} from "../types";
import {
  Badge,
  Button,
  Card,
  ErrorNotice,
  Field,
  inputClass,
  Page,
  ResourceState,
  useMutation,
  useResource,
} from "../components/common/TrainingUI";
import ContentActions from "../components/scenarios/ContentActions";

const emptyMessage = (): MessageContent => ({
  subject: "",
  sender: "training@example.invalid",
  body: "",
  attachment: "Inert fictional attachment preview. No file is downloaded.",
  verification: "",
  replies: [
    "Please verify the fictional reference through the trusted directory.",
  ],
  debrief: "",
  lesson: "",
});
const emptyScenario = (): Omit<
  Scenario,
  "id" | "version" | "status" | "author_id"
> => ({
  title: "",
  objective: "",
  difficulty: "standard",
  suspicious: true,
  verification_required: true,
  policy_id: null,
  variants: {
    en: { baseline: emptyMessage(), followup: emptyMessage() },
    ur: { baseline: emptyMessage(), followup: emptyMessage() },
  },
});
function Editor({
  initial,
  reload,
}: {
  initial?: Scenario;
  reload?: () => unknown;
}) {
  const [draft, setDraft] = useState(initial || emptyScenario());
  const [language, setLanguage] = useState<Language>("en");
  const [phase, setPhase] = useState<Phase>("baseline");
  const [preview, setPreview] = useState(false);
  const [reviewed, setReviewed] = useState('');
  const [confirmed, setConfirmed] = useState(false);
  const policies = useResource<Policy[]>("/policies?limit=200");
  const { session } = useAuth();
  const mutation = useMutation();
  const navigate = useNavigate();
  const canWrite =
    session?.user.role === "admin" ||
    (session?.user.role === "trainer" &&
      (!initial || initial.author_id === session.user.id));
  const readonly = !canWrite || (!!initial && initial.status !== "draft");
  const message = draft.variants[language][phase];
  const dirty = !!initial && JSON.stringify(initial) !== JSON.stringify(draft);
  const setMessage = (key: keyof MessageContent, value: string | string[]) =>
    setDraft({
      ...draft,
      variants: {
        ...draft.variants,
        [language]: {
          ...draft.variants[language],
          [phase]: { ...message, [key]: value },
        },
      },
    });
  const save = (e: FormEvent) => {
    e.preventDefault();
    void mutation.run(async () => {
      const {
        title,
        objective,
        difficulty,
        suspicious,
        verification_required,
        policy_id,
        variants,
      } = draft;
      const row = await api<Scenario>(
        initial ? `/scenarios/${initial.id}` : "/scenarios",
        initial ? "PUT" : "POST",
        {
          title,
          objective,
          difficulty,
          suspicious,
          verification_required,
          policy_id,
          variants,
        },
      );
      if (initial) await reload?.();
      else navigate(`/scenarios/${row.id}`);
    });
  };
  return (
    <div className="space-y-5">
      {initial && (
        <div className="flex gap-3">
          <Badge>{initial.status}</Badge>
          <Badge>Version {initial.version}</Badge>
        </div>
      )}
      <ErrorNotice message={mutation.error} />
      <form onSubmit={save} className="space-y-5">
        <Card>
          <fieldset
            disabled={readonly || mutation.busy}
            className="grid md:grid-cols-2 gap-5"
          >
            <Field label="Title">
              <input
                className={inputClass}
                required
                maxLength={160}
                value={draft.title}
                onChange={(e) => setDraft({ ...draft, title: e.target.value })}
              />
            </Field>
            <Field label="Learning objective">
              <input
                className={inputClass}
                required
                maxLength={120}
                value={draft.objective}
                onChange={(e) =>
                  setDraft({ ...draft, objective: e.target.value })
                }
              />
            </Field>
            <Field label="Difficulty">
              <select
                className={inputClass}
                value={draft.difficulty}
                onChange={(e) =>
                  setDraft({
                    ...draft,
                    difficulty: e.target.value as Scenario["difficulty"],
                  })
                }
              >
                <option>introductory</option>
                <option>standard</option>
                <option>advanced</option>
              </select>
            </Field>
            <Field label="Approved policy section">
              <select
                className={inputClass}
                value={draft.policy_id || ""}
                onChange={(e) =>
                  setDraft({ ...draft, policy_id: e.target.value || null })
                }
              >
                <option value="">No organization policy linked</option>
                {policies.data
                  ?.filter(
                    (p) => p.status === "approved" || p.id === draft.policy_id,
                  )
                  .map((p) => (
                    <option key={p.id} value={p.id}>
                      {p.title} · v{p.version} · {p.section}
                    </option>
                  ))}
              </select>
            </Field>
            <label className="flex gap-2 text-sm">
              <input
                type="checkbox"
                checked={draft.suspicious}
                onChange={(e) =>
                  setDraft({ ...draft, suspicious: e.target.checked })
                }
              />
              Suspicious message (unchecked = legitimate)
            </label>
            <label className="flex gap-2 text-sm">
              <input
                type="checkbox"
                checked={draft.verification_required}
                onChange={(e) =>
                  setDraft({
                    ...draft,
                    verification_required: e.target.checked,
                  })
                }
              />
              Independent verification is required
            </label>
          </fieldset>
          <ErrorNotice message={policies.error} />
        </Card>
        <Card>
          <div className="flex flex-wrap gap-4 items-end mb-5">
            <Field label="Language">
              <select
                className={inputClass}
                value={language}
                onChange={(e) => { setLanguage(e.target.value as Language); setConfirmed(false); setReviewed(''); }}
              >
                <option value="en">English</option>
                <option value="ur">Roman Urdu</option>
              </select>
            </Field>
            <Field label="Assessment form">
              <select
                className={inputClass}
                value={phase}
                onChange={(e) => setPhase(e.target.value as Phase)}
              >
                <option value="baseline">Baseline</option>
                <option value="followup">Follow-up</option>
              </select>
            </Field>
            <Button tone="secondary" onClick={() => setPreview(!preview)}>
              {preview ? "Show fields" : "Preview message"}
            </Button>
          </div>
          <p className="text-xs text-slate-500 mb-5">
            Both languages and forms are required. Actions and scoring remain
            equivalent. Preview is for trainers and does not create participant
            events.
          </p>
          {preview ? (
            <div className="rounded-lg bg-[#0b111a] p-5 space-y-3">
              <h3 className="font-semibold">{message.subject || "Untitled"}</h3>
              <p className="text-xs text-slate-500">From: {message.sender}</p>
              <p className="whitespace-pre-wrap text-sm">
                {message.body || "No content yet."}
              </p>
            </div>
          ) : (
            <fieldset
              disabled={readonly || mutation.busy}
              className="space-y-4"
            >
              {(
                [
                  "subject",
                  "sender",
                  "body",
                  "attachment",
                  "verification",
                  "debrief",
                  "lesson",
                ] as const
              ).map((key) => (
                <Field
                  key={key}
                  label={
                    key === "verification"
                      ? "Trusted-directory verification outcome"
                      : key.charAt(0).toUpperCase() + key.slice(1)
                  }
                >
                  {["subject", "sender"].includes(key) ? (
                    <input
                      className={inputClass}
                      value={message[key]}
                      onChange={(e) => setMessage(key, e.target.value)}
                      maxLength={160}
                      required
                    />
                  ) : (
                    <textarea
                      className={inputClass}
                      rows={3}
                      value={message[key]}
                      onChange={(e) => setMessage(key, e.target.value)}
                      required
                    />
                  )}
                </Field>
              ))}
              <Field label="Scripted sender replies (one per line, maximum three)">
                <textarea
                  className={inputClass}
                  rows={3}
                  value={message.replies.join("\n")}
                  onChange={(e) =>
                    setMessage("replies", e.target.value.split("\n"))
                  }
                  required
                />
              </Field>
            </fieldset>
          )}
        </Card>
        {!readonly && (
          <Button type="submit" disabled={mutation.busy}>
            Save draft
          </Button>
        )}
      </form>
      {initial?.status === 'approved' && session?.user.role === 'admin' && <Card><h2 className="font-semibold">Explicit detector label/language review</h2><p className="text-sm text-slate-400 mt-2">Review both immutable {language === 'en' ? 'English' : 'Roman Urdu'} forms above and attest the authored {initial.suspicious ? 'suspicious' : 'legitimate'} label. The benchmark uses baseline only. Synthetic preapproval does not count. If the label is wrong, create and approve a revision; this review does not edit it.</p>{initial.author_id === session.user.id ? <p className="text-amber-200 mt-3">An administrator other than the author must attest this version.</p> : <div className="space-y-3 mt-4"><label className="flex gap-3 text-sm"><input type="checkbox" checked={confirmed} onChange={e => setConfirmed(e.target.checked)}/>I reviewed the label and both forms in the selected language.</label><Button disabled={!confirmed || mutation.busy} onClick={() => mutation.run(async () => { await api(`/scenarios/${initial.id}/detector-review`, 'POST', { language, label: initial.suspicious ? 'suspicious' : 'legitimate', confirmed: true }); setReviewed(`Immutable ${language} label review saved.`); setConfirmed(false); })}>Attest selected language label</Button>{reviewed && <p role="status" className="text-teal-200">{reviewed}</p>}</div>}</Card>}
      {dirty && (
        <p className="text-sm text-amber-200">
          Save changes before submitting for review.
        </p>
      )}
      {initial && !dirty && !mutation.busy && (
        <ContentActions
          kind="scenarios"
          record={initial}
          onChange={(id) => {
            if (id === initial.id) reload?.();
            else navigate(`/scenarios/${id}`);
          }}
        />
      )}
    </div>
  );
}
function Existing({ id }: { id: string }) {
  const resource = useResource<Scenario>(`/scenarios/${id}`);
  return (
    <>
      <ResourceState {...resource} retry={resource.reload} />
      {resource.data && !resource.error && (
        <Editor
          key={JSON.stringify(resource.data)}
          initial={resource.data}
          reload={resource.reload}
        />
      )}
    </>
  );
}
export default function ScenarioEditor() {
  const { id } = useParams();
  return (
    <Page
      title={id ? "Scenario editor & review" : "New scenario"}
      subtitle="Plain-text fictional training only. Approved versions cannot be changed in place."
    >
      {id ? <Existing id={id} /> : <Editor />}
    </Page>
  );
}
