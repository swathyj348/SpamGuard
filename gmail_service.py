"""Gmail API Service for OAuth authentication and email fetching."""

import os
import pickle
import base64
from email.mime.text import MIMEText
from google.auth.transport.requests import Request
from google_auth_oauthlib.flow import Flow
from googleapiclient.discovery import build


class GmailService:
    """Handle Gmail API authentication and operations."""
    
    SCOPES = [
        'https://www.googleapis.com/auth/gmail.readonly',
        'https://www.googleapis.com/auth/gmail.send'
    ]
    
    def __init__(self):
        self.service = None
        self.creds = None
    
    def get_auth_url(self):
        """Generate OAuth authorization URL for user to visit."""
        if not os.path.exists('credentials.json'):
            raise FileNotFoundError(
                "credentials.json not found. Please download it from Google Cloud Console."
            )
        
        flow = Flow.from_client_secrets_file(
            'credentials.json',
            scopes=self.SCOPES,
            redirect_uri='http://localhost:5000/oauth2callback'
        )
        
        auth_url, _ = flow.authorization_url(
            access_type='offline',
            include_granted_scopes='true',
            prompt='consent'
        )
        
        return auth_url
    
    def authenticate_with_code(self, code):
        """Exchange authorization code for credentials."""
        flow = Flow.from_client_secrets_file(
            'credentials.json',
            scopes=self.SCOPES,
            redirect_uri='http://localhost:5000/oauth2callback'
        )
        
        flow.fetch_token(code=code)
        self.creds = flow.credentials
        
        # Save credentials for future use
        with open('token.pickle', 'wb') as token:
            pickle.dump(self.creds, token)
        
        self.service = build('gmail', 'v1', credentials=self.creds)
        return True
    
    def load_credentials(self):
        """Load saved credentials if they exist."""
        if os.path.exists('token.pickle'):
            with open('token.pickle', 'rb') as token:
                self.creds = pickle.load(token)
            
            # Refresh if expired
            if self.creds and self.creds.expired and self.creds.refresh_token:
                self.creds.refresh(Request())
                with open('token.pickle', 'wb') as token:
                    pickle.dump(self.creds, token)
            
            if self.creds and self.creds.valid:
                self.service = build('gmail', 'v1', credentials=self.creds)
                return True
        
        return False
    
    def is_authenticated(self):
        """Check if user is authenticated."""
        return self.service is not None
    
    def get_unread_emails(self, max_results=20):
        """Fetch unread emails from inbox."""
        if not self.service:
            raise Exception("Not authenticated with Gmail")
        
        try:
            # Get unread messages
            results = self.service.users().messages().list(
                userId='me',
                q='is:unread in:inbox',
                maxResults=max_results
            ).execute()
            
            messages = results.get('messages', [])
            emails = []
            
            for message in messages:
                # Get full message details
                msg = self.service.users().messages().get(
                    userId='me',
                    id=message['id'],
                    format='full'
                ).execute()
                
                email_data = self._extract_email_content(msg)
                emails.append(email_data)
            
            return emails
        
        except Exception as error:
            print(f'Error fetching emails: {error}')
            return []
    
    def _extract_email_content(self, message):
        """Extract readable content from Gmail message."""
        headers = message['payload'].get('headers', [])
        
        # Extract sender and subject
        sender = next((h['value'] for h in headers if h['name'].lower() == 'from'), 'Unknown')
        subject = next((h['value'] for h in headers if h['name'].lower() == 'subject'), 'No Subject')
        date = next((h['value'] for h in headers if h['name'].lower() == 'date'), '')
        
        # Get message body
        body = self._get_message_body(message['payload'])
        
        return {
            'id': message['id'],
            'sender': sender,
            'subject': subject,
            'date': date,
            'body': body,
            'snippet': message.get('snippet', ''),
            'full_text': f"{subject} {body}"  # Combined text for spam detection
        }
    
    def _get_message_body(self, payload):
        """Recursively extract body text from message payload."""
        body = ""
        
        if 'parts' in payload:
            for part in payload['parts']:
                if part['mimeType'] == 'text/plain':
                    data = part['body'].get('data', '')
                    if data:
                        body = base64.urlsafe_b64decode(data).decode('utf-8', errors='ignore')
                        break
                elif part['mimeType'] == 'multipart/alternative':
                    body = self._get_message_body(part)
                    if body:
                        break
        else:
            if payload.get('mimeType') == 'text/plain':
                data = payload['body'].get('data', '')
                if data:
                    body = base64.urlsafe_b64decode(data).decode('utf-8', errors='ignore')
        
        return body.strip()
    
    def mark_as_spam(self, message_id):
        """Move email to spam folder."""
        if not self.service:
            raise Exception("Not authenticated with Gmail")
        
        try:
            self.service.users().messages().modify(
                userId='me',
                id=message_id,
                body={'addLabelIds': ['SPAM'], 'removeLabelIds': ['INBOX', 'UNREAD']}
            ).execute()
            return True
        except Exception as error:
            print(f'Error marking as spam: {error}')
            return False
    
    def mark_as_read(self, message_id):
        """Mark email as read."""
        if not self.service:
            raise Exception("Not authenticated with Gmail")
        
        try:
            self.service.users().messages().modify(
                userId='me',
                id=message_id,
                body={'removeLabelIds': ['UNREAD']}
            ).execute()
            return True
        except Exception as error:
            print(f'Error marking as read: {error}')
            return False

    def send_verification_email(self, recipient_email, verification_token):
        """Send verification email to the user."""
        if not self.service:
            raise Exception("Not authenticated with Gmail")
        
        verification_url = f"http://127.0.0.1:5000/verify/{verification_token}"
        
        # Create email content
        html_content = f"""
        <html>
          <body style="font-family: Arial, sans-serif; max-width: 600px; margin: 0 auto; padding: 20px;">
            <div style="text-align: center; margin-bottom: 30px;">
              <h1 style="color: #dc2626;">SpamGuard Email Verification</h1>
            </div>
            
            <div style="background-color: #f8fafc; padding: 30px; border-radius: 10px; margin-bottom: 20px;">
              <h2 style="color: #374151; margin-bottom: 15px;">Verify Your Gmail Account</h2>
              <p style="color: #6b7280; margin-bottom: 25px; line-height: 1.6;">
                Please click the button below to verify your Gmail account and complete the setup for SpamGuard.
              </p>
              
              <div style="text-align: center;">
                <a href="{verification_url}" 
                   style="display: inline-block; background-color: #dc2626; color: white; padding: 15px 30px; 
                          text-decoration: none; border-radius: 5px; font-weight: bold; font-size: 16px;">
                  Verify Gmail Account
                </a>
              </div>
            </div>
            
            <div style="border-top: 1px solid #e5e7eb; padding-top: 20px; text-align: center;">
              <p style="color: #9ca3af; font-size: 14px;">
                If the button doesn't work, copy and paste this link in your browser:<br>
                <a href="{verification_url}" style="color: #dc2626;">{verification_url}</a>
              </p>
            </div>
          </body>
        </html>
        """
        
        try:
            # Create message
            message = MIMEText(html_content, 'html')
            message['to'] = recipient_email
            message['from'] = 'me'  # This will use the authenticated user's email
            message['subject'] = 'SpamGuard - Verify Your Gmail Account'
            
            # Encode message
            raw_message = base64.urlsafe_b64encode(message.as_bytes()).decode()
            
            # Send email
            send_result = self.service.users().messages().send(
                userId='me',
                body={'raw': raw_message}
            ).execute()
            
            return True
        except Exception as error:
            print(f'Error sending verification email: {error}')
            return False
