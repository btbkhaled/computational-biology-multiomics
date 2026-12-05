/**
 * Capture the multi-omics dashboard for the marketing kit.
 *
 * Usage:
 *   cd dashboard && pnpm build && pnpm start -p 3300
 *   cd marketing && pnpm install
 *   node capture-screenshots.mjs
 */
import { execFileSync } from "node:child_process";
import { mkdirSync } from "node:fs";
import { dirname, resolve } from "node:path";
import { fileURLToPath } from "node:url";

import { chromium } from "playwright-core";

const __dirname = dirname(fileURLToPath(import.meta.url));
const outputDir = resolve(__dirname, "screenshots");
const assetsDir = resolve(__dirname, "assets");
const baseUrl = process.env.APP_URL ?? "http://localhost:3300";
const chromePath =
  process.env.CHROME_PATH ??
  "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome";

mkdirSync(outputDir, { recursive: true });
mkdirSync(assetsDir, { recursive: true });

const browser = await chromium.launch({
  executablePath: chromePath,
  headless: true,
  args: ["--force-color-profile=srgb", "--hide-scrollbars"],
});

const context = await browser.newContext({
  viewport: { width: 1600, height: 1000 },
  deviceScaleFactor: 2,
  colorScheme: "dark",
  locale: "en-US",
});

const page = await context.newPage();
page.on("console", (message) => {
  if (message.type() === "error") console.error(`[browser] ${message.text()}`);
});

await page.addStyleTag({
  content:
    "*{scrollbar-width:none!important}*::-webkit-scrollbar{display:none!important}",
});

async function capture(name, path, { wait, scrollY = 0, delay = 1200 } = {}) {
  console.log(`capturing ${name}`);
  await page.goto(`${baseUrl}${path}`, { waitUntil: "domcontentloaded", timeout: 60_000 });
  await page.evaluate(() =>
    Promise.race([
      document.fonts.ready,
      new Promise((resolve) => setTimeout(resolve, 3000)),
    ]),
  );
  if (wait) {
    await page.getByText(wait, { exact: false }).first().waitFor({
      state: "visible",
      timeout: 30_000,
    });
  }
  await page.waitForTimeout(delay);
  if (scrollY > 0) {
    await page.evaluate((value) => window.scrollTo(0, value), scrollY);
    await page.waitForTimeout(500);
  }
  const raw = resolve(outputDir, `.raw-${name}.png`);
  const final = resolve(outputDir, `${name}.png`);
  await page.screenshot({ path: raw, animations: "disabled", caret: "hide" });
  execFileSync("sips", ["-Z", "2400", raw, "--out", final], { stdio: "ignore" });
  execFileSync("rm", ["-f", raw]);
}

await capture("01-overview", "/", { wait: "From tumours", delay: 1600 });
await capture("02-differential-expression", "/differential-expression", {
  wait: "Differential expression",
  scrollY: 0,
  delay: 1400,
});
await capture("03-enrichment", "/enrichment", {
  wait: "Pathways and programs",
  scrollY: 0,
  delay: 1400,
});
await capture("04-single-cell", "/single-cell", {
  wait: "Cellular localisation",
  scrollY: 0,
  delay: 1800,
});
await capture("05-multi-omics", "/multi-omics", {
  wait: "Multi-omics factors",
  scrollY: 0,
  delay: 1400,
});
await capture("06-depmap", "/depmap", {
  wait: "Dependency translation",
  scrollY: 0,
  delay: 1400,
});
await capture("07-methods", "/methods", {
  wait: "How the evidence is produced",
  delay: 1000,
});

const mobile = await browser.newContext({
  viewport: { width: 393, height: 852 },
  deviceScaleFactor: 3,
  colorScheme: "dark",
  isMobile: true,
  hasTouch: true,
});
const mobilePage = await mobile.newPage();
await mobilePage.goto(`${baseUrl}/`, { waitUntil: "domcontentloaded", timeout: 60_000 });
await mobilePage.evaluate(() => document.fonts.ready);
await mobilePage.getByText("From tumours", { exact: false }).first().waitFor({ timeout: 30_000 });
await mobilePage.waitForTimeout(1500);
await mobilePage.screenshot({
  path: resolve(outputDir, "08-mobile-overview.png"),
  animations: "disabled",
  caret: "hide",
});
await mobile.close();

const social = await browser.newContext({
  viewport: { width: 1200, height: 630 },
  deviceScaleFactor: 2,
  colorScheme: "dark",
});
const socialPage = await social.newPage();
await socialPage.goto(`file://${resolve(__dirname, "social-card.html")}`, {
  waitUntil: "load",
});
await socialPage.evaluate(() => document.fonts.ready);
await socialPage.waitForTimeout(700);
await socialPage.screenshot({
  path: resolve(assetsDir, "social-card.png"),
  animations: "disabled",
});
await social.close();

await browser.close();
console.log("screenshots complete");
