import { useNavigate, useParams } from "react-router-dom";
import { useAuth } from "../context/AuthContext";
import { api } from "../services/api";
import type { TrainingReport, User } from "../types";
import TrainingReportView from "../components/analytics/TrainingReportView";
import {
  Button,
  ErrorNotice,
  Page,
  ResourceState,
  useMutation,
  useResource,
} from "../components/common/TrainingUI";
export default function TargetDetail() {
  const { id } = useParams();
  const { session } = useAuth();
  const navigate = useNavigate();
  const resource = useResource<{ user: User; report: TrainingReport }>(
    `/organizations/me/users/${id}/profile`,
  );
  const mutation = useMutation();
  const erase = () =>
    mutation.run(async () => {
      if (
        !window.confirm(
          "Permanently erase this participant’s training data and deactivate their account? Active assignments must first be stopped or withdrawn.",
        )
      )
        return;
      await api(`/organizations/me/users/${id}/data`, "DELETE");
      navigate("/targets");
    });
  return (
    <Page
      title={resource.data?.user.name || "Participant profile"}
      subtitle="Recorded learning outcomes only. No inferred personality or employee-risk ratings."
      actions={
        session?.user.role === "admin" && (
          <>
            <a
              className="text-teal-200 p-2"
              href={`/api/v1/organizations/me/users/${id}/export`}
              target="_blank"
              rel="noreferrer"
            >
              Export participant JSON
            </a>
            <Button tone="danger" disabled={mutation.busy} onClick={erase}>
              Erase participant data
            </Button>
          </>
        )
      }
    >
      <ErrorNotice message={mutation.error} />
      <ResourceState {...resource} retry={resource.reload} />
      {resource.data && !resource.error && (
        <TrainingReportView report={resource.data.report} />
      )}
    </Page>
  );
}
