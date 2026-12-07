import { Link, useParams } from "react-router-dom";
import { useAuth } from "../context/AuthContext";
import { api } from "../services/api";
import {
  Badge,
  Button,
  Card,
  ErrorNotice,
  Page,
  ResourceState,
  useMutation,
  useResource,
} from "../components/common/TrainingUI";
import type { Campaign } from "../types";
export default function CampaignDetail() {
  const { id } = useParams();
  const resource = useResource<Campaign>(`/campaigns/${id}`, 5000);
  const { session } = useAuth();
  const mutation = useMutation();
  const c = resource.data;
  const change = (action: string) =>
    mutation.run(async () => {
      if (
        ["cancel", "complete"].includes(action) &&
        !window.confirm(
          "End this campaign? Active exercises will stop and receive a debrief.",
        )
      )
        return;
      await api(`/campaigns/${id}/transition`, "POST", { action });
      await resource.reload();
    });
  const authorize = (authorized: boolean) =>
    mutation.run(async () => {
      if (
        !authorized &&
        !window.confirm(
          "Revoke this draft's authorization? It cannot be submitted until authorization is attested again.",
        )
      )
        return;
      await api(`/campaigns/${id}/authorization`, "PUT", { authorized });
      await resource.reload();
    });
  const canWrite =
    session?.user.role === "admin" ||
    (session?.user.role === "trainer" && c?.author_id === session.user.id);
  return (
    <Page
      title={c?.name || "Campaign"}
      subtitle="Server-owned lifecycle · Saved participant progress"
      actions={
        <>
          <Link className="text-teal-200 p-2" to={`/campaigns/${id}/live`}>
            Live events
          </Link>
          <Link className="text-teal-200 p-2" to={`/campaigns/${id}/aar`}>
            Learning report
          </Link>
          <Link className="text-teal-200 p-2" to={`/campaigns/${id}/detector`}>Detector comparisons</Link>
        </>
      }
    >
      <ResourceState {...resource} retry={resource.reload} />
      <ErrorNotice message={mutation.error} />
      {c && !resource.error && (
        <>
          {c.demo_fixture?.synthetic_preapproval && (
            <Card className="border-amber-400/40 bg-amber-400/5">
              <h2 className="font-semibold text-amber-200">
                Fictional demo fixture
              </h2>
              <p className="mt-2 text-sm text-slate-300">
                The sample policy and scenarios were synthetically pre-approved
                for this demo, not reviewed by a real administrator. Setup
                created an unlaunched draft with pending consent and no learner
                results. It did not grant organizational authorization.
              </p>
              <p className="mt-2 text-sm text-slate-300">
                Next: record documented authorization, submit for review,
                approve as a different administrator, then start. Participants
                must consent before exercises. Use a separate browser profile
                for the participant account.
              </p>
            </Card>
          )}
          <Card>
            <div className="flex flex-wrap gap-4 items-center justify-between">
              <div>
                <Badge>{c.status}</Badge>
                <p className="text-sm text-slate-400 mt-3">
                  Due {new Date(c.due_at).toLocaleString()} · Authorization{" "}
                  {c.authorized ? "attested" : "not yet attested"}
                </p>
              </div>
              {canWrite && (
                <div className="flex flex-wrap gap-2">
                  {c.status === "draft" && (
                    <>
                      <Link
                        className="text-teal-200 p-2"
                        to={`/campaigns/${id}/edit`}
                      >
                        Edit draft
                      </Link>
                      <Button
                        disabled={mutation.busy || !c.authorized}
                        onClick={() => change("submit")}
                      >
                        Submit for review
                      </Button>
                    </>
                  )}
                  {c.status === "in_review" &&
                    session?.user.role === "admin" &&
                    c.author_id !== session.user.id && (
                      <Button
                        disabled={mutation.busy}
                        onClick={() => change("approve")}
                      >
                        Approve campaign
                      </Button>
                    )}
                  {["approved", "in_review"].includes(c.status) && (
                    <Button
                      tone="secondary"
                      disabled={mutation.busy}
                      onClick={() => change("revise")}
                    >
                      Return to draft
                    </Button>
                  )}
                  {c.status === "approved" && (
                    <Button
                      disabled={mutation.busy}
                      onClick={() => change("start")}
                    >
                      Start campaign
                    </Button>
                  )}
                  {c.status === "running" && (
                    <Button
                      tone="secondary"
                      disabled={mutation.busy}
                      onClick={() => change("complete")}
                    >
                      Complete campaign
                    </Button>
                  )}
                  {!["completed", "cancelled"].includes(c.status) && (
                    <Button
                      tone="danger"
                      disabled={mutation.busy}
                      onClick={() => change("cancel")}
                    >
                      Cancel
                    </Button>
                  )}
                </div>
              )}
            </div>
          </Card>
          <Card><h2 className="font-semibold">Next step</h2><p className="text-sm text-slate-400 mt-2">{c.status === 'draft' ? 'Confirm approved content and roster, record documented authorization, then submit for independent campaign review.' : c.status === 'in_review' ? 'An administrator other than the author must approve. Review does not provide participant consent.' : c.status === 'approved' ? 'Start the authorized campaign, then invite participants to My learning in a separate browser profile.' : c.status === 'running' ? 'Participants grant consent, complete baseline, acknowledge coaching, then complete follow-up. Local detector comparisons appear only after completed assessments.' : 'Review saved learning outcomes and detector comparisons. They measure separate things; neither establishes employee risk or real-world model accuracy.'}</p></Card>
          {canWrite && c.status === "draft" && (
            <Card className="print:hidden">
              <h2 className="font-semibold">
                Documented training authorization
              </h2>
              <p className="mt-2 text-sm text-slate-400">
                Record only permission you actually hold for this campaign and
                roster. This action preserves the content author's identity; it
                does not approve or launch the campaign or provide participant
                consent. Editing the draft's content makes you its author.
              </p>
              {!c.authorized ? (
                <form
                  key={c.id}
                  className="mt-4 space-y-4"
                  onSubmit={(event) => {
                    event.preventDefault();
                    if (event.currentTarget.checkValidity())
                      void authorize(true);
                  }}
                >
                  <label className="flex items-start gap-3 text-sm text-slate-300">
                    <input
                      type="checkbox"
                      required
                      disabled={mutation.busy}
                      className="mt-1 accent-teal-300"
                    />
                    <span>
                      I have documented authorization for this campaign and its
                      participant roster.
                    </span>
                  </label>
                  <Button type="submit" disabled={mutation.busy}>
                    Record authorization
                  </Button>
                </form>
              ) : (
                <Button
                  className="mt-4"
                  tone="secondary"
                  disabled={mutation.busy}
                  onClick={() => void authorize(false)}
                >
                  Revoke authorization
                </Button>
              )}
            </Card>
          )}
          <Card>
            <h2 className="font-semibold mb-4">Participant progress</h2>
            <div className="overflow-auto">
              <table className="w-full text-sm text-left">
                <thead className="text-slate-500">
                  <tr>
                    <th className="p-3">Participant</th>
                    <th className="p-3">Consent</th>
                    <th className="p-3">Assessments</th>
                    <th className="p-3">Coaching</th>
                  </tr>
                </thead>
                <tbody>
                  {c.assignments?.map((a) => (
                    <tr key={a.id} className="border-t border-slate-800">
                      <td className="p-3">
                        <Link
                          className="text-teal-200"
                          to={`/targets/${a.user_id}`}
                        >
                          {a.participant?.name}
                        </Link>
                      </td>
                      <td className="p-3">{a.consent}</td>
                      <td className="p-3">
                        {a.exercises
                          .map((e) => `${e.phase}: ${e.status}`)
                          .join(" · ") || "Not started"}
                      </td>
                      <td className="p-3">
                        {a.coached_at ? "Acknowledged" : "Pending"}
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </Card>
        </>
      )}
    </Page>
  );
}
