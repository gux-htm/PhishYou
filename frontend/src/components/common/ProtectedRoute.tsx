import { Navigate, Outlet, useLocation } from "react-router-dom";
import { useAuth } from "../../context/AuthContext";
import { ResourceState } from "./TrainingUI";
import type { Role } from "../../types";
export default function ProtectedRoute({ roles }: { roles?: Role[] }) {
  const { session, loading, error, refresh } = useAuth();
  const location = useLocation();
  if ((!session && loading) || error)
    return <ResourceState loading={loading} error={error} retry={refresh} />;
  if (!session) return <Navigate to="/login" replace />;
  if (session.user.must_change_password && location.pathname !== "/settings")
    return <Navigate to="/settings" replace />;
  if (roles && !roles.includes(session.user.role))
    return (
      <Navigate
        to={session.user.role === "participant" ? "/learn" : "/dashboard"}
        replace
      />
    );
  return <Outlet />;
}
