import { useState } from "react";
import { Link, useParams } from "react-router-dom";
import { useAuth } from "../context/AuthContext";
import { api } from "../services/api";
import type {
  DetectorEvaluation,
  DetectorStatus,
  DetectorSummary,
} from "../types";
import {
  Button,
  Card,
  Empty,
  ErrorNotice,
  Page,
  Pager,
  ResourceState,
  useMutation,
  useResource,
} from "../components/common/TrainingUI";
import {
  DetectorReportView,
  Limitations,
  ModelRulesMetrics,
} from "../components/detector/DetectorViews";

export default function Detector() {
  const { session } = useAuth();
  const writable =
    session?.user.role === "admin" || session?.user.role === "trainer";
  const [offset, setOffset] = useState(0);
  const status = useResource<DetectorStatus>("/detector/status");
  const evaluations = useResource<DetectorEvaluation[]>(
    `/detector/evaluations?offset=${offset}&limit=20`,
  );
  const mutation = useMutation();
  return (
    <Page
      title="Offline detector & evaluations"
      subtitle="A frozen bilingual educational model and a transparent lexical baseline. No inbox scanning, external calls or employee-risk scoring."
    >
      <ResourceState {...status} retry={status.reload} />
      {status.data && (
        <>
          <Card>
            <h2 className="font-semibold">Installed bundle</h2>
            <p className="text-sm mt-3">
              {status.data.available
                ? `${status.data.model_version} · ${status.data.dataset_version} · threshold ${status.data.threshold}`
                : status.data.reason}
            </p>
            <p className="text-xs text-slate-400 mt-3 break-all">
              {status.data.model_digest}
            </p>
            <p className="text-sm text-slate-400 mt-3">
              Core learning works even if the optional detector is unavailable.
            </p>
          </Card>
          {status.data.packaged_benchmark && (
            <>
              <ModelRulesMetrics
                data={status.data.packaged_benchmark.overall}
                title="Frozen synthetic test benchmark (not real-world accuracy)"
              />
              {(["en", "ur"] as const).map((language) => (
                <ModelRulesMetrics
                  key={language}
                  data={status.data!.packaged_benchmark!.languages[language]}
                  title={
                    language === "en"
                      ? "Synthetic English test"
                      : "Synthetic Roman Urdu test"
                  }
                />
              ))}
            </>
          )}
          <Limitations items={status.data.limitations} />
        </>
      )}
      <Card>
        <h2 className="font-semibold">
          Explicitly reviewed organizational benchmarks
        </h2>
        <p className="text-sm text-slate-400 mt-3">
          An administrator other than the scenario author must explicitly attest
          each approved version/language in the scenario editor. Synthetic
          preapproval does not count. A baseline-only benchmark excludes corpus
          overlap and repeated families. At least 20 families and five examples
          per class in each language are required for headline metrics.
          Insufficient evidence is a valid result.
        </p>
        <Link to="/scenarios" className="inline-block text-teal-200 mt-3">
          Open scenarios for independent label review →
        </Link>
        {writable && (
          <div className="mt-4">
            <Button
              disabled={mutation.busy || !status.data?.available}
              onClick={() =>
                mutation.run(async () => {
                  await api("/detector/evaluations", "POST", {});
                  setOffset(0);
                  await evaluations.reload();
                })
              }
            >
              Evaluate explicitly reviewed baselines
            </Button>
          </div>
        )}
      </Card>
      <ErrorNotice message={mutation.error} />
      <ResourceState {...evaluations} retry={evaluations.reload} />
      {evaluations.data && (
        <>
          {!evaluations.data.length && (
            <Empty>
              No persisted evaluations. Packaged metrics above are available
              without seeding. Operators explicitly use detector-init to record
              the synthetic evaluation.
            </Empty>
          )}
          {evaluations.data.map((row) => (
            <section key={row.id} className="space-y-4">
              <Card>
                <h2 className="font-semibold">
                  {row.kind === "synthetic"
                    ? "Persisted synthetic evaluation"
                    : "Operator-attested reviewed benchmark"}
                </h2>
                <p className="text-sm mt-3">
                  {row.metrics.sufficient
                    ? "Minimum evidence met for this benchmark; not independent real-world validation."
                    : "Insufficient evidence for headline metrics."}
                </p>
                <p className="text-xs mt-3 break-all">
                  {row.model_version} · model {row.model_digest} · dataset{" "}
                  {row.dataset_digest}
                </p>
                <details className="mt-3">
                  <summary className="cursor-pointer text-teal-200 text-sm">
                    Counts and exclusions
                  </summary>
                  <pre className="text-xs overflow-auto mt-3">
                    {JSON.stringify(row.counts, null, 2)}
                  </pre>
                </details>
              </Card>
              {row.metrics.overall && (
                <ModelRulesMetrics
                  data={row.metrics.overall}
                  title="Saved overall model-versus-rules metrics"
                />
              )}
              {(["en", "ur"] as const).map((language) => (
                <ModelRulesMetrics
                  key={language}
                  data={row.metrics.languages[language]}
                  title={
                    language === "en"
                      ? "Saved English evidence"
                      : "Saved Roman Urdu evidence"
                  }
                />
              ))}
              <Limitations items={row.limitations} />
            </section>
          ))}
          <Pager
            offset={offset}
            count={evaluations.data.length}
            onChange={setOffset}
            size={20}
          />
        </>
      )}
    </Page>
  );
}

export function CampaignDetector() {
  const { id } = useParams();
  const { session } = useAuth();
  const writable =
    session?.user.role === "admin" || session?.user.role === "trainer";
  const [offset, setOffset] = useState(0);
  const resource = useResource<DetectorSummary>(
    `/campaigns/${id}/detector-results?offset=${offset}&limit=20`,
  );
  const mutation = useMutation();
  const [notice, setNotice] = useState("");
  return (
    <Page
      title="Campaign detector comparisons"
      subtitle="Saved, consent-gated post-completion snapshots. These comparisons are separate from educational scoring and provider costs."
      actions={
        <Link to={`/campaigns/${id}`} className="text-teal-200">
          Back to campaign →
        </Link>
      }
    >
      <Card>
        <p className="text-sm text-slate-400">
          Only completed assessments with consent still granted are eligible.
          Analysis is local, idempotent and bounded to 20 exercises per request;
          repeat explicitly if coverage remains incomplete. Campaign author
          labels and repeated exposures are not independent validation.
        </p>
        {writable && (
          <Button
            className="mt-4"
            disabled={mutation.busy}
            onClick={() =>
              mutation.run(async () => {
                const result = await api<{
                  processed_exercises: number;
                  created_predictions: number;
                }>(`/campaigns/${id}/detector-analysis`, "POST", { limit: 20 });
                setNotice(
                  `Processed ${result.processed_exercises} exercises; saved ${result.created_predictions} new predictions.`,
                );
                await resource.reload();
              })
            }
          >
            Analyze eligible completed assessments
          </Button>
        )}
        {notice && (
          <p role="status" className="text-sm text-teal-200 mt-3">
            {notice}
          </p>
        )}
        <div className="flex flex-wrap gap-4 mt-4 text-teal-200 text-sm">
          <Link to="/detector">Model provenance & benchmarks</Link>
          <Link to={`/campaigns/${id}/report`}>
            Controlled JSON/CSV report exports →
          </Link>
        </div>
      </Card>
      <ErrorNotice message={mutation.error} />
      <ResourceState {...resource} retry={resource.reload} />
      {resource.data && (
        <>
          <DetectorReportView report={resource.data} />
          <Pager
            offset={offset}
            count={resource.data.predictions.length}
            onChange={setOffset}
            size={20}
          />
        </>
      )}
    </Page>
  );
}
