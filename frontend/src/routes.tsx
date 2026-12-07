/** PhishYou — authenticated, role-scoped local training routes. */
import { Navigate, RouteObject, useRoutes } from "react-router-dom";
import AppShell from "./App";
import AIAssistant from "./pages/AIAssistant";
import Dashboard from "./pages/Dashboard";
import Integrations from "./pages/Integrations";
import LiveCampaignMonitor from "./pages/LiveCampaignMonitor";
import Login from "./pages/Login";
import NotFound from "./pages/NotFound";
import Organization from "./pages/Organization";
import Reports from "./pages/Reports";
import Settings from "./pages/Settings";
import TargetDetail from "./pages/TargetDetail";
import Targets from "./pages/Targets";
import Users from "./pages/Users";
import ProtectedRoute from "./components/common/ProtectedRoute";
import CampaignList from "./pages/CampaignList";
import CampaignDetail from "./pages/CampaignDetail";
import CreateCampaign from "./pages/CreateCampaign";
import ScenarioLibrary from "./pages/ScenarioLibrary";
import ScenarioEditor from "./pages/ScenarioEditor";
import Policies from "./pages/Policies";
import LearningPortal from "./pages/LearningPortal";
import TrainingSession from "./pages/TrainingSession";
import LearningResults from "./pages/LearningResults";
import AuditLogs from "./pages/AuditLogs";
import Usage from "./pages/Usage";
import Detector, { CampaignDetector } from "./pages/Detector";

const routes: RouteObject[] = [
  { path: "/login", element: <Login /> },
  {
    element: <ProtectedRoute />,
    children: [
      {
        path: "/",
        element: <AppShell />,
        children: [
          { index: true, element: <Navigate to="/dashboard" replace /> },
          {
            element: <ProtectedRoute roles={["admin", "trainer", "auditor"]} />,
            children: [
              { path: "dashboard", element: <Dashboard /> },
              { path: "campaigns", element: <CampaignList /> },
              { path: "campaigns/:id", element: <CampaignDetail /> },
              { path: "campaigns/:id/live", element: <LiveCampaignMonitor /> },
              { path: "campaigns/:id/report", element: <Reports /> },
              { path: "campaigns/:id/detector", element: <CampaignDetector /> },
              { path: "detector", element: <Detector /> },
              { path: "campaigns/:id/aar", element: <Reports /> },
              { path: "scenarios", element: <ScenarioLibrary /> },
              { path: "scenarios/:id", element: <ScenarioEditor /> },
              { path: "policies", element: <Policies /> },
              { path: "policies/:id", element: <Policies /> },
              { path: "targets", element: <Targets /> },
              { path: "targets/:id", element: <TargetDetail /> },
              { path: "reports", element: <Reports /> },
              { path: "analytics", element: <Reports /> },
              { path: "organization", element: <Organization /> },
              { path: "audit", element: <AuditLogs /> },
              { path: "usage", element: <Usage /> },
            ],
          },
          {
            element: <ProtectedRoute roles={["admin", "trainer"]} />,
            children: [
              { path: "campaigns/new", element: <CreateCampaign /> },
              { path: "campaigns/:id/edit", element: <CreateCampaign /> },
              { path: "scenarios/new", element: <ScenarioEditor /> },
              { path: "ai-assistant", element: <AIAssistant /> },
            ],
          },
          {
            element: <ProtectedRoute roles={["admin"]} />,
            children: [{ path: "users", element: <Users /> }],
          },
          {
            element: <ProtectedRoute roles={["participant"]} />,
            children: [
              { path: "learn", element: <LearningPortal /> },
              { path: "learn/sessions/:id", element: <TrainingSession /> },
              { path: "learn/results/:id", element: <LearningResults /> },
            ],
          },
          { path: "settings", element: <Settings /> },
          { path: "settings/integrations", element: <Integrations /> },
          { path: "*", element: <NotFound /> },
        ],
      },
    ],
  },
];

export default function AppRoutes() {
  return useRoutes(routes);
}
