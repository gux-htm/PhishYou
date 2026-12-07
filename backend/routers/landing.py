"""Landing page and simulation interaction endpoints."""
from fastapi import APIRouter, Depends, HTTPException, Request, Response
from fastapi.responses import HTMLResponse, RedirectResponse
from pydantic import BaseModel
from typing import Optional, Dict, Any
from core.database import get_db
import uuid

router = APIRouter(tags=['Landing'])


class SubmissionData(BaseModel):
    sessionId: str
    messageId: str
    assignmentId: Optional[str] = None
    formData: Dict[str, Any]
    timingData: Optional[Dict[str, Any]] = None


@router.get('/land', response_class=HTMLResponse)
async def landing_page(
    sid: str,  # session ID
    mid: str,  # message ID
    aid: Optional[str] = None,  # assignment ID
    db=Depends(get_db)
):
    """
    Serve dynamic phishing simulation landing page.
    
    Parameters:
    - sid: Session ID for tracking
    - mid: Message ID from email
    - aid: Assignment ID (optional)
    """
    # TODO: Implement landing page rendering
    # 1. Look up scenario from message_id
    # 2. Render appropriate template
    # 3. Inject tracking scripts
    # 4. Log page view
    
    # For now, return a placeholder
    html_content = f"""
    <!DOCTYPE html>
    <html>
    <head>
        <title>Secure Login</title>
        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
        <style>
            body {{
                font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Oxygen, Ubuntu, Cantarell, sans-serif;
                display: flex;
                justify-content: center;
                align-items: center;
                min-height: 100vh;
                margin: 0;
                background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            }}
            .container {{
                background: white;
                padding: 2rem;
                border-radius: 10px;
                box-shadow: 0 10px 25px rgba(0,0,0,0.2);
                width: 100%;
                max-width: 400px;
            }}
            h1 {{
                margin: 0 0 1.5rem 0;
                font-size: 1.5rem;
                color: #333;
            }}
            .form-group {{
                margin-bottom: 1rem;
            }}
            label {{
                display: block;
                margin-bottom: 0.5rem;
                color: #555;
                font-weight: 500;
            }}
            input {{
                width: 100%;
                padding: 0.75rem;
                border: 1px solid #ddd;
                border-radius: 5px;
                font-size: 1rem;
                box-sizing: border-box;
            }}
            input:focus {{
                outline: none;
                border-color: #667eea;
            }}
            button {{
                width: 100%;
                padding: 0.75rem;
                background: #667eea;
                color: white;
                border: none;
                border-radius: 5px;
                font-size: 1rem;
                font-weight: 600;
                cursor: pointer;
                margin-top: 1rem;
            }}
            button:hover {{
                background: #5568d3;
            }}
            .footer {{
                margin-top: 1.5rem;
                text-align: center;
                font-size: 0.75rem;
                color: #999;
            }}
        </style>
    </head>
    <body>
        <div class="container">
            <h1>🔒 Secure Login</h1>
            <form id="loginForm" action="/simulate/submit" method="POST">
                <input type="hidden" name="sessionId" value="{sid}">
                <input type="hidden" name="messageId" value="{mid}">
                <input type="hidden" name="assignmentId" value="{aid or ''}">
                
                <div class="form-group">
                    <label for="email">Email Address</label>
                    <input type="email" id="email" name="email" required>
                </div>
                
                <div class="form-group">
                    <label for="password">Password</label>
                    <input type="password" id="password" name="password" required>
                </div>
                
                <button type="submit">Sign In</button>
            </form>
            
            <div class="footer">
                This is a security awareness simulation.
            </div>
        </div>
        
        <script>
            // Basic timing tracker
            const pageLoadTime = Date.now();
            const events = [];
            
            // Track form interactions
            document.querySelectorAll('input').forEach(input => {{
                input.addEventListener('focus', () => {{
                    events.push({{
                        type: 'field_focus',
                        field: input.name,
                        timestamp: Date.now(),
                        timeFromLoad: Date.now() - pageLoadTime
                    }});
                }});
                
                input.addEventListener('blur', () => {{
                    events.push({{
                        type: 'field_blur',
                        field: input.name,
                        timestamp: Date.now(),
                        timeFromLoad: Date.now() - pageLoadTime
                    }});
                }});
            }});
            
            // Send timing data before form submit
            document.getElementById('loginForm').addEventListener('submit', function(e) {{
                e.preventDefault();
                
                const timingData = {{
                    sessionId: '{sid}',
                    messageId: '{mid}',
                    pageLoadTime: pageLoadTime,
                    events: events,
                    pageDwellTime: Date.now() - pageLoadTime
                }};
                
                // Send timing data via beacon
                navigator.sendBeacon('/api/v1/tracking/timing', JSON.stringify(timingData));
                
                // Submit form after short delay
                setTimeout(() => this.submit(), 100);
            }});
        </script>
    </body>
    </html>
    """
    
    return HTMLResponse(content=html_content)


@router.post('/simulate/submit')
async def submit_simulation(
    request: Request,
    db=Depends(get_db)
):
    """
    Handle form submission from phishing simulation landing page.
    """
    # Get form data
    form_data = await request.form()
    
    session_id = form_data.get('sessionId')
    message_id = form_data.get('messageId')
    assignment_id = form_data.get('assignmentId')
    
    # TODO: Implement submission handling
    # 1. Store form data (anonymized/hashed)
    # 2. Update assignment status to 'failed'
    # 3. Trigger resistance detection
    # 4. Trigger timing analysis
    # 5. Assign remedial training if needed
    
    # For now, redirect to education page
    return RedirectResponse(
        url=f'/simulate/educate?sid={session_id}&result=failed',
        status_code=303
    )


@router.get('/simulate/educate', response_class=HTMLResponse)
async def education_page(
    sid: str,
    result: str,
    db=Depends(get_db)
):
    """
    Show educational page after user interacts with simulation.
    """
    html_content = """
    <!DOCTYPE html>
    <html>
    <head>
        <title>Security Awareness</title>
        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
        <style>
            body {
                font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
                display: flex;
                justify-content: center;
                align-items: center;
                min-height: 100vh;
                margin: 0;
                background: linear-gradient(135deg, #f093fb 0%, #f5576c 100%);
            }
            .container {
                background: white;
                padding: 2rem;
                border-radius: 10px;
                box-shadow: 0 10px 25px rgba(0,0,0,0.2);
                width: 100%;
                max-width: 600px;
            }
            h1 {
                margin: 0 0 1rem 0;
                font-size: 1.75rem;
                color: #d32f2f;
            }
            .icon {
                font-size: 4rem;
                text-align: center;
                margin-bottom: 1rem;
            }
            p {
                line-height: 1.6;
                color: #555;
                margin-bottom: 1rem;
            }
            .warning-box {
                background: #fff3cd;
                border-left: 4px solid #ffc107;
                padding: 1rem;
                margin: 1.5rem 0;
            }
            .info-box {
                background: #e3f2fd;
                border-left: 4px solid #2196f3;
                padding: 1rem;
                margin: 1.5rem 0;
            }
            ul {
                margin: 0.5rem 0;
                padding-left: 1.5rem;
            }
            li {
                margin-bottom: 0.5rem;
                color: #555;
            }
            .btn {
                display: inline-block;
                padding: 0.75rem 1.5rem;
                background: #2196f3;
                color: white;
                text-decoration: none;
                border-radius: 5px;
                font-weight: 600;
                margin-top: 1rem;
            }
            .btn:hover {
                background: #1976d2;
            }
        </style>
    </head>
    <body>
        <div class="container">
            <div class="icon">⚠️</div>
            <h1>This Was a Phishing Simulation</h1>
            
            <p>
                You just interacted with a simulated phishing attack. This was a 
                <strong>training exercise</strong> designed to help you recognize 
                and avoid real phishing attempts.
            </p>
            
            <div class="warning-box">
                <strong>⚠️ What You Should Have Noticed:</strong>
                <ul>
                    <li>Always verify the sender's email address</li>
                    <li>Check the URL before entering credentials</li>
                    <li>Look for security indicators (HTTPS, padlock icon)</li>
                    <li>Be suspicious of urgent requests</li>
                </ul>
            </div>
            
            <div class="info-box">
                <strong>📚 What Happens Next:</strong>
                <ul>
                    <li>Your response has been recorded for training purposes</li>
                    <li>No actual credentials were captured</li>
                    <li>You may receive additional security awareness training</li>
                    <li>Use this as a learning opportunity</li>
                </ul>
            </div>
            
            <p>
                <strong>Remember:</strong> Real attackers use similar techniques. 
                Always verify before clicking links or entering sensitive information.
            </p>
            
            <a href="/dashboard" class="btn">Return to Dashboard</a>
        </div>
    </body>
    </html>
    """
    
    return HTMLResponse(content=html_content)


@router.get('/simulate/report')
async def report_suspicious(
    sid: str,
    mid: str,
    db=Depends(get_db)
):
    """
    Handle user reporting the email as suspicious (correct action).
    """
    # TODO: Implement suspicious reporting
    # 1. Mark assignment as 'passed' (user correctly identified phishing)
    # 2. Log the report action
    # 3. Update user score positively
    
    return RedirectResponse(
        url=f'/simulate/educate?sid={sid}&result=passed',
        status_code=303
    )


@router.get('/track/pixel/{message_id}.png')
async def tracking_pixel(
    message_id: str,
    request: Request,
    db=Depends(get_db)
):
    """
    Serve 1x1 transparent tracking pixel for email opens.
    """
    # TODO: Log email open event
    # This would call EmailTracker.track_open()
    
    # Return 1x1 transparent PNG
    pixel_data = bytes([
        0x89, 0x50, 0x4E, 0x47, 0x0D, 0x0A, 0x1A, 0x0A,
        0x00, 0x00, 0x00, 0x0D, 0x49, 0x48, 0x44, 0x52,
        0x00, 0x00, 0x00, 0x01, 0x00, 0x00, 0x00, 0x01,
        0x08, 0x06, 0x00, 0x00, 0x00, 0x1F, 0x15, 0xC4,
        0x89, 0x00, 0x00, 0x00, 0x0A, 0x49, 0x44, 0x41,
        0x54, 0x78, 0x9C, 0x63, 0x00, 0x01, 0x00, 0x00,
        0x05, 0x00, 0x01, 0x0D, 0x0A, 0x2D, 0xB4, 0x00,
        0x00, 0x00, 0x00, 0x49, 0x45, 0x4E, 0x44, 0xAE,
        0x42, 0x60, 0x82
    ])
    
    return Response(
        content=pixel_data,
        media_type='image/png',
        headers={
            'Cache-Control': 'no-cache, no-store, must-revalidate',
            'Pragma': 'no-cache',
            'Expires': '0'
        }
    )
