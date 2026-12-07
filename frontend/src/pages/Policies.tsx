import { FormEvent, useState } from "react";
import { Link, useNavigate, useParams } from "react-router-dom";
import { useAuth } from "../context/AuthContext";
import { api } from "../services/api";
import type { Policy } from "../types";
import ContentActions from "../components/scenarios/ContentActions";
import {
  Badge,
  Button,
  Card,
  Empty,
  ErrorNotice,
  Field,
  inputClass,
  Page,
  Pager,
  ResourceState,
  useMutation,
  useResource,
} from "../components/common/TrainingUI";

function PolicyEditor({
  initial,
  reload,
}: {
  initial?: Policy;
  reload?: () => unknown;
}) {
  const original = initial
    ? {
        title: initial.title,
        source: initial.source,
        section: initial.section,
        text: initial.text,
      }
    : { title: "", source: "", section: "", text: "" };
  const [draft, setDraft] = useState(original);
  const dirty = JSON.stringify(draft) !== JSON.stringify(original);
  const { session } = useAuth();
  const mutation = useMutation();
  const navigate = useNavigate();
  const canWrite =
    session?.user.role === "admin" ||
    (session?.user.role === "trainer" &&
      (!initial || initial.author_id === session.user.id));
  const readonly = !canWrite || (!!initial && initial.status !== "draft");
  const save = (event: FormEvent) => {
    event.preventDefault();
    void mutation.run(async () => {
      const { title, source, section, text } = draft;
      const result = await api<Policy>(
        initial ? `/policies/${initial.id}` : "/policies",
        initial ? "PUT" : "POST",
        { title, source, section, text },
      );
      if (initial) await reload?.();
      else navigate(`/policies/${result.id}`);
    });
  };
  return (
    <div className="space-y-5">
      {initial && (
        <Badge>
          {initial.status} · Version {initial.version}
        </Badge>
      )}
      <ErrorNotice message={mutation.error} />
      <form onSubmit={save} className="space-y-4">
        <Card>
          <fieldset disabled={readonly || mutation.busy} className="space-y-4">
            {(["title", "source", "section", "text"] as const).map((key) => (
              <Field
                key={key}
                label={
                  key === "source"
                    ? "Source reference (plain text)"
                    : key.charAt(0).toUpperCase() + key.slice(1)
                }
              >
                {key === "text" ? (
                  <textarea
                    rows={10}
                    required
                    minLength={10}
                    maxLength={12000}
                    className={inputClass}
                    value={draft[key]}
                    onChange={(e) => {
                      setDraft({ ...draft, [key]: e.target.value });
                    }}
                  />
                ) : (
                  <input
                    required
                    maxLength={
                      key === "source" ? 300 : key === "section" ? 120 : 160
                    }
                    className={inputClass}
                    value={draft[key]}
                    onChange={(e) => {
                      setDraft({ ...draft, [key]: e.target.value });
                    }}
                  />
                )}
              </Field>
            ))}
            {!readonly && (
              <Button type="submit" disabled={mutation.busy}>
                Save policy draft
              </Button>
            )}
          </fieldset>
        </Card>
      </form>
      {dirty && (
        <p className="text-sm text-amber-200">
          Save your changes before submitting for review.
        </p>
      )}
      {initial && !dirty && !mutation.busy && (
        <ContentActions
          kind="policies"
          record={initial}
          onChange={(id) => {
            if (id === initial.id) reload?.();
            else navigate(`/policies/${id}`);
          }}
        />
      )}
    </div>
  );
}
function Existing({ id }: { id: string }) {
  const resource = useResource<Policy>(`/policies/${id}`);
  return (
    <>
      <ResourceState {...resource} retry={resource.reload} />
      {resource.data && !resource.error && (
        <PolicyEditor
          key={JSON.stringify(resource.data)}
          initial={resource.data}
          reload={resource.reload}
        />
      )}
    </>
  );
}
function Library() {
  const [offset, setOffset] = useState(0);
  const resource = useResource<Policy[]>(`/policies?offset=${offset}`);
  return (
    <>
      <ResourceState {...resource} retry={resource.reload} />
      {resource.data && !resource.error && (
        <>
          <div className="grid md:grid-cols-2 gap-4">
            {resource.data.map((policy) => (
              <Card key={policy.id}>
                <Badge>
                  {policy.status} · v{policy.version}
                </Badge>
                <h2 className="mt-3 font-semibold">{policy.title}</h2>
                <p className="text-sm text-slate-400 mt-2">
                  {policy.section} · {policy.source}
                </p>
                <Link
                  className="inline-block mt-4 text-teal-200"
                  to={`/policies/${policy.id}`}
                >
                  Open policy →
                </Link>
              </Card>
            ))}
          </div>
          {!resource.data.length && <Empty>No policies yet.</Empty>}
          <Pager
            offset={offset}
            count={resource.data.length}
            onChange={setOffset}
          />
        </>
      )}
    </>
  );
}
export default function Policies() {
  const { id } = useParams();
  const { session } = useAuth();
  return (
    <Page
      title="Organization policies"
      subtitle="Versioned policy sections, linked to scenario objectives and coaching. Approval requires a different administrator."
      actions={
        <>
          <Link to="/policies" className="text-teal-200">
            Library
          </Link>
          {session?.user.role !== "auditor" && (
            <Link to="/policies/new" className="text-teal-200">
              + New policy
            </Link>
          )}
        </>
      }
    >
      {id === "new" ? (
        <PolicyEditor key="new" />
      ) : id ? (
        <Existing id={id} />
      ) : (
        <Library />
      )}
    </Page>
  );
}
