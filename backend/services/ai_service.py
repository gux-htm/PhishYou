"""AI email generation service for PhishYou."""
import os
import json
from typing import Optional, Dict, Any

# Try to import OpenAI
try:
    from openai import OpenAI
    OPENAI_AVAILABLE = True
except ImportError:
    OPENAI_AVAILABLE = False
    print("ℹ️  OpenAI not installed. Install with: pip install openai")

class AIGenerator:
    """AI-powered phishing email generator."""
    
    def __init__(self):
        self.api_key = os.getenv("OPENAI_API_KEY")
        self.model = os.getenv("OPENAI_MODEL", "gpt-4")
        self.client = None
        
        if self.api_key and OPENAI_AVAILABLE:
            try:
                self.client = OpenAI(api_key=self.api_key)
                print(f"✅ OpenAI client initialized with model: {self.model}")
            except Exception as e:
                print(f"❌ OpenAI initialization failed: {e}")
                self.client = None
    
    def generate_phishing_email(self, 
                                scenario_title: str,
                                target_role: str,
                                suspicious: bool = True,
                                language: str = "en") -> Dict[str, Any]:
        """Generate a realistic phishing email using GPT-4."""
        
        if not self.client:
            return self._generate_demo_email(scenario_title, target_role, suspicious, language)
        
        prompt = f"""Generate a realistic phishing email for security training.

Scenario: {scenario_title}
Target Role: {target_role}
Type: {"Suspicious (Phishing)" if suspicious else "Legitimate (Safe)"}

Return JSON with: subject, sender, body (150-300 words)"""
        
        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": "Generate realistic phishing emails for security training. Return only JSON."},
                    {"role": "user", "content": prompt}
                ],
                response_format={"type": "json_object"},
                temperature=0.7,
                max_tokens=500
            )
            
            result = json.loads(response.choices[0].message.content)
            
            return {
                "subject": result.get("subject", "Important Update Required"),
                "sender": result.get("sender", "admin@company-security.com"),
                "body": result.get("body", "Dear Employee,"),
                "verified": True,
                "model_used": self.model
            }
            
        except Exception as e:
            print(f"❌ AI generation failed: {e}")
            return self._generate_demo_email(scenario_title, target_role, suspicious, language)
    
    def _generate_demo_email(self, scenario_title: str, target_role: str, suspicious: bool, language: str) -> Dict[str, Any]:
        """Generate demo email when AI is not available."""
        
        return {
            "subject": f"Urgent: {scenario_title}",
            "sender": "security-alert@company-verify.com",
            "body": f"""Dear {target_role},

This is a simulated phishing email for security awareness training.

Scenario: {scenario_title}

Type: {"Suspicious - Report immediately" if suspicious else "Legitimate - Safe"}

Click the link below to verify your account:
https://training.phishyou.com/verify

This email is part of your mandatory security training.

Best regards,
Security Team""",
            "verified": False,
            "model_used": "demo_mode"
        }
    
    def analyze_response(self, user_action: str, scenario: dict) -> Dict[str, Any]:
        """Analyze user's response and provide feedback."""
        
        if not self.client:
            return self._generate_demo_feedback(user_action, scenario)
        
        return self._generate_demo_feedback(user_action, scenario)
    
    def _generate_demo_feedback(self, user_action: str, scenario: dict) -> Dict[str, Any]:
        """Generate demo feedback."""
        
        return {
            "analysis": f"User action: {user_action}",
            "feedback_score": 0.8,
            "model_used": "demo_mode",
            "recommendation": "Good job! Always verify suspicious emails."
        }


# Global instance
ai_service = AIGenerator()
