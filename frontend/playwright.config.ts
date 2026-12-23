import { defineConfig } from "@playwright/test";

export default defineConfig({
  testDir: "./tests",
  use: { baseURL: process.env.TEST_URL ?? "http://127.0.0.1:5173" },
  webServer: process.env.TEST_URL
    ? undefined
    : {
        command: "npm run dev -- --host 127.0.0.1 --strictPort",
        url: "http://127.0.0.1:5173",
      },
});
