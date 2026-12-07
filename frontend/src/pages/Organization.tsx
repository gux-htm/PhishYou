import { FormEvent, useState } from "react";
import { useAuth } from "../context/AuthContext";
import { api } from "../services/api";
import type { Organization as OrganizationData } from "../types";
import {
  Badge,
  Button,
  Card,
  ErrorNotice,
  Field,
  inputClass,
  Page,
  ResourceState,
  useMutation,
  useResource,
} from "../components/common/TrainingUI";
function OrganizationForm({
  initial,
  reload,
}: {
  initial: OrganizationData;
  reload: () => unknown;
}) {
  const [form, setForm] = useState(initial);
  const [department, setDepartment] = useState("");
  const [message, setMessage] = useState("");
  const { session } = useAuth();
  const mutation = useMutation();
  const departments = useResource<{ id: string; name: string }[]>(
    "/organizations/me/departments",
  );
  const admin = session?.user.role === "admin";
  const save = (event: FormEvent) => {
    event.preventDefault();
    void mutation.run(async () => {
      const { name, retention_days, audit_retention_days } = form;
      await api("/organizations/me", "PUT", {
        name,
        retention_days,
        audit_retention_days,
      });
      setMessage("Organization settings saved.");
      reload();
    });
  };
  const addDepartment = (event: FormEvent) => {
    event.preventDefault();
    void mutation.run(async () => {
      await api("/organizations/me/departments", "POST", { name: department });
      setDepartment("");
      await departments.reload();
    });
  };
  const maintain = () =>
    mutation.run(async () => {
      if (
        !window.confirm(
          "Run retention maintenance now? Eligible expired records will be permanently removed according to the saved retention settings.",
        )
      )
        return;
      const result = await api<Record<string, number>>(
        "/organizations/me/maintenance",
        "POST",
      );
      setMessage(`Maintenance completed: ${JSON.stringify(result)}`);
    });
  return (
    <div className="space-y-5">
      <Badge>
        {initial.demo ? "Fictional demo organization" : "Organization"} ·{" "}
        {initial.slug}
      </Badge>
      <ErrorNotice message={mutation.error} />
      {message && (
        <p role="status" className="text-teal-200">
          {message}
        </p>
      )}
      <Card>
        <form onSubmit={save}>
          <fieldset
            disabled={!admin || mutation.busy}
            className="grid md:grid-cols-3 gap-4"
          >
            <Field label="Organization name">
              <input
                className={inputClass}
                required
                maxLength={160}
                value={form.name}
                onChange={(e) => setForm({ ...form, name: e.target.value })}
              />
            </Field>
            <Field label="Training retention (days)">
              <input
                className={inputClass}
                type="number"
                min={1}
                max={3650}
                required
                value={form.retention_days}
                onChange={(e) =>
                  setForm({ ...form, retention_days: Number(e.target.value) })
                }
              />
            </Field>
            <Field label="Audit retention (days)">
              <input
                className={inputClass}
                type="number"
                min={1}
                max={3650}
                required
                value={form.audit_retention_days}
                onChange={(e) =>
                  setForm({
                    ...form,
                    audit_retention_days: Number(e.target.value),
                  })
                }
              />
            </Field>
            {admin && <Button type="submit">Save settings</Button>}
          </fieldset>
        </form>
        <p className="text-xs text-slate-400 mt-4">
          Retention runs only through explicit maintenance. Backups and
          operating-system copies require separate administration.
        </p>
      </Card>
      <Card>
        <h2 className="font-semibold mb-4">Departments</h2>
        <ResourceState {...departments} retry={departments.reload} />
        <ul className="text-sm space-y-2 mb-4">
          {departments.data?.map((d) => (
            <li key={d.id}>{d.name}</li>
          ))}
        </ul>
        {admin && (
          <form
            onSubmit={addDepartment}
            className="flex flex-wrap items-end gap-3"
          >
            <Field label="New department">
              <input
                required
                maxLength={120}
                className={inputClass}
                value={department}
                onChange={(e) => setDepartment(e.target.value)}
              />
            </Field>
            <Button type="submit" disabled={mutation.busy}>
              Add department
            </Button>
          </form>
        )}
      </Card>
      {admin && (
        <Card>
          <h2 className="font-semibold mb-3">Data maintenance</h2>
          <p className="text-sm text-slate-400 mb-4">
            Reconcile deadlines and purge eligible retained training, audit, and
            session records.
          </p>
          <Button tone="danger" disabled={mutation.busy} onClick={maintain}>
            Run maintenance
          </Button>
        </Card>
      )}
    </div>
  );
}
export default function Organization() {
  const resource = useResource<OrganizationData>("/organizations/me");
  return (
    <Page
      title="Organization"
      subtitle="Local governance settings, departments, and explicit data retention."
    >
      <ResourceState {...resource} retry={resource.reload} />
      {resource.data && !resource.error && (
        <OrganizationForm initial={resource.data} reload={resource.reload} />
      )}
    </Page>
  );
}
