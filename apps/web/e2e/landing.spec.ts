import { test, expect } from '@playwright/test'

test('landing page shows the hero and primary CTAs', async ({ page }) => {
  await page.goto('/')

  await expect(page.getByRole('heading', { name: /AI Customer Support/i })).toBeVisible()
  await expect(page.getByRole('link', { name: 'Login' })).toBeVisible()
  await expect(page.getByRole('link', { name: /Start Free Trial/i }).first()).toBeVisible()
})

test('Get Started navigates to the register page', async ({ page }) => {
  await page.goto('/')
  await page.getByRole('link', { name: 'Get Started' }).click()
  await expect(page).toHaveURL(/\/register/)
  await expect(page.getByRole('heading', { name: 'Create Account' })).toBeVisible()
})

test('Login link navigates to the login page', async ({ page }) => {
  await page.goto('/')
  await page.getByRole('link', { name: 'Login' }).click()
  await expect(page).toHaveURL(/\/login/)
  await expect(page.getByRole('heading', { name: 'Sign In' })).toBeVisible()
})
