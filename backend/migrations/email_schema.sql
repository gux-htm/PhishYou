-- Email System Database Schema
-- This file contains the SQL schema for the email queue and tracking system
-- To be converted to Alembic migration

-- Email Queue Table
-- Stores emails to be sent and tracks their delivery status
CREATE TABLE IF NOT EXISTS email_queue (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    to_email VARCHAR(255) NOT NULL,
    from_email VARCHAR(255),
    subject VARCHAR(500) NOT NULL,
    body TEXT NOT NULL,
    campaign_id UUID REFERENCES campaigns(id) ON DELETE SET NULL,
    assignment_id UUID,
    organization_id UUID NOT NULL REFERENCES organizations(id) ON DELETE CASCADE,
    status VARCHAR(50) DEFAULT 'pending' CHECK (status IN ('pending', 'sent', 'failed', 'cancelled')),
    message_id VARCHAR(255) UNIQUE,
    error_message TEXT,
    retry_count INT DEFAULT 0,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    sent_at TIMESTAMP WITH TIME ZONE,
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

-- Indexes for email_queue
CREATE INDEX idx_email_queue_status ON email_queue(status);
CREATE INDEX idx_email_queue_campaign ON email_queue(campaign_id);
CREATE INDEX idx_email_queue_organization ON email_queue(organization_id);
CREATE INDEX idx_email_queue_message_id ON email_queue(message_id);
CREATE INDEX idx_email_queue_created_at ON email_queue(created_at);

-- Email Tracking Table
-- Stores email engagement events (opens, clicks)
CREATE TABLE IF NOT EXISTS email_tracking (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    message_id VARCHAR(255) NOT NULL,
    campaign_id UUID REFERENCES campaigns(id) ON DELETE SET NULL,
    assignment_id UUID,
    event_type VARCHAR(50) NOT NULL CHECK (event_type IN ('sent', 'delivered', 'opened', 'clicked', 'bounced', 'failed')),
    event_data JSONB,
    url VARCHAR(1000),
    ip_address VARCHAR(45),
    user_agent TEXT,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

-- Indexes for email_tracking
CREATE INDEX idx_email_tracking_message_id ON email_tracking(message_id);
CREATE INDEX idx_email_tracking_campaign ON email_tracking(campaign_id);
CREATE INDEX idx_email_tracking_event_type ON email_tracking(event_type);
CREATE INDEX idx_email_tracking_created_at ON email_tracking(created_at);
CREATE INDEX idx_email_tracking_assignment ON email_tracking(assignment_id);

-- Comments for documentation
COMMENT ON TABLE email_queue IS 'Queue of emails to be sent for phishing campaigns';
COMMENT ON TABLE email_tracking IS 'Tracking events for sent emails (opens, clicks, etc.)';

COMMENT ON COLUMN email_queue.status IS 'Status: pending, sent, failed, cancelled';
COMMENT ON COLUMN email_queue.retry_count IS 'Number of retry attempts for failed emails';
COMMENT ON COLUMN email_tracking.event_type IS 'Event type: sent, delivered, opened, clicked, bounced, failed';
COMMENT ON COLUMN email_tracking.event_data IS 'Additional event data in JSON format';

-- Trigger to update updated_at timestamp
CREATE OR REPLACE FUNCTION update_email_queue_updated_at()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = CURRENT_TIMESTAMP;
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

CREATE TRIGGER email_queue_updated_at
    BEFORE UPDATE ON email_queue
    FOR EACH ROW
    EXECUTE FUNCTION update_email_queue_updated_at();

-- View for email campaign statistics
CREATE OR REPLACE VIEW email_campaign_stats AS
SELECT 
    eq.campaign_id,
    COUNT(DISTINCT eq.id) as total_sent,
    COUNT(DISTINCT CASE WHEN eq.status = 'sent' THEN eq.id END) as successfully_sent,
    COUNT(DISTINCT CASE WHEN eq.status = 'failed' THEN eq.id END) as failed,
    COUNT(DISTINCT CASE WHEN et.event_type = 'opened' THEN et.message_id END) as total_opened,
    COUNT(DISTINCT CASE WHEN et.event_type = 'clicked' THEN et.message_id END) as total_clicked,
    ROUND(
        COUNT(DISTINCT CASE WHEN et.event_type = 'opened' THEN et.message_id END)::NUMERIC / 
        NULLIF(COUNT(DISTINCT eq.id), 0), 
        4
    ) as open_rate,
    ROUND(
        COUNT(DISTINCT CASE WHEN et.event_type = 'clicked' THEN et.message_id END)::NUMERIC / 
        NULLIF(COUNT(DISTINCT eq.id), 0), 
        4
    ) as click_rate,
    MIN(eq.created_at) as first_sent_at,
    MAX(eq.sent_at) as last_sent_at
FROM email_queue eq
LEFT JOIN email_tracking et ON eq.message_id = et.message_id
WHERE eq.campaign_id IS NOT NULL
GROUP BY eq.campaign_id;

COMMENT ON VIEW email_campaign_stats IS 'Aggregated email statistics per campaign';

-- Sample queries for email analytics

-- Get pending emails ready to send
-- SELECT * FROM email_queue WHERE status = 'pending' ORDER BY created_at LIMIT 100;

-- Get failed emails that can be retried
-- SELECT * FROM email_queue WHERE status = 'failed' AND retry_count < 3 ORDER BY created_at;

-- Get campaign email performance
-- SELECT * FROM email_campaign_stats WHERE campaign_id = 'your-campaign-id';

-- Get detailed tracking for a specific email
-- SELECT 
--     eq.to_email,
--     eq.subject,
--     eq.sent_at,
--     et.event_type,
--     et.created_at as event_time,
--     et.url as clicked_url
-- FROM email_queue eq
-- LEFT JOIN email_tracking et ON eq.message_id = et.message_id
-- WHERE eq.message_id = 'your-message-id'
-- ORDER BY et.created_at;

-- Get users who opened but didn't click (suspicious awareness)
-- SELECT DISTINCT
--     eq.assignment_id,
--     eq.to_email
-- FROM email_queue eq
-- JOIN email_tracking et_open ON eq.message_id = et_open.message_id AND et_open.event_type = 'opened'
-- LEFT JOIN email_tracking et_click ON eq.message_id = et_click.message_id AND et_click.event_type = 'clicked'
-- WHERE eq.campaign_id = 'your-campaign-id'
--   AND et_click.id IS NULL;
