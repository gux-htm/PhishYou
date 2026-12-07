import { Link } from "react-router-dom";
import { ArrowRight, ShieldCheck } from "lucide-react";
import {
  Badge,
  Card,
  Empty,
  Metric,
  Page,
  ResourceState,
  useResource,
} from "../components/common/TrainingUI";
import { useAuth } from "../context/AuthContext";
import type { TrainingReport } from "../types";
export default function Dashboard() {
  const { session } = useAuth();
  const resource = useResource<TrainingReport>("/reports");
  const data = resource.data;
  return (
    <Page
      title="Training overview"
      subtitle="Build a repeatable learning cycle, grounded in your organization's procedures."
      actions={
        session?.user.role !== "auditor" && (
          <Link
            className="rounded-lg bg-teal-300 text-slate-950 font-semibold px-4 py-2.5 text-sm"
            to="/campaigns/new"
          >
            Create campaign
          </Link>
        )
      }
    >
      <ResourceState {...resource} retry={resource.reload} />
      {data && !resource.error && (
        <>
          <section className="rounded-2xl border border-teal-300/20 bg-gradient-to-r from-teal-950/50 to-[#141c27] p-7">
            <div className="flex gap-4">
              <ShieldCheck className="text-teal-300 shrink-0" size={30} />
              <div>
                <h2 className="text-xl font-semibold text-white">
                  Better decisions start with practice
                </h2>
                <p className="mt-2 text-sm text-slate-400 max-w-2xl">
                  Assess → simulate → explain → coach → reassess. Exercises stay
                  inside this workspace and require each participant’s consent.
                </p>
              </div>
            </div>
            <div className="mt-5 flex flex-wrap gap-3">
              <Badge>Offline learning core</Badge>
              <Badge>English + Roman Urdu</Badge>
              <Badge>Policy-linked feedback</Badge>
            </div>
          </section>
          <div className="grid sm:grid-cols-2 xl:grid-cols-4 gap-4">
            <Metric label="Running campaigns" value={data.active_campaigns} />
            <Metric
              label="Learners with recorded activity"
              value={data.active_learners}
            />
            <Metric
              label="Completed exercises"
              value={data.completed_exercises}
            />
            <Metric
              label="Paired change"
              value={data.mean_change === null ? "—" : `${data.mean_change} pp`}
              hint={`${data.paired_count} comparable pairs`}
            />
          </div>
          <div className="grid xl:grid-cols-3 gap-5">
            <div className="xl:col-span-2">
              <Card>
                <div className="flex justify-between gap-4 mb-5">
                  <h2 className="font-semibold text-white">Recent campaigns</h2>
                  <Link className="text-teal-200 text-sm" to="/campaigns">
                    View all
                  </Link>
                </div>
                {data.campaigns.length ? (
                  data.campaigns.slice(0, 6).map((c) => (
                    <Link
                      key={c.id}
                      to={`/campaigns/${c.id}`}
                      className="flex justify-between gap-4 py-4 border-t border-slate-800"
                    >
                      <div>
                        <p className="font-medium">{c.name}</p>
                        <p className="text-xs text-slate-500 mt-1">
                          Due {new Date(c.due_at).toLocaleString()}
                        </p>
                      </div>
                      <Badge>{c.status}</Badge>
                    </Link>
                  ))
                ) : (
                  <Empty>Create your first approved training campaign.</Empty>
                )}
              </Card>
            </div>
            <Card>
              <h2 className="font-semibold text-white mb-5">
                Workspace checklist
              </h2>
              <div className="space-y-5 text-sm">
                {[
                  ["/policies", "1. Review organization policies"],
                  ["/scenarios", "2. Approve bilingual scenarios"],
                  ["/campaigns", "3. Assign a controlled exercise"],
                  ["/reports", "4. Examine actual learning outcomes"],
                ].map(([path, label]) => (
                  <Link
                    to={path}
                    key={path}
                    className="flex justify-between text-slate-300 hover:text-teal-200"
                  >
                    {label}
                    <ArrowRight size={16} />
                  </Link>
                ))}
              </div>
              <p className="text-xs text-slate-500 mt-7">
                Seeded content is fictional. Results appear only after
                participants complete exercises.
              </p>
            </Card>
          </div>
        </>
      )}
    </Page>
  );
}
