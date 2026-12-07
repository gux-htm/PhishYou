import { useState } from "react";
import { useAuth } from "../../context/AuthContext";
import { api } from "../../services/api";
import { Button, ErrorNotice, useMutation } from "../common/TrainingUI";
export default function ContentActions({
  kind,
  record,
  onChange,
}: {
  kind: "policies" | "scenarios";
  record: { id: string; status: string; author_id: string };
  onChange: (id: string) => unknown;
}) {
  const { session } = useAuth();
  const mutation = useMutation();
  const [reviewed, setReviewed] = useState(false);
  if (!session || !["admin", "trainer"].includes(session.user.role))
    return null;
  const canWrite =
    session.user.role === "admin" || record.author_id === session.user.id;
  const action = (action: string) =>
    mutation.run(async () => {
      const result = await api<{ id: string }>(
        `/${kind}/${record.id}/transition`,
        "POST",
        { action },
      );
      setReviewed(false);
      onChange(result.id);
    });
  return (
    <div className="space-y-3 border-t border-slate-800 pt-4">
      <ErrorNotice message={mutation.error} />
      {record.status === "in_review" && (
        <label className="flex gap-2 text-sm text-slate-300">
          <input
            type="checkbox"
            checked={reviewed}
            onChange={(e) => setReviewed(e.target.checked)}
          />
          I reviewed the content
          {kind === "scenarios"
            ? ", both languages, equivalent actions, and the learning rubric"
            : " and its source reference"}
          .
        </label>
      )}
      <div className="flex flex-wrap gap-2">
        {record.status === "draft" && canWrite && (
          <Button disabled={mutation.busy} onClick={() => action("submit")}>
            Submit for review
          </Button>
        )}
        {record.status === "in_review" &&
          session?.user.role === "admin" &&
          record.author_id !== session.user.id && (
            <Button
              disabled={mutation.busy || !reviewed}
              onClick={() => action("approve")}
            >
              Approve version
            </Button>
          )}
        {record.status !== "draft" && (
          <Button
            tone="secondary"
            disabled={mutation.busy}
            onClick={() => action("revise")}
          >
            Create draft revision
          </Button>
        )}
        {record.status === "approved" && canWrite && (
          <Button
            tone="secondary"
            disabled={mutation.busy}
            onClick={() => action("archive")}
          >
            Archive version
          </Button>
        )}
      </div>
      {record.status === "in_review" &&
        record.author_id === session?.user.id && (
          <p className="text-xs text-amber-200">
            A different administrator must approve your work.
          </p>
        )}
    </div>
  );
}
