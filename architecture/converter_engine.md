# Architecture: Converter Engine

## 1. Goal
To determinstically convert a string of Selenium Java code into a string of Playwright TypeScript code, preserving logic while adapting to Playwright's async paradigms.

## 2. Process Flow (SOP)

The conversion process is a pipeline:

**Input:** Raw Java String
**Output:** Formatted TypeScript String

### Step 1: Sanitation
- Remove Java imports (`package x`, `import org.openqa...`).
- Identify the class name to use as the top-level `test.describe`.

### Step 2: Block Extraction
- Split code into "chunks" based on methods.
- Identify `@Test`, `@BeforeClass`, etc.

### Step 3: Syntax Translation (The "Dictionary")
Iterate through lines and apply regex replacements:

1.  **Variable Declaration**:
    - `WebElement x = ...` -> `const x = ...`
    - `String s = ...` -> `const s = ...` (or `let`)
2.  **Driver Actions**:
    - `driver.get(x)` -> `await page.goto(x)`
    - `driver.findElement(By.id(x))` -> `page.locator('#' + x)`
    - `driver.findElement(By.xpath(x))` -> `page.locator('xpath=' + x)`
3.  **Element Interactions**:
    - `.click()` -> `.click()` (add `await` prefix)
    - `.sendKeys(x)` -> `.fill(x)` (add `await` prefix)
    - `.getText()` -> `.innerText()` (add `await` prefix)
4.  **Assertions**:
    - `Assert.assertEquals(x.getText(), y)` -> `await expect(x).toHaveText(y)`

### Step 4: Wrapper Construction
- Wrap the converted lines in the standard Playwright boilerplate:
  ```typescript
  import { test, expect } from '@playwright/test';

  test.describe('ConvertedClass', () => {
      // Converted methods go here
  });
  ```

## 3. Edge Cases
- **Implicit Waits**: `driver.manage().timeouts()...` should be removed or converted to explicit `await page.waitForTimeout()` (discouraged) or rely on auto-waiting.
- **Complex Logic**: Loops and conditionals in Java (`if`, `for`) translate fairly well to TS, but type declarations inside them (`int i`) need to become `let i`.

## 4. Tools Required
- `tools/converter.py` (The main engine)
