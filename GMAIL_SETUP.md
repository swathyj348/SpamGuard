# Gmail API Setup Guide for Spam Guard

This guide will help you set up Gmail OAuth authentication for the Spam Guard application.

## Prerequisites

- A Google account
- Access to [Google Cloud Console](https://console.cloud.google.com/)

## Step-by-Step Setup

### 1. Create a Google Cloud Project

1. Go to [Google Cloud Console](https://console.cloud.google.com/)
2. Click on the project dropdown at the top
3. Click "**New Project**"
4. Enter project name: `Spam Guard` (or any name you prefer)
5. Click "**Create**"

### 2. Enable Gmail API

1. In the Google Cloud Console, make sure your project is selected
2. Go to "**APIs & Services**" > "**Library**" (or search for "Gmail API")
3. Search for "**Gmail API**"
4. Click on it and click "**Enable**"

### 3. Configure OAuth Consent Screen

1. Go to "**APIs & Services**" > "**OAuth consent screen**"
2. Select "**External**" (unless you have a Google Workspace account)
3. Click "**Create**"

4. Fill in the required information:
   - **App name**: `Spam Guard`
   - **User support email**: Your email address
   - **Developer contact information**: Your email address
5. Click "**Save and Continue**"

6. On the "**Scopes**" page:
   - Click "**Add or Remove Scopes**"
   - Search for "Gmail API"
   - Check the box for: `https://www.googleapis.com/auth/gmail.readonly`
   - Click "**Update**"
   - Click "**Save and Continue**"

7. On the "**Test users**" page:
   - Click "**Add Users**"
   - Add your Gmail address that you want to scan
   - Click "**Save and Continue**"

8. Review and click "**Back to Dashboard**"

### 4. Create OAuth 2.0 Credentials

1. Go to "**APIs & Services**" > "**Credentials**"
2. Click "**Create Credentials**" > "**OAuth client ID**"
3. Select **Application type**: "**Web application**"
4. **Name**: `Spam Guard Web Client`

5. Under "**Authorized redirect URIs**":
   - Click "**Add URI**"
   - Add: `http://localhost:5000/oauth2callback`
   - Click "**Create**"

6. A dialog will appear with your credentials:
   - Click "**Download JSON**"
   - Save the file

### 5. Setup Credentials File

1. Rename the downloaded file to `credentials.json`
2. Move `credentials.json` to your project directory:
   ```
   C:\Users\Swathy\OneDrive\Desktop\ML PROJ1\credentials.json
   ```

### 6. Install Required Python Packages

All required packages should already be installed:
- google-auth
- google-auth-oauthlib
- google-auth-httplib2
- google-api-python-client

### 7. Run the Application

1. **Start the backend server:**
   ```powershell
   cd "C:\Users\Swathy\OneDrive\Desktop\ML PROJ1"
   .\sklearn-env\Scripts\Activate.ps1
   python app.py
   ```

2. **Start the frontend server** (in a new terminal):
   ```powershell
   cd "C:\Users\Swathy\OneDrive\Desktop\ML PROJ1"
   .\sklearn-env\Scripts\Activate.ps1
   python -m http.server 5173 --directory "repo-mlproj1"
   ```

3. **Open the application:**
   - Navigate to: http://127.0.0.1:5173/

### 8. Connect Your Gmail Account

1. Click "**Connect with Google**"
2. A new window will open with Google's OAuth consent screen
3. Sign in with your Gmail account
4. Click "**Continue**" on the app verification screen
5. Review permissions and click "**Allow**"
6. The window will close and you'll be redirected back
7. Your emails will start loading automatically!

## API Endpoints Available

Your Flask backend now provides these endpoints:

- `POST /api/test-model` - Test spam detection on custom text
- `GET /api/gmail/auth` - Get Gmail OAuth URL
- `GET /oauth2callback` - OAuth callback handler
- `GET /api/gmail/status` - Check authentication status
- `GET /api/gmail/emails?max=20` - Fetch and scan unread emails
- `POST /api/gmail/mark-spam` - Mark email as spam
- `POST /api/gmail/mark-read` - Mark email as read

## Security Notes

⚠️ **Important Security Information:**

1. **credentials.json** contains sensitive OAuth client information
2. **token.pickle** (created after first auth) contains your access tokens
3. **Do NOT commit these files to Git** - they're in `.gitignore`
4. The app only requests `gmail.readonly` scope - it can read emails but cannot send or delete
5. You can revoke access anytime at: https://myaccount.google.com/permissions

## Troubleshooting

### "credentials.json not found"
- Make sure you downloaded the credentials file
- Rename it to `credentials.json`
- Place it in the project root directory

### "Access blocked: This app isn't verified"
- Click "Advanced"
- Click "Go to Spam Guard (unsafe)"
- This is normal for development apps

### "Invalid redirect URI"
- Make sure you added `http://localhost:5000/oauth2callback` in Google Cloud Console
- Double-check the spelling and port number

### Emails not loading
- Check that both backend (port 5000) and frontend (port 5173) are running
- Open browser console (F12) to see any JavaScript errors
- Verify authentication by visiting: http://127.0.0.1:5000/api/gmail/status

## Features

✅ **Real-time Gmail Integration**
- Fetches unread emails from your inbox
- Analyzes each email with your trained ML model
- Shows spam probability percentage

✅ **Email Management**
- Mark emails as spam (moves to spam folder)
- Mark emails as read
- Search and filter emails

✅ **Privacy & Security**
- OAuth 2.0 secure authentication
- Read-only access to Gmail
- No password storage
- Tokens stored locally

## Next Steps

Once everything is working, you can:
1. Train the model on more data for better accuracy
2. Add automatic spam filtering
3. Create email rules based on spam scores
4. Add email notifications for high-risk spam
5. Deploy to a web server for remote access

Enjoy your Gmail-integrated Spam Guard! 🎉
