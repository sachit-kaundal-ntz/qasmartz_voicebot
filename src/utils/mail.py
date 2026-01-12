from fastapi import HTTPException, status
import os
import smtplib
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText

from src.config.config import settings
from src.utils.logger import log_info,log_error
 
from fastapi import HTTPException, status
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
import smtplib

def send_report_card_email(summary: str, report_card: str, candidate_name:str):
    """
    Send an HTML‐formatted Interview Report Card to two hiring managers.
    """
    try:
        # Log start
        log_info("Preparing to send Interview Report Card email")

        # Configure recipients
        recipients = [
            settings.EMAIL_TO_PRIMARY,
            settings.EMAIL_TO_SECONDARY
        ]
        log_info(f"This is the recipents list{recipients}")

        # Create secure message container
        msg = MIMEMultipart('alternative')
        msg['From'] = settings.EMAIL_FROM
        msg['To'] = ', '.join(recipients)
        msg['Subject'] = "Secure Interview Report - NetSmartz HR"


        # Build HTML body
        body = f"""

<body style="font-family: Arial, sans-serif; background-color: #f4f4f4; padding: 20px;">
<div class="container" style="max-width: 600px; background: #ffffff; margin: auto; padding: 20px; border-radius: 10px;">
<img src="https://media.licdn.com/dms/image/v2/D560BAQHR_As6h1GlLw/company-logo_200_200/company-logo_200_200/0/1726744178805/netsmartz_logo?e=2147483647&v=beta&t=CuAEJdhfVmqERpBmLpaD1_RpYhyDl5NHXyc4-uuVCck"
            alt="Netsmartz Logo" class="logo"
            style="width: 150px; display: block; margin: 0 auto 20px;">
 
        <h1 style="color: #333;">Candidate Evaluation Report</h1>
 
        <p style="font-size: 16px; color: #555;">Dear Hiring Manager,</p>
        <p style="font-size: 16px; color: #555;">Please find below the evaluation report for candidate <strong>{candidate_name}</strong>.</p>

        <!-- Summary Section -->
        <div style="margin-top: 20px; text-align: left;">
            <h2 style="font-size: 18px; color: #333; border-bottom: 2px solid #f08942; padding-bottom: 5px;">Executive Summary</h2>
            <p style="font-size: 16px; color: #555; margin-top: 10px;">{summary}</p>
        </div>

        <!-- Report Card Section -->
        <div style="margin-top: 30px; text-align: left;">
            <h2 style="font-size: 18px; color: #333; border-bottom: 2px solid #f08942; padding-bottom: 5px;">Detailed Evaluation</h2>
            <div style="background: #f8f8f8; padding: 15px; border-radius: 5px; margin-top: 15px;">
                {report_card}
            </div>
        </div>


        <p style="margin-top: 30px;">Please reach out to the hiring team for any clarification or additional details.</p>
        <p>Best regards,<br>The Talent Acquisition Team</p>
</div>
</body>
"""
 
        msg.attach(MIMEText(body, "html"))
        log_info("Message composed")

        # Connect to SMTP
        log_info(f"Connecting to SMTP {settings.EMAIL_HOST}:{settings.EMAIL_PORT}")
        smtp = smtplib.SMTP(settings.EMAIL_HOST, settings.EMAIL_PORT, timeout=10)

        if settings.EMAIL_USE_TLS:
            log_info("Starting TLS")
            smtp.starttls()
            smtp.ehlo()

        log_info("Logging in to SMTP server")
        smtp.login(settings.EMAIL_USERNAME, settings.EMAIL_PASSWORD)

        # Send
        log_info("Sending email")
        smtp.send_message(msg, to_addrs=recipients)
        smtp.quit()

        log_info("Email sent successfully")
        return True

    except smtplib.SMTPAuthenticationError as auth_error:
        log_error(f"SMTP auth error: {auth_error}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Email authentication failed: {auth_error}"
        )
    except smtplib.SMTPException as smtp_error:
        log_error(f"SMTP error: {smtp_error}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Email sending failed: {smtp_error}"
        )
    except Exception as e:
        log_error(f"Unexpected error: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Unexpected error sending report card: {e}"
        )
