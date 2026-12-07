import { FormEvent, useState } from "react";
import { Link } from "react-router-dom";
import { useAuth } from "../context/AuthContext";
import { api } from "../services/api";
import type { AIConfig, Campaign, Language } from "../types";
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
function Configuration({
  initial,
  reload,
}: {
  initial: AIConfig;
  reload: () => unknown;
}) {
  const [form, setForm] = useState(initial);
  const [key, setKey] = useState("");
  const [message, setMessage] = useState("");
  const mutation = useMutation();
  const save = (event: FormEvent) => {
    event.preventDefault();
    void mutation.run(async () => {
      const {
        enabled,
        provider,
        model,
        daily_limit,
        input_price,
        output_price,
      } = form;
      await api("/ai/config", "PUT", {
        enabled,
        provider,
        model,
        daily_limit,
        input_price,
        output_price,
        api_key: key || null,
      });
      setKey("");
      setMessage("Tenant AI settings saved.");
      reload();
    });
  };
  const test = () =>
    mutation.run(async () => {
      if (
        !window.confirm(
          "Send a connection-test request to the saved external provider? This consumes quota and may incur cost.",
        )
      )
        return;
      await api("/ai/test-connection", "POST");
      setMessage("Provider connection test succeeded.");
    });
  return (
    <Card>
      <h2 className="font-semibold mb-4">Administrator configuration</h2>
      <ErrorNotice message={mutation.error} />
      {message && (
        <p role="status" className="text-teal-200 my-3">
          {message}
        </p>
      )}
      <form onSubmit={save} className="grid md:grid-cols-2 gap-4">
        <Field label="Provider">
          <select
            className={inputClass}
            value={form.provider}
            onChange={(e) =>
              setForm({
                ...form,
                provider: e.target.value as AIConfig["provider"],
              })
            }
          >
            <option value="openrouter">OpenRouter</option>
            <option value="qwen">Qwen / DashScope</option>
          </select>
        </Field>
        <Field label="Model identifier">
          <input
            className={inputClass}
            maxLength={160}
            value={form.model}
            onChange={(e) => setForm({ ...form, model: e.target.value })}
          />
        </Field>
        <Field
          label={
            initial.api_key_set
              ? "Replace encrypted API key (blank = unchanged)"
              : "API key"
          }
        >
          <input
            type="password"
            autoComplete="new-password"
            className={inputClass}
            maxLength={512}
            value={key}
            onChange={(e) => setKey(e.target.value)}
          />
        </Field>
        <Field label="External request limit per day">
          <input
            type="number"
            min={1}
            max={1000}
            required
            className={inputClass}
            value={form.daily_limit}
            onChange={(e) =>
              setForm({ ...form, daily_limit: Number(e.target.value) })
            }
          />
        </Field>
        {(["input_price", "output_price"] as const).map((field) => (
          <Field
            key={field}
            label={`${field === "input_price" ? "Input" : "Output"} USD per million tokens (blank = unknown)`}
          >
            <input
              type="number"
              min={0}
              max={1000}
              step="any"
              className={inputClass}
              value={form[field] ?? ""}
              onChange={(e) =>
                setForm({
                  ...form,
                  [field]:
                    e.target.value === "" ? null : Number(e.target.value),
                })
              }
            />
          </Field>
        ))}
        <label className="text-sm flex gap-2">
          <input
            type="checkbox"
            checked={form.enabled}
            onChange={(e) => setForm({ ...form, enabled: e.target.checked })}
          />
          Enable external trainer assistance
        </label>
        <p className="text-xs text-slate-400">
          Saved price version: {initial.price_version}. Changing providers
          clears the previous key. Keys never appear in API responses.
        </p>
        <Button type="submit" disabled={mutation.busy}>
          Save AI settings
        </Button>
        <Button
          tone="secondary"
          disabled={mutation.busy || !initial.enabled}
          onClick={test}
        >
          Test saved connection (external)
        </Button>
      </form>
    </Card>
  );
}
export default function AIAssistant() {
  const resource = useResource<AIConfig>("/ai/status");
  const campaigns = useResource<Campaign[]>("/campaigns?limit=200");
  const { session } = useAuth();
  const mutation = useMutation();
  const [objective, setObjective] = useState("");
  const [text, setText] = useState("");
  const [language, setLanguage] = useState<Language>("en");
  const [campaign, setCampaign] = useState("");
  const [consent, setConsent] = useState(false);
  const [draft, setDraft] = useState<{
    subject: string;
    body: string;
    lesson: string;
  } | null>(null);
  const generate = (event: FormEvent) => {
    event.preventDefault();
    void mutation.run(async () => {
      setDraft(null);
      setDraft(
        await api("/ai/draft", "POST", {
          objective,
          training_text: text,
          language,
          campaign_id: campaign || null,
        }),
      );
    });
  };
  return (
    <Page
      title="Optional trainer AI"
      subtitle="Draft fictional wording only. No participant data, autonomous messages, live-session changes, or scoring decisions."
      actions={
        <Link className="text-teal-200" to="/usage">
          Usage & costs →
        </Link>
      }
    >
      <ResourceState {...resource} retry={resource.reload} />
      {resource.data && !resource.error && (
        <>
          <Badge>
            {resource.data.enabled
              ? "External assistance enabled"
              : "Offline core · AI disabled"}
          </Badge>
          {session?.user.role === "admin" && (
            <Configuration initial={resource.data} reload={resource.reload} />
          )}
          <Card>
            <h2 className="font-semibold mb-4">Request an unapproved draft</h2>
            <ErrorNotice message={mutation.error} />
            <form onSubmit={generate} className="space-y-4">
              <fieldset
                disabled={!resource.data.enabled || mutation.busy}
                className="space-y-4"
              >
                <Field label="Learning objective">
                  <input
                    required
                    minLength={5}
                    maxLength={500}
                    className={inputClass}
                    value={objective}
                    onChange={(e) => setObjective(e.target.value)}
                  />
                </Field>
                <Field label="Selected fictional training text">
                  <textarea
                    required
                    minLength={10}
                    maxLength={3000}
                    rows={5}
                    className={inputClass}
                    value={text}
                    onChange={(e) => setText(e.target.value)}
                  />
                </Field>
                <div className="grid md:grid-cols-2 gap-4">
                  <Field label="Language">
                    <select
                      className={inputClass}
                      value={language}
                      onChange={(e) => setLanguage(e.target.value as Language)}
                    >
                      <option value="en">English</option>
                      <option value="ur">Roman Urdu</option>
                    </select>
                  </Field>
                  <Field label="Cost attribution">
                    <select
                      className={inputClass}
                      value={campaign}
                      onChange={(e) => setCampaign(e.target.value)}
                    >
                      <option value="">General administration</option>
                      {campaigns.data?.map((c) => (
                        <option key={c.id} value={c.id}>
                          {c.name}
                        </option>
                      ))}
                    </select>
                  </Field>
                </div>
                <label className="flex gap-3 text-sm">
                  <input
                    required
                    type="checkbox"
                    checked={consent}
                    onChange={(e) => setConsent(e.target.checked)}
                  />
                  I selected fictional text only and authorize sending it to the
                  configured provider. This request may incur cost.
                </label>
                <Button type="submit" disabled={!consent || mutation.busy}>
                  Generate draft (external request)
                </Button>
              </fieldset>
            </form>
            <ErrorNotice message={campaigns.error} />
            {!resource.data.enabled && (
              <p className="text-sm text-slate-400 mt-4">
                An administrator must enable AI. All core training remains
                available without it.
              </p>
            )}
          </Card>
        </>
      )}
      {draft && (
        <Card>
          <Badge>Unapproved AI draft</Badge>
          <p className="text-sm text-amber-200 my-4">
            Review all text and translations before copying into a scenario
            draft. Normal independent approval is still required.
          </p>
          {Object.entries(draft).map(([key, value]) => (
            <div key={key} className="my-4">
              <h3 className="font-semibold capitalize">{key}</h3>
              <p className="whitespace-pre-wrap text-sm mt-2">{value}</p>
            </div>
          ))}
        </Card>
      )}
    </Page>
  );
}
