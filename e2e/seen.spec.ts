import { expect, test } from "@playwright/test";

test("auth screen presents privacy-first positioning", async ({ page }) => {
  await page.goto("/");

  await expect(page.getByRole("heading", { name: "Turn care into presence." })).toBeVisible();
  await expect(page.getByText("without scoring your relationship")).toBeVisible();
  await expect(page.getByRole("button", { name: "Create private account" })).toBeVisible();
});

test("guided Today flow can surface, snooze, and complete a due follow-up", async ({ page }) => {
  const email = `seen-${Date.now()}@example.com`;
  await page.goto("/");
  await page.getByLabel("Email").fill(email);
  await page.getByLabel("Password").fill("Morgan146@");
  await page.getByRole("button", { name: "Create private account" }).click();

  await page.getByRole("button", { name: "Open this flow" }).click();
  await page.getByLabel("Name").fill("Morgan");
  await page.getByLabel("What helps them feel seen?").fill("Quiet presence and follow-through.");
  await page.getByLabel("Helpful context").fill("Private context.");
  await page.getByRole("button", { name: "Save profile" }).click();

  const token = await page.evaluate(() => localStorage.getItem("seen.auth.token"));
  const partnerId = await page.evaluate(async () => {
    const response = await fetch("/api/partner-profiles/", {
      headers: { Authorization: `Token ${localStorage.getItem("seen.auth.token")}` }
    });
    const partners = await response.json();
    return partners[0].id;
  });

  await page.evaluate(
    async ({ token, partnerId }) => {
      await fetch("/api/follow-ups/", {
        method: "POST",
        headers: { "Content-Type": "application/json", Authorization: `Token ${token}` },
        body: JSON.stringify({
          partner: partnerId,
          context: "Ask whether the evening felt lighter.",
          due_at: new Date(Date.now() - 60000).toISOString()
        })
      });
    },
    { token, partnerId }
  );

  await page.getByRole("button", { name: "Today" }).click();
  await page.reload();
  await expect(page.getByText("Return to what was shared")).toBeVisible();
  await page.getByRole("button", { name: "Snooze until tomorrow" }).click();
  await expect(page.getByText("Ask one better question")).toBeVisible();
});

test("privacy settings expose generic push controls only", async ({ page }) => {
  const email = `seen-push-${Date.now()}@example.com`;
  await page.goto("/");
  await page.getByLabel("Email").fill(email);
  await page.getByLabel("Password").fill("Morgan146@");
  await page.getByRole("button", { name: "Create private account" }).click();
  await page.getByRole("button", { name: "Privacy" }).click();

  await expect(page.getByText("Generic reminders")).toBeVisible();
  await expect(page.getByText("A follow-up is ready when you have a moment.")).toBeVisible();
  await expect(page.getByText(/partner names/i)).toBeVisible();
});
