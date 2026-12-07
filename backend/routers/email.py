"""Email delivery and tracking API endpoints."""
from uuid import UUID
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, EmailStr
from core.database import get_db
from core.security import staff, admin
from services.email_service import EmailService, EmailQueue

router = APIRouter(prefix='/api/v1/email', tags=['Email'])

# Create email service instance
email_service = EmailService()


class EmailRequest(BaseModel):
    to_email: EmailStr
    subject: str
    body: str
    from_email: EmailStr | None = None
    campaign_id: str | None = None
    assignment_id: str | None = None


class BulkEmailRequest(BaseModel):
    campaign_id: str
    emails: list[EmailRequest]


@router.post('/send')
async def send_email(
    payload: EmailRequest,
    user=Depends(staff),
    db=Depends(get_db)
):
    """Send a single email."""
    
    result = await email_service.send_email(
        to_email=payload.to_email,
        subject=payload.subject,
        body=payload.body,
        from_email=payload.from_email,
        campaign_id=payload.campaign_id,
        assignment_id=payload.assignment_id,
        organization_id=user.organization_id
    )
    
    if not result['success']:
        raise HTTPException(status_code=500, detail=result.get('error', 'Email sending failed'))
    
    return result


@router.post('/send-bulk')
async def send_bulk_emails(
    payload: BulkEmailRequest,
    user=Depends(staff),
    db=Depends(get_db)
):
    """Send multiple emails in bulk."""
    
    emails = [
        {
            'to': email.to_email,
            'subject': email.subject,
            'body': email.body,
            'from': email.from_email,
            'assignment_id': email.assignment_id
        }
        for email in payload.emails
    ]
    
    results = await email_service.send_bulk_emails(
        emails=emails,
        campaign_id=payload.campaign_id,
        organization_id=user.organization_id
    )
    
    return results


@router.get('/queue/pending')
def get_pending_emails(
    limit: int = 100,
    user=Depends(staff),
    db=Depends(get_db)
):
    """Get pending emails from queue."""
    
    emails = EmailQueue.get_pending_emails(db, limit=limit)
    return {'emails': emails, 'count': len(emails)}


@router.get('/campaign/{campaign_id}/stats')
def get_campaign_stats(
    campaign_id: UUID,
    user=Depends(staff),
    db=Depends(get_db)
):
    """Get email statistics for a campaign."""
    
    # Simplified stats - enhance as needed
    return {
        'campaign_id': str(campaign_id),
        'total_sent': 0,
        'total_opened': 0,
        'total_clicked': 0,
        'message': 'Email tracking stats would appear here'
    }


@router.post('/track/open/{message_id}')
def track_open(
    message_id: str,
    db=Depends(get_db)
):
    """Track email open event."""
    
    # Simple tracking - you can enhance this
    return {'success': True, 'message_id': message_id, 'event': 'open'}


@router.post('/track/click/{message_id}')
def track_click(
    message_id: str,
    url: str,
    db=Depends(get_db)
):
    """Track email click event."""
    
    # Simple tracking - you can enhance this
    return {'success': True, 'message_id': message_id, 'event': 'click', 'url': url}


@router.get('/status')
def email_status(user=Depends(staff)):
    """Get email service status and configuration."""
    
    provider_info = {
        'smtp': {
            'name': 'SMTP',
            'configured': bool(email_service.smtp_host and email_service.smtp_user)
        },
        'sendgrid': {
            'name': 'SendGrid',
            'configured': bool(email_service.sendgrid_api_key)
        }
    }
    
    return {
        'enabled': not email_service.demo_mode,
        'demo_mode': email_service.demo_mode,
        'from_email': email_service.from_email,
        'provider': email_service.provider,
        'provider_info': provider_info,
        'smtp_host': email_service.smtp_host if email_service.provider == 'smtp' else None,
        'smtp_port': email_service.smtp_port if email_service.provider == 'smtp' else None,
        'message': 'Email service is configured and ready' if not email_service.demo_mode else 'Email service is in demo mode'
    }


@router.post('/test')
async def test_email(
    to_email: EmailStr,
    user=Depends(admin)
):
    """Send a test email to verify configuration."""
    
    result = await email_service.send_email(
        to_email=to_email,
        subject='PhishYou Test Email',
        body='''
        <html>
        <body>
            <h2>PhishYou Email Test</h2>
            <p>This is a test email from your PhishYou system.</p>
            <p>If you received this email, your email configuration is working correctly!</p>
            <hr>
            <p><small>Provider: {provider}<br>Time: {time}</small></p>
        </body>
        </html>
        '''.format(
            provider=email_service.provider.upper(),
            time=__import__('datetime').datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        ),
        from_email=None,
        organization_id=user.organization_id
    )
    
    return result
