import { useEffect, useRef, useState } from "react";
import { api } from "../../services/api";
import type {
  DetectorMetricPair,
  DetectorPrediction,
  DetectorSession,
  DetectorSummary,
} from "../../types";
import { Button, Card, Empty, ErrorNotice, Metric } from "../common/TrainingUI";

export function Limitations({ items }: { items: string[] }) {
  return (
    <ul className="text-xs text-slate-400 space-y-2 list-disc pl-5">
      {items.map((item) => (
        <li key={item}>{item}</li>
      ))}
    </ul>
  );
}

export function ModelRulesMetrics({
  data,
  title,
}: {
  data: DetectorMetricPair;
  title: string;
}) {
  return (
    <Card>
      <h3 className="font-semibold mb-3">{title}</h3>
      {!data.model || !data.rules ? (
        <p className="text-slate-400">
          Insufficient evidence for headline metrics.
        </p>
      ) : (
        <div className="overflow-auto">
          <table className="w-full text-sm text-left">
            <caption className="text-left text-xs text-slate-400 mb-3">
              {data.model.count} observations
              {data.family_count !== undefined
                ? `; ${data.family_count} families`
                : ""}
              {data.template_group_count !== undefined
                ? `; ${data.template_group_count} template groups`
                : ""}
              . Suspicious is the positive class.
            </caption>
            <thead>
              <tr>
                <th className="p-2">Measure</th>
                <th className="p-2">Offline model</th>
                <th className="p-2">Lexical rules</th>
              </tr>
            </thead>
            <tbody>
              {(["accuracy", "balanced_accuracy", "macro_f1"] as const).map(
                (key) => (
                  <tr key={key}>
                    <th className="p-2">{key.replace(/_/g, " ")}</th>
                    <td className="p-2">
                      {(data.model![key] * 100).toFixed(2)}%
                    </td>
                    <td className="p-2">
                      {(data.rules![key] * 100).toFixed(2)}%
                    </td>
                  </tr>
                ),
              )}
              {(
                [
                  "true_positive",
                  "true_negative",
                  "false_positive",
                  "false_negative",
                ] as const
              ).map((key) => (
                <tr key={key}>
                  <th className="p-2">{key.replace(/_/g, " ")}</th>
                  <td className="p-2">{data.model!.confusion_matrix[key]}</td>
                  <td className="p-2">{data.rules!.confusion_matrix[key]}</td>
                </tr>
              ))}
              {(["suspicious", "legitimate"] as const).map((label) => (
                <tr key={label}>
                  <th className="p-2">{label} precision / recall / F1</th>
                  {[data.model!, data.rules!].map((metrics, index) => (
                    <td key={index} className="p-2">
                      {(["precision", "recall", "f1"] as const)
                        .map(
                          (key) =>
                            (metrics.per_class[label][key] * 100).toFixed(2) +
                            "%",
                        )
                        .join(" / ")}
                    </td>
                  ))}
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}
      {data.class_counts && (
        <p className="text-xs text-slate-400 mt-3">
          Reviewed families: {data.family_count || 0}; suspicious:{" "}
          {data.class_counts.suspicious || 0}; legitimate:{" "}
          {data.class_counts.legitimate || 0}.
        </p>
      )}
    </Card>
  );
}

export function PredictionList({
  predictions,
}: {
  predictions: DetectorPrediction[];
}) {
  if (!predictions.length)
    return <Empty>No saved detector comparisons yet.</Empty>;
  return (
    <div className="space-y-4">
      {predictions.map((row) => (
        <Card key={row.id}>
          <h3 className="font-semibold">{row.subject}</h3>
          <p className="text-xs text-slate-400 mt-2">
            {row.language === "en" ? "English" : "Roman Urdu"} · {row.phase} ·
            scenario v{row.ground_truth.scenario_version}
          </p>
          <dl className="grid sm:grid-cols-2 gap-3 mt-4 text-sm">
            <div>
              <dt className="text-slate-400">Authored label</dt>
              <dd>
                {row.ground_truth.label} — {row.ground_truth.provenance}
              </dd>
            </div>
            <div>
              <dt className="text-slate-400">Learner decision</dt>
              <dd>
                {row.learner_decision || "Not classified"}
                {row.disagreement === true ? " — differs from model" : ""}
              </dd>
            </div>
            <div>
              <dt className="text-slate-400">Offline model label</dt>
              <dd>{row.predicted_label}</dd>
            </div>
            <div>
              <dt className="text-slate-400">Uncalibrated model score</dt>
              <dd>
                {row.model_score.toFixed(4)}; threshold{" "}
                {row.threshold.toFixed(2)}. Not reliable confidence.
              </dd>
            </div>
            <div>
              <dt className="text-slate-400">Lexical rules label</dt>
              <dd>{row.rules_label}</dd>
            </div>
            <div>
              <dt className="text-slate-400">Lexical signals</dt>
              <dd>
                {row.rules_signals.join(", ") || "No matched signals"}; not
                contextual judgments.
              </dd>
            </div>
          </dl>
          {row.ground_truth.review_scope && (
            <p className="text-xs text-slate-400 mt-4">
              Review scope: {row.ground_truth.review_scope}
            </p>
          )}
          <details className="mt-4">
            <summary className="text-teal-200 cursor-pointer text-sm">
              Evidence, pinned policy and model provenance
            </summary>
            <div className="space-y-3 text-xs mt-3">
              <ol className="space-y-2">
                {row.learner_evidence.map((event, index) => (
                  <li key={index}>
                    {event.action} · {new Date(event.at).toLocaleString()}
                  </li>
                ))}
                {!row.learner_evidence.length && <li>No recorded actions.</li>}
              </ol>
              {row.policy ? (
                <div>
                  <p>
                    {row.policy.title} · v{row.policy.version} ·{" "}
                    {row.policy.section} · {row.policy.source}
                  </p>
                  <p className="whitespace-pre-wrap mt-2">{row.policy.text}</p>
                </div>
              ) : (
                <p>No organization policy linked.</p>
              )}
              <p className="break-all">
                Model: {row.model_version} · SHA-256 {row.model_digest}
              </p>
              <p className="break-all">Input SHA-256: {row.input_digest}</p>
              <p>Saved: {new Date(row.created_at).toLocaleString()}</p>
            </div>
          </details>
        </Card>
      ))}
    </div>
  );
}

export function DetectorReportView({
  report,
  showPredictions = true,
}: {
  report: DetectorSummary;
  showPredictions?: boolean;
}) {
  return (
    <section className="space-y-4">
      <h2 className="text-xl font-semibold">Separate detector comparisons</h2>
      <div className="grid sm:grid-cols-3 gap-4">
        <Metric
          label="Current-model exercise coverage"
          value={`${report.analyzed_exercises}/${report.eligible_exercises}`}
          hint="Completed exercises with current consent"
        />
        <Metric
          label="Current-model message coverage"
          value={`${report.analyzed_messages}/${report.eligible_messages}`}
          hint={`${report.total_saved_predictions} saved snapshots across model versions`}
        />
        <Metric
          label="Learner/model disagreements"
          value={report.disagreements}
          hint="Descriptive; does not change educational scores"
        />
      </div>
      <ModelRulesMetrics
        data={report}
        title="Current-model versus authored labels (repeated exposures)"
      />
      {showPredictions && <PredictionList predictions={report.predictions} />}
      <Limitations items={report.limitations} />
    </section>
  );
}

export function LearnerDetector({ exerciseId }: { exerciseId: string }) {
  const request = useRef<{ id: string; promise: Promise<DetectorSession> }>();
  const [attempt, setAttempt] = useState(0);
  const [state, setState] = useState<{
    data: DetectorSession | null;
    error: string;
    loading: boolean;
  }>({ data: null, error: "", loading: true });
  useEffect(() => {
    let active = true;
    setState({ data: null, error: "", loading: true });
    // Share the first request across StrictMode effect replays; the API also
    // serializes repeated requests and preserves immutable saved predictions.
    if (!request.current || request.current.id !== exerciseId)
      request.current = {
        id: exerciseId,
        promise: api<DetectorSession>(
          `/learning/sessions/${exerciseId}/detector`,
          "POST",
          {},
        ),
      };
    request.current.promise.then(
      (data) => {
        if (active) setState({ data, error: "", loading: false });
      },
      (error) => {
        if (active)
          setState({
            data: null,
            error: (error as Error).message,
            loading: false,
          });
      },
    );
    return () => {
      active = false;
    };
  }, [exerciseId, attempt]);
  return (
    <section className="space-y-4" aria-label="Offline detector comparison">
      <Card>
        <h2 className="text-xl font-semibold">Local model comparison</h2>
        <p className="text-sm text-slate-400 mt-2">
          This separate, post-completion request requires your assignment
          consent to remain granted. It never changes your saved educational
          results and makes no external AI call.
        </p>
      </Card>
      {state.loading && (
        <p role="status">Analyzing the completed assessment locally…</p>
      )}
      <ErrorNotice message={state.error} />
      {state.error && (
        <>
          <p className="text-sm text-slate-400">
            Saved learning results remain available above.
          </p>
          <Button
            tone="secondary"
            onClick={() => {
              request.current = undefined;
              setAttempt((n) => n + 1);
            }}
          >
            Retry local comparison
          </Button>
        </>
      )}
      {state.data && (
        <>
          <PredictionList predictions={state.data.predictions} />
          <Limitations items={state.data.limitations} />
        </>
      )}
    </section>
  );
}
