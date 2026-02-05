# Architecture: LLM Converter Engine (Node.js)

## 1. Goal
To intelligently convert Selenium Java code to Playwright TypeScript using a local LLM (Ollama/CodeLlama) for superior semantic understanding compared to regex.

## 2. Infrastructure
- **Runtime**: Node.js
- **Framework**: Express.js
- **AI Engine**: Ollama (Local) running `codellama` model.

## 3. Data Flow
1. **Client (UI)** sends JSON: `{ "sourceCode": "...", ... }` to Node Server.
2. **Node Server** constructs a prompt:
   > "You are an expert SDET. Convert the following Selenium Java code to strict Playwright TypeScript. Prefer `await expect()` assertions. Return ONLY the code."
3. **Node Server** calls Ollama API (`POST http://localhost:11434/api/generate`).
4. **Ollama** streams/returns the response.
5. **Node Server** cleans the output (removes markdown code fences) and saves the file.
6. **Node Server** responds to Client.

## 4. Prompt Strategy
- **Role**: Expert Automation Engineer.
- **Constraint**: Output ONLY the code. No explanation.
- **Constraint**: Use `test.describe` for classes and `test` for methods.
