import { useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import { api } from "../services/api";
import type { Assignment, Exercise, Language, Phase } from "../types";
import {
  Badge,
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
  LanguagePicker,
  languageText,
  SafetyNotice,
} from "../components/learning/LearningUI";

export default function LearningPortal() {
  const [language, setLanguage] = useState<Language>("en");
  const [offset, setOffset] = useState(0);
  const resource = useResource<Assignment[]>(
    `/learning/assignments?offset=${offset}`,
    15000,
  );
  const mutation = useMutation();
  const navigate = useNavigate();
  const t = (en: string, ur: string) => languageText(language, en, ur);
  const consent = (id: string, decision: string) =>
    mutation.run(async () => {
      if (
        decision !== "granted" &&
        !window.confirm(
          t(
            "This decision is final for this campaign. Continue?",
            "Is campaign ke liye yeh faisla aakhri hai. Jari rakhein?",
          ),
        )
      )
        return;
      await api(`/learning/assignments/${id}/consent`, "POST", { decision });
      await resource.reload();
    });
  const start = (id: string, phase: Phase) =>
    mutation.run(async () => {
      const exercise = await api<Exercise>(
        `/learning/assignments/${id}/start`,
        "POST",
        { phase, language },
      );
      navigate(
        `/learn/${exercise.status === "active" ? "sessions" : "results"}/${exercise.id}`,
      );
    });
  return (
    <Page
      title={t("My learning", "Meri training")}
      subtitle={t(
        "Assess → practice → understand → learn → reassess.",
        "Jaiza → mashq → samajh → seekhna → dobara jaiza.",
      )}
      actions={<LanguagePicker value={language} onChange={setLanguage} />}
    >
      <SafetyNotice language={language} />
      <ResourceState {...resource} retry={resource.reload} />
      <ErrorNotice message={mutation.error} />
      {resource.data && !resource.error && (
        <>
          <div className="space-y-4">
            {resource.data.map((assignment) => {
              const baseline = assignment.exercises.find(
                (e) => e.phase === "baseline",
              );
              const followup = assignment.exercises.find(
                (e) => e.phase === "followup",
              );
              const running = assignment.campaign?.status === "running";
              return (
                <Card key={assignment.id}>
                  <div className="flex flex-wrap justify-between gap-3">
                    <h2 className="text-xl font-semibold">
                      {assignment.campaign?.name}
                    </h2>
                    <Badge>{assignment.consent}</Badge>
                  </div>
                  <p className="text-sm text-slate-400 mt-2">
                    {t("Due", "Aakhri waqt")}:{" "}
                    {assignment.campaign &&
                      new Date(
                        assignment.campaign.due_at,
                      ).toLocaleString()}{" "}
                    · {assignment.campaign?.status}
                  </p>
                  {assignment.consent === "pending" && running && (
                    <div className="mt-4 space-y-3">
                      <p className="text-sm">
                        {t(
                          "I have read the notice above and choose whether to participate in this campaign.",
                          "Main ne upar diya gaya notice parh liya hai aur is campaign mein shirkat ka faisla kar raha/rahi hoon.",
                        )}
                      </p>
                      <div className="flex flex-wrap gap-3">
                        <Button
                          disabled={mutation.busy}
                          onClick={() => consent(assignment.id, "granted")}
                        >
                          {t(
                            "I consent to participate",
                            "Main shirkat par razi hoon",
                          )}
                        </Button>
                        <Button
                          tone="secondary"
                          disabled={mutation.busy}
                          onClick={() => consent(assignment.id, "refused")}
                        >
                          {t("Decline", "Inkar")}
                        </Button>
                      </div>
                    </div>
                  )}
                  <div className="flex flex-wrap gap-3 mt-5">
                    {assignment.exercises.map((exercise) => (
                      <Link
                        key={exercise.id}
                        className="rounded-lg border border-slate-600 px-4 py-2 text-teal-200 text-sm"
                        to={`/learn/${exercise.status === "active" ? "sessions" : "results"}/${exercise.id}`}
                      >
                        {exercise.phase === "baseline"
                          ? t("Baseline", "Pehla jaiza")
                          : t("Follow-up", "Dobara jaiza")}{" "}
                        ·{" "}
                        {exercise.status === "active"
                          ? t("Resume", "Jari rakhein")
                          : t("Debrief", "Wazahat")}
                      </Link>
                    ))}
                    {assignment.consent === "granted" && running && (
                      <>
                        {!baseline && (
                          <Button
                            disabled={mutation.busy}
                            onClick={() => start(assignment.id, "baseline")}
                          >
                            {t("Start baseline", "Pehla jaiza shuru karein")}
                          </Button>
                        )}
                        {baseline?.status === "completed" &&
                          assignment.coached_at &&
                          !followup && (
                            <Button
                              disabled={mutation.busy}
                              onClick={() => start(assignment.id, "followup")}
                            >
                              {t(
                                "Start follow-up",
                                "Dobara jaiza shuru karein",
                              )}
                            </Button>
                          )}
                        <Button
                          tone="danger"
                          disabled={mutation.busy}
                          onClick={() => consent(assignment.id, "withdrawn")}
                        >
                          {t("Withdraw consent", "Razamandi wapas lein")}
                        </Button>
                      </>
                    )}
                  </div>
                  {baseline?.status === "completed" &&
                    !assignment.coached_at && (
                      <p className="text-sm text-amber-200 mt-4">
                        {t(
                          "Read and acknowledge baseline coaching to unlock the follow-up.",
                          "Dobara jaize ke liye pehle jaize ki rehnumai parhein aur tasdeeq karein.",
                        )}
                      </p>
                    )}
                </Card>
              );
            })}
          </div>
          {!resource.data.length && (
            <Empty>
              {t(
                "No launched campaigns assigned to you.",
                "Aap ke liye koi shuru shuda campaign nahin hai.",
              )}
            </Empty>
          )}
          <Pager
            offset={offset}
            count={resource.data.length}
            onChange={setOffset}
          />
        </>
      )}
    </Page>
  );
}
