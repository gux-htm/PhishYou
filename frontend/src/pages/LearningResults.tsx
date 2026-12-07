import { useState } from "react";
import { Link, Navigate, useParams } from "react-router-dom";
import { api } from "../services/api";
import type { Exercise } from "../types";
import { LearnerDetector } from "../components/detector/DetectorViews";
import {
  Badge,
  Button,
  Card,
  ErrorNotice,
  Metric,
  Page,
  ResourceState,
  useMutation,
  useResource,
} from "../components/common/TrainingUI";
import {
  actionLabels,
  languageText,
  TrainingAction,
} from "../components/learning/LearningUI";

export default function LearningResults() {
  const { id } = useParams();
  const resource = useResource<Exercise>(`/learning/sessions/${id}`);
  const mutation = useMutation();
  const [read, setRead] = useState(false);
  const exercise = resource.data;
  const result = exercise?.result;
  const language = exercise?.language || "en";
  const t = (en: string, ur: string) => languageText(language, en, ur);
  if (exercise?.status === "active")
    return <Navigate to={`/learn/sessions/${id}`} replace />;
  const acknowledge = () =>
    mutation.run(async () => {
      await api(`/learning/sessions/${id}/coaching`, "POST");
      await resource.reload();
    });
  return (
    <Page
      title={t("Evidence & coaching", "Saboot aur rehnumai")}
      subtitle={t(
        "Your saved actions explain your results. Acknowledging a lesson is not proof of improvement.",
        "Aap ke record shuda amal nataij ki wazahat karte hain. Sabaq ki tasdeeq behtari ka saboot nahin.",
      )}
      actions={
        <Link to="/learn" className="text-teal-200">
          {t("My learning", "Meri training")} →
        </Link>
      }
    >
      <ResourceState {...resource} retry={resource.reload} />
      <ErrorNotice message={mutation.error} />
      {exercise && result && !resource.error && (
        <>
          <div className="grid sm:grid-cols-3 gap-4">
            <Metric
              label={t("Educational score", "Taleemi score")}
              value={result.score === null ? "—" : `${result.score}%`}
              hint={
                result.score === null
                  ? t("Not a completed assessment", "Mukammal jaiza nahin")
                  : t(
                      "Not a validated employee-risk score",
                      "Mulazim ke khatre ka tasdeeq shuda score nahin",
                    )
              }
            />
            <Metric label={t("Status", "Haalat")} value={exercise.status} />
            <Metric
              label={t("Rubric version", "Score ke usool")}
              value={result.rubric}
            />
          </div>
          <Card>
            <p className="text-sm text-slate-300">
              {t(
                result.description,
                "Har paigham ke 50 number sahi pehchan aur 50 zaroori tasdeeq ke hain. Mukammal paighamat ka ausat liya jata hai. Raftaar par number nahin katte.",
              )}
            </p>
          </Card>
          {result.items.map((item) => (
            <Card key={item.scenario_id}>
              <div className="space-y-4">
                <div className="flex flex-wrap justify-between gap-3">
                  <h2 className="font-semibold text-xl">{item.subject}</h2>
                  <Badge>
                    {item.suspicious
                      ? t("Suspicious example", "Mashkook misaal")
                      : t("Legitimate example", "Durust misaal")}
                  </Badge>
                </div>
                <p className="text-sm text-slate-400">
                  {item.objective} · {item.points}/100{" "}
                  {t("item points", "paigham ke number")}
                </p>
                <div className="text-sm grid sm:grid-cols-2 gap-3">
                  <p>
                    {t("Classification", "Pehchan")}:{" "}
                    {item.classification_correct
                      ? t("Correct", "Sahi")
                      : item.classified
                        ? t("Incorrect", "Ghalat")
                        : t("Not classified", "Faisla nahin hua")}
                  </p>
                  <p>
                    {t("Verification", "Tasdeeq")}:{" "}
                    {item.verification_correct
                      ? t("Satisfied", "Mukammal")
                      : t("Missed", "Reh gayi")}
                  </p>
                </div>
                <p className="whitespace-pre-wrap text-sm">{item.debrief}</p>
                <div
                  className={`rounded-lg p-4 ${item.points < 100 ? "bg-amber-400/10 border border-amber-400/30" : "bg-teal-400/5 border border-teal-400/20"}`}
                >
                  <h3 className="font-semibold mb-2">
                    {item.points < 100
                      ? t("Focus lesson", "Zaroori sabaq")
                      : t("Reinforcement", "Mazeed rehnumai")}
                  </h3>
                  <p className="text-sm whitespace-pre-wrap">{item.lesson}</p>
                </div>
                <p className="text-xs text-slate-400">
                  {item.policy
                    ? `${item.policy.title} · v${item.policy.version} · ${item.policy.section} · ${item.policy.source}`
                    : t(
                        "No organization policy linked.",
                        "Organization ki policy se rabta nahin hai.",
                      )}
                </p>
                {item.seconds_to_report !== null && (
                  <p className="text-xs text-slate-400">
                    {t(
                      "Time to report (descriptive only)",
                      "Report ka waqt (sirf maloomat)",
                    )}
                    : {item.seconds_to_report}s
                  </p>
                )}
                <details>
                  <summary className="cursor-pointer text-teal-200 text-sm">
                    {t(
                      "Recorded action timeline",
                      "Record shuda amal ki tarteeb",
                    )}
                  </summary>
                  <ol className="mt-3 space-y-2 text-xs text-slate-400">
                    {item.evidence.map((event, index) => (
                      <li key={index}>
                        {new Date(event.at).toLocaleString()} —{" "}
                        {actionLabels[language][
                          event.action as TrainingAction
                        ] || event.action}
                      </li>
                    ))}
                    {!item.evidence.length && (
                      <li>
                        {t(
                          "No actions recorded.",
                          "Koi amal record nahin hua.",
                        )}
                      </li>
                    )}
                  </ol>
                </details>
              </div>
            </Card>
          ))}
          {exercise.status === "completed" && <LearnerDetector key={exercise.id} exerciseId={exercise.id} />}
          {exercise.phase === "baseline" && exercise.status === "completed" && (
            <Card>
              {exercise.coached_at ? (
                <p role="status" className="text-teal-200">
                  {t(
                    "Coaching acknowledged. Return to My learning for your follow-up.",
                    "Rehnumai ki tasdeeq ho gayi. Dobara jaize ke liye Meri training par jayein.",
                  )}
                </p>
              ) : (
                <div className="space-y-4">
                  <label className="flex gap-3 text-sm">
                    <input
                      type="checkbox"
                      checked={read}
                      onChange={(e) => setRead(e.target.checked)}
                    />
                    {t(
                      "I have read the lessons and policy references above.",
                      "Main ne upar diye gaye asbaq aur policy ke hawale parh liye hain.",
                    )}
                  </label>
                  <Button
                    disabled={!read || mutation.busy}
                    onClick={acknowledge}
                  >
                    {t("Acknowledge coaching", "Rehnumai ki tasdeeq")}
                  </Button>
                </div>
              )}
            </Card>
          )}
        </>
      )}
    </Page>
  );
}
