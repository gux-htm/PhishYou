"""Resistance signal detection and analysis service."""
from typing import Dict, List, Any, Optional
from datetime import datetime
import re


class ResistanceDetectionService:
    """Service for detecting resistance behaviors in user interactions."""
    
    def __init__(self):
        self.fake_credential_patterns = [
            'test', 'fake', 'dummy', 'asdf', '123', 'xxx', 'aaaa', '1111',
            'password', 'qwerty', 'admin', 'user'
        ]
    
    def detect_too_fast_pattern(self, timing_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Detect if user completed simulation too fast to be genuine.
        """
        indicators = []
        
        time_to_open = timing_data.get('time_to_open_seconds', float('inf'))
        time_to_click = timing_data.get('time_to_click_seconds', float('inf'))
        form_completion_time = timing_data.get('form_completion_seconds', float('inf'))
        
        # Instant open (< 3 seconds)
        if time_to_open < 3:
            indicators.append({
                'signal': 'instant_open',
                'severity': 'high',
                'detail': f'Opened in {time_to_open:.1f}s (< 3s minimum)'
            })
        
        # No read time before click
        email_length = timing_data.get('email_length', 100)
        min_read_time = max(email_length / 50, 5)  # Rough estimate: 50 chars per second
        
        if time_to_click < min_read_time * 0.3:
            indicators.append({
                'signal': 'no_read_time',
                'severity': 'high',
                'detail': f'Clicked in {time_to_click:.1f}s (< {min_read_time:.1f}s needed)'
            })
        
        # Form submitted impossibly fast
        fields_count = timing_data.get('form_field_count', 0)
        if form_completion_time < 5 and fields_count > 2:
            indicators.append({
                'signal': 'instant_submission',
                'severity': 'high',
                'detail': 'Form submitted impossibly fast'
            })
        
        confidence = min(len(indicators) * 35, 100)
        
        return {
            'has_too_fast_pattern': len(indicators) > 0,
            'indicators': indicators,
            'confidence': confidence
        }
    
    def detect_minimal_engagement(self, interaction_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Detect minimal engagement with simulation content.
        """
        score = 0
        indicators = []
        
        mouse_count = interaction_data.get('mouse_movement_count', 0)
        scroll_distance = interaction_data.get('email_scroll_distance', 0)
        page_height = interaction_data.get('email_height', 0)
        page_visible_time = interaction_data.get('page_visible_time', 0)
        
        # No mouse movement
        if mouse_count < 10:
            score += 30
            indicators.append('No meaningful mouse interaction')
        
        # No scrolling on long email
        if scroll_distance == 0 and page_height > 1000:
            score += 25
            indicators.append('Did not scroll through content')
        
        # Minimal page visibility
        if page_visible_time < 10:
            score += 20
            indicators.append('Page barely visible (background tab?)')
        
        # No hover on key elements
        if not interaction_data.get('hovered_on_sender'):
            score += 15
            indicators.append('Did not examine sender details')
        
        # Clicked first link only
        if interaction_data.get('clicked_first_link_only'):
            score += 20
            indicators.append('Clicked first link without exploration')
        
        engagement_score = 100 - score
        
        return {
            'has_minimal_engagement': score >= 50,
            'engagement_score': engagement_score,
            'indicators': indicators,
            'score': score
        }
    
    def detect_fake_credentials(self, form_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Detect obviously fake or nonsensical credentials.
        """
        indicators = []
        
        username = form_data.get('username', '').lower()
        password = form_data.get('password', '').lower()
        
        # Check username
        if username:
            if any(pattern in username for pattern in self.fake_credential_patterns):
                indicators.append('Obvious fake username')
            
            if len(set(username)) == 1:  # All same character
                indicators.append('Repetitive username pattern')
            
            if username in ['aaaa', '1111', 'xxxx']:
                indicators.append('Keyboard mashing username')
        
        # Check password
        if password:
            if any(pattern in password for pattern in self.fake_credential_patterns):
                indicators.append('Obvious fake password')
            
            if len(password) < 3:
                indicators.append('Unrealistically short password')
            
            if len(set(password)) == 1:
                indicators.append('Repetitive password pattern')
        
        # Check if username == password
        if username and password and username == password:
            indicators.append('Username and password identical')
        
        confidence = min(len(indicators) * 30, 100)
        
        return {
            'appears_fake': len(indicators) > 0,
            'fake_indicators': indicators,
            'confidence': confidence
        }
    
    def detect_fail_fast_pattern(self, user_history: List[Dict[str, Any]]) -> Dict[str, Any]:
        """
        Detect consistent pattern of failing simulations very quickly.
        """
        if len(user_history) < 3:
            return {'insufficient_data': True}
        
        fast_failures = [
            sim for sim in user_history
            if sim.get('failed') and sim.get('total_time_seconds', float('inf')) < 60
        ]
        
        fast_fail_rate = len(fast_failures) / len(user_history)
        avg_failure_time = sum(s['total_time_seconds'] for s in fast_failures) / len(fast_failures) if fast_failures else 0
        
        return {
            'has_fail_fast_pattern': fast_fail_rate > 0.7,
            'fast_fail_rate': fast_fail_rate,
            'fast_failure_count': len(fast_failures),
            'avg_failure_time': avg_failure_time,
            'interpretation': 'User may be deliberately failing quickly' if fast_fail_rate > 0.7 else 'Normal variation'
        }
    
    def analyze_feedback_sentiment(self, feedback_text: Optional[str]) -> Dict[str, Any]:
        """
        Analyze user feedback for resistance sentiment.
        """
        if not feedback_text:
            return {'no_feedback': True}
        
        # Resistance keywords by category
        resistance_indicators = {
            'protest': ['waste of time', 'pointless', 'useless', 'annoying', 'stupid'],
            'fatigue': ['tired of', 'too many', 'again', 'another one', 'sick of'],
            'cynicism': ['obviously fake', 'too easy', 'unrealistic', 'never happen'],
            'helplessness': ['impossible', 'cant tell', 'too hard', 'give up', 'cant avoid'],
            'gaming': ['got me again', 'you win', 'failed on purpose', 'wanted to fail']
        }
        
        detected_sentiments = []
        text_lower = feedback_text.lower()
        
        for category, keywords in resistance_indicators.items():
            matches = [kw for kw in keywords if kw in text_lower]
            if matches:
                severity = len(matches) * 20  # Simple severity calculation
                detected_sentiments.append({
                    'category': category,
                    'matched_phrases': matches,
                    'severity': min(severity, 100)
                })
        
        has_resistance_sentiment = len(detected_sentiments) > 0
        resistance_score = sum(s['severity'] for s in detected_sentiments)
        
        return {
            'has_resistance_sentiment': has_resistance_sentiment,
            'sentiment_categories': detected_sentiments,
            'overall_sentiment': 'negative' if has_resistance_sentiment else 'neutral',
            'resistance_score': min(resistance_score, 100)
        }
    
    def calculate_resistance_score(
        self,
        timing_data: Dict[str, Any],
        interaction_data: Dict[str, Any],
        form_data: Dict[str, Any],
        user_history: Optional[List[Dict[str, Any]]] = None,
        feedback: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Calculate overall resistance likelihood score.
        
        Returns:
            {
                'resistance_score': int (0-100),
                'resistance_level': str (low, medium, high),
                'shows_resistance': bool,
                'contributing_factors': List[str],
                'recommendation': str,
                'confidence': float
            }
        """
        score = 0
        contributing_factors = []
        
        # Temporal signals (25% weight)
        too_fast = self.detect_too_fast_pattern(timing_data)
        if too_fast['has_too_fast_pattern']:
            score += 25
            contributing_factors.append(f"Too fast pattern (confidence: {too_fast['confidence']}%)")
        
        # Interaction signals (25% weight)
        minimal = self.detect_minimal_engagement(interaction_data)
        if minimal['has_minimal_engagement']:
            score += 25
            contributing_factors.append(f"Minimal engagement (score: {minimal['engagement_score']}/100)")
        
        # Data quality signals (20% weight)
        fake_creds = self.detect_fake_credentials(form_data)
        if fake_creds['appears_fake']:
            score += 20
            contributing_factors.append("Fake credentials detected")
        
        # Historical signals (20% weight)
        if user_history:
            fail_fast = self.detect_fail_fast_pattern(user_history)
            if not fail_fast.get('insufficient_data') and fail_fast['has_fail_fast_pattern']:
                score += 20
                contributing_factors.append(f"Fail fast pattern ({fail_fast['fast_fail_rate']:.0%} rate)")
        
        # Sentiment signals (10% weight)
        if feedback:
            sentiment = self.analyze_feedback_sentiment(feedback)
            if sentiment.get('has_resistance_sentiment'):
                score += 10
                contributing_factors.append("Negative feedback sentiment")
        
        # Classify resistance level
        if score >= 70:
            level = 'high'
            recommendation = 'Likely deliberate resistance. Consider individual intervention.'
        elif score >= 40:
            level = 'medium'
            recommendation = 'Possible resistance or disengagement. Monitor and provide support.'
        else:
            level = 'low'
            recommendation = 'Normal behavior or genuine mistake.'
        
        # Calculate confidence based on number of factors
        confidence = min(len(contributing_factors) * 0.2 + 0.4, 1.0)
        
        return {
            'resistance_score': score,
            'resistance_level': level,
            'shows_resistance': score >= 40,
            'contributing_factors': contributing_factors,
            'recommendation': recommendation,
            'confidence': confidence,
            'detailed_analysis': {
                'temporal_analysis': too_fast,
                'interaction_analysis': minimal,
                'credential_analysis': fake_creds,
                'historical_analysis': self.detect_fail_fast_pattern(user_history) if user_history else None,
                'sentiment_analysis': self.analyze_feedback_sentiment(feedback) if feedback else None
            }
        }
    
    def get_intervention_recommendation(self, resistance_analysis: Dict[str, Any]) -> Dict[str, Any]:
        """
        Get specific intervention recommendations based on resistance analysis.
        """
        level = resistance_analysis['resistance_level']
        factors = resistance_analysis['contributing_factors']
        
        interventions = {
            'immediate_actions': [],
            'long_term_changes': [],
            'priority': 'low'
        }
        
        if level == 'high':
            interventions['immediate_actions'] = [
                'Schedule one-on-one conversation with manager',
                'Understand root cause of resistance',
                'Address concerns about training approach'
            ]
            interventions['long_term_changes'] = [
                'Reduce simulation frequency',
                'Improve simulation realism',
                'Provide more engaging training content'
            ]
            interventions['priority'] = 'high'
        
        elif level == 'medium':
            interventions['immediate_actions'] = [
                'Send personalized reminder of training importance',
                'Provide success stories from peers',
                'Offer flexible training schedule'
            ]
            interventions['long_term_changes'] = [
                'Make training more relevant to role',
                'Gamify engagement',
                'Provide immediate feedback and recognition'
            ]
            interventions['priority'] = 'medium'
        
        else:
            interventions['immediate_actions'] = [
                'Continue normal training progression'
            ]
            interventions['long_term_changes'] = [
                'Monitor for pattern changes'
            ]
            interventions['priority'] = 'low'
        
        return interventions


# Singleton instance
resistance_detection_service = ResistanceDetectionService()
