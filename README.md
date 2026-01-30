# Google Docs Template Worker with Groq AI

A powerful system that reads templates from Google Docs, generates content using Groq's 120B AI model, and creates filled documents while preserving all formatting.

## 🎯 What It Does

1. **Reads templates from Google Docs** - Pull templates dynamically from the cloud
2. **Parses `{{variable: description}}` syntax** - Automatically extracts variables
3. **Generates content with AI** - Uses Groq's 120B model for realistic content
4. **Creates filled Google Doc** - Clones your template and fills it with AI content
5. **Preserves formatting** - All bold, fonts, colors, and styles are maintained

## 📁 Project Structure

### Core Scripts

- **`google_docs_template_processor.py`** - Main script (Google Docs → AI → Filled Doc)
- **`google_docs_reader.py`** - Reads content from Google Docs
- **`google_docs_writer.py`** - Clones and fills Google Docs
- **`template_generator.py`** - Local template processing (optional)

### Documentation

- **`GOOGLE_DOCS_SETUP.md`** - Detailed Google API setup guide
- **`README.md`** - This file

### Configuration

- **`requirements.txt`** - Python dependencies
- **`credentials.json`** - OAuth credentials (keep secret!)
- **`token.json`** - Access token (auto-generated)
- **`.gitignore`** - Protects sensitive files

## 🚀 Quick Start

### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

### 2. Set Up Google API Access

Follow the detailed guide in `GOOGLE_DOCS_SETUP.md` to:

- Create a Google Cloud Project
- Enable Google Docs and Drive APIs
- Create OAuth credentials
- Download `credentials.json`

### 3. Set Environment Variable

Set your Groq API key as an environment variable:

**Windows (PowerShell):**

```powershell
$env:GROQ_API_KEY="your_groq_api_key_here"
```

**Windows (CMD):**

```cmd
set GROQ_API_KEY=your_groq_api_key_here
```

**Mac/Linux:**

```bash
export GROQ_API_KEY="your_groq_api_key_here"
```

### 4. Run the Processor

```bash
python google_docs_template_processor.py
```

You'll be prompted to:

1. Authenticate with Google (first time only)
2. Enter your Google Doc URL
3. Provide context for content generation

The system will create a new filled Google Doc and print the URL!

## 📝 Template Syntax

Create templates in Google Docs using this simple syntax:

```
{{variable_name: description of what this variable should contain}}
```

### Example Template

```
{{project_name: the name of the project}}
Statement of Work
By Promevo
Written for {{client_name: the name of the client}}

The client needs:
{{connectors: a list of the connectors the client needs}}

Timeline: {{timeline: project duration in weeks}}
```

### Syntax Rules

- **Variable names** come before the colon
- **Descriptions** come after the colon (provides context for AI)
- Use double curly braces: `{{...}}`
- Type inference from keywords:
  - "list", "array" → generates array
  - "number", "amount", "rate" → generates number
  - Otherwise → generates string

## 🎨 Key Features

✅ **Google Docs Integration** - Read and write directly from/to Google Docs  
✅ **Format Preservation** - Bold, italics, fonts, colors all maintained  
✅ **Dynamic Schema** - Automatically generates schema from template  
✅ **AI-Powered** - Uses Groq's powerful 120B model  
✅ **Pydantic Validation** - Type-safe data generation  
✅ **Multiple Outputs** - Creates Google Doc + local files  
✅ **Context-Aware** - Guide AI with specific requirements

## 📋 Complete Workflow

```
┌─────────────────────┐
│  Google Docs        │
│  Template           │
│  {{variables}}      │
└──────┬──────────────┘
       │
       ↓ (Read)
┌──────────────────────┐
│  Parse Variables     │
│  {{var: description}}│
└──────┬───────────────┘
       │
       ↓ (Generate)
┌──────────────────────┐
│  Groq AI 120B        │
│  Content Generation  │
└──────┬───────────────┘
       │
       ↓ (Clone + Replace)
┌──────────────────────┐
│  New Google Doc      │
│  ✓ Filled Content    │
│  ✓ Preserved Format  │
└──────────────────────┘
```

## 💻 Usage Examples

### Interactive Mode (Recommended)

```bash
python google_docs_template_processor.py
```

Follow the prompts to:

1. Enter Google Doc URL
2. Provide generation context
3. Get a link to your filled document!

### Programmatic Usage

```python
from google_docs_template_processor import process_google_doc_template

# Process a template
title, content, data = process_google_doc_template(
    doc_url_or_id="YOUR_DOC_URL",
    api_key="YOUR_GROQ_API_KEY",
    user_context="Generate an SOW for cloud migration",
    save_filled_locally=True
)

print(f"New document created: {title}")
```

### Local Template Processing (Without Google Docs)

```python
from template_generator import generate_from_template, fill_template

# For local .txt files
data, schema = generate_from_template(
    template_path="my_template.txt",
    api_key="YOUR_GROQ_API_KEY",
    user_context="Generate professional content"
)

filled = fill_template("my_template.txt", data)
```

## 📤 Output Files

### Google Docs Output

- **New Google Doc** - Clone of template with filled content
- **Clickable URL** - Direct link to open the document

### Local Files (in `outputs/` directory)

- `{template}_schema.json` - Generated JSON schema
- `{template}_output.json` - AI-generated data
- `{template}_output.txt` - Data in text format
- `{template}_filled.txt` - Filled template (local copy)

## ⚙️ Configuration

### Groq API Settings

The system uses these default parameters:

- **Model**: `openai/gpt-oss-120b`
- **Temperature**: 1 (creative)
- **Max Tokens**: 8192
- **Response Format**: JSON object

### Google API Permissions

Required OAuth scopes:

- `https://www.googleapis.com/auth/documents` - Read/write Google Docs
- `https://www.googleapis.com/auth/drive` - Clone files in Drive

## 🛡️ Security Best Practices

⚠️ **Never commit these files to version control:**

- `credentials.json` - Your OAuth client secrets
- `token.json` - Your access tokens
- Any files with API keys

✅ **Use environment variables for API keys:**

```python
import os
API_KEY = os.getenv("GROQ_API_KEY")
```

✅ **Check your `.gitignore`:**
The project includes a `.gitignore` that protects:

- `credentials.json`
- `token.json`
- `outputs/`
- `google_docs_output/`

## 🔧 Troubleshooting

### "credentials.json not found"

- Follow `GOOGLE_DOCS_SETUP.md` to create and download credentials
- Place file in project root directory

### "403 Access Denied"

- Make sure you have access to the Google Doc
- Check that you're using the correct Google account

### "404 File not found"

- Verify the document ID/URL is correct
- Ensure document hasn't been deleted

### Variables not replaced

- Check that variables use exact syntax: `{{name: description}}`
- Verify no typos in variable names

### Need to re-authenticate

- Delete `token.json`
- Run script again to go through OAuth flow

## 📚 Additional Resources

- [Google Docs API Documentation](https://developers.google.com/docs/api)
- [Groq API Documentation](https://console.groq.com/docs)
- [Pydantic Documentation](https://docs.pydantic.dev/)

## 🎯 Use Cases

Perfect for generating:

- 📄 Statements of Work (SOW)
- 📝 Project Proposals
- 🧾 Invoices and Quotes
- 📧 Professional Emails
- 📋 Meeting Notes
- 📊 Status Reports
- 📑 Contracts and Agreements
- 🎯 Any templated business document

## 🤝 Contributing

This project is designed to be extensible:

- Add new template parsing patterns
- Integrate additional AI models
- Extend formatting preservation
- Add support for other document types

## 📄 License

This project is open source and available for educational and commercial use.

---

**Getting Started:** Run `python google_docs_template_processor.py` and follow the prompts!

**Need Help?** Check `GOOGLE_DOCS_SETUP.md` for detailed setup instructions.
