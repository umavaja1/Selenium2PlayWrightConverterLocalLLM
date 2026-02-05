# Project Constitution (gemini.md)

## Data Schemas

### 1. Conversion Request (Input)
```json
{
  "sourceCode": "string (Raw Selenium Java Code from UI)",
  "outputDirectory": "string (Target directory path)",
  "outputFilename": "string (Desired filename, e.g., 'test.spec.ts')"
}
```

### 2. Conversion Result (Output)
```json
{
  "convertedCode": "string (Playwright TypeScript Code)",
  "status": "string ('success' | 'error')",
  "message": "string (Details)",
  "filePath": "string (Absolute path to the saved file)"
}
```

## Behavioral Rules
- **READABILITY OVER 1:1**: The code must be idiomatic Playwright (await, locators) rather than a line-by-line translation of Java if it compromises readability.
- **Conversion Scope**: Focus on TestNG + Selenium Java -> Playwright TypeScript.
- **Error Handling**: Gracefully handle unrecognized patterns with comments in the output code (e.g., `// TODO: Manual intervention needed`).
- **Input Source**: UI Text Area.
- **Output**: Display in UI AND write to file.

## Architectural Invariants
- 3-Layer Architecture:
    1. Architecture (SOPs)
    2. Navigation (Logic)
    3. Tools (Scripts)
- Data-First Rule: Schema defined before coding.
