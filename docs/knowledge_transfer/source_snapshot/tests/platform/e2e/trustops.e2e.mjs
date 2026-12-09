import fs from "node:fs";
import path from "node:path";
import assert from "node:assert/strict";
import { createRequire } from "node:module";

const ROOT_DIR = path.resolve(import.meta.dirname, "../../..");
const require = createRequire(import.meta.url);
const { chromium } = require(path.join(ROOT_DIR, "apps/web/node_modules/playwright"));
const WEB_URL = "http://localhost:3000";
const CREDS_FILE = path.join(ROOT_DIR, ".demo_credentials.local.json");
const SAMPLE_IMAGE = path.join(
  ROOT_DIR,
  "data/raw/chest_xray/test/PNEUMONIA/person100_bacteria_482.jpeg",
);

const creds = JSON.parse(fs.readFileSync(CREDS_FILE, "utf-8"));
const byLabel = Object.fromEntries(creds.accounts.map((a) => [a.label, a]));

async function loginThroughBrowser(page, account) {
  await page.goto(`${WEB_URL}/login`, { waitUntil: "networkidle" });
  await page.fill("#phone", account.phone);
  await page.fill("#password", account.password);
  await page.fill("#orgSlug", account.organization_slug);
  await page.click('button[type="submit"]');
  await page.waitForURL((url) => !url.pathname.endsWith("/login"), { timeout: 15000 });
}

function resolveChromiumPath() {
  const cacheDir = path.join(process.env.HOME || "", "Library/Caches/ms-playwright");
  if (fs.existsSync(cacheDir)) {
    const dirs = fs.readdirSync(cacheDir).filter((d) => d.startsWith("chromium_headless_shell-")).sort().reverse();
    for (const d of dirs) {
      const candidate = path.join(cacheDir, d, "chrome-headless-shell-mac-arm64/chrome-headless-shell");
      if (fs.existsSync(candidate)) return candidate;
    }
  }
  return undefined;
}

async function main() {
  const executablePath = resolveChromiumPath();
  const browser = await chromium.launch({ headless: true, executablePath });
  const context = await browser.newContext();
  const page = await context.newPage();

  try {
    // 1. Verify invalid login displays error cleanly
    await page.goto(`${WEB_URL}/login`, { waitUntil: "networkidle" });
    await page.fill("#phone", byLabel.alpha_operator.phone);
    await page.fill("#password", "WrongPassword123!");
    await page.click('button[type="submit"]');
    await page.waitForSelector('[role="alert"]', { timeout: 10000 });

    // 2. Log in as Operator -> Upload actual public radiograph -> Observe live SSE -> Inspect Analysis
    await loginThroughBrowser(page, byLabel.alpha_operator);
    await page.goto(`${WEB_URL}/scans/new`, { waitUntil: "networkidle" });
    await page.setInputFiles("#scan-file", SAMPLE_IMAGE);
    await page.click('button[type="submit"]');

    await page.waitForSelector('a:has-text("Open Complete XAI & ECI Analysis Workspace")', {
      timeout: 90000,
    });
    const analysisHref = await page.getAttribute(
      'a:has-text("Open Complete XAI & ECI Analysis Workspace")',
      "href",
    );
    assert(analysisHref && analysisHref.startsWith("/scans/"), "Missing analysis workspace link");
    const scanId = analysisHref.split("/").pop();

    await page.click('a:has-text("Open Complete XAI & ECI Analysis Workspace")');
    await page.waitForSelector("text=Visual Attribution & Lung Mask Comparison", { timeout: 15000 });
    await page.waitForSelector("text=Deterministic Policy Evaluation", { timeout: 15000 });

    // Sign out operator
    await page.click('button:has-text("Sign out")');
    await page.waitForURL("**/login", { timeout: 10000 });

    // 3. Log in as Reviewer -> Open review queue -> Submit review -> Verify persisted history
    await loginThroughBrowser(page, byLabel.alpha_reviewer);
    await page.goto(`${WEB_URL}/reviews/${scanId}`, { waitUntil: "networkidle" });
    await page.waitForSelector("text=Submit Research Review", { timeout: 15000 });
    await page.fill("#review-notes", "E2E Playwright verification: corner focus checked.");
    await page.click('button:has-text("Record Audited Review")');
    await page.waitForSelector("text=Research review record persisted and audited.", {
      timeout: 15000,
    });
    await page.waitForSelector("text=E2E Playwright verification: corner focus checked.", {
      timeout: 10000,
    });

    await page.click('button:has-text("Sign out")');
    await page.waitForURL("**/login", { timeout: 10000 });

    // 4. Log in as Admin -> Verify System Observability & Audit Trail
    await loginThroughBrowser(page, byLabel.alpha_admin);
    await page.goto(`${WEB_URL}/admin/system`, { waitUntil: "networkidle" });
    await page.waitForSelector("text=AI Worker Status", { timeout: 15000 });
    await page.goto(`${WEB_URL}/admin/audit`, { waitUntil: "networkidle" });
    await page.waitForSelector("text=REVIEW_SUBMITTED", { timeout: 15000 });

    console.log("PLAYWRIGHT E2E FULL WORKFLOW PASSED: scanId=" + scanId);
  } finally {
    await browser.close();
  }
}

main().catch((err) => {
  console.error("E2E FAILED:", err);
  process.exit(1);
});
