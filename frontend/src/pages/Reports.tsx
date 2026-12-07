import { useParams } from "react-router-dom";
import {
  Button,
  Page,
  ResourceState,
  useResource,
} from "../components/common/TrainingUI";
import TrainingReportView from "../components/analytics/TrainingReportView";
import type { TrainingReport } from "../types";
export default function Reports() {
  const { id } = useParams();
  const query = id ? `?campaign_id=${id}` : "";
  const resource = useResource<TrainingReport>(`/reports${query}`);
  return (
    <Page
      title={id ? "After-action learning report" : "Learning outcomes"}
      subtitle="Evidence from saved assessments. No generated outcomes or compliance claims."
      actions={
        <>
          <Button tone="secondary" onClick={() => window.print()}>
            Print report
          </Button>
          <a
            className="text-teal-200 p-2"
            href={`/api/v1/reports/export?format=csv${id ? `&campaign_id=${id}` : ""}`}
          >
            Export CSV
          </a>
          <a
            className="text-teal-200 p-2"
            href={`/api/v1/reports/export?format=json${id ? `&campaign_id=${id}` : ""}`}
          >
            Export JSON
          </a>
        </>
      }
    >
      <ResourceState {...resource} retry={resource.reload} />
      {resource.data && !resource.error && (
        <TrainingReportView report={resource.data} />
      )}
    </Page>
  );
}
