import { useParams } from "react-router-dom";
import CampaignWizard from "../components/campaigns/CampaignWizard";
import {
  Page,
  ErrorNotice,
  ResourceState,
  useResource,
} from "../components/common/TrainingUI";
import { useAuth } from "../context/AuthContext";
import type { Campaign } from "../types";
function Edit({ id }: { id: string }) {
  const resource = useResource<Campaign>(`/campaigns/${id}`);
  const { session } = useAuth();
  const editable =
    resource.data?.status === "draft" &&
    (session?.user.role === "admin" ||
      resource.data.author_id === session?.user.id);
  return (
    <>
      <ResourceState {...resource} retry={resource.reload} />
      {resource.data &&
        !resource.error &&
        (editable ? (
          <CampaignWizard
            key={JSON.stringify(resource.data)}
            initial={resource.data}
          />
        ) : (
          <ErrorNotice message="Only the author or an administrator can edit a campaign in draft status." />
        ))}
    </>
  );
}
export default function CreateCampaign() {
  const { id } = useParams();
  return (
    <Page
      title={id ? "Edit campaign draft" : "Create a training campaign"}
      subtitle="Select approved content and participants. A different administrator reviews the campaign before launch."
    >
      {id ? <Edit id={id} /> : <CampaignWizard />}
    </Page>
  );
}
