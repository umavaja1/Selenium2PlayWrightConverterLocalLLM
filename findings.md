# Findings & Research

## Discoveries

### Selenium Java to Playwright TypeScript Mapping

| Category | Selenium Java | Playwright TypeScript | Notes |
| :--- | :--- | :--- | :--- |
| **Setup** | `WebDriver driver = new ChromeDriver();` | `const browser = await chromium.launch();` | Playwright handles browser binaries automatically. |
| **Navigation** | `driver.get("url")` | `await page.goto("url")` | Async/await is critical. |
| **Locators** | `By.cssSelector(".cls")` | `page.locator(".cls")` | |
| **Locators** | `By.xpath("//div")` | `page.locator("xpath=//div")` | |
| **Actions** | `element.click()` | `await locator.click()` | Auto-waits for actionability. |
| **Actions** | `element.sendKeys("txt")` | `await locator.fill("txt")` | `fill` clears input first. |
| **Assertions** | `Assert.assertEquals(a, b)` | `expect(locator).toHaveText(b)` | Use web-first assertions where possible. |
| **TestNG** | `@Test` | `test('name', async ({ page }) => { ... })` | |
| **TestNG** | `@BeforeMethod` | `test.beforeEach(async ({ page }) => { ... })` | |
| **TestNG** | `@AfterClass` | `test.afterAll(async () => { ... })` | |

### Conversion Strategy
- **Regex/String Replacement**: For an MVP, robust regex patterns are likely sufficient for line-by-line conversion of standard Selenium commands.
- **Structure mapping**:
    - Java Class -> `test.describe('ClassName', () => { ... })`
    - Java Method -> `test('MethodName', async ({ page }) => { ... })`

## Constraints
- **Async/Await**: Java is synchronous, Playwright TS is async. We must aggressively append `await` to all Playwright interaction calls.
- **Variable Types**: Java strictly types `WebElement`. TS uses `Locator`. We need to convert `WebElement element = ...` to `const element = ...`.
