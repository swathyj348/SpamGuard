from flask import Flask, request, jsonify, redirect, session
from flask_cors import CORS
import pandas as pd
from sklearn.feature_extraction.text import CountVectorizer
from sklearn.naive_bayes import MultinomialNB
from gmail_service import GmailService
import os
import secrets
import time

app = Flask(__name__)
app.secret_key = os.urandom(24)  # For session management
CORS(app, supports_credentials=True)  # Allow requests from local frontend

# Global model objects
cv: CountVectorizer | None = None
model: MultinomialNB | None = None
gmail_service = GmailService()

# Store verification tokens temporarily (in production, use a proper database)
verification_tokens = {}


def train_model():
    """Train the spam model once at startup."""
    global cv, model

    # Load and prepare data
    data = pd.read_csv("mail_data.csv", encoding="latin-1")
    data = data[["Category", "Message"]]
    data.columns = ["label", "message"]
    data["label"] = data["label"].map({"ham": 0, "spam": 1})

    X_text = data["message"]
    y = data["label"]

    # Vectorize text and train model
    cv = CountVectorizer()
    X = cv.fit_transform(X_text)

    model = MultinomialNB()
    model.fit(X, y)


@app.route("/api/test-model", methods=["POST"])
def test_model():
    """Return spam probability for provided text.

    Request JSON: { "text": "..." }
    Response JSON: { "spam_probability": 0.0..1.0 }
    """
    global cv, model
    if cv is None or model is None:
        return jsonify({"error": "Model not initialized"}), 500

    payload = request.get_json(silent=True) or {}
    text = payload.get("text", "")
    if not isinstance(text, str) or not text.strip():
        return jsonify({"error": "Text required"}), 400

    X = cv.transform([text])
    spam_prob = float(model.predict_proba(X)[0][1])
    return jsonify({"spam_probability": spam_prob})


@app.route("/api/send-verification", methods=["POST"])
def send_verification_email():
    """Send verification email to the user's Gmail."""
    payload = request.get_json(silent=True) or {}
    email = payload.get("email", "").strip()
    
    if not email:
        return jsonify({"error": "Email address required"}), 400
    
    if not email.endswith("@gmail.com"):
        return jsonify({"error": "Please use a Gmail address"}), 400
    
    try:
        # Generate verification token
        verification_token = secrets.token_urlsafe(32)
        verification_tokens[verification_token] = {
            "email": email,
            "timestamp": time.time(),
            "verified": False
        }
        
        # Return success with demo verification URL
        return jsonify({
            "success": True,
            "message": f"Verification email sent to {email}",
            "verification_url": f"http://127.0.0.1:5000/verify/{verification_token}",
            "demo_mode": True
        })
        
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route("/demo-verification/<token>", methods=["GET"])
def demo_verification_page(token):
    """Show demo verification page for development."""
    if token not in verification_tokens:
        return "<h1>Invalid verification token</h1>", 404
    
    token_data = verification_tokens[token]
    verify_url = f"http://127.0.0.1:5000/verify/{token}"
    
    return f"""
    <!DOCTYPE html>
    <html>
    <head>
        <title>SpamGuard Email Verification</title>
        <style>
            body {{ font-family: Arial, sans-serif; max-width: 600px; margin: 50px auto; padding: 20px; }}
            .container {{ background-color: #f8fafc; padding: 30px; border-radius: 10px; text-align: center; }}
            .btn {{ background-color: #dc2626; color: white; padding: 15px 30px; 
                     text-decoration: none; border-radius: 5px; font-weight: bold; }}
            .btn:hover {{ background-color: #b91c1c; }}
        </style>
    </head>
    <body>
        <div class="container">
            <h1 style="color: #dc2626;">SpamGuard Email Verification</h1>
            <p><strong>Email:</strong> {token_data['email']}</p>
            <p>Click the button below to verify your Gmail account and complete the setup.</p>
            <br>
            <a href="{verify_url}" class="btn">Verify Gmail Account</a>
            <br><br>
            <p style="font-size: 12px; color: #666;">
                Note: This is a demo verification page. In production, 
                this would be sent as an email to your Gmail account.
            </p>
        </div>
    </body>
    </html>
    """


@app.route("/verify/<token>", methods=["GET"])
def verify_email(token):
    """Handle email verification from the link clicked in email."""
    if token not in verification_tokens:
        return redirect("http://127.0.0.1:5173/?verification=invalid")
    
    token_data = verification_tokens[token]
    
    # Check if token is expired (24 hours)
    if time.time() - token_data["timestamp"] > 86400:
        del verification_tokens[token]
        return redirect("http://127.0.0.1:5173/?verification=expired")
    
    # Mark as verified
    token_data["verified"] = True
    
    # Now initiate Gmail OAuth for this email
    try:
        auth_url = gmail_service.get_auth_url()
        return redirect(auth_url)
    except Exception as e:
        return redirect(f"http://127.0.0.1:5173/?verification=error&message={str(e)}")


@app.route("/api/gmail/auth", methods=["GET"])
def gmail_auth():
    """Initiate Gmail OAuth flow."""
    try:
        auth_url = gmail_service.get_auth_url()
        return jsonify({"auth_url": auth_url})
    except FileNotFoundError as e:
        return jsonify({"error": str(e)}), 400
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route("/oauth2callback", methods=["GET"])
def oauth2callback():
    """Handle OAuth callback from Google."""
    code = request.args.get('code')
    if not code:
        return jsonify({"error": "No authorization code"}), 400
    
    try:
        gmail_service.authenticate_with_code(code)
        # Redirect to frontend with success
        return redirect("http://127.0.0.1:5173/?auth=success")
    except Exception as e:
        return redirect(f"http://127.0.0.1:5173/?auth=error&message={str(e)}")


@app.route("/api/gmail/status", methods=["GET"])
def gmail_status():
    """Check if user is authenticated with Gmail."""
    if gmail_service.load_credentials():
        return jsonify({"authenticated": True})
    return jsonify({"authenticated": False})


@app.route("/api/gmail/emails", methods=["GET"])
def get_emails():
    """Fetch and scan unread emails from Gmail."""
    global cv, model
    
    # Check authentication
    if not gmail_service.load_credentials():
        return jsonify({"error": "Not authenticated with Gmail"}), 401
    
    try:
        max_emails = request.args.get('max', 20, type=int)
        emails = gmail_service.get_unread_emails(max_results=max_emails)
        
        # Analyze each email for spam
        for email in emails:
            text = email['full_text']
            if text.strip():
                X = cv.transform([text])
                spam_prob = float(model.predict_proba(X)[0][1])
                email['spam_probability'] = spam_prob
                email['is_spam'] = spam_prob > 0.5
            else:
                email['spam_probability'] = 0.0
                email['is_spam'] = False
        
        return jsonify({
            "success": True,
            "total": len(emails),
            "emails": emails
        })
    
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route("/api/gmail/mark-spam", methods=["POST"])
def mark_email_spam():
    """Mark an email as spam in Gmail."""
    if not gmail_service.load_credentials():
        return jsonify({"error": "Not authenticated"}), 401
    
    payload = request.get_json(silent=True) or {}
    message_id = payload.get("message_id")
    
    if not message_id:
        return jsonify({"error": "message_id required"}), 400
    
    try:
        success = gmail_service.mark_as_spam(message_id)
        return jsonify({"success": success})
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route("/api/gmail/mark-read", methods=["POST"])
def mark_email_read():
    """Mark an email as read in Gmail."""
    if not gmail_service.load_credentials():
        return jsonify({"error": "Not authenticated"}), 401
    
    payload = request.get_json(silent=True) or {}
    message_id = payload.get("message_id")
    
    if not message_id:
        return jsonify({"error": "message_id required"}), 400
    
    try:
        success = gmail_service.mark_as_read(message_id)
        return jsonify({"success": success})
    except Exception as e:
        return jsonify({"error": str(e)}), 500


if __name__ == "__main__":
    train_model()
    app.run(host="127.0.0.1", port=5000, debug=True)
