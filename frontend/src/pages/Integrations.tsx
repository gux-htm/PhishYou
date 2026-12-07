import { Card, Page } from "../components/common/TrainingUI";
export default function Integrations() {
  return (
    <Page
      title="External integrations unavailable"
      subtitle="This release is an offline, consent-based training application."
    >
      <Card>
        <p className="text-slate-300">
          Email, social messaging, telephony, voice cloning, payments, and
          credential collection are not connected. There are no live delivery
          controls. Optional trainer AI is managed separately and is disabled by
          default.
        </p>
      </Card>
    </Page>
  );
}
