import { FormEvent, useState } from "react";
import { Navigate } from "react-router-dom";
import { ShieldCheck, BookOpen, CheckCircle2 } from "lucide-react";
import { useAuth } from "../context/AuthContext";
import {
  Button,
  ErrorNotice,
  Field,
  inputClass,
  useMutation,
} from "../components/common/TrainingUI";

export default function Login() {
  const auth = useAuth();
  const mutation = useMutation();
  const [organization, setOrganization] = useState("");
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  if (auth.session)
    return (
      <Navigate
        replace
        to={
          auth.session.user.must_change_password
            ? "/settings"
            : auth.session.user.role === "participant"
              ? "/learn"
              : "/dashboard"
        }
      />
    );
  const submit = (e: FormEvent) => {
    e.preventDefault();
    void mutation.run(() => auth.login(organization, email, password));
  };
  return (
    <main className="min-h-screen bg-[#0b111a] text-slate-100 grid lg:grid-cols-2">
      <section className="hidden lg:flex flex-col justify-between p-16 border-r border-slate-800 bg-gradient-to-br from-[#101e29] to-[#0b111a]">
        <div className="flex items-center gap-3 text-2xl font-bold">
          <ShieldCheck className="text-teal-300" size={32} />
          PhishYou
        </div>
        <div>
          <p className="text-xs uppercase tracking-[.3em] text-teal-300 mb-6">
            Practice. Verify. Improve.
          </p>
          <h1 className="text-5xl font-bold leading-tight">
            Build confidence.
            <br />
            Recognize the signs.
          </h1>
          <p className="text-slate-400 mt-6 max-w-md leading-relaxed">
            A controlled security-training workspace that turns everyday
            decisions into explainable lessons.
          </p>
          <div className="space-y-4 mt-10 text-sm text-slate-300">
            <p className="flex gap-3">
              <BookOpen className="text-teal-300" size={18} />
              English and Roman Urdu learning
            </p>
            <p className="flex gap-3">
              <CheckCircle2 className="text-teal-300" size={18} />
              Consent, independent verification, and coaching
            </p>
          </div>
        </div>
        <p className="text-xs text-slate-500">
          Local training platform · No external message delivery
        </p>
      </section>
      <section className="flex items-center justify-center p-6 sm:p-12">
        <div className="w-full max-w-md space-y-7">
          <div>
            <h2 className="text-3xl font-bold">Welcome to your workspace</h2>
            <p className="text-slate-400 mt-3 text-sm">
              Sign in with an account provisioned by your administrator.
            </p>
          </div>
          <ErrorNotice message={auth.error || mutation.error} />
          <form className="space-y-5" onSubmit={submit}>
            <Field label="Organization slug">
              <input
                className={inputClass}
                value={organization}
                onChange={(e) => setOrganization(e.target.value)}
                placeholder="demo-alpha"
                required
                autoComplete="organization"
              />
            </Field>
            <Field label="Email">
              <input
                className={inputClass}
                type="email"
                value={email}
                onChange={(e) => setEmail(e.target.value)}
                required
                autoComplete="username"
              />
            </Field>
            <Field label="Password">
              <input
                className={inputClass}
                type="password"
                value={password}
                onChange={(e) => setPassword(e.target.value)}
                required
                maxLength={256}
                autoComplete="current-password"
              />
            </Field>
            <Button
              className="w-full"
              type="submit"
              disabled={mutation.busy || auth.loading}
            >
              {mutation.busy ? "Signing in…" : "Sign in"}
            </Button>
          </form>
          <p className="text-xs text-slate-500 leading-relaxed">
            No demo-login bypass. If the backend is unavailable, access remains
            locked. Lost access? Ask your administrator for a temporary password
            reset.
          </p>
        </div>
      </section>
    </main>
  );
}
