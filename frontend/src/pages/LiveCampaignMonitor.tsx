import { useState } from "react";
import { Link, useParams } from "react-router-dom";
import {
  Badge,
  Card,
  Empty,
  Page,
  Pager,
  ResourceState,
  useResource,
} from "../components/common/TrainingUI";
interface Event {
  id: string;
  action: string;
  exercise_id: string;
  created_at: string;
}
export default function LiveCampaignMonitor() {
  const { id } = useParams();
  const [offset, setOffset] = useState(0);
  const resource = useResource<Event[]>(
    `/campaigns/${id}/events?offset=${offset}`,
    5000,
  );
  return (
    <Page
      title="Confirmed exercise events"
      subtitle="Refreshes every five seconds. Only database-confirmed participant actions appear here."
      actions={
        <Link className="text-teal-200" to={`/campaigns/${id}`}>
          Campaign details
        </Link>
      }
    >
      <ResourceState {...resource} retry={resource.reload} />
      {resource.data && !resource.error && (
        <>
          <Card>
            {resource.data.map((e) => (
              <div
                key={e.id}
                className="flex flex-wrap justify-between items-center gap-4 py-4 border-b border-slate-800"
              >
                <div>
                  <Badge>{e.action}</Badge>
                  <p className="mt-2 text-xs text-slate-500">
                    Exercise {e.exercise_id}
                  </p>
                </div>
                <time className="text-xs text-slate-400">
                  {new Date(e.created_at).toLocaleString()}
                </time>
              </div>
            ))}
            {!resource.data.length && (
              <Empty>No participant actions recorded yet.</Empty>
            )}
          </Card>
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
