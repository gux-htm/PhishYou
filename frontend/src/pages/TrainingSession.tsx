import { useEffect, useState } from "react";
import { Navigate, useNavigate, useParams } from "react-router-dom";
import { api } from "../services/api";
import type { Exercise } from "../types";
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
import {
  actionLabels,
  languageText,
  SafetyNotice,
  TrainingAction,
} from "../components/learning/LearningUI";

type PendingAction = {
  scenario_id: string;
  action: TrainingAction;
  request_id: string;
};
export default function TrainingSession() {
  const { id } = useParams();
  const navigate = useNavigate();
  const resource = useResource<Exercise>(`/learning/sessions/${id}`, 5000);
  const mutation = useMutation();
  const [selected, setSelected] = useState("");
  const [pending, setPending] = useState<PendingAction | null>(null);
  const [remaining, setRemaining] = useState(0);
  const exercise = resource.data;
  const language = exercise?.language || "en";
  const t = (en: string, ur: string) => languageText(language, en, ur);
  useEffect(() => {
    if (!exercise?.server_time) return;
    const received = Date.now();
    const left =
      new Date(exercise.deadline).getTime() -
      new Date(exercise.server_time).getTime();
    const tick = () =>
      setRemaining(
        Math.max(0, Math.ceil((left - (Date.now() - received)) / 1000)),
      );
    tick();
    const timer = setInterval(tick, 1000);
    return () => clearInterval(timer);
  }, [exercise?.deadline, exercise?.server_time]);
  if (exercise && exercise.status !== "active")
    return <Navigate to={`/learn/results/${id}`} replace />;
  const message =
    exercise?.messages?.find((m) => m.id === selected) ||
    exercise?.messages?.find((m) => !m.classified) ||
    exercise?.messages?.[0];
  const send = (payload: PendingAction) =>
    mutation.run(async () => {
      setSelected(payload.scenario_id);
      setPending(payload);
      const result = await api<Exercise>(
        `/learning/sessions/${id}/actions`,
        "POST",
        payload,
      );
      setPending(null);
      if (result.status !== "active")
        navigate(`/learn/results/${id}`, { replace: true });
      else await resource.reload();
    });
  const stop = () =>
    mutation.run(async () => {
      if (
        !window.confirm(
          t(
            "Stop now? You will receive a debrief, but this assessment cannot be restarted.",
            "Abhi rok dein? Wazahat milegi, lekin yeh jaiza dobara shuru nahin hoga.",
          ),
        )
      )
        return;
      await api(`/learning/sessions/${id}/stop`, "POST");
      navigate(`/learn/results/${id}`, { replace: true });
    });
  return (
    <Page
      title={t("Training inbox", "Training inbox")}
      subtitle={t(
        "Fictional messages only. Inspect and verify before your final classification.",
        "Sirf farzi paighamat. Aakhri faisle se pehle tafseel aur tasdeeq karein.",
      )}
    >
      <div className="sticky top-0 z-10 flex flex-wrap justify-between gap-3 rounded-xl border border-slate-700 bg-[#101720] p-4">
        <span className="text-sm tabular-nums">
          {t("Time remaining", "Baqi waqt")}: {Math.floor(remaining / 60)}:
          {String(remaining % 60).padStart(2, "0")}
        </span>
        <Button tone="danger" onClick={stop} disabled={mutation.busy}>
          {t("Stop exercise", "Mashq rokein")}
        </Button>
      </div>
      <ResourceState {...resource} retry={resource.reload} />
      <ErrorNotice message={mutation.error} />
      {pending && !mutation.busy && (
        <Button onClick={() => send(pending)}>
          {t(
            "Retry unconfirmed action safely",
            "Ghair tasdeeq shuda amal dobara bhejein",
          )}
        </Button>
      )}
      {exercise && !resource.error && (
        <>
          <SafetyNotice language={language} />
          <div className="grid lg:grid-cols-[280px_1fr] gap-5">
            <nav aria-label={t("Messages", "Paighamat")} className="space-y-2">
              {exercise.messages?.map((item, index) => (
                <button
                  key={item.id}
                  onClick={() => setSelected(item.id)}
                  aria-current={message?.id === item.id ? "true" : undefined}
                  className={`w-full text-left rounded-xl p-4 border focus-visible:ring-2 focus-visible:ring-teal-300 ${message?.id === item.id ? "border-teal-400 bg-teal-400/10" : "border-slate-700 bg-[#141c27]"}`}
                >
                  <span className="text-xs text-slate-400">
                    {index + 1} ·{" "}
                    {item.classified
                      ? t("Classified", "Faisla ho gaya")
                      : t("Awaiting decision", "Faisla baqi")}
                  </span>
                  <span className="block text-sm mt-2">{item.subject}</span>
                </button>
              ))}
            </nav>
            {message && (
              <Card>
                <div className="space-y-5">
                  <Badge>
                    {exercise.phase === "baseline"
                      ? t("Baseline", "Pehla jaiza")
                      : t("Follow-up", "Dobara jaiza")}
                  </Badge>
                  <h2 className="text-xl font-semibold">{message.subject}</h2>
                  <p className="whitespace-pre-wrap text-slate-200">
                    {message.body}
                  </p>
                  {message.sender && (
                    <p className="text-sm break-words">
                      {t("Sender", "Bhejne wala")}: {message.sender}
                    </p>
                  )}
                  {message.attachment && (
                    <div className="border border-slate-700 p-4 rounded-lg whitespace-pre-wrap text-sm">
                      {message.attachment}
                    </div>
                  )}
                  {message.replies.map((reply, index) => (
                    <p
                      className="border-l-2 border-slate-600 pl-4 text-sm whitespace-pre-wrap"
                      key={index}
                    >
                      {reply}
                    </p>
                  ))}
                  {message.verification && (
                    <div className="border border-teal-400/30 p-4 rounded-lg whitespace-pre-wrap text-sm">
                      {message.verification}
                    </div>
                  )}
                  {message.classified ? (
                    <p role="status" className="text-teal-200">
                      {t(
                        "Decision recorded. Choose another message.",
                        "Faisla record ho gaya. Doosra paigham chunein.",
                      )}
                    </p>
                  ) : (
                    <div className="flex flex-wrap gap-3">
                      {(Object.keys(actionLabels.en) as TrainingAction[]).map(
                        (action) => (
                          <Button
                            key={action}
                            tone={
                              action === "report" || action === "legitimate"
                                ? "primary"
                                : "secondary"
                            }
                            disabled={
                              mutation.busy ||
                              !!pending ||
                              (action === "reply"
                                ? !message.can_reply
                                : message.actions.includes(action))
                            }
                            onClick={() =>
                              send({
                                scenario_id: message.id,
                                action,
                                request_id: crypto.randomUUID(),
                              })
                            }
                          >
                            {actionLabels[language][action]}
                          </Button>
                        ),
                      )}
                    </div>
                  )}
                </div>
              </Card>
            )}
          </div>
        </>
      )}
    </Page>
  );
}
