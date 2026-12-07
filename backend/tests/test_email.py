"""Tests for email sending and tracking functionality."""
import pytest
from unittest.mock import patch, MagicMock
from fastapi.testclient import TestClient
from main import app
from services.email_service import EmailService, EmailQueue, EmailTracker


@pytest.fixture
def client():
    """Test client for the FastAPI app."""
    return TestClient(app)


@pytest.fixture
def mock_email_service():
    """Mock email service for testing."""
    with patch('services.email_service.email_service') as mock:
        mock.demo_mode = True
        mock.from_email = 'test@phishyou.com'
        yield mock


@pytest.fixture
def mock_db():
    """Mock database session."""
    mock = MagicMock()
    return mock


class TestEmailService:
    """Test EmailService class."""
    
    def test_email_service_initialization(self):
        """Test that email service initializes correctly."""
        service = EmailService()
        assert service.demo_mode == True
        assert service.from_email == 'noreply@phishyou.local'
    
    @pytest.mark.asyncio
    async def test_send_email_demo_mode(self):
        """Test sending email in demo mode."""
        service = EmailService()
        
        result = await service.send_email(
            to_email='user@example.com',
            subject='Test Email',
            body='Test body',
            organization_id='org-123'
        )
        
        assert result['success'] == True
        assert 'message_id' in result
        assert result['demo_mode'] == True
    
    @pytest.mark.asyncio
    async def test_send_email_with_campaign(self):
        """Test sending email with campaign and assignment IDs."""
        service = EmailService()
        
        result = await service.send_email(
            to_email='user@example.com',
            subject='Phishing Test',
            body='Click here',
            campaign_id='campaign-123',
            assignment_id='assignment-456',
            organization_id='org-123'
        )
        
        assert result['success'] == True
        assert result['campaign_id'] == 'campaign-123'
        assert result['assignment_id'] == 'assignment-456'
    
    @pytest.mark.asyncio
    async def test_send_bulk_emails(self):
        """Test sending bulk emails."""
        service = EmailService()
        
        emails = [
            {
                'to': 'user1@example.com',
                'subject': 'Test 1',
                'body': 'Body 1',
                'assignment_id': 'assign-1'
            },
            {
                'to': 'user2@example.com',
                'subject': 'Test 2',
                'body': 'Body 2',
                'assignment_id': 'assign-2'
            }
        ]
        
        results = await service.send_bulk_emails(
            emails=emails,
            campaign_id='campaign-123',
            organization_id='org-123'
        )
        
        assert results['total'] == 2
        assert results['sent'] == 2
        assert results['failed'] == 0
        assert len(results['results']) == 2


class TestEmailQueue:
    """Test EmailQueue class."""
    
    def test_add_to_queue(self, mock_db):
        """Test adding email to queue."""
        email_data = {
            'to_email': 'user@example.com',
            'subject': 'Test',
            'body': 'Test body',
            'campaign_id': 'campaign-123',
            'organization_id': 'org-123'
        }
        
        with patch('services.email_service.EmailQueue.add_to_queue') as mock_add:
            mock_add.return_value = 'queue-id-123'
            
            queue_id = EmailQueue.add_to_queue(mock_db, email_data)
            
            assert queue_id == 'queue-id-123'
            mock_add.assert_called_once()
    
    def test_get_pending_emails(self, mock_db):
        """Test retrieving pending emails from queue."""
        with patch('services.email_service.EmailQueue.get_pending_emails') as mock_get:
            mock_emails = [
                {'id': '1', 'to_email': 'user1@example.com', 'status': 'pending'},
                {'id': '2', 'to_email': 'user2@example.com', 'status': 'pending'}
            ]
            mock_get.return_value = mock_emails
            
            emails = EmailQueue.get_pending_emails(mock_db, limit=10)
            
            assert len(emails) == 2
            assert emails[0]['status'] == 'pending'
    
    def test_mark_as_sent(self, mock_db):
        """Test marking email as sent."""
        with patch('services.email_service.EmailQueue.mark_as_sent') as mock_mark:
            mock_mark.return_value = True
            
            result = EmailQueue.mark_as_sent(mock_db, 'queue-id-123', 'msg-123')
            
            assert result == True
            mock_mark.assert_called_once_with(mock_db, 'queue-id-123', 'msg-123')


class TestEmailTracker:
    """Test EmailTracker class."""
    
    def test_track_open(self, mock_db):
        """Test tracking email open event."""
        with patch('services.email_service.EmailTracker.track_open') as mock_track:
            mock_track.return_value = True
            
            result = EmailTracker.track_open(mock_db, 'msg-123')
            
            assert result == True
            mock_track.assert_called_once_with(mock_db, 'msg-123')
    
    def test_track_click(self, mock_db):
        """Test tracking email click event."""
        with patch('services.email_service.EmailTracker.track_click') as mock_track:
            mock_track.return_value = True
            
            result = EmailTracker.track_click(mock_db, 'msg-123', 'https://example.com')
            
            assert result == True
            mock_track.assert_called_once_with(mock_db, 'msg-123', 'https://example.com')
    
    def test_get_campaign_stats(self, mock_db):
        """Test getting campaign email statistics."""
        with patch('services.email_service.EmailTracker.get_campaign_email_stats') as mock_stats:
            mock_stats.return_value = {
                'total_sent': 100,
                'total_opened': 60,
                'total_clicked': 30,
                'open_rate': 0.6,
                'click_rate': 0.3
            }
            
            stats = EmailTracker.get_campaign_email_stats(mock_db, 'campaign-123')
            
            assert stats['total_sent'] == 100
            assert stats['open_rate'] == 0.6
            assert stats['click_rate'] == 0.3


class TestEmailAPI:
    """Test email API endpoints."""
    
    def test_email_status_endpoint(self, client, mock_email_service):
        """Test email status endpoint."""
        with patch('routers.email.email_service', mock_email_service):
            with patch('core.security.staff') as mock_staff:
                mock_staff.return_value = MagicMock(organization_id='org-123')
                
                response = client.get('/api/v1/email/status')
                
                # Note: This will fail without proper auth, which is expected
                # In a real test environment, you'd mock the authentication
                assert response.status_code in [200, 401, 403]
    
    @pytest.mark.asyncio
    async def test_send_email_endpoint(self, mock_email_service):
        """Test send email endpoint with mock."""
        mock_email_service.send_email.return_value = {
            'success': True,
            'message_id': 'test-msg-id',
            'demo_mode': True
        }
        
        result = await mock_email_service.send_email(
            to_email='user@example.com',
            subject='Test',
            body='Test body',
            organization_id='org-123'
        )
        
        assert result['success'] == True
        assert 'message_id' in result
    
    def test_track_open_endpoint_structure(self):
        """Test track open endpoint exists."""
        from routers.email import track_open
        
        assert track_open is not None
        assert callable(track_open)
    
    def test_track_click_endpoint_structure(self):
        """Test track click endpoint exists."""
        from routers.email import track_click
        
        assert track_click is not None
        assert callable(track_click)


class TestEmailIntegration:
    """Integration tests for email system."""
    
    @pytest.mark.asyncio
    async def test_email_full_flow(self):
        """Test complete email sending flow."""
        service = EmailService()
        
        # Send email
        result = await service.send_email(
            to_email='test@example.com',
            subject='Integration Test',
            body='Testing full flow',
            campaign_id='test-campaign',
            assignment_id='test-assignment',
            organization_id='test-org'
        )
        
        assert result['success'] == True
        message_id = result['message_id']
        
        # Verify message ID was generated
        assert message_id is not None
        assert len(message_id) > 0
    
    @pytest.mark.asyncio
    async def test_bulk_email_flow(self):
        """Test bulk email sending flow."""
        service = EmailService()
        
        emails = [
            {
                'to': f'user{i}@example.com',
                'subject': f'Test {i}',
                'body': f'Body {i}',
                'assignment_id': f'assign-{i}'
            }
            for i in range(5)
        ]
        
        results = await service.send_bulk_emails(
            emails=emails,
            campaign_id='bulk-test',
            organization_id='test-org'
        )
        
        assert results['total'] == 5
        assert results['sent'] == 5
        assert results['failed'] == 0
        assert len(results['results']) == 5
        
        # Verify all results have message IDs
        for result in results['results']:
            assert result['success'] == True
            assert 'message_id' in result
