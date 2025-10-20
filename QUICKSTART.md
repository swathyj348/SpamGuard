# Spam Guard - Quick Start Guide

## What I've Set Up For You

✅ **Removed all mock email examples**
✅ **Integrated real Gmail API with OAuth 2.0**
✅ **Created Gmail service module** (`gmail_service.py`)
✅ **Updated Flask backend** with Gmail endpoints
✅ **Updated frontend** to fetch real emails
✅ **Created comprehensive setup guide** (`GMAIL_SETUP.md`)
✅ **Added security files** (`.gitignore` for credentials)
✅ **Documented all dependencies** (`requirements.txt`)

## What You Need To Do

### 1. Get Google Cloud Credentials

Follow the detailed instructions in `GMAIL_SETUP.md` to:
1. Create a Google Cloud project
2. Enable Gmail API
3. Set up OAuth consent screen
4. Create OAuth credentials
5. Download `credentials.json`

**Important:** Place `credentials.json` in this directory:
```
C:\Users\Swathy\OneDrive\Desktop\ML PROJ1\credentials.json
```

### 2. Run the Application

**Terminal 1 - Backend:**
```powershell
cd "C:\Users\Swathy\OneDrive\Desktop\ML PROJ1"
.\sklearn-env\Scripts\Activate.ps1
python app.py
```

**Terminal 2 - Frontend:**
```powershell
cd "C:\Users\Swathy\OneDrive\Desktop\ML PROJ1"
.\sklearn-env\Scripts\Activate.ps1
python -m http.server 5173 --directory "repo-mlproj1"
```

**Browser:**
```
http://127.0.0.1:5173/
```

### 3. Connect Gmail

1. Click "Connect with Google"
2. Sign in and authorize the app
3. Your unread emails will load automatically
4. Each email shows spam probability from your ML model!

## New Features

### Backend API Endpoints

- `GET /api/gmail/auth` - Start Gmail OAuth flow
- `GET /api/gmail/status` - Check if authenticated
- `GET /api/gmail/emails?max=20` - Fetch & analyze emails
- `POST /api/gmail/mark-spam` - Move to spam folder
- `POST /api/gmail/mark-read` - Mark as read
- `POST /api/test-model` - Test custom text

### Frontend Features

- Real Gmail OAuth login (no mock data!)
- Fetches unread emails from your inbox
- AI-powered spam detection on each email
- Categorizes by risk level (low/medium/high)
- Mark emails as spam or read
- Search and filter emails
- Test custom messages

## Files Created/Modified

### New Files:
- `gmail_service.py` - Gmail API integration
- `GMAIL_SETUP.md` - Complete setup instructions
- `.gitignore` - Protects credentials from Git
- `requirements.txt` - All dependencies
- `QUICKSTART.md` - This file

### Modified Files:
- `app.py` - Added Gmail endpoints
- `repo-mlproj1/index.html` - Removed mocks, added real API calls

## Security

✅ OAuth 2.0 secure authentication
✅ Read-only Gmail access
✅ No passwords stored
✅ Credentials protected by `.gitignore`
✅ Tokens stored locally in `token.pickle`

## Troubleshooting

**Problem:** "credentials.json not found"
**Solution:** Download from Google Cloud Console (see GMAIL_SETUP.md)

**Problem:** Servers not running
**Solution:** Check both terminals are active with commands above

**Problem:** "Not authenticated"
**Solution:** Click "Connect with Google" and complete OAuth flow

**Problem:** No emails showing
**Solution:** Make sure you have unread emails in your Gmail inbox

## What's Different Now?

### Before:
- ❌ Fake mock email data
- ❌ Client-side heuristic spam detection
- ❌ No real Gmail connection

### After:
- ✅ Real emails from your Gmail inbox
- ✅ ML model trained on 5,572 real emails
- ✅ OAuth secure connection to Gmail
- ✅ Actual spam probability scores
- ✅ Can mark emails as spam in real Gmail

## Next Steps (Optional)

Once you have Gmail connected:
1. Deploy to cloud for remote access
2. Add automatic spam filtering rules
3. Train model on your own spam/ham emails
4. Add email notifications for high-risk spam
5. Create scheduled email scanning

Need help? Check `GMAIL_SETUP.md` for detailed instructions! 🚀
