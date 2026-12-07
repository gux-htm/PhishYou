import { useState } from "react";
import { Link } from "react-router-dom";
import type { User } from "../types";
import {
  Badge,
  Card,
  Empty,
  Page,
  Pager,
  ResourceState,
  useResource,
} from "../components/common/TrainingUI";
export default function Targets() {
  const [offset, setOffset] = useState(0);
  const resource = useResource<User[]>(
    `/organizations/me/users?offset=${offset}`,
  );
  const participants = resource.data?.filter(
    (user) => user.role === "participant",
  );
  return (
    <Page
      title="Participants"
      subtitle="Consenting learners, not psychological profiles. Campaign consent is managed only by each participant."
    >
      <ResourceState {...resource} retry={resource.reload} />
      {resource.data && !resource.error && (
        <>
          <div className="grid md:grid-cols-2 xl:grid-cols-3 gap-4">
            {participants?.map((user) => (
              <Card key={user.id}>
                <Badge>{user.active ? "Active" : "Inactive"}</Badge>
                <h2 className="font-semibold mt-4">{user.name}</h2>
                <p className="text-sm text-slate-400 mt-2 break-all">
                  {user.email}
                </p>
                <Link
                  className="inline-block text-teal-200 mt-5"
                  to={`/targets/${user.id}`}
                >
                  Learning profile →
                </Link>
              </Card>
            ))}
          </div>
          {!participants?.length && (
            <Empty>No participants on this roster page.</Empty>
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
