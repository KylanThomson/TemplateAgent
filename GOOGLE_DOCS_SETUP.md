# Google Docs API Setup Guide

This guide will walk you through setting up Google Docs API access for the `google_docs_reader.py` script.

## Overview

The script uses Google's OAuth 2.0 authentication to securely access Google Docs. You'll need to:

1. Create a Google Cloud Project
2. Enable the Google Docs API
3. Create OAuth 2.0 credentials
4. Download the credentials file
5. Install required Python packages
6. Run the script and authorize access

## Prerequisites

- A Google account
- Python 3.7 or higher installed
- Internet connection

## Step-by-Step Setup

### Step 1: Create a Google Cloud Project

1. Go to the [Google Cloud Console](https://console.cloud.google.com/)
2. Click the project dropdown at the top
3. Click **"New Project"**
4. Enter a project name (e.g., "Template Worker Docs Reader")
5. Click **"Create"**
6. Wait for the project to be created (you'll see a notification)

### Step 2: Enable the Google Docs API

1. Make sure your new project is selected in the project dropdown
2. Go to **"APIs & Services"** > **"Library"** (or search for "API Library")
3. Search for **"Google Docs API"**
4. Click on **"Google Docs API"**
5. Click the **"Enable"** button
6. Wait for the API to be enabled

### Step 3: Configure OAuth Consent Screen

Before creating credentials, you need to configure the OAuth consent screen:

1. Go to **"APIs & Services"** > **"OAuth consent screen"**
2. Select **"External"** user type (unless you have a Google Workspace account)
3. Click **"Create"**
4. Fill in the required fields:
   - **App name**: "Template Worker Docs Reader" (or any name you prefer)
   - **User support email**: Your email address
   - **Developer contact information**: Your email address
5. Click **"Save and Continue"**
6. On the "Scopes" page, click **"Save and Continue"** (we don't need to add scopes manually)
7. On the "Test users" page:
   - Click **"Add Users"**
   - Enter your Google account email address
   - Click **"Add"**
   - Click **"Save and Continue"**
8. Review the summary and click **"Back to Dashboard"**

### Step 4: Create OAuth 2.0 Credentials

1. Go to **"APIs & Services"** > **"Credentials"**
2. Click **"+ Create Credentials"** at the top
3. Select **"OAuth client ID"**
4. If prompted to configure the consent screen, follow the steps in Step 3
5. For **"Application type"**, select **"Desktop app"**
6. Enter a name (e.g., "Template Worker Desktop Client")
7. Click **"Create"**
8. A dialog will appear with your client ID and secret - click **"OK"**

### Step 5: Download the Credentials File

1. In the Credentials page, you'll see your newly created OAuth 2.0 Client ID
2. Click the **download icon** (⬇️) on the right side of the credential
3. This will download a JSON file with a name like `client_secret_XXXXX.json`
4. **IMPORTANT**: Rename this file to **`credentials.json`**
5. Move `credentials.json` to your project directory:
   ```
   c:\Users\thomsonkr\Desktop\Coding\template_worker\credentials.json
   ```

### Step 6: Install Required Python Packages

Open a terminal in your project directory and run:

```bash
pip install --upgrade google-api-python-client google-auth-httplib2 google-auth-oauthlib
```

Or update your `requirements.txt` and run `pip install -r requirements.txt`.

### Step 7: Run the Script for the First Time

1. Run the script:

   ```bash
   python google_docs_reader.py
   ```

2. A browser window will open automatically
3. You may see a warning: **"Google hasn't verified this app"**
   - Click **"Advanced"**
   - Click **"Go to [Your App Name] (unsafe)"**
   - This is safe because it's your own application
4. Sign in with your Google account (must be the test user you added)
5. Review the permissions and click **"Allow"**
6. You should see "The authentication flow has completed" in your browser
7. The browser will close and the script will save a `token.json` file

### Step 8: Use the Script

Once authenticated, the script will:

1. Prompt you for a Google Doc URL or ID
2. Fetch the document content
3. Print it to the terminal
4. Optionally save it to a file

**Example usage:**

```
Enter the Google Doc URL or Document ID:
> https://docs.google.com/document/d/1ABC123xyz/edit
```

Or just the document ID:

```
> 1ABC123xyz
```

## File Structure

After setup, your directory should contain:

```
template_worker/
├── google_docs_reader.py       # The main script
├── credentials.json             # OAuth credentials (KEEP SECRET!)
├── token.json                   # Access token (auto-generated)
├── GOOGLE_DOCS_SETUP.md        # This file
└── requirements.txt             # Python dependencies
```

## Important Security Notes

### ⚠️ **Never commit credentials.json or token.json to version control!**

Add these to your `.gitignore`:

```gitignore
# Google API credentials
credentials.json
token.json
```

### Credentials Files Explained

- **`credentials.json`**: Contains your OAuth client ID and secret. This identifies your application to Google.
- **`token.json`**: Contains your access and refresh tokens. This is created after you authorize the app and allows the script to access your Google Docs without repeatedly asking for permission.

## Troubleshooting

### Error: "credentials.json file not found"

- Make sure you've downloaded the credentials file from Google Cloud Console
- Rename it to exactly `credentials.json`
- Place it in the same directory as `google_docs_reader.py`

### Error: "Access denied" or 403 error

- Make sure you have access to the Google Doc you're trying to read
- The document must be either:
  - Owned by you, or
  - Shared with you (at least view access), or
  - Publicly accessible

### Error: "Document not found" or 404 error

- Double-check the document ID or URL
- Make sure the document exists and hasn't been deleted
- Verify you're using the correct Google account

### Browser doesn't open for authentication

- Check if your firewall is blocking the local server (runs on localhost)
- Try running the script with administrator privileges
- Manually visit the URL printed in the terminal

### "Google hasn't verified this app" warning

- This is normal for apps in testing mode
- Click "Advanced" and then "Go to [app name] (unsafe)"
- You're the developer, so it's safe
- To remove this warning, you'd need to submit your app for Google's verification (not necessary for personal use)

### Token expired errors

- Delete the `token.json` file
- Run the script again to re-authenticate

## Programmatic Usage

You can also use the functions in your own code:

```python
from google_docs_reader import authenticate, get_google_doc_text

# Authenticate
creds = authenticate()

# Get document text
title, text = get_google_doc_text('YOUR_DOCUMENT_ID', creds)

print(f"Title: {title}")
print(f"Content: {text}")
```

## API Quotas and Limits

The Google Docs API has the following default quotas:

- **Read requests**: 300 per minute per user
- **Read requests**: 300 per minute per project

For most personal use cases, these limits are more than sufficient. If you need higher limits, you can request a quota increase in the Google Cloud Console.

## Next Steps

Now that you have Google Docs reading capability, you can:

1. **Integrate with template_generator.py**: Read templates from Google Docs instead of local files
2. **Batch process multiple documents**: Loop through multiple document IDs
3. **Auto-update templates**: Pull the latest version of templates from Google Docs
4. **Combine with Groq API**: Use Google Doc content as context for AI generation

## Additional Resources

- [Google Docs API Documentation](https://developers.google.com/docs/api)
- [Google OAuth 2.0 Documentation](https://developers.google.com/identity/protocols/oauth2)
- [Python Quickstart Guide](https://developers.google.com/docs/api/quickstart/python)

## Support

If you encounter issues not covered in this guide:

1. Check the [Google Docs API troubleshooting page](https://developers.google.com/docs/api/troubleshooting)
2. Review the error message carefully
3. Verify all steps were completed correctly
4. Check that all required Python packages are installed

---

**Last Updated**: January 29, 2026
