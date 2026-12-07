import { FormEvent, useState } from "react";
import { useAuth } from "../context/AuthContext";
import { api } from "../services/api";
import {
  Button,
  Card,
  ErrorNotice,
  Field,
  inputClass,
  Page,
  useMutation,
} from "../components/common/TrainingUI";
export default function Settings() {
  const { session, refresh } = useAuth();
  const mutation = useMutation();
  const [current, setCurrent] = useState("");
  const [password, setPassword] = useState("");
  const [confirm, setConfirm] = useState("");
  const [message, setMessage] = useState("");
  const save = (event: FormEvent) => {
    event.preventDefault();
    void mutation.run(async () => {
      if (password !== confirm)
        throw new Error("The new passwords do not match.");
      await api("/auth/password", "POST", {
        current_password: current,
        new_password: password,
      });
      setCurrent("");
      setPassword("");
      setConfirm("");
      setMessage("Password changed. Other sessions were revoked.");
      await refresh();
    });
  };
  const erase = () =>
    mutation.run(async () => {
      if (
        !window.confirm(
          "Permanently erase your training data and deactivate your account? Withdraw from active campaigns first. This cannot be undone.",
        )
      )
        return;
      await api(`/organizations/me/users/${session?.user.id}/data`, "DELETE");
      await refresh();
    });
  return (
    <Page
      title="Account settings"
      subtitle="Secure session and personal data controls."
    >
      <ErrorNotice message={mutation.error} />
      {message && (
        <p role="status" className="text-teal-200">
          {message}
        </p>
      )}
      {session?.user.must_change_password && (
        <Card>
          <p className="text-amber-200">
            Change your temporary password before accessing any other page.
          </p>
        </Card>
      )}
      <Card>
        <h2 className="font-semibold mb-5">Change password</h2>
        <form onSubmit={save} className="max-w-lg space-y-4">
          <Field label="Current password">
            <input
              type="password"
              autoComplete="current-password"
              required
              maxLength={256}
              className={inputClass}
              value={current}
              onChange={(e) => setCurrent(e.target.value)}
            />
          </Field>
          <Field label="New password (at least 12 characters)">
            <input
              type="password"
              autoComplete="new-password"
              required
              minLength={12}
              maxLength={256}
              className={inputClass}
              value={password}
              onChange={(e) => setPassword(e.target.value)}
            />
          </Field>
          <Field label="Confirm new password">
            <input
              type="password"
              autoComplete="new-password"
              required
              minLength={12}
              maxLength={256}
              className={inputClass}
              value={confirm}
              onChange={(e) => setConfirm(e.target.value)}
            />
          </Field>
          <Button type="submit" disabled={mutation.busy}>
            Change password
          </Button>
        </form>
      </Card>
      {!session?.user.must_change_password &&
        session?.user.role === "participant" && (
          <Card>
            <h2 className="font-semibold mb-3">My training data</h2>
            <p className="text-sm text-slate-400 mb-4">
              Export your records or erase your personal training data. Erasure
              also ends your access. Minimal audit references are pseudonymized.
            </p>
            <div className="flex flex-wrap gap-3">
              <a
                className="text-teal-200 p-2"
                href={`/api/v1/organizations/me/users/${session.user.id}/export`}
                target="_blank"
                rel="noreferrer"
              >
                Export my JSON data
              </a>
              <Button tone="danger" disabled={mutation.busy} onClick={erase}>
                Erase my training data
              </Button>
            </div>
          </Card>
        )}
      <Card>
        <p className="text-sm text-slate-400">
          MFA, SSO, external message delivery, and cloud deployment are
          unavailable in this local release. No compliance certification is
          claimed.
        </p>
      </Card>
    </Page>
  );
}
