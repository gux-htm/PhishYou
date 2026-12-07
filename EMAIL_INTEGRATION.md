# Email Integration System

## Overview

This document describes the email sending and tracking system integrated into PhishYou for delivering phishing simulation campaigns.

## Components

### 1. Email Service (`services/email_service.py`)

The core email service that handles all email operations.

**Key Features:**
- **Demo Mode**: By default, operates in demo mode without requiring SendGrid API key
- **SendGrid Integration**: Production-ready integration with SendGrid API
- **Email Queue**: Queue system for managing email delivery
- **Email Tracking**: Track opens and clicks for campaign analytics

**Classes:**

#### `EmailService`
Main service for sending emails.

```python
# Initialize
service = EmailService()  # Auto-detects SendGrid API key from env

# Send single email
result = await service.send_email(
    to_email="user@example.com",
    subject="Security Awareness Training",
    body="<html>...</html>",
    campaign_id="campaign-123",
    assignment_id="assignment-456",
    organization_id="org-123"
)

# Send bulk emails
results = await service.send_bulk_emails(
    emails=[...],
    campaign_id="campaign-123",
    organization_id="org-123"
)
```

#### `EmailQueue`
Database-backed queue for email delivery.

```python
# Add to queue
queue_id = EmailQueue.add_to_queue(db, email_data)

# Get pending emails
pending = EmailQueue.get_pending_emails(db, limit=100)

# Mark as sent
EmailQueue.mark_as_sent(db, queue_id, message_id)

# Mark as failed
EmailQueue.mark_as_failed(db, queue_id, error_message)
```

#### `EmailTracker`
Track email engagement metrics.

```python
# Track open
EmailTracker.track_open(db, message_id)

# Track click
EmailTracker.track_click(db, message_id, url)

# Get campaign stats
stats = EmailTracker.get_campaign_email_stats(db, campaign_id)
```

### 2. Email API Router (`routers/email.py`)

RESTful API endpoints for email operations.

**Endpoints:**

#### `POST /api/v1/email/send`
Send a single email.

**Request:**
```json
{
  "to_email": "user@example.com",
  "subject": "Test Email",
  "body": "<html>Email content</html>",
  "from_email": "sender@company.com",
  "campaign_id": "campaign-123",
  "assignment_id": "assignment-456"
}
```

**Response:**
```json
{
  "success": true,
  "message_id": "msg-abc123",
  "demo_mode": true,
  "campaign_id": "campaign-123",
  "assignment_id": "assignment-456"
}
```

#### `POST /api/v1/email/send-bulk`
Send multiple emails in bulk.

**Request:**
```json
{
  "campaign_id": "campaign-123",
  "emails": [
    {
      "to_email": "user1@example.com",
      "subject": "Test 1",
      "body": "<html>Content 1</html>",
      "assignment_id": "assign-1"
    },
    {
      "to_email": "user2@example.com",
      "subject": "Test 2",
      "body": "<html>Content 2</html>",
      "assignment_id": "assign-2"
    }
  ]
}
```

**Response:**
```json
{
  "total": 2,
  "sent": 2,
  "failed": 0,
  "campaign_id": "campaign-123",
  "results": [
    {"success": true, "message_id": "msg-1", "to": "user1@example.com"},
    {"success": true, "message_id": "msg-2", "to": "user2@example.com"}
  ]
}
```

#### `GET /api/v1/email/queue/pending`
Get pending emails from the queue.

**Query Parameters:**
- `limit` (optional): Maximum number of emails to return (default: 100)

**Response:**
```json
{
  "emails": [...],
  "count": 10
}
```

#### `GET /api/v1/email/campaign/{campaign_id}/stats`
Get email statistics for a campaign.

**Response:**
```json
{
  "total_sent": 100,
  "total_opened": 60,
  "total_clicked": 30,
  "total_failed": 2,
  "open_rate": 0.6,
  "click_rate": 0.3,
  "failure_rate": 0.02
}
```

#### `POST /api/v1/email/track/open/{message_id}`
Track email open event.

**Response:**
```json
{
  "success": true,
  "message_id": "msg-123",
  "event": "open"
}
```

#### `POST /api/v1/email/track/click/{message_id}`
Track email click event.

**Query Parameters:**
- `url`: The URL that was clicked

**Response:**
```json
{
  "success": true,
  "message_id": "msg-123",
  "event": "click",
  "url": "https://example.com/phishing-link"
}
```

#### `GET /api/v1/email/status`
Get email service status and configuration.

**Response:**
```json
{
  "enabled": false,
  "demo_mode": true,
  "from_email": "noreply@phishyou.local",
  "provider": "Demo"
}
```

### 3. Database Schema

The email system requires the following tables (migrations to be created):

#### `email_queue`
Stores emails to be sent.

```sql
CREATE TABLE email_queue (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    to_email VARCHAR(255) NOT NULL,
    from_email VARCHAR(255),
    subject VARCHAR(500) NOT NULL,
    body TEXT NOT NULL,
    campaign_id UUID,
    assignment_id UUID,
    organization_id UUID NOT NULL,
    status VARCHAR(50) DEFAULT 'pending',
    message_id VARCHAR(255),
    error_message TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    sent_at TIMESTAMP,
    INDEX idx_status (status),
    INDEX idx_campaign (campaign_id)
);
```

#### `email_tracking`
Stores email engagement events.

```sql
CREATE TABLE email_tracking (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    message_id VARCHAR(255) NOT NULL,
    campaign_id UUID,
    assignment_id UUID,
    event_type VARCHAR(50) NOT NULL,
    event_data JSONB,
    ip_address VARCHAR(45),
    user_agent TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    INDEX idx_message (message_id),
    INDEX idx_campaign (campaign_id),
    INDEX idx_event_type (event_type)
);
```

## Configuration

### Environment Variables

```bash
# SendGrid API Key (optional - runs in demo mode without it)
SENDGRID_API_KEY=SG.your-api-key-here

# Default sender email
EMAIL_FROM=noreply@yourcompany.com
```

### Demo Mode

When `SENDGRID_API_KEY` is not set, the system operates in demo mode:
- All emails are logged but not actually sent
- Unique message IDs are still generated
- Tracking endpoints work normally
- Perfect for development and testing

### Production Mode

Set `SENDGRID_API_KEY` in your environment:
1. Sign up for SendGrid account
2. Create an API key with "Mail Send" permissions
3. Set the environment variable
4. Configure verified sender email
5. The system automatically switches to production mode

## Security Considerations

1. **Authentication**: All endpoints require staff-level authentication
2. **Rate Limiting**: Implement rate limiting for bulk operations
3. **Email Validation**: Email addresses are validated using Pydantic's EmailStr
4. **SQL Injection**: Uses parameterized queries via SQLAlchemy
5. **Tracking Privacy**: Only tracks opens/clicks, not sensitive user data
6. **Organization Isolation**: All operations are scoped to user's organization

## Testing

Comprehensive test suite in `tests/test_email.py`:

```bash
# Run email tests
pytest tests/test_email.py -v

# Run with coverage
pytest tests/test_email.py --cov=services.email_service --cov=routers.email
```

**Test Coverage:**
- Email service initialization
- Single email sending
- Bulk email sending
- Queue operations
- Tracking operations
- API endpoint validation
- Integration tests

## Usage Examples

### Campaign Email Flow

```python
# 1. Create campaign assignments
assignments = create_campaign_assignments(campaign_id, users)

# 2. Prepare emails for each assignment
emails = []
for assignment in assignments:
    emails.append({
        'to': assignment.user_email,
        'subject': campaign.email_subject,
        'body': render_email_template(campaign, assignment),
        'assignment_id': str(assignment.id)
    })

# 3. Send bulk emails
results = await email_service.send_bulk_emails(
    emails=emails,
    campaign_id=str(campaign.id),
    organization_id=str(campaign.organization_id)
)

# 4. Track results
print(f"Sent: {results['sent']}, Failed: {results['failed']}")
```

### Tracking Email Engagement

```python
# When user opens email (tracking pixel)
@app.get("/track/pixel/{message_id}.png")
def track_pixel(message_id: str, db=Depends(get_db)):
    EmailTracker.track_open(db, message_id)
    return send_tracking_pixel()

# When user clicks link
@app.get("/track/link/{message_id}")
def track_link(message_id: str, url: str, db=Depends(get_db)):
    EmailTracker.track_click(db, message_id, url)
    return redirect(url)

# Get campaign analytics
stats = EmailTracker.get_campaign_email_stats(db, campaign_id)
print(f"Open rate: {stats['open_rate']:.1%}")
print(f"Click rate: {stats['click_rate']:.1%}")
```

## Integration with Campaign System

The email system integrates with the existing campaign router:

```python
# In campaigns.py
from services.email_service import email_service

@router.post('/campaigns/{campaign_id}/launch')
async def launch_campaign(campaign_id: UUID, user=Depends(staff), db=Depends(get_db)):
    campaign = get_campaign(db, campaign_id)
    assignments = get_campaign_assignments(db, campaign_id)
    
    # Prepare emails
    emails = prepare_campaign_emails(campaign, assignments)
    
    # Send via email service
    results = await email_service.send_bulk_emails(
        emails=emails,
        campaign_id=str(campaign_id),
        organization_id=user.organization_id
    )
    
    # Update campaign status
    update_campaign_status(db, campaign_id, 'active')
    
    return {'campaign_id': campaign_id, 'emails_sent': results['sent']}
```

## Monitoring and Observability

### Metrics to Track

1. **Delivery Metrics**:
   - Total emails sent
   - Success/failure rates
   - Queue depth and processing time

2. **Engagement Metrics**:
   - Open rates per campaign
   - Click-through rates
   - Time to first open/click

3. **System Health**:
   - SendGrid API response times
   - Queue processing lag
   - Error rates by type

### Logging

The service includes comprehensive logging:

```python
import logging
logger = logging.getLogger(__name__)

# Service logs
logger.info(f"Email sent: {message_id} to {to_email}")
logger.warning(f"Failed to send: {error}")
logger.debug(f"Demo mode: email would be sent to {to_email}")
```

## Future Enhancements

1. **Email Templates**: Template system for reusable email designs
2. **Scheduling**: Schedule emails for future delivery
3. **Retry Logic**: Automatic retry for failed deliveries
4. **Attachments**: Support for file attachments
5. **Unsubscribe**: One-click unsubscribe functionality
6. **A/B Testing**: Split testing for email content
7. **Analytics Dashboard**: Visual analytics for email metrics
8. **Webhook Integration**: Real-time delivery and engagement webhooks

## Migration Path

To add this system to an existing PhishYou deployment:

1. Run database migrations to create tables
2. Set `SENDGRID_API_KEY` environment variable (optional)
3. Update campaign launch logic to use email service
4. Add tracking pixels and links to email templates
5. Test in demo mode before production deployment

## Support

For issues or questions:
- Check logs in demo mode first
- Verify SendGrid API key configuration
- Review database connection and migrations
- Check campaign and assignment data integrity
