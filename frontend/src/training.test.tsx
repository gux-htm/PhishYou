import {
  act,
  fireEvent,
  render,
  renderHook,
  screen,
  waitFor,
} from "@testing-library/react";
import { beforeEach, describe, expect, it, vi } from "vitest";
import { MemoryRouter, Route, Routes } from "react-router-dom";
import { api, ApiError, setCsrf } from "./services/api";
import { AuthProvider, useAuth } from "./context/AuthContext";
import ProtectedRoute from "./components/common/ProtectedRoute";
import { useMutation, useResource } from "./components/common/TrainingUI";
import Login from "./pages/Login";
import Settings from "./pages/Settings";
import TrainingSession from "./pages/TrainingSession";
import Policies from "./pages/Policies";
import ContentActions from "./components/scenarios/ContentActions";
import CampaignWizard from "./components/campaigns/CampaignWizard";
import CampaignDetail from "./pages/CampaignDetail";
import type { Campaign } from "./types";

const response = (data: unknown, status = 200) => ({
  ok: status < 400,
  status,
  json: async () => data,
});
const session = {
  user: { id: "learner", role: "participant", must_change_password: false },
  organization: { id: "org" },
  csrf_token: "csrf-test",
};
let fetchMock: ReturnType<typeof vi.fn>;
beforeEach(() => {
  fetchMock = vi.fn();
  vi.stubGlobal("fetch", fetchMock);
  setCsrf("");
});

describe("typed API and authentication", () => {
  it("sends same-origin cookies and in-memory CSRF on mutations", async () => {
    fetchMock.mockResolvedValue(response({ success: true }));
    setCsrf("csrf-test");
    await api("/auth/logout", "POST");
    expect(fetchMock).toHaveBeenCalledWith(
      "/api/v1/auth/logout",
      expect.objectContaining({
        credentials: "same-origin",
        headers: expect.objectContaining({ "X-CSRF-Token": "csrf-test" }),
      }),
    );
  });
  it("rejects outages and invalid responses without fabricated success", async () => {
    fetchMock.mockRejectedValue(new Error("offline"));
    await expect(api("/reports")).rejects.toBeInstanceOf(ApiError);
    fetchMock.mockResolvedValue({
      ok: true,
      status: 200,
      json: async () => {
        throw new Error("invalid");
      },
    });
    await expect(api("/reports")).rejects.toThrow("invalid response");
  });
  it("emits expiration for authenticated 401 responses", async () => {
    const expire = vi.fn();
    window.addEventListener("session-expired", expire);
    fetchMock.mockResolvedValue(response({ error: "Sign in" }, 401));
    await expect(api("/reports")).rejects.toThrow("Sign in");
    expect(expire).toHaveBeenCalledTimes(1);
    window.removeEventListener("session-expired", expire);
  });
  it("keeps wrong-password login locked", async () => {
    fetchMock.mockResolvedValue(
      response({ error: "Invalid organization, email, or password." }, 401),
    );
    render(
      <MemoryRouter>
        <AuthProvider>
          <Login />
        </AuthProvider>
      </MemoryRouter>,
    );
    await waitFor(() =>
      expect(screen.getByRole("button", { name: "Sign in" })).toBeEnabled(),
    );
    fireEvent.change(screen.getByLabelText("Organization slug"), {
      target: { value: "demo-alpha" },
    });
    fireEvent.change(screen.getByLabelText("Email"), {
      target: { value: "learner@example.invalid" },
    });
    fireEvent.change(screen.getByLabelText("Password"), {
      target: { value: "wrong" },
    });
    fireEvent.click(screen.getByRole("button", { name: "Sign in" }));
    expect(await screen.findByRole("alert")).toHaveTextContent(
      "Invalid organization",
    );
    expect(screen.getByLabelText("Password")).toBeInTheDocument();
  });
  it("redirects participants away from staff routes", async () => {
    fetchMock.mockResolvedValue(response(session));
    render(
      <MemoryRouter initialEntries={["/dashboard"]}>
        <AuthProvider>
          <Routes>
            <Route
              element={
                <ProtectedRoute roles={["admin", "trainer", "auditor"]} />
              }
            >
              <Route path="/dashboard" element={<p>Staff secret</p>} />
            </Route>
            <Route path="/learn" element={<p>Participant learning</p>} />
          </Routes>
        </AuthProvider>
      </MemoryRouter>,
    );
    expect(await screen.findByText("Participant learning")).toBeInTheDocument();
    expect(screen.queryByText("Staff secret")).not.toBeInTheDocument();
  });
  it("requires a temporary-password change", async () => {
    fetchMock.mockResolvedValue(
      response({
        ...session,
        user: { ...session.user, must_change_password: true },
      }),
    );
    render(
      <MemoryRouter initialEntries={["/learn"]}>
        <AuthProvider>
          <Routes>
            <Route element={<ProtectedRoute />}>
              <Route path="/learn" element={<p>Private learning</p>} />
            </Route>
            <Route
              path="/settings"
              element={<p>Change temporary password</p>}
            />
          </Routes>
        </AuthProvider>
      </MemoryRouter>,
    );
    expect(
      await screen.findByText("Change temporary password"),
    ).toBeInTheDocument();
  });
});

describe("authentication generations", () => {
  function deferredResponse() {
    let resolve!: (value: ReturnType<typeof response>) => void;
    const promise = new Promise<ReturnType<typeof response>>((done) => {
      resolve = done;
    });
    return { promise, resolve };
  }

  it.each([401, 200])(
    "ignores stale initial restoration (%s) after a new login",
    async (status) => {
      const old = deferredResponse();
      const currentSession = { ...session, csrf_token: "csrf-new-login" };
      fetchMock
        .mockReturnValueOnce(old.promise)
        .mockResolvedValueOnce(response(currentSession));
      const hook = renderHook(useAuth, { wrapper: AuthProvider });
      await act(async () => {
        await hook.result.current.login(
          "demo-alpha",
          "learner@example.invalid",
          "new-password",
        );
      });
      expect(hook.result.current.session).toEqual(currentSession);
      await act(async () => {
        old.resolve(
          response(status === 401 ? { error: "Expired" } : session, status),
        );
      });
      expect(hook.result.current.session).toEqual(currentSession);
      expect(hook.result.current.loading).toBe(false);
      fetchMock.mockResolvedValueOnce(response({ success: true }));
      await api("/auth/password", "POST", {});
      expect(fetchMock).toHaveBeenLastCalledWith(
        "/api/v1/auth/password",
        expect.objectContaining({
          headers: expect.objectContaining({
            "X-CSRF-Token": "csrf-new-login",
          }),
        }),
      );
    },
  );

  it("preserves password feedback and mounted Settings during authenticated refresh", async () => {
    const pending = deferredResponse();
    fetchMock
      .mockResolvedValueOnce(
        response({
          ...session,
          user: { ...session.user, must_change_password: true },
        }),
      )
      .mockResolvedValueOnce(response({ success: true }))
      .mockReturnValueOnce(pending.promise);
    render(
      <MemoryRouter initialEntries={["/settings"]}>
        <AuthProvider>
          <Routes>
            <Route element={<ProtectedRoute />}>
              <Route path="/settings" element={<Settings />} />
            </Route>
          </Routes>
        </AuthProvider>
      </MemoryRouter>,
    );
    const current = await screen.findByLabelText("Current password");
    fireEvent.change(current, { target: { value: "temporary-password" } });
    fireEvent.change(
      screen.getByLabelText("New password (at least 12 characters)"),
      { target: { value: "changed-password-42" } },
    );
    fireEvent.change(screen.getByLabelText("Confirm new password"), {
      target: { value: "changed-password-42" },
    });
    fireEvent.click(screen.getByRole("button", { name: "Change password" }));
    expect(await screen.findByRole("status")).toHaveTextContent(
      "Password changed.",
    );
    expect(screen.getByLabelText("Current password")).toBe(current);
    expect(
      screen.getByRole("button", { name: "Change password" }),
    ).toBeDisabled();
    await act(async () => pending.resolve(response(session)));
    expect(screen.getByRole("status")).toHaveTextContent("Password changed.");
    expect(screen.getByLabelText("Current password")).toBe(current);
    expect(
      screen.queryByText(
        "Change your temporary password before accessing any other page.",
      ),
    ).not.toBeInTheDocument();
    expect(
      screen.getByRole("button", { name: "Change password" }),
    ).toBeEnabled();
  });

  it("does not restore a delayed refresh after logout", async () => {
    const old = deferredResponse();
    fetchMock
      .mockResolvedValueOnce(response(session))
      .mockReturnValueOnce(old.promise)
      .mockResolvedValueOnce(response({ success: true }));
    const hook = renderHook(useAuth, { wrapper: AuthProvider });
    await waitFor(() => expect(hook.result.current.session).toEqual(session));
    let refresh!: Promise<void>;
    act(() => {
      refresh = hook.result.current.refresh();
    });
    await act(async () => {
      await hook.result.current.logout();
    });
    await act(async () => {
      old.resolve(response(session));
      await refresh;
    });
    expect(hook.result.current.session).toBeNull();
    expect(hook.result.current.loading).toBe(false);
    fetchMock.mockResolvedValueOnce(response({ success: true }));
    await api("/auth/password", "POST", {});
    expect(fetchMock).toHaveBeenLastCalledWith(
      "/api/v1/auth/password",
      expect.objectContaining({
        headers: expect.objectContaining({ "X-CSRF-Token": "" }),
      }),
    );
  });

  it("ignores an old resource 401 but still expires the current session", async () => {
    const old = deferredResponse();
    fetchMock
      .mockResolvedValueOnce(response({ error: "Sign in" }, 401))
      .mockReturnValueOnce(old.promise)
      .mockResolvedValueOnce(response(session));
    const hook = renderHook(useAuth, { wrapper: AuthProvider });
    await waitFor(() => expect(hook.result.current.loading).toBe(false));
    const pending = api("/reports").catch((error) => error);
    await act(async () => {
      await hook.result.current.login(
        "demo-alpha",
        "learner@example.invalid",
        "new-password",
      );
    });
    await act(async () => {
      old.resolve(response({ error: "Expired old session" }, 401));
      await pending;
    });
    expect(hook.result.current.session).toEqual(session);
    fetchMock.mockResolvedValueOnce(
      response({ error: "Expired current session" }, 401),
    );
    await act(async () => {
      await expect(api("/reports")).rejects.toThrow("Expired current session");
    });
    expect(hook.result.current.session).toBeNull();
    expect(hook.result.current.loading).toBe(false);
  });

  it("does not accept a pending refresh after current-session expiration", async () => {
    const old = deferredResponse();
    fetchMock
      .mockResolvedValueOnce(response(session))
      .mockReturnValueOnce(old.promise)
      .mockResolvedValueOnce(response({ error: "Expired" }, 401));
    const hook = renderHook(useAuth, { wrapper: AuthProvider });
    await waitFor(() => expect(hook.result.current.session).toEqual(session));
    let refresh!: Promise<void>;
    act(() => {
      refresh = hook.result.current.refresh();
    });
    await act(async () => {
      await expect(api("/reports")).rejects.toThrow("Expired");
    });
    await act(async () => {
      old.resolve(response(session));
      await refresh;
    });
    expect(hook.result.current.session).toBeNull();
    expect(hook.result.current.loading).toBe(false);
  });
});

describe("training inbox selection", () => {
  it("keeps an implicitly selected message visible after recording a decision", async () => {
    const message = {
      id: "first",
      subject: "First message",
      body: "Fictional request",
      sender: null,
      attachment: null,
      verification: null,
      replies: [],
      can_reply: true,
      actions: [],
      classified: false,
    };
    const exercise = {
      id: "exercise",
      status: "active",
      language: "en",
      phase: "baseline",
      deadline: new Date(Date.now() + 600000).toISOString(),
      server_time: new Date().toISOString(),
      messages: [
        message,
        { ...message, id: "second", subject: "Second message" },
      ],
    };
    const recorded = {
      ...exercise,
      messages: [
        { ...message, actions: ["report"], classified: true },
        exercise.messages[1],
      ],
    };
    fetchMock
      .mockResolvedValueOnce(response(exercise))
      .mockResolvedValueOnce(response(recorded))
      .mockResolvedValue(response(recorded));
    render(
      <MemoryRouter initialEntries={["/learn/sessions/exercise"]}>
        <Routes>
          <Route path="/learn/sessions/:id" element={<TrainingSession />} />
        </Routes>
      </MemoryRouter>,
    );
    fireEvent.click(
      await screen.findByRole("button", { name: "Report suspicious" }),
    );
    expect(
      await screen.findByText("Decision recorded. Choose another message."),
    ).toBeInTheDocument();
    expect(
      screen.getByRole("heading", { name: "First message" }),
    ).toBeInTheDocument();
    expect(
      screen.queryByRole("heading", { name: "Second message" }),
    ).not.toBeInTheDocument();
  });
});

describe("content editing boundaries", () => {
  const policy = {
    id: "policy",
    author_id: "author",
    status: "draft",
    version: 1,
    title: "Verified policy",
    source: "Handbook",
    section: "1",
    text: "Verify independently before deciding.",
  };
  const trainerSession = {
    ...session,
    user: { ...session.user, id: "author", role: "trainer" },
  };
  it("restores review actions when edits are reverted", async () => {
    fetchMock.mockImplementation((path: string) =>
      Promise.resolve(
        response(path.endsWith("/auth/session") ? trainerSession : policy),
      ),
    );
    render(
      <MemoryRouter initialEntries={["/policies/policy"]}>
        <AuthProvider>
          <Routes>
            <Route path="/policies/:id" element={<Policies />} />
          </Routes>
        </AuthProvider>
      </MemoryRouter>,
    );
    const title = await screen.findByLabelText("Title");
    await screen.findByRole("button", { name: "Submit for review" });
    fireEvent.change(title, { target: { value: "Unsaved title" } });
    expect(
      screen.queryByRole("button", { name: "Submit for review" }),
    ).not.toBeInTheDocument();
    fireEvent.change(title, { target: { value: policy.title } });
    expect(
      screen.getByRole("button", { name: "Submit for review" }),
    ).toBeInTheDocument();
  });
  it("makes another trainer's draft read-only", async () => {
    fetchMock.mockImplementation((path: string) =>
      Promise.resolve(
        response(
          path.endsWith("/auth/session")
            ? {
                ...trainerSession,
                user: { ...trainerSession.user, id: "other" },
              }
            : policy,
        ),
      ),
    );
    render(
      <MemoryRouter initialEntries={["/policies/policy"]}>
        <AuthProvider>
          <Routes>
            <Route path="/policies/:id" element={<Policies />} />
          </Routes>
        </AuthProvider>
      </MemoryRouter>,
    );
    expect(await screen.findByLabelText("Title")).toBeDisabled();
    expect(
      screen.queryByRole("button", { name: "Save policy draft" }),
    ).not.toBeInTheDocument();
    expect(
      screen.queryByRole("button", { name: "Submit for review" }),
    ).not.toBeInTheDocument();
  });
  it("does not offer archival to a non-author trainer", async () => {
    fetchMock.mockResolvedValue(response(trainerSession));
    render(
      <MemoryRouter>
        <AuthProvider>
          <ContentActions
            kind="policies"
            record={{ ...policy, author_id: "other", status: "approved" }}
            onChange={() => {}}
          />
        </AuthProvider>
      </MemoryRouter>,
    );
    await screen.findByRole("button", { name: "Create draft revision" });
    expect(
      screen.queryByRole("button", { name: "Archive version" }),
    ).not.toBeInTheDocument();
  });
});

describe("campaign save guidance", () => {
  const scenarios = [
    {
      id: "scenario-a",
      title: "Scenario A",
      status: "approved",
      suspicious: true,
      version: 1,
      objective: "Verification",
    },
    {
      id: "scenario-b",
      title: "Scenario B",
      status: "approved",
      suspicious: false,
      version: 1,
      objective: "Verification",
    },
  ];
  const participant = {
    id: "participant",
    name: "Demo Participant",
    email: "participant@example.invalid",
    role: "participant",
    active: true,
  };
  const future = () =>
    new Date(Date.now() + 86400000).toISOString().slice(0, 16);
  function resources(content = scenarios, people = [participant]) {
    fetchMock.mockImplementation((path: string) =>
      Promise.resolve(
        response(
          path.startsWith("/api/v1/scenarios")
            ? content
            : path.includes("/users")
              ? people
              : { id: "saved-campaign" },
        ),
      ),
    );
  }
  function show(initial?: Campaign) {
    return render(
      <MemoryRouter initialEntries={["/campaigns/new"]}>
        <Routes>
          <Route
            path="/campaigns/new"
            element={<CampaignWizard initial={initial} />}
          />
          <Route path="/campaigns/:id" element={<p>Campaign draft saved</p>} />
        </Routes>
      </MemoryRouter>,
    );
  }
  function fields() {
    fireEvent.change(screen.getByLabelText("Campaign name"), {
      target: { value: "Learning campaign" },
    });
    fireEvent.change(screen.getByLabelText("Due date (your local time)"), {
      target: { value: future() },
    });
  }
  function selectValid() {
    fields();
    fireEvent.click(screen.getByRole("checkbox", { name: /Scenario A/ }));
    fireEvent.click(screen.getByRole("checkbox", { name: /Scenario B/ }));
    fireEvent.click(screen.getByRole("checkbox", { name: /Demo Participant/ }));
  }
  function initialDraft(): Campaign {
    return {
      id: "draft",
      name: "Learning campaign",
      status: "draft",
      due_at: new Date(Date.now() + 86400000).toISOString(),
      authorized: false,
      author_id: "trainer",
      approved_by: null,
      scenario_ids: ["scenario-a", "scenario-b"],
      assignments: [
        {
          id: "assignment",
          campaign_id: "draft",
          user_id: "participant",
          consent: "pending",
          coached_at: null,
          exercises: [],
        },
      ],
    };
  }

  it("explains the demo's missing approved scenarios beside the disabled button", async () => {
    resources(scenarios.map((scenario) => ({ ...scenario, status: "draft" })));
    show();
    await screen.findByRole("checkbox", { name: /Demo Participant/ });
    fields();
    fireEvent.click(screen.getByRole("checkbox", { name: /Demo Participant/ }));
    fireEvent.click(
      screen.getByRole("checkbox", { name: /I have documented authorization/ }),
    );
    const save = screen.getByRole("button", { name: "Save draft" });
    expect(save).toBeDisabled();
    expect(save).toHaveAccessibleDescription(
      /No approved scenarios are available/,
    );
    expect(
      screen.getByRole("link", { name: "Review policies" }),
    ).toHaveAttribute("href", "/policies");
    expect(
      screen.getByRole("link", { name: "Review scenarios" }),
    ).toHaveAttribute("href", "/scenarios");
    expect(
      screen.getByRole("link", { name: "Review participants" }),
    ).toHaveAttribute("href", "/targets");
    expect(
      screen.queryByRole("checkbox", { name: /Scenario A/ }),
    ).not.toBeInTheDocument();
    fireEvent.submit(save.closest("form")!);
    expect(
      fetchMock.mock.calls.some(([, options]) => options?.method === "POST"),
    ).toBe(false);
  });

  it("does not report missing content prematurely or save preselected data while loading", async () => {
    let resolve!: (value: ReturnType<typeof response>) => void;
    fetchMock.mockImplementation((path: string) =>
      path.includes("/users")
        ? Promise.resolve(response([participant]))
        : new Promise((done) => {
            resolve = done;
          }),
    );
    show(initialDraft());
    expect(screen.getByRole("button", { name: "Save draft" })).toBeDisabled();
    expect(
      screen.getByText(
        "Wait for scenarios and participants to finish loading.",
      ),
    ).toBeInTheDocument();
    expect(
      screen.queryByText(/No approved scenarios are available/),
    ).not.toBeInTheDocument();
    await act(async () => {
      resolve(response(scenarios));
    });
    await waitFor(() =>
      expect(screen.getByRole("button", { name: "Save draft" })).toBeEnabled(),
    );
  });

  it.each(["/scenarios", "/organizations/me/users"])(
    "keeps saving locked when %s fails and offers retry",
    async (failed) => {
      fetchMock.mockImplementation((path: string) =>
        Promise.resolve(
          path.includes(failed)
            ? response({ error: "Fixture resource failure" }, 503)
            : response(path.includes("/users") ? [participant] : scenarios),
        ),
      );
      show(initialDraft());
      expect(await screen.findByRole("alert")).toHaveTextContent(
        "Fixture resource failure",
      );
      expect(screen.getByRole("button", { name: "Save draft" })).toBeDisabled();
      expect(
        screen.getByText(/records could not be loaded\. Use Retry above/),
      ).toBeInTheDocument();
      resources();
      fireEvent.click(screen.getByRole("button", { name: "Retry" }));
      await waitFor(() =>
        expect(
          screen.getByRole("button", { name: "Save draft" }),
        ).toBeEnabled(),
      );
    },
  );

  it("distinguishes insufficient selection from a missing message type", async () => {
    resources(scenarios.map((scenario) => ({ ...scenario, suspicious: true })));
    show();
    await screen.findByRole("checkbox", { name: /Scenario A/ });
    fields();
    fireEvent.click(screen.getByRole("checkbox", { name: /Scenario A/ }));
    expect(
      screen.getByText("Select 2–12 approved scenarios (1 selected)."),
    ).toBeInTheDocument();
    expect(
      screen.getByText("Select at least one active participant."),
    ).toBeInTheDocument();
    fireEvent.click(screen.getByRole("checkbox", { name: /Scenario B/ }));
    fireEvent.click(screen.getByRole("checkbox", { name: /Demo Participant/ }));
    expect(
      screen.getByText(
        "Include at least one suspicious and one legitimate scenario.",
      ),
    ).toBeInTheDocument();
    expect(screen.getByRole("button", { name: "Save draft" })).toBeDisabled();
  });

  it("explains empty active-participant availability", async () => {
    resources(scenarios, [{ ...participant, active: false }]);
    show();
    expect(
      await screen.findByText(/No active participant accounts are available/),
    ).toBeInTheDocument();
    expect(
      screen.queryByRole("checkbox", { name: /Demo Participant/ }),
    ).not.toBeInTheDocument();
    expect(screen.getByRole("button", { name: "Save draft" })).toBeDisabled();
  });

  it("blocks empty names and past dates with visible guidance", async () => {
    resources();
    show();
    await screen.findByRole("checkbox", { name: /Scenario A/ });
    selectValid();
    fireEvent.change(screen.getByLabelText("Campaign name"), {
      target: { value: "   " },
    });
    fireEvent.change(screen.getByLabelText("Due date (your local time)"), {
      target: { value: "2000-01-01T12:00" },
    });
    expect(screen.getByText("Enter a campaign name.")).toBeInTheDocument();
    expect(
      screen.getByText("Choose a due date in the future."),
    ).toBeInTheDocument();
    const save = screen.getByRole("button", { name: "Save draft" });
    expect(save).toBeDisabled();
    fireEvent.submit(save.closest("form")!);
    expect(
      fetchMock.mock.calls.some(([, options]) => options?.method === "POST"),
    ).toBe(false);
  });

  it("preserves the 12-scenario maximum", async () => {
    const many = Array.from({ length: 13 }, (_, index) => ({
      ...scenarios[index % 2],
      id: `s-${index}`,
      title: `Choice ${index}`,
    }));
    resources(many);
    show();
    await screen.findByRole("checkbox", { name: /Choice 0 / });
    fields();
    for (let index = 0; index < 13; index++)
      fireEvent.click(
        screen.getByRole("checkbox", { name: new RegExp(`^Choice ${index} `) }),
      );
    fireEvent.click(screen.getByRole("checkbox", { name: /Demo Participant/ }));
    expect(
      screen.getByText("Select 2–12 approved scenarios (13 selected)."),
    ).toBeInTheDocument();
    expect(screen.getByRole("button", { name: "Save draft" })).toBeDisabled();
    fireEvent.click(screen.getByRole("checkbox", { name: /^Choice 12 / }));
    expect(screen.getByRole("button", { name: "Save draft" })).toBeEnabled();
  });

  it("lets an editor clear unavailable selections without changing saved data", async () => {
    resources();
    const draft = initialDraft();
    draft.scenario_ids!.push("archived");
    draft.assignments!.push({
      ...draft.assignments![0],
      id: "inactive-assignment",
      user_id: "inactive",
    });
    show(draft);
    await screen.findByRole("button", { name: "Clear unavailable selections" });
    expect(screen.getByRole("button", { name: "Save draft" })).toBeDisabled();
    fireEvent.click(
      screen.getByRole("button", { name: "Clear unavailable selections" }),
    );
    expect(screen.getByRole("button", { name: "Save draft" })).toBeEnabled();
    expect(
      fetchMock.mock.calls.some(([, options]) => options?.method === "PUT"),
    ).toBe(false);
  });

  it("saves valid draft payloads without requiring launch authorization", async () => {
    resources();
    show();
    await screen.findByRole("checkbox", { name: /Scenario A/ });
    selectValid();
    const save = screen.getByRole("button", { name: "Save draft" });
    expect(save).toBeEnabled();
    expect(
      screen.getByText(/Saving a draft does not launch training/),
    ).toBeInTheDocument();
    fireEvent.click(save);
    expect(await screen.findByText("Campaign draft saved")).toBeInTheDocument();
    const call = fetchMock.mock.calls.find(
      ([path]) => path === "/api/v1/campaigns",
    )!;
    const payload = JSON.parse(call[1].body);
    expect(payload).toMatchObject({
      name: "Learning campaign",
      scenario_ids: ["scenario-a", "scenario-b"],
      participant_ids: ["participant"],
      authorized: false,
    });
    expect(payload.due_at).toMatch(/Z$/);
  });
});

describe("ready demo and campaign authorization", () => {
  const draft = (): Campaign => ({
    id: "demo",
    name: "Renamed example",
    status: "draft",
    due_at: new Date(Date.now() + 86400000).toISOString(),
    authorized: false,
    author_id: "author",
    approved_by: null,
    assignments: [],
    demo_fixture: { key: "ready-demo-v1", synthetic_preapproval: true },
  });
  function show(
    record = draft(),
    role = "admin",
    userId = "reviewer",
    failure = false,
  ) {
    const current = { ...record };
    fetchMock.mockImplementation(
      (path: string, options: { method?: string; body?: string }) => {
        if (path.endsWith("/auth/session"))
          return Promise.resolve(
            response({
              ...session,
              user: { ...session.user, id: userId, role },
            }),
          );
        if (options?.method === "PUT") {
          if (failure)
            return Promise.resolve(
              response({ error: "Authorization was not saved." }, 503),
            );
          current.authorized = JSON.parse(options.body!).authorized;
        }
        return Promise.resolve(response({ ...current }));
      },
    );
    return render(
      <MemoryRouter initialEntries={["/campaigns/demo"]}>
        <AuthProvider>
          <Routes>
            <Route path="/campaigns/:id" element={<CampaignDetail />} />
          </Routes>
        </AuthProvider>
      </MemoryRouter>,
    );
  }
  it("labels synthetic content independently of the editable name and creates no automatic attestation", async () => {
    show();
    expect(
      await screen.findByRole("heading", { name: "Fictional demo fixture" }),
    ).toBeInTheDocument();
    expect(
      screen.getByText(/not reviewed by a real administrator/),
    ).toBeInTheDocument();
    expect(screen.getByText(/not yet attested/)).toBeInTheDocument();
    expect(
      screen.getByRole("button", { name: "Submit for review" }),
    ).toBeDisabled();
    expect(
      fetchMock.mock.calls.some(([, options]) => options?.method !== "GET"),
    ).toBe(false);
  });
  it("requires an explicit checkbox and records only authorization without editing the draft", async () => {
    show();
    const button = await screen.findByRole("button", {
      name: "Record authorization",
    });
    fireEvent.submit(button.closest("form")!);
    expect(
      fetchMock.mock.calls.some(([, options]) => options?.method === "PUT"),
    ).toBe(false);
    fireEvent.click(
      screen.getByRole("checkbox", { name: /I have documented authorization/ }),
    );
    fireEvent.submit(button.closest("form")!);
    await screen.findByRole("button", { name: "Revoke authorization" });
    expect(
      screen.getByRole("button", { name: "Submit for review" }),
    ).toBeEnabled();
    const call = fetchMock.mock.calls.find(
      ([, options]) => options?.method === "PUT",
    )!;
    expect(call[0]).toBe("/api/v1/campaigns/demo/authorization");
    expect(JSON.parse(call[1].body)).toEqual({ authorized: true });
    expect(
      fetchMock.mock.calls.filter(([, options]) => options?.method === "PUT"),
    ).toHaveLength(1);
    expect(
      screen.queryByRole("button", { name: "Start campaign" }),
    ).not.toBeInTheDocument();
  });
  it("does not fabricate saved authorization when the API fails", async () => {
    show(draft(), "admin", "reviewer", true);
    const button = await screen.findByRole("button", {
      name: "Record authorization",
    });
    fireEvent.click(
      screen.getByRole("checkbox", { name: /I have documented authorization/ }),
    );
    fireEvent.submit(button.closest("form")!);
    expect(await screen.findByRole("alert")).toHaveTextContent(
      "Authorization was not saved.",
    );
    expect(
      screen.getByRole("button", { name: "Submit for review" }),
    ).toBeDisabled();
    expect(
      screen.queryByRole("button", { name: "Revoke authorization" }),
    ).not.toBeInTheDocument();
  });
  it("requires confirmation before revoking draft authorization", async () => {
    show({ ...draft(), authorized: true });
    const revoke = await screen.findByRole("button", {
      name: "Revoke authorization",
    });
    const confirm = vi
      .spyOn(window, "confirm")
      .mockReturnValueOnce(false)
      .mockReturnValueOnce(true);
    fireEvent.click(revoke);
    await waitFor(() => expect(revoke).toBeEnabled());
    expect(
      fetchMock.mock.calls.some(([, options]) => options?.method === "PUT"),
    ).toBe(false);
    fireEvent.click(revoke);
    await screen.findByRole("button", { name: "Record authorization" });
    expect(
      screen.getByRole("button", { name: "Submit for review" }),
    ).toBeDisabled();
    confirm.mockRestore();
  });
  it.each(["auditor", "trainer"])(
    "does not offer attestation to a non-author %s",
    async (role) => {
      show(draft(), role);
      await screen.findByRole("heading", { name: "Fictional demo fixture" });
      await waitFor(() =>
        expect(
          fetchMock.mock.calls.some(([path]) => path.endsWith("/auth/session")),
        ).toBe(true),
      );
      expect(
        screen.queryByRole("button", { name: "Record authorization" }),
      ).not.toBeInTheDocument();
    },
  );
  it("offers attestation to the author trainer but not on reviewed campaigns", async () => {
    const view = show(draft(), "trainer", "author");
    await screen.findByRole("button", { name: "Record authorization" });
    view.unmount();
    show({ ...draft(), status: "in_review", authorized: true });
    await screen.findByRole("button", { name: "Approve campaign" });
    expect(
      screen.queryByRole("button", { name: "Record authorization" }),
    ).not.toBeInTheDocument();
    expect(
      screen.queryByRole("button", { name: "Revoke authorization" }),
    ).not.toBeInTheDocument();
  });
  it("does not label ordinary campaigns as fictional fixtures", async () => {
    show({ ...draft(), demo_fixture: null });
    await screen.findByRole("button", { name: "Record authorization" });
    expect(
      screen.queryByRole("heading", { name: "Fictional demo fixture" }),
    ).not.toBeInTheDocument();
  });
});

describe("request lifecycle", () => {
  it("ignores stale responses from the previous resource path", async () => {
    let oldResolve: (value: unknown) => void = () => {};
    fetchMock.mockImplementation((path: string) =>
      path.endsWith("/old")
        ? new Promise((resolve) => {
            oldResolve = resolve;
          })
        : Promise.resolve(response(["new"])),
    );
    const hook = renderHook(({ path }) => useResource<string[]>(path), {
      initialProps: { path: "/old" },
    });
    hook.rerender({ path: "/new" });
    await waitFor(() => expect(hook.result.current.data).toEqual(["new"]));
    await act(async () => {
      oldResolve(response(["old"]));
    });
    expect(hook.result.current.data).toEqual(["new"]);
  });
  it("blocks duplicate mutations before React renders busy state", async () => {
    let resolve: () => void = () => {};
    const work = vi.fn(
      () =>
        new Promise<void>((done) => {
          resolve = done;
        }),
    );
    const hook = renderHook(() => useMutation());
    act(() => {
      void hook.result.current.run(work);
      void hook.result.current.run(work);
    });
    expect(work).toHaveBeenCalledTimes(1);
    await act(async () => resolve());
    expect(hook.result.current.busy).toBe(false);
  });
});
