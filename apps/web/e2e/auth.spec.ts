import { test, expect } from '@playwright/test'

/**
 * These exercise the real registration flow against a running backend
 * (`docker compose up`, or `npm run dev:api` with Postgres/Redis up).
 * They're skipped automatically if the API isn't reachable so the rest
 * of the suite still runs with just the web app up.
 */
test.describe('registration flow', () => {
  test.beforeEach(async ({ request }) => {
    const apiUrl = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000'
    const reachable = await request.get(`${apiUrl}/health`).then((r) => r.ok()).catch(() => false)
    test.skip(!reachable, 'API is not running — start it with `docker compose up` to run this test')
  })

  test('a new user can register and land on the dashboard', async ({ page }) => {
    const uniqueEmail = `e2e-${Date.now()}@example.com`

    await page.goto('/register')
    await page.getByLabel('Full Name').fill('E2E Test User')
    await page.getByLabel('Email').fill(uniqueEmail)
    await page.getByLabel('Password').fill('supersecret123')
    await page.getByLabel('Organization Name').fill('E2E Test Org')
    await page.getByRole('button', { name: /Create Account/i }).click()

    await expect(page).toHaveURL(/\/dashboard/, { timeout: 15_000 })
    await expect(page.getByRole('heading', { name: 'Dashboard' })).toBeVisible()
  })

  test('shows an error for invalid login credentials', async ({ page }) => {
    await page.goto('/login')
    await page.getByLabel('Email').fill('nobody@example.com')
    await page.getByLabel('Password').fill('wrong-password')
    await page.getByRole('button', { name: /Sign In/i }).click()

    await expect(page.getByText(/incorrect|invalid/i)).toBeVisible({ timeout: 10_000 })
  })
})
