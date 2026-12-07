import { defineConfig } from "@playwright/test";
export default defineConfig({
  testDir: "./e2e",
  // Runner cleanup must not erase evidence used across the explicit app restart.
  outputDir: "./test-results/runner",
  workers: 1,
  timeout: 180000,
  expect: { timeout: 15000 },
  reporter: [["list"], ["html", { open: "never" }]],
  use: {
    actionTimeout: 15000,
    navigationTimeout: 30000,
    baseURL: process.env.E2E_BASE_URL || "http://localhost:18000",
    launchOptions: {
      executablePath: process.env.PLAYWRIGHT_CHROMIUM_EXECUTABLE_PATH,
    },
    trace: "retain-on-failure",
    screenshot: "only-on-failure",
  },
});
