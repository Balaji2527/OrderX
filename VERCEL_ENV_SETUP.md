# Vercel Environment Variables Setup Guide

Follow these steps to configure environment variables in your Vercel project:

## 1. Navigate to Vercel Dashboard
- Go to https://vercel.com/dashboard
- Select your project (or create a new one)
- Click on "Settings" tab
- Click on "Environment Variables" in the left sidebar

## 2. Add Required Environment Variables

### Essential Variables

| Variable Name | Value | Description |
|--------------|-------|-------------|
| `SECRET_KEY` | `your-secret-key-here` | Flask session secret (generate a random string) |
| `FLASK_ENV` | `production` | Flask environment mode |

### Firebase Configuration (Frontend)

| Variable Name | Example Value | Where to Find |
|--------------|---------------|---------------|
| `FIREBASE_API_KEY` | `AIzaSyXXXXXXXXXXXXXXXXXXXXXXXXX` | Firebase Console → Project Settings → General |
| `FIREBASE_AUTH_DOMAIN` | `your-project.firebaseapp.com` | Firebase Console → Project Settings → General |
| `FIREBASE_PROJECT_ID` | `your-project-id` | Firebase Console → Project Settings → General |
| `FIREBASE_STORAGE_BUCKET` | `your-project.appspot.com` | Firebase Console → Project Settings → General |
| `FIREBASE_MESSAGING_SENDER_ID` | `123456789012` | Firebase Console → Project Settings → General |
| `FIREBASE_APP_ID` | `1:123456789012:web:abcdef123456` | Firebase Console → Project Settings → General |
| `FIREBASE_MEASUREMENT_ID` | `G-XXXXXXXXXX` | Firebase Console → Project Settings → General |

### Firebase Admin SDK (Backend)

**Option 1: Using Service Account JSON (Recommended for Vercel)**

1. Encode your `serviceAccountKey.json` file to base64:
   
   **Windows PowerShell:**
   ```powershell
   [Convert]::ToBase64String([IO.File]::ReadAllBytes("database\serviceAccountKey.json")) | Set-Clipboard
   ```
   
   **Linux/Mac:**
   ```bash
   base64 database/serviceAccountKey.json | pbcopy
   ```

2. Add this environment variable:
   - **Name:** `FIREBASE_SERVICE_ACCOUNT_BASE64`
   - **Value:** Paste the base64-encoded string

**Option 2: Individual Service Account Fields**

Alternatively, you can add individual fields from your `serviceAccountKey.json`:

| Variable Name | JSON Field |
|--------------|------------|
| `FIREBASE_TYPE` | `type` |
| `FIREBASE_PROJECT_ID` | `project_id` |
| `FIREBASE_PRIVATE_KEY_ID` | `private_key_id` |
| `FIREBASE_PRIVATE_KEY` | `private_key` (keep the `\n` characters) |
| `FIREBASE_CLIENT_EMAIL` | `client_email` |
| `FIREBASE_CLIENT_ID` | `client_id` |
| `FIREBASE_AUTH_URI` | `auth_uri` |
| `FIREBASE_TOKEN_URI` | `token_uri` |
| `FIREBASE_AUTH_PROVIDER_CERT_URL` | `auth_provider_x509_cert_url` |
| `FIREBASE_CLIENT_CERT_URL` | `client_x509_cert_url` |

### Dialogflow Configuration (Optional - for AI Chatbot)

| Variable Name | Value | Where to Find |
|--------------|-------|---------------|
| `DIALOGFLOW_PROJECT_ID` | `your-dialogflow-project-id` | Dialogflow Console → Settings |
| `GOOGLE_APPLICATION_CREDENTIALS` | Use same as Firebase Service Account | Same as above |

## 3. Environment Scope

For each variable, select the appropriate environment:
- ✅ **Production** - For live deployment
- ✅ **Preview** - For preview deployments (optional)
- ✅ **Development** - For local development with `vercel dev` (optional)

## 4. Generate a Secure SECRET_KEY

Run this Python command to generate a secure random key:

```python
python -c "import secrets; print(secrets.token_hex(32))"
```

Copy the output and use it as your `SECRET_KEY` value.

## 5. Verify Configuration

After adding all variables:
1. Click "Save" for each variable
2. Redeploy your application:
   ```bash
   vercel --prod
   ```
3. Check the deployment logs for any errors

## 6. Update Backend Code (if using base64 encoded credentials)

If you chose Option 1 (base64 encoding), update `backend/firebase_config.py` to decode the credentials:

```python
import os
import json
import base64

# Decode base64 service account
if os.environ.get('FIREBASE_SERVICE_ACCOUNT_BASE64'):
    service_account_json = base64.b64decode(
        os.environ.get('FIREBASE_SERVICE_ACCOUNT_BASE64')
    ).decode('utf-8')
    service_account_dict = json.loads(service_account_json)
    # Use service_account_dict to initialize Firebase Admin SDK
```

## Troubleshooting

### Error: "Firebase credentials not found"
- Verify all Firebase environment variables are set correctly
- Check for typos in variable names
- Ensure base64 encoding was done correctly

### Error: "Invalid credentials"
- Verify the service account JSON is valid
- Check that the Firebase project ID matches
- Ensure the service account has proper permissions

### Error: "Module not found"
- Verify `requirements.txt` is in the project root
- Check that all dependencies are listed
- Redeploy after making changes

## Security Best Practices

✅ **DO:**
- Use environment variables for all secrets
- Rotate your `SECRET_KEY` periodically
- Keep `serviceAccountKey.json` in `.gitignore`
- Use Vercel's encrypted environment variables

❌ **DON'T:**
- Commit secrets to Git
- Share your service account key publicly
- Use the same `SECRET_KEY` across multiple projects
- Hardcode credentials in your code
