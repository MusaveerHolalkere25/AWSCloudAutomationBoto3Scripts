import boto3
import os
import smtplib
from datetime import datetime, timedelta
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import letter
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from email.mime.base import MIMEBase
from email import encoders

AWS_REGION = "us-east-1"
COST_EXPLORER_CLIENT = boto3.client("ce", region_name=AWS_REGION)
SES_CLIENT = boto3.client("ses", region_name=AWS_REGION)
END_DATE = datetime.utcnow().date()
START_DATE = END_DATE - timedelta(days=7)

# get_billing_data and generate_pdf_report same as above

def send_email_with_pdf(recipient_email, pdf_filename):
    sender_email = "alerts@example.com"
    subject = "AWS Cost Report"

    with open(pdf_filename, "rb") as attachment:
        pdf_part = MIMEBase("application", "octet-stream")
        pdf_part.set_payload(attachment.read())
        encoders.encode_base64(pdf_part)
        pdf_part.add_header("Content-Disposition", f'attachment; filename="{pdf_filename}"')

    msg = MIMEMultipart()
    msg["From"] = sender_email
    msg["To"] = recipient_email
    msg["Subject"] = subject
    msg.attach(MIMEText("Please find the attached AWS billing report.", "plain"))
    msg.attach(pdf_part)

    try:
        response = SES_CLIENT.send_raw_email(
            Source=sender_email,
            Destinations=[recipient_email],
            RawMessage={"Data": msg.as_string()},
        )
        print(f"📧 Report sent to {recipient_email}, Message ID: {response['MessageId']}")
    except Exception as e:
        print(f"❌ Failed to send email: {e}")

if __name__ == "__main__":
    cost_data = get_billing_data()
    if cost_data:
        report_file = generate_pdf_report(cost_data)
        send_email_with_pdf("admin@example.com", report_file)
