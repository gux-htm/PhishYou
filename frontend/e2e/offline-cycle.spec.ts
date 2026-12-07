import {
  test,
  expect,
  type Browser,
  type BrowserContext,
  type Page,
} from "@playwright/test";
import { mkdirSync, readFileSync, writeFileSync } from "node:fs";

// These credentials exist only in the explicitly provisioned phishyou_test fixtures.
const initialPassword = "Browser-fixture-password-42!";
const changedPassword = "Changed-browser-fixture-43!";

async function identity(browser: Browser, role: string, slug = "e2e-alpha") {
  const context = await browser.newContext();
  const page = await context.newPage();
  const errors: string[] = [];
  page.on("pageerror", (error) => errors.push(error.message));
  await context.route("**/*", async (route) => {
    const requested = new URL(route.request().url());
    const base = new URL(process.env.E2E_BASE_URL || "http://localhost:18000");
    if (requested.origin !== base.origin) await route.abort();
    else await route.continue();
  });
  await page.goto("/login");
  await page.getByLabel("Organization slug").fill(slug);
  await page
    .getByLabel("Email", { exact: true })
    .fill(`${role}@example.invalid`);
  await page.getByLabel("Password", { exact: true }).fill(initialPassword);
  await page.getByRole("button", { name: "Sign in", exact: true }).click();
  await expect(page).toHaveURL(/\/settings$/);
  await page.getByLabel("Current password").fill(initialPassword);
  await page
    .getByLabel("New password (at least 12 characters)")
    .fill(changedPassword);
  await page.getByLabel("Confirm new password").fill(changedPassword);
  await page
    .getByRole("button", { name: "Change password", exact: true })
    .click();
  await expect(page.getByRole("status")).toContainText("Password changed.");
  await page.getByRole("button", { name: "Sign out", exact: true }).click();
  await expect(page).toHaveURL(/\/login$/);
  await page.getByLabel("Organization slug").fill(slug);
  await page
    .getByLabel("Email", { exact: true })
    .fill(`${role}@example.invalid`);
  await page.getByLabel("Password", { exact: true }).fill(changedPassword);
  await page.getByRole("button", { name: "Sign in", exact: true }).click();
  await expect(page).toHaveURL(
    role === "participant" ? /\/learn$/ : /\/dashboard$/,
  );
  expect((await read(page, "/auth/session")).status).toBe(200);
  expect(
    (
      await read(
        page,
        role === "participant" ? "/learning/assignments" : "/reports",
      )
    ).status,
  ).toBe(200);
  await page.reload();
  await expect(
    page.getByRole("button", { name: "Sign out", exact: true }),
  ).toBeVisible();
  return { context, page, errors };
}

async function read(page: Page, path: string) {
  return page.evaluate(async (path) => {
    const response = await fetch(`/api/v1${path}`, {
      credentials: "same-origin",
    });
    return { status: response.status, data: await response.json() };
  }, path);
}

async function mutate(
  page: Page,
  path: string,
  method: string,
  payload: unknown,
) {
  const session = (await read(page, "/auth/session")).data;
  return page.evaluate(
    async ({ path, method, payload, csrf }) => {
      const response = await fetch(`/api/v1${path}`, {
        method,
        credentials: "same-origin",
        headers: { "Content-Type": "application/json", "X-CSRF-Token": csrf },
        body: JSON.stringify(payload),
      });
      return { status: response.status, data: await response.json() };
    },
    { path, method, payload, csrf: session.csrf_token },
  );
}

async function transition(page: Page, button: string, status: string) {
  const saved = page.waitForResponse(
    (response) =>
      response.url().includes("/transition") &&
      response.request().method() === "POST",
  );
  await page.getByRole("button", { name: button, exact: true }).click();
  expect((await saved).status()).toBe(200);
  await expect(page.getByText(status, { exact: true }).first()).toBeVisible();
}

async function assessment(page: Page, refresh = false) {
  await expect(page).toHaveURL(/\/learn\/sessions\/[a-f0-9-]+$/);
  const path = new URL(page.url()).pathname.replace("/learn/", "/learning/");
  const before = (await read(page, path)).data;
  expect(before).not.toHaveProperty("result");
  for (const message of before.messages) {
    expect(message).not.toHaveProperty("suspicious");
    expect(message.verification).toBeFalsy();
    expect(message.replies).toEqual([]);
  }
  for (let index = 0; index < before.messages.length; index++) {
    const message = before.messages[index];
    await page
      .getByRole("navigation", { name: "Messages", exact: true })
      .getByRole("button")
      .nth(index)
      .click();
    await expect(
      page.getByRole("button", { name: "Stop exercise", exact: true }),
    ).toBeVisible();
    const verified = page.waitForResponse(
      (response) =>
        response.url().endsWith("/actions") &&
        response.request().method() === "POST",
    );
    await page
      .getByRole("button", { name: "Check trusted directory", exact: true })
      .click();
    const response = await verified;
    expect(response.status()).toBe(200);
    const saved = await response.json();
    const current = saved.messages.find(
      (item: { id: string }) => item.id === message.id,
    );
    await expect(
      page.getByText(current.verification, { exact: true }),
    ).toBeVisible();
    if (refresh && index === 0) {
      await page.reload();
      const restored = (await read(page, path)).data;
      expect(restored.id).toBe(before.id);
      expect(restored.deadline).toBe(before.deadline);
      expect(
        restored.messages.find((item: { id: string }) => item.id === message.id)
          .actions,
      ).toContain("verify");
      await expect(
        page.getByRole("button", {
          name: "Check trusted directory",
          exact: true,
        }),
      ).toBeDisabled();
    }
    const classified = page.waitForResponse(
      (response) =>
        response.url().endsWith("/actions") &&
        response.request().method() === "POST",
    );
    await page
      .getByRole("button", {
        name: current.verification.includes("does not recognize")
          ? "Report suspicious"
          : "Mark legitimate",
        exact: true,
      })
      .click();
    expect((await classified).status()).toBe(200);
    if (index < before.messages.length - 1)
      await expect(page.getByRole("status")).toContainText(
        "Decision recorded.",
      );
  }
  await expect(page).toHaveURL(/\/learn\/results\/[a-f0-9-]+$/);
  await expect(
    page.getByRole("heading", { name: "Evidence & coaching" }),
  ).toBeVisible();
  const result = (await read(page, path)).data;
  expect(result.status).toBe("completed");
  expect(result.result.score).toBe(100);
  expect(result.result.items).toHaveLength(6);
  const detector = page.getByRole('region', {name: 'Offline detector comparison'});
  await expect(detector.getByText('Offline model label', {exact: true})).toHaveCount(6);
  const saved = (await read(page, path + '/detector')).data;
  expect(saved.predictions).toHaveLength(6);
  expect(saved.educational_score_unchanged).toBe(100);
  await page.reload();
  await expect(page.getByText('Offline model label', {exact: true})).toHaveCount(6);
  expect((await read(page, path + '/detector')).data.predictions).toEqual(saved.predictions);
  return result;
}

test("password change, sign-out and immediate dashboard access preserve authentication", async ({
  browser,
}) => {
  const account = await identity(browser, "auditor", "e2e-auth");
  try {
    const base = process.env.E2E_BASE_URL || "http://localhost:18000";
    await account.context.addCookies([
      {
        name: "phishyou_session",
        value: "unrelated-main-session",
        url: base,
        httpOnly: true,
        sameSite: "Strict",
      },
    ]);
    expect((await read(account.page, "/reports")).status).toBe(200);
    for (let attempt = 0; attempt < 3; attempt++) {
      await account.page
        .getByRole("button", { name: "Sign out", exact: true })
        .click();
      await expect(account.page).toHaveURL(/\/login$/);
      await account.page.getByLabel("Organization slug").fill("e2e-auth");
      await account.page
        .getByLabel("Email", { exact: true })
        .fill("auditor@example.invalid");
      if (attempt === 0) {
        await account.page
          .getByLabel("Password", { exact: true })
          .fill(initialPassword);
        await account.page
          .getByRole("button", { name: "Sign in", exact: true })
          .click();
        await expect(account.page.getByRole("alert")).toContainText(
          "Invalid organization",
        );
      }
      await account.page
        .getByLabel("Password", { exact: true })
        .fill(changedPassword);
      await account.page
        .getByRole("button", { name: "Sign in", exact: true })
        .click();
      await expect(account.page).toHaveURL(/\/dashboard$/);
      expect((await read(account.page, "/reports")).status).toBe(200);
      await account.page.reload();
      await expect(
        account.page.getByRole("heading", {
          name: "Training overview",
          exact: true,
        }),
      ).toBeVisible();
    }
    const cookies = await account.context.cookies();
    expect(cookies.map((cookie) => cookie.name)).toContain(
      "phishyou_test_session",
    );
    expect(
      cookies.find((cookie) => cookie.name === "phishyou_session")?.value,
    ).toBe("unrelated-main-session");
    await account.page.screenshot({
      path: "test-results/authentication-dashboard.png",
      fullPage: true,
    });
    expect(account.errors).toEqual([]);
  } finally {
    await account.context.close();
  }
});

test("offline UI learning cycle, persisted evidence, governance and tenant isolation", async ({
  browser,
}) => {
  test.setTimeout(600000);
  const contexts: BrowserContext[] = [];
  try {
    const trainer = await identity(browser, "trainer");
    contexts.push(trainer.context);
    const admin = await identity(browser, "admin");
    contexts.push(admin.context);
    const participant = await identity(browser, "participant");
    contexts.push(participant.context);
    const policy = (await read(trainer.page, "/policies")).data[0];
    await trainer.page.goto(`/policies/${policy.id}`);
    await trainer.page
      .getByRole("button", { name: "Submit for review", exact: true })
      .click();
    await expect(
      trainer.page.getByText(
        "A different administrator must approve your work.",
      ),
    ).toBeVisible();
    await admin.page.goto(`/policies/${policy.id}`);
    await admin.page
      .getByRole("checkbox", { name: /I reviewed the content/ })
      .check();
    await admin.page
      .getByRole("button", { name: "Approve version", exact: true })
      .click();
    await expect(
      admin.page.getByRole("button", { name: "Archive version" }),
    ).toBeVisible();

    const scenarios = (await read(trainer.page, "/scenarios")).data;
    expect(scenarios).toHaveLength(6);
    for (const scenario of scenarios) {
      await trainer.page.goto(`/scenarios/${scenario.id}`);
      await trainer.page
        .getByLabel("Approved policy section")
        .selectOption(policy.id);
      await expect(
        trainer.page.getByRole("button", { name: "Submit for review" }),
      ).toHaveCount(0);
      await trainer.page
        .getByRole("combobox", { name: "Language", exact: true })
        .selectOption("ur");
      await trainer.page.getByLabel("Assessment form").selectOption("followup");
      await trainer.page
        .getByRole("button", { name: "Preview message" })
        .click();
      await expect(
        trainer.page.getByRole("heading", { name: /Tarbiyati paigham/ }),
      ).toBeVisible();
      await trainer.page.getByRole("button", { name: "Show fields" }).click();
      await trainer.page
        .getByRole("button", { name: "Save draft", exact: true })
        .click();
      await trainer.page
        .getByRole("button", { name: "Submit for review", exact: true })
        .click();
      await expect(
        trainer.page.getByText(
          "A different administrator must approve your work.",
        ),
      ).toBeVisible();
      await admin.page.goto(`/scenarios/${scenario.id}`);
      await admin.page
        .getByRole("checkbox", { name: /I reviewed the content/ })
        .check();
      await admin.page
        .getByRole("button", { name: "Approve version", exact: true })
        .click();
      await expect(
        admin.page.getByRole("button", { name: "Archive version" }),
      ).toBeVisible();
      for (const language of ['en', 'ur']) {
        await admin.page.getByRole('combobox', {name: 'Language', exact: true}).selectOption(language);
        await admin.page.getByRole('checkbox', {name: /I reviewed the label and both forms/}).check();
        await admin.page.getByRole('button', {name: 'Attest selected language label', exact: true}).click();
        await expect(admin.page.getByRole('status')).toContainText(`Immutable ${language} label review saved.`);
      }
    }

    await admin.page.goto('/detector');
    await expect(admin.page.getByRole('heading', {name: 'Frozen synthetic test benchmark (not real-world accuracy)'})).toBeVisible();
    await admin.page.getByRole('button', {name: 'Evaluate explicitly reviewed baselines'}).click();
    await expect(admin.page.getByText('Operator-attested reviewed benchmark', {exact: true})).toBeVisible();
    await expect(admin.page.getByText('Insufficient evidence for headline metrics.').first()).toBeVisible();
    await admin.page.screenshot({path: 'test-results/detector-benchmarks.png', fullPage: true});

    await trainer.page.goto("/campaigns/new");
    await trainer.page
      .getByLabel("Campaign name")
      .fill("Verified offline browser cycle");
    const due = new Date(Date.now() + 86400000).toISOString().slice(0, 16);
    await trainer.page.getByLabel("Due date (your local time)").fill(due);
    for (const scenario of scenarios)
      await trainer.page
        .getByRole("checkbox", { name: new RegExp(scenario.title) })
        .check();
    await trainer.page
      .getByRole("checkbox", { name: /Demo Participant/ })
      .check();
    await trainer.page
      .getByRole("checkbox", { name: /I have documented authorization/ })
      .check();
    await trainer.page
      .getByRole("button", { name: "Save draft", exact: true })
      .click();
    await expect(trainer.page).toHaveURL(/\/campaigns\/[a-f0-9-]+$/);
    const campaignId = new URL(trainer.page.url()).pathname.split("/").pop();
    await transition(trainer.page, "Submit for review", "in_review");
    await admin.page.goto(`/campaigns/${campaignId}`);
    await transition(admin.page, "Approve campaign", "approved");
    await transition(admin.page, "Start campaign", "running");
    await admin.page.screenshot({
      path: "test-results/offline-campaign.png",
      fullPage: true,
    });

    await participant.page.goto("/learn");
    await participant.page
      .getByRole("button", { name: "I consent to participate", exact: true })
      .click();
    await participant.page
      .getByRole("button", { name: "Start baseline", exact: true })
      .click();
    const baseline = await assessment(participant.page, true);
    await participant.page.route('**/api/v1/learning/sessions/*/detector', route => route.fulfill({status: 503, contentType: 'application/json', body: JSON.stringify({error: 'Offline detector unavailable. Saved learning results are unchanged.'})}));
    await participant.page.reload();
    await expect(participant.page.getByRole('alert')).toContainText('detector unavailable');
    await expect(participant.page.getByText('100%', {exact: true})).toBeVisible();
    await participant.page.getByRole('button', {name: 'Retry local comparison'}).focus();
    await expect(participant.page.getByRole('button', {name: 'Retry local comparison'})).toBeFocused();
    await participant.page.unroute('**/api/v1/learning/sessions/*/detector');
    await participant.page.keyboard.press('Enter');
    await expect(participant.page.getByText('Offline model label', {exact: true})).toHaveCount(6);
    await participant.page.getByRole('region', {name: 'Offline detector comparison'}).screenshot({path: 'test-results/detector-learner.png'});
    await participant.page.getByText("Recorded action timeline", {exact: true}).first().click();
    await participant.page.screenshot({
      path: "test-results/offline-evidence.png",
      fullPage: true,
    });
    await participant.page
      .getByRole("checkbox", {
        name: /I have read the lessons and policy references/,
      })
      .check();
    await participant.page
      .getByRole("button", { name: "Acknowledge coaching", exact: true })
      .click();
    await expect(participant.page.getByRole("status")).toContainText(
      "Coaching acknowledged.",
    );
    await participant.page.goto("/learn");
    await participant.page
      .getByRole("button", { name: "Start follow-up", exact: true })
      .click();
    const followup = await assessment(participant.page);
    expect(followup.id).not.toBe(baseline.id);
    await admin.page.goto(`/campaigns/${campaignId}`);
    admin.page.once("dialog", (dialog) => dialog.accept());
    await transition(admin.page, "Complete campaign", "completed");
    await admin.page
      .getByRole("link", { name: "Learning report", exact: true })
      .click();
    await expect(admin.page.getByText("0 pp", { exact: true })).toBeVisible();
    const report = (
      await read(admin.page, `/reports?campaign_id=${campaignId}`)
    ).data;
    expect(report.completed_exercises).toBe(2);
    expect(report.assignments).toBe(1);
    expect(report.paired_count).toBe(1);
    expect(report.mean_change).toBe(0);
    expect(report.classification).toMatchObject({
      numerator: 12,
      denominator: 12,
    });
    expect(report.false_positives).toMatchObject({
      numerator: 0,
      denominator: 6,
    });
    expect(report.verification).toMatchObject({
      numerator: 12,
      denominator: 12,
    });
    const exported = (
      await read(admin.page, `/reports/export?campaign_id=${campaignId}`)
    ).data;
    expect(exported.completed_exercises).toBe(2);
    expect(exported.detector.analyzed_messages).toBe(12);
    await admin.page.goto(`/campaigns/${campaignId}/detector`);
    await admin.page.getByRole('button', {name: 'Analyze eligible completed assessments'}).click();
    await expect(admin.page.getByRole('status')).toContainText('saved 0 new predictions');
    await expect(admin.page.getByText('12/12', {exact: true})).toBeVisible();
    await admin.page.screenshot({path: 'test-results/detector-campaign.png', fullPage: true});
    await admin.page.goto(`/campaigns/${campaignId}/report`);
    for (const format of ['CSV', 'JSON']) {
      const download = admin.page.waitForEvent('download');
      await admin.page.getByRole('link', {name: `Export ${format}`, exact: true}).click();
      expect((await download).suggestedFilename()).toBe(`training-report.${format.toLowerCase()}`);
    }
    await admin.page.goto("/audit");
    await expect(
      admin.page.getByText("report.exported", { exact: true }).first(),
    ).toBeVisible();
    await admin.page.goto("/usage");
    const usage = (await read(admin.page, "/usage")).data;
    expect(usage.request_count).toBe(0);
    expect(usage.completed_exercises).toBe(2);
    expect(usage.requests).toEqual([]);
    await expect(admin.page.getByText("No AI calls recorded. Core training works without a provider.", {exact: true})).toBeVisible();
    await admin.page.screenshot({
      path: "test-results/offline-usage.png",
      fullPage: true,
    });
    await admin.page.goto(`/campaigns/${campaignId}/aar`);
    await expect(admin.page.getByText("0 pp", {exact: true})).toBeVisible();
    await admin.page.screenshot({
      path: "test-results/offline-report.png",
      fullPage: true,
    });

    await participant.page.setViewportSize({ width: 390, height: 844 });
    await participant.page.goto("/learn");
    await expect(
      participant.page.getByRole("heading", { name: "My learning" }),
    ).toBeVisible();
    await expect(participant.page.getByRole("link", {name: "Baseline · Debrief", exact: true})).toBeVisible();
    await expect(participant.page.getByRole("link", {name: "Follow-up · Debrief", exact: true})).toBeVisible();
    expect(
      await participant.page.evaluate(
        () => document.documentElement.scrollWidth <= window.innerWidth,
      ),
    ).toBe(true);
    await participant.page.screenshot({
      path: "test-results/mobile-learning.png",
      fullPage: true,
    });
    await participant.page.goto(`/learn/results/${baseline.id}`);
    await expect(participant.page.getByText('Offline model label', {exact: true})).toHaveCount(6);
    expect(await participant.page.evaluate(() => document.documentElement.scrollWidth <= window.innerWidth)).toBe(true);
    await participant.page.screenshot({path: 'test-results/detector-mobile.png', fullPage: true});
    await participant.page.goto("/dashboard");
    await expect(participant.page).toHaveURL(/\/learn$/);
    expect((await read(participant.page, "/reports")).status).toBe(403);

    const beta = await identity(browser, "admin", "e2e-beta");
    contexts.push(beta.context);
    const roster = (await read(admin.page, "/organizations/me/users")).data;
    const learner = roster.find(
      (user: { role: string }) => user.role === "participant",
    );
    for (const path of [
      `/campaigns/${campaignId}`,
      `/campaigns/${campaignId}/detector-results`,
      `/policies/${policy.id}`,
      `/scenarios/${scenarios[0].id}`,
      `/reports?campaign_id=${campaignId}`,
      `/reports/export?campaign_id=${campaignId}`,
      `/usage?campaign_id=${campaignId}`,
      `/organizations/me/users/${learner.id}/export`,
    ]) {
      expect((await read(beta.page, path)).status, path).toBe(404);
    }
    expect((await read(beta.page, "/campaigns")).data).toEqual([]);
    await beta.page.goto(`/campaigns/${campaignId}`);
    await expect(beta.page.getByRole("alert")).toContainText(/not found/i);
    await admin.page.route("**/api/v1/reports*", (route) => route.abort());
    await admin.page.goto("/reports");
    await expect(admin.page.getByRole("alert")).toContainText(
      "could not be reached",
    );
    await admin.page
      .getByRole("button", { name: "Retry", exact: true })
      .focus();
    await expect(
      admin.page.getByRole("button", { name: "Retry", exact: true }),
    ).toBeFocused();
    await admin.page.keyboard.press("Enter");
    await expect(admin.page.getByRole("alert")).toBeVisible();
    for (const account of [trainer, admin, participant, beta])
      expect(account.errors).toEqual([]);

    // Leave one explicitly consented test-only exercise active for the separate
    // restart verification. No session cookies or passwords enter the snapshot.
    const restart = await mutate(trainer.page, "/campaigns", "POST", {
      name: "Application restart verification",
      scenario_ids: scenarios.map((s: { id: string }) => s.id),
      participant_ids: [learner.id],
      authorized: true,
      due_at: new Date(Date.now() + 86400000).toISOString(),
    });
    expect(restart.status).toBe(200);
    for (const [page, action] of [
      [trainer.page, "submit"],
      [admin.page, "approve"],
      [admin.page, "start"],
    ] as const)
      expect(
        (
          await mutate(
            page,
            `/campaigns/${restart.data.id}/transition`,
            "POST",
            { action },
          )
        ).status,
      ).toBe(200);
    await participant.page.goto("/learn");
    await participant.page
      .getByRole("button", { name: "I consent to participate", exact: true })
      .click();
    await participant.page
      .getByRole("button", { name: "Start baseline", exact: true })
      .click();
    await expect(participant.page).toHaveURL(/\/learn\/sessions\/[a-f0-9-]+$/);
    const verified = participant.page.waitForResponse(
      (r) => r.url().endsWith("/actions") && r.request().method() === "POST",
    );
    await participant.page
      .getByRole("button", { name: "Check trusted directory", exact: true })
      .click();
    expect((await verified).status()).toBe(200);
    const snapshot = (
      await read(
        participant.page,
        new URL(participant.page.url()).pathname.replace(
          "/learn/",
          "/learning/",
        ),
      )
    ).data;
    expect(snapshot.status).toBe("active");
    mkdirSync("test-results", { recursive: true });
    writeFileSync(
      "test-results/restart-snapshot.json",
      JSON.stringify({
        id: snapshot.id,
        detector_exercise_id: baseline.id,
        detector_predictions: (await read(participant.page, `/learning/sessions/${baseline.id}/detector`)).data.predictions,
        deadline: snapshot.deadline,
        actions: snapshot.messages.map(
          (m: { id: string; actions: string[] }) => ({
            id: m.id,
            actions: m.actions,
          }),
        ),
      }),
    );
  } finally {
    for (const context of contexts) await context.close();
  }
});

test("restart verification preserves an active exercise and its saved actions", async ({
  browser,
}) => {
  test.skip(
    process.env.E2E_AFTER_RESTART !== "1",
    "Run separately after restarting only test-app, without reprovisioning fixtures.",
  );
  const snapshot = JSON.parse(
    readFileSync("test-results/restart-snapshot.json", "utf8"),
  );
  const context = await browser.newContext();
  try {
    const page = await context.newPage();
    await context.route("**/*", async (route) => {
      const base = new URL(
        process.env.E2E_BASE_URL || "http://localhost:18000",
      );
      if (new URL(route.request().url()).origin !== base.origin)
        await route.abort();
      else await route.continue();
    });
    await page.goto("/login");
    await page.getByLabel("Organization slug").fill("e2e-alpha");
    await page
      .getByLabel("Email", { exact: true })
      .fill("participant@example.invalid");
    await page.getByLabel("Password", { exact: true }).fill(changedPassword);
    await page.getByRole("button", { name: "Sign in", exact: true }).click();
    await expect(page).toHaveURL(/\/learn$/);
    await page.goto(`/learn/sessions/${snapshot.id}`);
    await expect(
      page.getByRole("button", {
        name: "Check trusted directory",
        exact: true,
      }),
    ).toBeDisabled();
    const restored = (await read(page, `/learning/sessions/${snapshot.id}`))
      .data;
    expect(restored.id).toBe(snapshot.id);
    expect(restored.deadline).toBe(snapshot.deadline);
    expect(restored.status).toBe("active");
    expect(restored).not.toHaveProperty("result");
    expect(
      restored.messages.map((m: { id: string; actions: string[] }) => ({
        id: m.id,
        actions: m.actions,
      })),
    ).toEqual(snapshot.actions);
    await page.goto(`/learn/results/${snapshot.detector_exercise_id}`);
    await expect(page.getByText('Offline model label', {exact: true})).toHaveCount(6);
    expect((await read(page, `/learning/sessions/${snapshot.detector_exercise_id}/detector`)).data.predictions).toEqual(snapshot.detector_predictions);
    await page.screenshot({path: 'test-results/detector-after-restart.png', fullPage: true});
    const assignments = (await read(page, '/learning/assignments')).data;
    const assignment = assignments.find((a: {exercises: {id: string}[]}) => a.exercises.some(e => e.id === snapshot.detector_exercise_id));
    expect((await mutate(page, `/learning/assignments/${assignment.id}/consent`, 'POST', {decision: 'withdrawn'})).status).toBe(200);
    await page.reload();
    await expect(page.getByRole('alert')).toContainText('consent');
    await expect(page.getByText('100%', {exact: true})).toBeVisible();
    expect((await read(page, `/learning/sessions/${snapshot.detector_exercise_id}/detector`)).status).toBe(409);
    await page.screenshot({path: 'test-results/detector-withdrawn-consent.png', fullPage: true});
    await page.goto(`/learn/sessions/${snapshot.id}`);
    await page.screenshot({
      path: "test-results/restarted-exercise.png",
      fullPage: true,
    });
  } finally {
    await context.close();
  }
});
