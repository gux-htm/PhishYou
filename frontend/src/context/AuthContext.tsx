import {
  createContext,
  ReactNode,
  useContext,
  useEffect,
  useRef,
  useState,
} from "react";
import {
  api,
  ApiError,
  advanceAuthGeneration,
  getAuthGeneration,
  setCsrf,
} from "../services/api";
import type { AuthSession } from "../types";

interface AuthValue {
  session: AuthSession | null;
  loading: boolean;
  error: string;
  refresh: () => Promise<void>;
  login: (
    organization: string,
    email: string,
    password: string,
  ) => Promise<void>;
  logout: () => Promise<void>;
}
const AuthContext = createContext<AuthValue | null>(null);
export function AuthProvider({ children }: { children: ReactNode }) {
  const [session, setSession] = useState<AuthSession | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const operation = useRef(0);
  const accept = (data: AuthSession | null) => {
    setSession(data);
    setCsrf(data?.csrf_token || "");
  };
  const refresh = async () => {
    const epoch = ++operation.current;
    const generation = getAuthGeneration();
    const current = () =>
      epoch === operation.current && generation === getAuthGeneration();
    setLoading(true);
    setError("");
    try {
      const data = await api<AuthSession>("/auth/session");
      if (current()) accept(data);
    } catch (e) {
      if (!current()) return;
      accept(null);
      if (!(e instanceof ApiError && e.status === 401))
        setError((e as Error).message);
    } finally {
      if (epoch === operation.current) setLoading(false);
    }
  };
  useEffect(() => {
    const expire = () => {
      ++operation.current;
      accept(null);
      setLoading(false);
      setError("");
    };
    window.addEventListener("session-expired", expire);
    void refresh();
    return () => {
      ++operation.current;
      advanceAuthGeneration();
      window.removeEventListener("session-expired", expire);
    };
  }, []);
  const login = async (
    organization: string,
    email: string,
    password: string,
  ) => {
    const epoch = ++operation.current;
    const generation = advanceAuthGeneration();
    setLoading(true);
    try {
      const data = await api<AuthSession>("/auth/login", "POST", {
        organization,
        email,
        password,
      });
      if (epoch === operation.current && generation === getAuthGeneration()) {
        accept(data);
        setError("");
      }
    } finally {
      if (epoch === operation.current) setLoading(false);
    }
  };
  const logout = async () => {
    const epoch = ++operation.current;
    advanceAuthGeneration();
    setLoading(false);
    await api("/auth/logout", "POST");
    if (epoch === operation.current) {
      accept(null);
      setError("");
    }
  };
  return (
    <AuthContext.Provider
      value={{ session, loading, error, refresh, login, logout }}
    >
      {children}
    </AuthContext.Provider>
  );
}
export function useAuth() {
  const value = useContext(AuthContext);
  if (!value) throw new Error("AuthProvider is required");
  return value;
}
