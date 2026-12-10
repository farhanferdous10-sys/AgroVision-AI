import { chromium } from "@playwright/test";
import fs from "node:fs";
import path from "node:path";

const root = path.resolve("..");
const base = process.env.APP_URL || "http://127.0.0.1:5173";
const browser = await chromium.launch({
  channel: process.env.BROWSER_CHANNEL || "chrome",
  headless: true,
});
const page = await browser.newPage({ viewport: { width: 1440, height: 1100 } });
const errors = [];
const checks = [];
page.on("pageerror", (e) => errors.push(e.message));
const check = (name, condition) => {
  if (!condition) throw new Error(name);
  checks.push({ name, passed: true });
};
try {
  await page.goto(base);
  await page.getByText("99.1%", { exact: true }).waitFor();
  await page.screenshot({
    path: path.join(root, "screenshots/01-home-desktop.png"),
    fullPage: true,
  });
  await page.getByRole("button", { name: "Analyze a lychee leaf" }).click();
  await page
    .locator("input[type=file]")
    .first()
    .setInputFiles(path.join(root, "evaluation/smoke_test_tile.jpg"));
  await page.getByRole("button", { name: "Analyze leaf", exact: true }).click();
  await page
    .getByRole("button", { name: "Ask the advisor" })
    .waitFor({ timeout: 60000 });
  check(
    "Real upload produced bounding boxes",
    (await page.locator(".result-image svg rect").count()) > 0,
  );
  await page.screenshot({
    path: path.join(root, "screenshots/02-detection-desktop.png"),
    fullPage: true,
  });
  await page.getByRole("button", { name: "Ask the advisor" }).click();
  await page.getByRole("button", { name: "Get guidance" }).click();
  await page
    .getByRole("alert")
    .filter({ hasText: "Gemini is not configured" })
    .waitFor();
  check("Missing Gemini configuration is shown honestly", true);
  await page.screenshot({
    path: path.join(root, "screenshots/03-advisor-unconfigured.png"),
    fullPage: true,
  });
  await page.locator("nav").getByRole("link", { name: "My history" }).click();
  await page.getByRole("button", { name: "View report" }).first().waitFor();
  await page.getByRole("button", { name: "View report" }).first().click();
  await page.getByRole("dialog").waitFor();
  check("Saved report reopens", true);
  const download = page.waitForEvent("download");
  await page.getByRole("button", { name: "Download JSON" }).click();
  check(
    "Report download has JSON filename",
    (await download).suggestedFilename().endsWith(".json"),
  );
  await page.getByRole("button", { name: "Close report" }).click();
  await page.screenshot({
    path: path.join(root, "screenshots/04-history-desktop.png"),
    fullPage: true,
  });
  await page
    .getByRole("textbox", { name: "Search detections" })
    .fill("no-such-condition");
  await page.getByRole("heading", { name: "No observations found" }).waitFor();
  check("History search filters stored results", true);
  await page.getByRole("textbox", { name: "Search detections" }).fill("");
  await page
    .locator("nav")
    .getByRole("link", { name: "Analytics", exact: true })
    .click();
  await page.getByRole("heading", { name: "Condition distribution" }).waitFor();
  check(
    "Analytics has actual condition bars",
    (await page.locator(".bar-row").count()) > 0,
  );
  await page.screenshot({
    path: path.join(root, "screenshots/05-analytics-desktop.png"),
    fullPage: true,
  });
  await page
    .locator("nav")
    .getByRole("link", { name: "About the model" })
    .click();
  await page.getByText("Verified class mapping", { exact: true }).waitFor();
  await page.locator(".figure-grid img").evaluateAll(async (imgs) => {
    await Promise.all(imgs.map((im) => im.decode()));
  });
  await page.screenshot({
    path: path.join(root, "screenshots/06-model-desktop.png"),
    fullPage: true,
  });
  const mobile = await browser.newPage({
    viewport: { width: 390, height: 844 },
    isMobile: true,
    hasTouch: true,
  });
  await mobile.goto(base);
  await mobile.getByText("99.1%", { exact: true }).waitFor();
  check(
    "Mobile overview fits viewport",
    await mobile.evaluate(
      () => document.documentElement.scrollWidth <= innerWidth,
    ),
  );
  await mobile.screenshot({
    path: path.join(root, "screenshots/07-home-mobile.png"),
    fullPage: true,
  });
  await mobile.getByRole("button", { name: "Toggle navigation" }).click();
  await mobile
    .locator("nav")
    .getByRole("link", { name: "Leaf detection" })
    .click();
  await mobile
    .getByRole("heading", { name: "Examine a lychee leaf" })
    .waitFor();
  check("Mobile navigation reaches detection", true);
  check(
    "Mobile detection fits viewport",
    await mobile.evaluate(
      () => document.documentElement.scrollWidth <= innerWidth,
    ),
  );
  await mobile.screenshot({
    path: path.join(root, "screenshots/08-detection-mobile.png"),
    fullPage: true,
  });
  await mobile.close();
  await page.goto(base + "/#history");
  await page
    .getByRole("button", { name: "Delete detection" })
    .first()
    .waitFor();
  page.once("dialog", (d) => d.accept());
  await page.getByRole("button", { name: "Delete detection" }).first().click();
  await page.getByRole("heading", { name: "No observations found" }).waitFor();
  check("Delete removes the saved scan", true);
  check("No browser runtime errors", errors.length === 0);
  fs.writeFileSync(
    path.join(root, "evaluation/browser_checks.json"),
    JSON.stringify(
      {
        checks,
        errors,
        notes:
          "Local Chromium, real model inference using supplied annotated validation montage. No live Gemini, hosted DB or physical camera tested.",
      },
      null,
      2,
    ),
  );
  console.log(JSON.stringify({ checks, errors }, null, 2));
} finally {
  await browser.close();
}
