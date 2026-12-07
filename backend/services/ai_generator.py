"""AI email generation and analytics service."""
import os
from typing import Optional
from openai import OpenAI
from core.database import aware, now

class AIGenerator:
    def __init__(self):
        self.api_key = os.getenv("OPENAI_API_KEY")
        self.model = os.getenv("OPENAI_MODEL", "gpt-4")
        self.client = None
        
        if self.api_key:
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
                                language: str = "en") -> dict:
        """Generate a realistic phishing email using GPT-4."""
        
        if not self.client:
            return self._generate_demo_email(scenario_title, target_role, suspicious, language)
        
        prompt = f"""You are a cybersecurity training expert. Generate a realistic phishing email for training purposes.

Scenario: {scenario_title}
Target Role: {target_role}
Type: {"Suspicious (Phishing)" if suspicious else "Legitimate (Safe)"}
Language: {language}

Generate a realistic email with:
1. Subject line
2. Sender email address (professional-looking but suspicious for phishing)
3. Email body that includes:
   - Greeting
   - Urgent/misleading content
   - Suspicious elements (if phishing)
   - Professional tone
   - 150-300 words

Format your response as JSON with: subject, sender, body"""

        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": "You are a phishing simulation expert. Generate realistic emails for security training."},
                    {"role": "user", "content": prompt}
                ],
                response_format={"type": "json_object"},
                temperature=0.7
            )
            
            import json
            email_content = json.loads(response.choices[0].message.content)
            
            return {
                "subject": email_content.get("subject", "Important Update Required"),
                "sender": email_content.get("sender", "admin@company-security.com"),
                "body": email_content.get("body", "Dear Employee,"),
                "verified": True,
                "model_used": self.model,
                "cost_estimate": 0.001  # Approximate cost
            }
            
        except Exception as e:
            print(f"❌ AI generation failed: {e}")
            return self._generate_demo_email(scenario_title, target_role, suspicious, language)
    
    def _generate_demo_email(self, scenario_title: str, target_role: str, suspicious: bool, language: str) -> dict:
        """Generate a demo email when AI is not available."""
        
        return {
            "subject": f" Urgent: {scenario_title}",
            "sender": "security-alert@company-verify.com",
            "body": f"""Dear {target_role},

This is a simulated phishing email for training purposes.

Subject: {scenario_title}

Click the link below to verify your account:
https://training.phishyou.com/verify

This email is part of your security awareness training.

Best regards,
Security Team""",
            "verified": False,
            "model_used": "demo",
            "cost_estimate": 0
        }
    
    def analyze_response(self, user_action: str, scenario: dict) -> dict:
        """Analyze user's response to phishing email and provide feedback."""
        
        if not self.client:
            return self._generate_demo_feedback(user_action, scenario)
        
        prompt = f"""Analyze the user's phishing response and provide educational feedback.

User Action: {user_action}
Scenario: {scenario.get('title', 'Unknown')}
Type: {"Suspicious (Phishing)" if scenario.get('suspicious') else "Legitimate"}

Provide feedback that includes:
1. Assessment of user's decision
2. Educational lesson
3. Recommendations for improvement
4. Positive reinforcement

Keep it concise and educational."""
        
        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": "You are a security training educator. Provide constructive feedback."},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.7
            )
            
            return {
                "analysis": response.choices[0].message.content,
                "feedback_score": 0.8 if "report" in user_action.lower() or "don't click" in user_action.lower() else 0.5,
                "model_used": self.model
            }
            
        except Exception as e:
            print(f"❌ AI analysis failed: {e}")
            return self._generate_demo_feedback(user_action, scenario)
    
    def _generate_demo_feedback(self, user_action: str, scenario: dict) -> dict:
        """Generate demo feedback when AI is not available."""
        
        return {
            "analysis": f"User action analyzed: {user_action}",
            "feedback_score": 0.8,
            "model_used": "demo",
            "recommendation": "Good job! Always verify suspicious emails with your security team."
        }

# Global instance
ai_generator = AIGenerator()
