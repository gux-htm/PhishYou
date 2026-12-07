import { useState } from "react";
import { Link } from "react-router-dom";
import { useAuth } from "../context/AuthContext";
import {
  Badge,
  Card,
  Empty,
  Page,
  Pager,
  ResourceState,
  useResource,
} from "../components/common/TrainingUI";
import type { Scenario } from "../types";
export default function ScenarioLibrary() {
  const [offset, setOffset] = useState(0);
  const resource = useResource<Scenario[]>(`/scenarios?offset=${offset}`);
  const { session } = useAuth();
  return (
    <Page
      title="Scenario library"
      subtitle="Versioned, bilingual exercises. Each scenario includes equivalent baseline and follow-up forms. Draft translations need human review."
      actions={
        session?.user.role !== "auditor" && (
          <Link className="text-teal-200" to="/scenarios/new">
            + New scenario
          </Link>
        )
      }
    >
      <ResourceState {...resource} retry={resource.reload} />
      {resource.data && !resource.error && (
        <>
          <div className="grid md:grid-cols-2 xl:grid-cols-3 gap-4">
            {resource.data.map((s) => (
              <Card key={s.id}>
                <div className="flex justify-between">
                  <Badge>{s.status}</Badge>
                  <span className="text-xs text-slate-500">v{s.version}</span>
                </div>
                <h2 className="font-semibold text-lg mt-4">{s.title}</h2>
                <p className="text-sm text-slate-400 mt-2">{s.objective}</p>
                <p className="text-xs text-slate-500 mt-2">
                  {s.suspicious ? "Suspicious example" : "Legitimate example"} ·{" "}
                  {s.difficulty}
                </p>
                <Link
                  className="inline-block text-sm text-teal-200 mt-5"
                  to={`/scenarios/${s.id}`}
                >
                  Edit / review / preview →
                </Link>
              </Card>
            ))}
          </div>
          {!resource.data.length && (
            <Empty>
              Create a scenario or run the explicit local seed command.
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
