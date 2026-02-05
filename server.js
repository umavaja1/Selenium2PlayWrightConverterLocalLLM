const express = require('express');
const bodyParser = require('body-parser');
const axios = require('axios');
const fs = require('fs');
const path = require('path');
const cors = require('cors');

const app = express();
const PORT = 8000;

app.use(cors());
app.use(bodyParser.json());

// Serve static files from tools/ui
app.use(express.static(path.join(__dirname, 'tools/ui')));

app.get('/', (req, res) => {
    res.sendFile(path.join(__dirname, 'tools/ui/index.html'));
});

app.post('/api/convert', async (req, res) => {
    const { sourceCode, outputDirectory, outputFilename } = req.body;

    console.log("Received conversion request...");

    const prompt = `
You are an expert SDET and Code Converter. 
Goal: Convert the following Selenium Java code (TestNG) into strict Playwright TypeScript.

Rules:
1. Use 'test.describe' for classes and 'test' for methods.
2. Use 'await page.locator(...)' and 'await expect(...)' patterns.
3. PREFER 'getByRole', 'getByText', or 'locator' over XPath unless necessary.
4. return ONLY the code. Do not include markdown formatting (like \`\`\`typescript). Do not include explanations.
5. If imports are needed, include: import { test, expect } from '@playwright/test';

Input Java Code:
${sourceCode}

Output TypeScript Code:
    `;

    try {
        const ollamaResponse = await axios.post('http://localhost:11434/api/generate', {
            model: "codellama",
            prompt: prompt,
            stream: false
        });

        let convertedCode = ollamaResponse.data.response;

        // Clean up markdown code blocks if the model ignores the instruction
        convertedCode = convertedCode.replace(/```typescript/g, '').replace(/```/g, '').trim();

        // Ensure output directory exists
        const dirPath = outputDirectory || './output';
        if (!fs.existsSync(dirPath)){
            fs.mkdirSync(dirPath, { recursive: true });
        }

        const filePath = path.join(dirPath, outputFilename || 'converted.spec.ts');
        fs.writeFileSync(filePath, convertedCode);

        console.log(`Saved to ${filePath}`);

        res.json({
            status: 'success',
            convertedCode: convertedCode,
            filePath: path.resolve(filePath),
            message: 'Conversion successful using CodeLlama'
        });

    } catch (error) {
        console.error("Error calling Ollama:", error.message);
        res.json({
            status: 'error',
            message: 'Failed to generate code via Ollama. Is it running?',
            convertedCode: ''
        });
    }
});

app.listen(PORT, () => {
    console.log(`🚀 Node.js Converter Server running at http://localhost:${PORT}`);
    console.log(`🧠 Connected to AI Engine: Ollama (codellama)`);
});
