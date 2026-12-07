import { useState } from "react";
import { useSearchParams } from "react-router-dom";
import type { AIUsage } from "../types";
import {
  Card,
  Empty,
  Metric,
  Page,
  Pager,
  ResourceState,
  useResource,
} from "../components/common/TrainingUI";
const usd = (value: number | null) =>
  value === null ? "Unknown" : `$${value.toFixed(6)}`;
export default function Usage() {
  const [params] = useSearchParams();
  const [offset, setOffset] = useState(0);
  const campaign = params.get("campaign_id");
  const resource = useResource<AIUsage>(
    `/usage?offset=${offset}${campaign ? `&campaign_id=${encodeURIComponent(campaign)}` : ""}`,
  );
  const data = resource.data;
  return (
    <Page
      title="Usage & AI costs"
      subtitle={
        campaign
          ? "Campaign-attributed requests and completed exercises."
          : "Recorded optional AI requests only. Offline learning makes no AI calls; this is not total operating expense."
      }
    >
      <ResourceState {...resource} retry={resource.reload} />
      {data && !resource.error && (
        <>
          <div className="grid sm:grid-cols-2 xl:grid-cols-4 gap-4">
            <Metric label="External requests" value={data.request_count} />
            <Metric
              label="Known AI cost subtotal"
              value={usd(data.known_cost_usd)}
              hint={`${data.unknown_cost_requests} requests have unknown cost`}
            />
            <Metric
              label="Completed exercises"
              value={data.completed_exercises}
            />
            <Metric
              label="Campaign AI cost / exercise"
              value={usd(data.campaign_cost_per_completed_exercise)}
              hint="Campaign drafting allocated to completed exercises"
            />
          </div>
          <Card>
            <p className="text-sm text-slate-400">
              General administration known subtotal:{" "}
              {usd(data.general_administration_cost_usd)}. {data.note}
            </p>
          </Card>
          {data.requests.length ? (
            <Card>
              <div className="overflow-auto">
                <table className="w-full text-sm text-left">
                  <thead>
                    <tr>
                      {[
                        "Time",
                        "Kind / model",
                        "Outcome",
                        "Latency",
                        "Input / output tokens",
                        "USD",
                        "Basis",
                      ].map((h) => (
                        <th key={h} className="p-3">
                          {h}
                        </th>
                      ))}
                    </tr>
                  </thead>
                  <tbody>
                    {data.requests.map((row) => (
                      <tr className="border-t border-slate-800" key={row.id}>
                        <td className="p-3 whitespace-nowrap">
                          {new Date(row.created_at).toLocaleString()}
                        </td>
                        <td className="p-3">
                          {row.kind} / {row.model}
                        </td>
                        <td className="p-3">{row.status}</td>
                        <td className="p-3">{row.latency_ms ?? "—"} ms</td>
                        <td className="p-3">
                          {row.input_tokens ?? "?"} / {row.output_tokens ?? "?"}
                        </td>
                        <td className="p-3">{usd(row.cost_usd)}</td>
                        <td className="p-3">{row.cost_basis}</td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            </Card>
          ) : (
            <Empty>
              No AI calls recorded. Core training works without a provider.
            </Empty>
          )}
          <Pager
            offset={offset}
            count={data.requests.length}
            onChange={setOffset}
          />
        </>
      )}
    </Page>
  );
}
