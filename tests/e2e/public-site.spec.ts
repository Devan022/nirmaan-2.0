import { expect, test } from '@playwright/test';

const publicRoutes = [
  '/',
  '/about',
  '/features',
  '/solutions',
  '/how-it-works',
  '/contact',
  '/login',
  '/register',
];

for (const route of publicRoutes) {
  test(`renders ${route}`, async ({ page }) => {
    await page.goto(route);
    await expect(page.getByRole('main').last()).toBeVisible();
    await expect(page).toHaveTitle(/NIRMAAN/);
  });
}

test('primary navigation reaches the feature page', async ({ page }) => {
  await page.goto('/');
  await page
    .getByRole('navigation', { name: 'Primary navigation' })
    .getByRole('link', { name: 'Features', exact: true })
    .click();
  await expect(page).toHaveURL(/\/features$/);
  await expect(page.getByRole('heading', { name: /everything in its place/i })).toBeVisible();
});

test('mobile navigation is operable and forms provide validation feedback', async ({ page }) => {
  await page.setViewportSize({ width: 390, height: 844 });
  await page.goto('/');
  await page.getByRole('button', { name: 'Open navigation' }).click();
  await expect(page.getByRole('navigation', { name: 'Mobile primary navigation' })).toBeVisible();
  await page.getByRole('link', { name: 'Contact', exact: true }).last().click();
  await page.getByRole('button', { name: 'Validate enquiry' }).click();
  await expect(page.getByText('Review the highlighted fields before submitting.')).toBeVisible();
  await expect(page.getByLabel('Work email')).toHaveAttribute('aria-invalid', 'true');
});

test('authentication pages direct users to the API-owned OIDC flow', async ({ page }) => {
  await page.goto('/login');
  await expect(page.getByRole('link', { name: 'Continue securely' })).toHaveAttribute(
    'href',
    /\/api\/v1\/auth\/login/,
  );
  await page.goto('/register');
  await expect(page.getByRole('link', { name: 'Create account securely' })).toHaveAttribute(
    'href',
    /signup=true/,
  );
});
