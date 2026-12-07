"""Email delivery service with SMTP and SendGrid integration and queue management."""
import os
import json
import asyncio
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from datetime import datetime, timezone
from typing import Optional, Dict, Any
from sqlalchemy import text
from sqlalchemy.orm import Session

# Load environment variables
from dotenv import load_dotenv
load_dotenv()

# SMTP Configuration
SMTP_HOST = os.getenv('SMTP_HOST', 'smtp.gmail.com')
SMTP_PORT = int(os.getenv('SMTP_PORT', '587'))
SMTP_USER = os.getenv('SMTP_USER', '')
SMTP_PASS = os.getenv('SMTP_PASS', '')
SMTP_FROM = os.getenv('SMTP_FROM', SMTP_USER)
SMTP_SECURE = os.getenv('SMTP_SECURE', 'false').lower() == 'true'

# SendGrid configuration
SENDGRID_API_KEY = os.getenv('SENDGRID_API_KEY', '')
SENDGRID_FROM_EMAIL = os.getenv('EMAIL_FROM', SMTP_FROM or 'noreply@phishyou.local')

# Email provider selection (smtp or sendgrid)
EMAIL_PROVIDER = os.getenv('EMAIL_PROVIDER', 'smtp').lower()
EMAIL_ENABLED = os.getenv('EMAIL_ENABLED', 'true').lower() == 'true'


class EmailService:
    """Email delivery service with SMTP and SendGrid integration."""
    
    def __init__(self):
        self.provider = EMAIL_PROVIDER
        self.from_email = SENDGRID_FROM_EMAIL
        self.email_enabled = EMAIL_ENABLED
        
        # SMTP configuration
        self.smtp_host = SMTP_HOST
        self.smtp_port = SMTP_PORT
        self.smtp_user = SMTP_USER
        self.smtp_pass = SMTP_PASS
        self.smtp_from = SMTP_FROM
        self.smtp_secure = SMTP_SECURE
        
        # SendGrid configuration
        self.sendgrid_api_key = SENDGRID_API_KEY
        
        # Determine if we're in demo mode
        self.demo_mode = not self.email_enabled or (
            self.provider == 'smtp' and not all([SMTP_HOST, SMTP_USER, SMTP_PASS])
        ) or (
            self.provider == 'sendgrid' and not SENDGRID_API_KEY
        )
        
    async def send_email(
        self,
        to_email: str,
        subject: str,
        body: str,
        from_email: Optional[str] = None,
        campaign_id: Optional[str] = None,
        assignment_id: Optional[str] = None,
        organization_id: Optional[str] = None
    ) -> Dict[str, Any]:
        """Send email via SMTP, SendGrid, or demo mode."""
        
        from_addr = from_email or self.from_email
        
        # Demo mode - simulate email sending
        if self.demo_mode:
            return {
                'success': True,
                'message_id': f'demo-{datetime.now().timestamp()}',
                'status': 'queued',
                'demo_mode': True,
                'provider': 'demo',
                'to': to_email,
                'subject': subject,
                'from': from_addr
            }
        
        # Route to appropriate provider
        if self.provider == 'smtp':
            return await self._send_via_smtp(to_email, subject, body, from_addr, campaign_id, assignment_id, organization_id)
        elif self.provider == 'sendgrid':
            return await self._send_via_sendgrid(to_email, subject, body, from_addr, campaign_id, assignment_id, organization_id)
        else:
            return {
                'success': False,
                'error': f'Unknown email provider: {self.provider}',
                'status': 'failed'
            }
    
    async def _send_via_smtp(
        self,
        to_email: str,
        subject: str,
        body: str,
        from_email: str,
        campaign_id: Optional[str] = None,
        assignment_id: Optional[str] = None,
        organization_id: Optional[str] = None
    ) -> Dict[str, Any]:
        """Send email via SMTP."""
        
        try:
            # Create message
            msg = MIMEMultipart('alternative')
            msg['Subject'] = subject
            msg['From'] = from_email
            msg['To'] = to_email
            
            # Add custom headers for tracking
            if campaign_id:
                msg['X-Campaign-ID'] = campaign_id
            if assignment_id:
                msg['X-Assignment-ID'] = assignment_id
            if organization_id:
                msg['X-Organization-ID'] = organization_id
            
            # Attach HTML body
            html_part = MIMEText(body, 'html')
            msg.attach(html_part)
            
            # Connect and send
            if self.smtp_secure or self.smtp_port == 465:
                # Use SSL
                import ssl
                context = ssl.create_default_context()
                with smtplib.SMTP_SSL(self.smtp_host, self.smtp_port, context=context) as server:
                    if self.smtp_user and self.smtp_pass:
                        server.login(self.smtp_user, self.smtp_pass)
                    server.send_message(msg)
            else:
                # Use STARTTLS
                with smtplib.SMTP(self.smtp_host, self.smtp_port) as server:
                    server.ehlo()
                    if server.has_extn('STARTTLS'):
                        server.starttls()
                        server.ehlo()
                    if self.smtp_user and self.smtp_pass:
                        server.login(self.smtp_user, self.smtp_pass)
                    server.send_message(msg)
            
            message_id = f'smtp-{datetime.now().timestamp()}'
            return {
                'success': True,
                'message_id': message_id,
                'status': 'sent',
                'provider': 'smtp',
                'demo_mode': False,
                'to': to_email,
                'from': from_email
            }
            
        except smtplib.SMTPAuthenticationError as e:
            return {
                'success': False,
                'error': f'SMTP authentication failed: {str(e)}',
                'status': 'failed',
                'provider': 'smtp'
            }
        except smtplib.SMTPException as e:
            return {
                'success': False,
                'error': f'SMTP error: {str(e)}',
                'status': 'failed',
                'provider': 'smtp'
            }
        except Exception as e:
            return {
                'success': False,
                'error': f'Failed to send email: {str(e)}',
                'status': 'failed',
                'provider': 'smtp'
            }
    
    async def _send_via_sendgrid(
        self,
        to_email: str,
        subject: str,
        body: str,
        from_email: str,
        campaign_id: Optional[str] = None,
        assignment_id: Optional[str] = None,
        organization_id: Optional[str] = None
    ) -> Dict[str, Any]:
        """Send email via SendGrid API."""
        
        try:
            import httpx
            
            payload = {
                'personalizations': [
                    {
                        'to': [{'email': to_email}],
                        'subject': subject
                    }
                ],
                'from': {'email': from_email},
                'content': [
                    {
                        'type': 'text/html',
                        'value': body
                    }
                ],
                'tracking_settings': {
                    'click_tracking': {'enable': True},
                    'open_tracking': {'enable': True}
                },
                'custom_args': {
                    'campaign_id': campaign_id or '',
                    'assignment_id': assignment_id or '',
                    'organization_id': organization_id or ''
                }
            }
            
            async with httpx.AsyncClient() as client:
                response = await client.post(
                    'https://api.sendgrid.com/v3/mail/send',
                    headers={
                        'Authorization': f'Bearer {self.sendgrid_api_key}',
                        'Content-Type': 'application/json'
                    },
                    json=payload,
                    timeout=30.0
                )
                
                if response.status_code in (200, 202):
                    message_id = response.headers.get('X-Message-Id', f'sg-{datetime.now().timestamp()}')
                    return {
                        'success': True,
                        'message_id': message_id,
                        'status': 'sent',
                        'provider': 'sendgrid',
                        'demo_mode': False,
                        'to': to_email,
                        'from': from_email
                    }
                else:
                    return {
                        'success': False,
                        'error': f'SendGrid error: {response.status_code} - {response.text}',
                        'status': 'failed',
                        'provider': 'sendgrid'
                    }
                    
        except Exception as e:
            return {
                'success': False,
                'error': f'SendGrid exception: {str(e)}',
                'status': 'failed',
                'provider': 'sendgrid'
            }
    
    async def send_bulk_emails(
        self,
        emails: list,
        campaign_id: str,
        organization_id: str
    ) -> Dict[str, Any]:
        """Send multiple emails in bulk."""
        
        results = {
            'total': len(emails),
            'sent': 0,
            'failed': 0,
            'queued': 0,
            'results': []
        }
        
        for email_data in emails:
            result = await self.send_email(
                to_email=email_data['to'],
                subject=email_data['subject'],
                body=email_data['body'],
                from_email=email_data.get('from'),
                campaign_id=campaign_id,
                assignment_id=email_data.get('assignment_id'),
                organization_id=organization_id
            )
            
            results['results'].append(result)
            
            if result['success']:
                if result.get('status') == 'sent':
                    results['sent'] += 1
                else:
                    results['queued'] += 1
            else:
                results['failed'] += 1
        
        return results


class EmailQueue:
    """Email queue management system."""
    
    @staticmethod
    def queue_email(
        db: Session,
        organization_id: str,
        campaign_id: str,
        assignment_id: str,
        to_email: str,
        subject: str,
        body: str,
        from_email: str,
        scheduled_at: Optional[datetime] = None
    ) -> str:
        """Queue an email for delivery."""
        
        email_id = f'email-{datetime.now().timestamp()}'
        
        db.execute(text("""
            INSERT INTO email_queue (
                id, organization_id, campaign_id, assignment_id,
                to_email, from_email, subject, body,
                status, scheduled_at, created_at
            ) VALUES (
                :id, :org_id, :campaign_id, :assignment_id,
                :to_email, :from_email, :subject, :body,
                'queued', :scheduled_at, :created_at
            )
        """), {
            'id': email_id,
            'org_id': organization_id,
            'campaign_id': campaign_id,
            'assignment_id': assignment_id,
            'to_email': to_email,
            'from_email': from_email,
            'subject': subject,
            'body': body,
            'scheduled_at': scheduled_at or datetime.now(timezone.utc),
            'created_at': datetime.now(timezone.utc)
        })
        
        db.commit()
        return email_id
    
    @staticmethod
    def get_pending_emails(db: Session, limit: int = 100):
        """Get pending emails from queue."""
        
        result = db.execute(text("""
            SELECT * FROM email_queue
            WHERE status = 'queued'
            AND scheduled_at <= :now
            ORDER BY scheduled_at ASC
            LIMIT :limit
        """), {
            'now': datetime.now(timezone.utc),
            'limit': limit
        })
        
        return [dict(row) for row in result.mappings()]
    
    @staticmethod
    def mark_sent(db: Session, email_id: str, message_id: str):
        """Mark email as sent."""
        
        db.execute(text("""
            UPDATE email_queue
            SET status = 'sent', sent_at = :sent_at, message_id = :message_id
            WHERE id = :email_id
        """), {
            'email_id': email_id,
            'message_id': message_id,
            'sent_at': datetime.now(timezone.utc)
        })
        
        db.commit()
    
    @staticmethod
    def mark_failed(db: Session, email_id: str, error: str):
        """Mark email as failed."""
        
        db.execute(text("""
            UPDATE email_queue
            SET status = 'failed', failed_at = :failed_at, error_message = :error
            WHERE id = :email_id
        """), {
            'email_id': email_id,
            'error': error,
            'failed_at': datetime.now(timezone.utc)
        })
        
        db.commit()
