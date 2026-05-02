import pandas as pd
from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas
from reportlab.lib import colors
import smtplib
from email.message import EmailMessage
import os
from dotenv import load_dotenv
from datetime import datetime
import random

# 🔐 1. LOAD CREDENTIALS
# Ensure your .env file has: EMAIL=yourmail@gmail.com and PASSWORD=xxxx xxxx xxxx xxxx
load_dotenv()
EMAIL_ADDRESS = os.getenv("EMAIL")
EMAIL_PASSWORD = os.getenv("PASSWORD")

# 🔁 2. THE EMAIL TOGGLE
# Changed to True so emails actually send now!
SEND_EMAILS = True  

# 📁 3. SETUP DIRECTORIES
if not os.path.exists("certificates"):
    os.makedirs("certificates")

def create_certificate(name):
    """Generates the PDF certificate with XYZ branding."""
    safe_name = name.replace(" ", "_")
    file_path = f"certificates/{safe_name}.pdf"

    c = canvas.Canvas(file_path, pagesize=letter)
    width, height = letter

    # Draw Background
    try:
        c.drawImage("assets/background.png", 0, 0, width=width, height=height)
    except:
        print(f"⚠ Background image missing. Generating plain certificate for {name}.")

    # Metadata
    cert_id = f"XYZ-2026-{random.randint(1000, 9999)}"
    date_str = datetime.now().strftime("%d %B %Y")

    # Title & Participant Name
    c.setFont("Helvetica-Bold", 30)
    c.drawCentredString(width / 2, 520, "Certificate of Participation")

    c.setFont("Helvetica-Bold", 26)
    c.setFillColor(colors.darkblue)
    c.drawCentredString(width / 2, 440, name)

    # Body Text
    c.setFillColor(colors.black)
    c.setFont("Helvetica", 14)
    c.drawCentredString(width / 2, 390, "has successfully participated in the event")
    c.drawCentredString(width / 2, 365, "Organized by XYZ")

    # Signatures (Moved UP to y=220)
    sig_y = 220
    c.line(100, sig_y, 250, sig_y)
    c.setFont("Helvetica", 10)
    c.drawCentredString(175, sig_y - 20, "Event Coordinator")

    c.line(350, sig_y, 500, sig_y)
    c.drawCentredString(425, sig_y - 20, "Authorized Signatory")

    # Footer
    c.setFont("Helvetica-Oblique", 9)
    c.drawString(50, 50, f"Date: {date_str}")
    c.drawRightString(width - 50, 50, f"ID: {cert_id}")

    c.save()
    return file_path

def send_email(receiver, file_path, name):
    """Sends the PDF via Gmail SMTP."""
    if not EMAIL_ADDRESS or not EMAIL_PASSWORD:
        print(f"❌ Error: Credentials missing for {name}.")
        return

    try:
        msg = EmailMessage()
        msg["Subject"] = f"Certificate of Achievement | {name}"
        msg["From"] = EMAIL_ADDRESS
        msg["To"] = receiver

        # HTML formatted body
        msg.add_alternative(f"""
        <html>
            <body>
                <h3>Hello {name},</h3>
                <p>Congratulations on completing the event! Please find your <b>XYZ Certificate</b> attached below.</p>
                <p>Best Regards,<br><b>XYZ Team</b></p>
            </body>
        </html>
        """, subtype="html")

        # Attachment logic
        with open(file_path, "rb") as f:
            msg.add_attachment(
                f.read(),
                maintype="application",
                subtype="pdf",
                filename=os.path.basename(file_path)
            )

        # SSL connection (Port 465 is more reliable for Gmail scripts)
        with smtplib.SMTP_SSL("smtp.gmail.com", 465) as smtp:
            smtp.login(EMAIL_ADDRESS, EMAIL_PASSWORD)
            smtp.send_message(msg)
        
        print(f"📧 Email successfully sent to: {name} ({receiver})")

    except Exception as e:
        print(f"❌ Failed to send email to {name}: {e}")

def run():
    try:
        df = pd.read_csv("participants.csv")
    except FileNotFoundError:
        print("❌ Error: 'participants.csv' not found. Create it with 'name,email' headers.")
        return

    print(f"--- Starting Automation for {len(df)} participants ---")

    for index, row in df.iterrows():
        participant_name = row["name"]
        participant_email = row["email"]

        path = create_certificate(participant_name)

        if SEND_EMAILS:
            send_email(participant_email, path, participant_name)
        else:
            print(f"🛠 Generated (but didn't send): {participant_name}")

    print("\n✅ Process Complete!")

if __name__ == "__main__":
    run()