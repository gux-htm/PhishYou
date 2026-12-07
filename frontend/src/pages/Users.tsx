import { FormEvent, useState } from "react";
import { api } from "../services/api";
import type { Role, User } from "../types";
import {
  Badge,
  Button,
  Card,
  ErrorNotice,
  Field,
  inputClass,
  Page,
  Pager,
  ResourceState,
  useMutation,
  useResource,
} from "../components/common/TrainingUI";

export default function Users() {
  const [offset, setOffset] = useState(0);
  const resource = useResource<User[]>(
    `/organizations/me/users?offset=${offset}`,
  );
  const departments = useResource<{ id: string; name: string }[]>(
    "/organizations/me/departments",
  );
  const mutation = useMutation();
  const [form, setForm] = useState({
    name: "",
    email: "",
    role: "participant" as Role,
    department_id: "",
  });
  const [secret, setSecret] = useState("");
  const create = (event: FormEvent) => {
    event.preventDefault();
    void mutation.run(async () => {
      const result = await api<{ temporary_password: string }>(
        "/organizations/me/users",
        "POST",
        { ...form, department_id: form.department_id || null },
      );
      setSecret(result.temporary_password);
      setForm({ name: "", email: "", role: "participant", department_id: "" });
      await resource.reload();
    });
  };
  const update = (user: User, changes: Partial<User>) =>
    mutation.run(async () => {
      if (
        !window.confirm(
          `Update access for ${user.name}? Changes to roles or activation revoke existing sessions.`,
        )
      )
        return;
      await api(`/organizations/me/users/${user.id}`, "PUT", {
        role: user.role,
        active: user.active,
        department_id: user.department_id,
        ...changes,
      });
      await resource.reload();
    });
  const reset = (user: User) =>
    mutation.run(async () => {
      if (
        !window.confirm(
          `Reset the password for ${user.name} and revoke their sessions?`,
        )
      )
        return;
      const result = await api<{ temporary_password: string }>(
        `/organizations/me/users/${user.id}/reset-password`,
        "POST",
      );
      setSecret(result.temporary_password);
    });
  return (
    <Page
      title="Team & roles"
      subtitle="Organization-scoped accounts. Temporary passwords require a change at first sign-in. Keep at least one active administrator."
    >
      <ErrorNotice message={mutation.error} />
      {secret && (
        <Card>
          <p className="text-sm text-amber-200">
            Temporary password — share privately, then dismiss. It will not be
            shown again.
          </p>
          <code className="block break-all mt-3 select-all">{secret}</code>
          <Button
            tone="secondary"
            className="mt-4"
            onClick={() => setSecret("")}
          >
            Dismiss password
          </Button>
        </Card>
      )}
      <Card>
        <h2 className="font-semibold mb-4">Create account</h2>
        <form onSubmit={create} className="grid md:grid-cols-2 gap-4">
          <Field label="Name">
            <input
              className={inputClass}
              required
              maxLength={160}
              value={form.name}
              onChange={(e) => setForm({ ...form, name: e.target.value })}
            />
          </Field>
          <Field label="Email">
            <input
              type="email"
              className={inputClass}
              required
              maxLength={254}
              value={form.email}
              onChange={(e) => setForm({ ...form, email: e.target.value })}
            />
          </Field>
          <Field label="Role">
            <select
              className={inputClass}
              value={form.role}
              onChange={(e) =>
                setForm({ ...form, role: e.target.value as Role })
              }
            >
              {["participant", "trainer", "auditor", "admin"].map((role) => (
                <option key={role}>{role}</option>
              ))}
            </select>
          </Field>
          <Field label="Department">
            <select
              className={inputClass}
              value={form.department_id}
              onChange={(e) =>
                setForm({ ...form, department_id: e.target.value })
              }
            >
              <option value="">Unassigned</option>
              {departments.data?.map((d) => (
                <option value={d.id} key={d.id}>
                  {d.name}
                </option>
              ))}
            </select>
          </Field>
          <Button type="submit" disabled={mutation.busy}>
            Create account
          </Button>
        </form>
        <ErrorNotice message={departments.error} />
      </Card>
      <ResourceState {...resource} retry={resource.reload} />
      {resource.data && !resource.error && (
        <>
          <Card>
            <div className="overflow-auto">
              <table className="w-full text-sm text-left">
                <thead>
                  <tr>
                    {["Account", "Role", "Department", "Status", "Actions"].map(
                      (h) => (
                        <th className="p-3" key={h}>
                          {h}
                        </th>
                      ),
                    )}
                  </tr>
                </thead>
                <tbody>
                  {resource.data.map((user) => (
                    <tr key={user.id} className="border-t border-slate-800">
                      <td className="p-3">
                        <p>{user.name}</p>
                        <p className="text-xs text-slate-400">{user.email}</p>
                      </td>
                      <td className="p-3">
                        <select
                          aria-label={`Role for ${user.name}`}
                          className={inputClass}
                          value={user.role}
                          disabled={mutation.busy}
                          onChange={(e) =>
                            update(user, { role: e.target.value as Role })
                          }
                        >
                          {["participant", "trainer", "auditor", "admin"].map(
                            (role) => (
                              <option key={role}>{role}</option>
                            ),
                          )}
                        </select>
                      </td>
                      <td className="p-3">
                        <select
                          aria-label={`Department for ${user.name}`}
                          className={inputClass}
                          value={user.department_id || ""}
                          disabled={mutation.busy}
                          onChange={(e) =>
                            update(user, {
                              department_id: e.target.value || null,
                            })
                          }
                        >
                          <option value="">Unassigned</option>
                          {departments.data?.map((d) => (
                            <option key={d.id} value={d.id}>
                              {d.name}
                            </option>
                          ))}
                        </select>
                      </td>
                      <td className="p-3">
                        <Badge>{user.active ? "Active" : "Inactive"}</Badge>
                      </td>
                      <td className="p-3">
                        <div className="flex gap-2">
                          <Button
                            tone="secondary"
                            disabled={mutation.busy}
                            onClick={() => reset(user)}
                          >
                            Reset password
                          </Button>
                          <Button
                            tone="secondary"
                            disabled={mutation.busy}
                            onClick={() =>
                              update(user, { active: !user.active })
                            }
                          >
                            {user.active ? "Deactivate" : "Activate"}
                          </Button>
                        </div>
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </Card>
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
