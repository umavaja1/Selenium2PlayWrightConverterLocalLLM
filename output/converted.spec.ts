import { test, expect } from '@playwright/test';

const URL = 'https://www.google.com';

test('Google Search Test', async ({ page }) => {
  // Open Google
  await page.goto(URL);

  // Find search box and type
  const searchBox = await page.locator('#tsf').waitFor();
  await searchBox.fill('Selenium WebDriver');

  // Submit the search
  await searchBox.press('Enter');

  // Print page title
  console.log(await page.title());

  // Close browser
  await page.close();
});