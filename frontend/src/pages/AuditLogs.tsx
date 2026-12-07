import { useState } from "react";
import type { AuditRecord } from "../types";
import {
  Card,
  Empty,
  Page,
  Pager,
  ResourceState,
  useResource,
} from "../components/common/TrainingUI";
export default function AuditLogs() {
  const [offset, setOffset] = useState(0);
  const resource = useResource<AuditRecord[]>(`/audit?offset=${offset}`);
  return (
    <Page
      title="Audit history"
      subtitle="Append-only application records within your organization. This log is not externally tamper-proof; retention and pseudonymization apply."
    >
      <ResourceState {...resource} retry={resource.reload} />
      {resource.data && !resource.error && (
        <>
          <Card>
            <div className="overflow-auto">
              <table className="w-full text-left text-sm">
                <thead>
                  <tr>
                    {["Time", "Action", "Actor", "Subject", "Details"].map(
                      (h) => (
                        <th key={h} className="p-3">
                          {h}
                        </th>
                      ),
                    )}
                  </tr>
                </thead>
                <tbody>
                  {resource.data.map((event) => (
                    <tr className="border-t border-slate-800" key={event.id}>
                      <td className="p-3 whitespace-nowrap">
                        {new Date(event.created_at).toLocaleString()}
                      </td>
                      <td className="p-3">{event.action}</td>
                      <td className="p-3 font-mono text-xs">
                        {event.actor_id || "Pseudonymized"}
                      </td>
                      <td className="p-3 font-mono text-xs">
                        {event.subject_id || "—"}
                      </td>
                      <td className="p-3 text-xs">
                        {JSON.stringify(event.details)}
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </Card>
          {!resource.data.length && (
            <Empty>No audit records on this page.</Empty>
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
