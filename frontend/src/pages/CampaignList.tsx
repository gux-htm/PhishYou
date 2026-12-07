import { useState } from "react";
import { Link } from "react-router-dom";
import { useAuth } from "../context/AuthContext";
import {
  Badge,
  Card,
  Empty,
  inputClass,
  Page,
  Pager,
  ResourceState,
  useResource,
} from "../components/common/TrainingUI";
import type { Campaign } from "../types";
export default function CampaignList() {
  const [offset, setOffset] = useState(0);
  const [filter, setFilter] = useState("");
  const { session } = useAuth();
  const resource = useResource<Campaign[]>(`/campaigns?offset=${offset}`);
  return (
    <Page
      title="Training campaigns"
      subtitle="Approved, version-pinned exercises with explicit consent and saved progress."
      actions={
        session?.user.role !== "auditor" && (
          <Link className="text-teal-200 p-2" to="/campaigns/new">
            + Create campaign
          </Link>
        )
      }
    >
      <label className="block max-w-sm text-sm text-slate-400">
        Filter this page
        <input
          className={inputClass}
          value={filter}
          onChange={(e) => setFilter(e.target.value)}
          placeholder="Campaign name"
        />
      </label>
      <ResourceState {...resource} retry={resource.reload} />
      {resource.data && !resource.error && (
        <>
          <div className="grid md:grid-cols-2 gap-4">
            {resource.data
              .filter((c) =>
                c.name.toLowerCase().includes(filter.toLowerCase()),
              )
              .map((c) => (
                <Card key={c.id}>
                  <Badge>{c.status}</Badge>
                  <h2 className="text-lg font-semibold mt-4">
                    <Link to={`/campaigns/${c.id}`}>{c.name}</Link>
                  </h2>
                  <p className="text-xs text-slate-500 mt-2">
                    Due {new Date(c.due_at).toLocaleString()}
                  </p>
                  <Link
                    className="inline-block text-teal-200 mt-5 text-sm"
                    to={`/campaigns/${c.id}`}
                  >
                    Open campaign →
                  </Link>
                </Card>
              ))}
          </div>
          {!resource.data.length && (
            <Empty>No campaigns yet. Start with approved scenarios.</Empty>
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
