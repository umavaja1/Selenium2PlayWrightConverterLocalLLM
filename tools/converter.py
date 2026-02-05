import re
import os

class SeleniumToPlaywrightConverter:
    def __init__(self, source_code):
        self.source_code = source_code
        self.output_lines = []

    def convert(self):
        lines = self.source_code.split('\n')
        
        # Add basic imports
        self.output_lines.append("import { test, expect } from '@playwright/test';\n")
        
        in_class = False
        
        for line in lines:
            line = line.rstrip()
            stripped = line.strip()
            
            # Skip package and imports
            if stripped.startswith("package ") or stripped.startswith("import "):
                continue
            
            # Class definition
            if "public class" in line:
                match = re.search(r'public class (\w+)', line)
                if match:
                    class_name = match.group(1)
                    self.output_lines.append(f"test.describe('{class_name}', () => {{")
                    in_class = True
                continue
                
            # Test Method
            if "@Test" in stripped:
                continue # Skip annotation line, handle method signature next
            
            # Method Signature (Assumption: public void method())
            if "public void" in line and "()" in line:
                match = re.search(r'public void (\w+)', line)
                if match:
                    method_name = match.group(1)
                    self.output_lines.append(f"  test('{method_name}', async ({{ page }}) => {{")
                continue
            
            # Closing braces
            if stripped == "}":
                self.output_lines.append("  });") # method close or class close
                continue
                
            # Body Conversions
            converted_line = self._convert_line_content(line)
            if converted_line:
                self.output_lines.append(converted_line)
        
        # Initial brace fix
        # The simplistic logic adds `});` to `}`, which serves methods. 
        # The class needs one final closure.
        if in_class:
            self.output_lines.append("});")
            
        return "\n".join(self.output_lines)

    def _convert_line_content(self, line):
        if not line.strip():
            return line
            
        # 1. Variables
        line = re.sub(r'WebElement (\w+)', r'const \1', line)
        line = re.sub(r'String (\w+)', r'const \1', line)
        line = re.sub(r'int (\w+)', r'let \1', line)
        
        # 2. Driver/Page Actions
        line = line.replace("driver.get(", "await page.goto(")
        line = line.replace("driver.navigate().to(", "await page.goto(")
        
        # 3. Locators
        # By.id("val") -> page.locator("#val") - Complex because of context
        # Driver.findElement(By.id("x")) -> page.locator("#x")
        
        # Regex for driver.findElement(By.id("..."))
        line = re.sub(r'driver\.findElement\(By\.id\("([^"]+)"\)\)', r'page.locator("#\1")', line)
        line = re.sub(r'driver\.findElement\(By\.cssSelector\("([^"]+)"\)\)', r'page.locator("\1")', line)
        line = re.sub(r'driver\.findElement\(By\.xpath\("([^"]+)"\)\)', r'page.locator("xpath=\1")', line)
        
            # 4. Actions
        # element.click() -> await element.click()
        # element.sendKeys("text") -> await element.fill("text")
        # element.getText() -> await element.innerText()
        
        # We use regex to find the variable action and prepend await ONLY to that part
        
        # Handle sendKeys -> fill replacement first
        line = line.replace(".sendKeys(", ".fill(")
        line = line.replace(".getText()", ".innerText()")
        
        # Regex to inject await before the variable calling the method
        # Pattern: look for [indent constraint] variable.action()
        # Simplified: if matches valid action, prepend await to the object reference if not already there.
        # However, simple replace is safer for MVP: 
        # "user.fill(" -> "await user.fill("
        # "btn.click(" -> "await btn.click("
        
        # Identify lines purely performing an action (no assignment)
        if any(act in line for act in [".click(", ".fill(", ".innerText(", ".goto("]):
            if "await" not in line:
                # Find the start of the code (ignoring whitespace)
                leading_spaces = len(line) - len(line.lstrip())
                indent = line[:leading_spaces]
                content = line.lstrip()
                
                # If it's an assignment: const x = driver.findElement... -> No await needed for locator usually, unless strict mode.
                # Playwright locators are lazy. 
                # But actions: `user.fill(...)` -> `await user.fill(...)`
                if not content.startswith("const ") and not content.startswith("let "):
                    line = indent + "await " + content

        # 5. Assertions

        # Assert.assertEquals(actual, expected)
        if "Assert.assertEquals" in line:
            # Try to extract args. This is hard with regex if args have commas.
            # Simple assumption: tokens separated by comma
            match = re.search(r'Assert\.assertEquals\((.+),\s*(.+)\);', line)
            if match:
                actual, expected = match.groups()
                # Check if actual is an element text
                line = f"    await expect({actual.replace('.innerText()', '')}).toHaveText({expected});"
                # If actual is just a value
                if "await" in actual:
                     line = f"    expect({actual}).toBe({expected});"

        # Comments
        if "//" in line:
            pass # Keep comments
            
        return line

def process_conversion(source_code, output_dir, filename):
    converter = SeleniumToPlaywrightConverter(source_code)
    result_code = converter.convert()
    
    # Save to file
    if not os.path.exists(output_dir):
        os.makedirs(output_dir)
        
    full_path = os.path.join(output_dir, filename)
    with open(full_path, 'w') as f:
        f.write(result_code)
        
    return result_code, full_path

if __name__ == "__main__":
    # Test stub
    sample_java = """
    package com.example;
    import org.openqa.selenium.*;
    import org.testng.Assert;
    import org.testng.annotations.Test;
    
    public class LoginTest {
        @Test
        public void testLogin() {
            driver.get("https://example.com");
            WebElement user = driver.findElement(By.id("user"));
            user.sendKeys("admin");
            WebElement btn = driver.findElement(By.cssSelector(".submit-btn"));
            btn.click();
            WebElement header = driver.findElement(By.xpath("//h1"));
            Assert.assertEquals(header.getText(), "Welcome");
        }
    }
    """
    print(SeleniumToPlaywrightConverter(sample_java).convert())
