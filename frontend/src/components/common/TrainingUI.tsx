import {
  ButtonHTMLAttributes,
  ReactNode,
  useCallback,
  useEffect,
  useRef,
  useState,
} from "react";
import { api } from "../../services/api";

export const inputClass =
  "w-full rounded-lg border border-slate-700 bg-[#101720] px-3 py-2.5 text-sm text-slate-100 focus:outline-none focus:ring-2 focus:ring-teal-400 disabled:opacity-50";
export function Page({
  title,
  subtitle,
  actions,
  children,
}: {
  title: string;
  subtitle?: string;
  actions?: ReactNode;
  children: ReactNode;
}) {
  return (
    <div className="max-w-7xl mx-auto px-4 sm:px-8 py-8 space-y-6">
      <header className="flex flex-wrap items-start justify-between gap-4">
        <div>
          <h1 className="text-3xl font-bold tracking-tight text-white">
            {title}
          </h1>
          {subtitle && (
            <p className="text-sm text-slate-400 mt-2 max-w-3xl">{subtitle}</p>
          )}
        </div>
        <div className="flex flex-wrap gap-2 print:hidden">{actions}</div>
      </header>
      {children}
    </div>
  );
}
export function Card({
  children,
  className = "",
}: {
  children: ReactNode;
  className?: string;
}) {
  return (
    <section
      className={`rounded-xl border border-slate-800 bg-[#141c27] p-5 ${className}`}
    >
      {children}
    </section>
  );
}
export function Button({
  children,
  tone = "primary",
  className = "",
  ...props
}: ButtonHTMLAttributes<HTMLButtonElement> & {
  tone?: "primary" | "secondary" | "danger";
}) {
  return (
    <button
      type="button"
      {...props}
      className={`inline-flex items-center justify-center rounded-lg px-4 py-2.5 text-sm font-semibold focus-visible:outline focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-teal-300 disabled:opacity-40 disabled:cursor-not-allowed ${tone === "primary" ? "bg-teal-300 text-slate-950 hover:bg-teal-200" : tone === "danger" ? "bg-rose-500/15 text-rose-300 border border-rose-500/40" : "border border-slate-600 text-slate-200 hover:bg-slate-800"} ${className}`}
    >
      {children}
    </button>
  );
}
export function Field({
  label,
  children,
}: {
  label: string;
  children: ReactNode;
}) {
  return (
    <label className="block text-sm text-slate-300 space-y-2">
      <span>{label}</span>
      {children}
    </label>
  );
}
export function Badge({ children }: { children: ReactNode }) {
  return (
    <span className="inline-block rounded-full border border-teal-400/20 bg-teal-400/10 text-teal-200 px-2.5 py-1 text-xs">
      {children}
    </span>
  );
}
export function ErrorNotice({ message }: { message: string }) {
  return message ? (
    <div
      role="alert"
      className="rounded-lg border border-rose-500/30 bg-rose-500/10 text-rose-200 p-4 text-sm"
    >
      {message}
    </div>
  ) : null;
}
export function Empty({
  children = "No records yet.",
}: {
  children?: ReactNode;
}) {
  return (
    <Card>
      <p className="text-slate-400 py-6 text-center">{children}</p>
    </Card>
  );
}
export function Metric({
  label,
  value,
  hint,
}: {
  label: string;
  value: ReactNode;
  hint?: string;
}) {
  return (
    <Card>
      <p className="text-sm text-slate-400">{label}</p>
      <p className="text-3xl font-bold text-teal-200 mt-3">{value}</p>
      {hint && <p className="text-xs text-slate-500 mt-2">{hint}</p>}
    </Card>
  );
}
export function useResource<T>(path: string, interval = 0) {
  const [state, setState] = useState<{
    path: string;
    data: T | null;
    error: string;
    loading: boolean;
  }>({ path, data: null, error: "", loading: true });
  const generation = useRef(0);
  const active = useRef(false);
  const load = useCallback(async () => {
    const request = ++generation.current;
    try {
      const result = await api<T>(path);
      if (active.current && request === generation.current)
        setState({ path, data: result, error: "", loading: false });
      return result;
    } catch (e) {
      if (active.current && request === generation.current)
        setState({
          path,
          data: null,
          error: (e as Error).message,
          loading: false,
        });
      return null;
    }
  }, [path]);
  useEffect(() => {
    let cancelled = false;
    let timer: ReturnType<typeof setTimeout>;
    active.current = true;
    setState({ path, data: null, error: "", loading: true });
    const poll = async () => {
      await load();
      if (!cancelled && interval) timer = setTimeout(poll, interval);
    };
    void poll();
    return () => {
      cancelled = true;
      active.current = false;
      generation.current++;
      clearTimeout(timer);
    };
  }, [load, interval, path]);
  return {
    ...(state.path === path ? state : { data: null, error: "", loading: true }),
    reload: load,
  };
}
export function ResourceState({
  loading,
  error,
  retry,
}: {
  loading: boolean;
  error: string;
  retry: () => unknown;
}) {
  if (error)
    return (
      <div className="space-y-3">
        <ErrorNotice message={error} />
        <Button tone="secondary" onClick={() => retry()}>
          Retry
        </Button>
      </div>
    );
  return loading ? (
    <p role="status" className="text-slate-400 p-8">
      Loading saved records…
    </p>
  ) : null;
}
export function useMutation() {
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState("");
  const locked = useRef(false);
  const run = async (work: () => Promise<unknown>) => {
    if (locked.current) return;
    locked.current = true;
    setBusy(true);
    setError("");
    try {
      await work();
    } catch (e) {
      setError((e as Error).message);
    } finally {
      locked.current = false;
      setBusy(false);
    }
  };
  return { busy, error, run };
}
export function Pager({
  offset,
  count,
  onChange,
  size = 100,
}: {
  offset: number;
  count: number;
  onChange: (n: number) => void;
  size?: number;
}) {
  return (
    <div className="flex gap-3 items-center print:hidden">
      <Button
        tone="secondary"
        disabled={!offset}
        onClick={() => onChange(Math.max(0, offset - size))}
      >
        Previous
      </Button>
      <span className="text-xs text-slate-400">
        Records {offset + (count ? 1 : 0)}–{offset + count}
      </span>
      <Button
        tone="secondary"
        disabled={count < size}
        onClick={() => onChange(offset + size)}
      >
        Next
      </Button>
    </div>
  );
}
