# Resistance Signals Detection Specification

**Document Version:** 1.0  
**Last Updated:** January 2025  
**Status:** Specification Complete

---

## Overview

Resistance signals are behavioral indicators that suggest users are actively resisting or deliberately failing phishing simulations. This can undermine training effectiveness and corrupt analytics data.

## Purpose

Detect when users are:
- Deliberately clicking to "get it over with"
- Intentionally failing to avoid future simulations
- Gaming the system to appear more vulnerable
- Protesting mandatory security training
- Demonstrating learned helplessness or cynicism

---

## Types of Resistance Behaviors

### 1. Active Resistance (Deliberate Failure)

**Characteristics:**
- Intentionally clicking phishing links
- Purposely entering fake credentials
- Speed-running through simulation
- Minimal interaction before failure

**Motivation:**
- Avoid future simulations ("fail fast to opt out")
- Protest mandatory training
- Save time by failing quickly
- Belief that training is pointless

### 2. Passive Resistance (Minimal Engagement)

**Characteristics:**
- Opening emails but not reading
- Clicking links without assessment
- Submitting forms with minimal data
- Background tab while doing other work

**Motivation:**
- Compliance fatigue
- Low perceived threat
- Distrust of organization
- Busy schedule priorities

### 3. Gaming Behavior (Manipulation)

**Characteristics:**
- Intentionally failing to appear vulnerable
- Strategic pattern of pass/fail
- Creating "teachable moment" for manager
- Testing detection capabilities

**Motivation:**
- Secure training budget/resources
- Prove need for security tools
- Demonstrate organizational vulnerability
- Intellectual curiosity about detection

### 4. Learned Helplessness

**Characteristics:**
- Resigned acceptance of "inevitable" failure
- No attempt to verify legitimacy
- Fatalistic comments in feedback
- Decreased vigilance over time

**Motivation:**
- Repeated failure despite effort
- Belief that phishing is undetectable
- Overwhelming volume of threats
- Lack of confidence in abilities

---

## Detection Signals

### Signal 1: Temporal Patterns

#### Too Fast to Be Genuine
```python
def detect_too_fast_pattern(timing_data):
    """
    User completes simulation faster than physically possible to read content.
    """
    indicators = []
    
    # Email subject + preview requires minimum 3 seconds to read
    if timing_data.time_to_open < 3:
        indicators.append({
            'signal': 'instant_open',
            'severity': 'high',
            'detail': f'Opened in {timing_data.time_to_open}s (< 3s minimum)'
        })
    
    # Email body requires minimum reading time based on length
    min_read_time = estimate_min_read_time(timing_data.email_length)
    if timing_data.time_to_click < min_read_time * 0.3:  # Less than 30% of minimum
        indicators.append({
            'signal': 'no_read_time',
            'severity': 'high',
            'detail': f'Clicked in {timing_data.time_to_click}s (< {min_read_time}s needed)'
        })
    
    # Form submission faster than filling is possible
    if timing_data.form_completion_time < 5 and timing_data.fields_count > 2:
        indicators.append({
            'signal': 'instant_submission',
            'severity': 'high',
            'detail': 'Form submitted impossibly fast'
        })
    
    return {
        'has_too_fast_pattern': len(indicators) > 0,
        'indicators': indicators,
        'confidence': calculate_confidence(indicators)
    }
```

#### Consistent "Fail Fast" Pattern
```python
def detect_fail_fast_pattern(user_history):
    """
    User consistently fails simulations very quickly.
    """
    if len(user_history.simulations) < 3:
        return {'insufficient_data': True}
    
    fast_failures = []
    for sim in user_history.simulations:
        if sim.failed and sim.total_time < 60:  # Failed in under 1 minute
            fast_failures.append(sim)
    
    fast_fail_rate = len(fast_failures) / len(user_history.simulations)
    
    return {
        'has_fail_fast_pattern': fast_fail_rate > 0.7,  # 70%+ are fast fails
        'fast_fail_rate': fast_fail_rate,
        'fast_failure_count': len(fast_failures),
        'avg_failure_time': calculate_avg_time(fast_failures),
        'interpretation': 'User may be deliberately failing quickly'
    }
```

### Signal 2: Interaction Patterns

#### Minimal Engagement
```python
def detect_minimal_engagement(interaction_data):
    """
    User shows minimal interaction with simulation content.
    """
    score = 0
    indicators = []
    
    # No mouse movement detected
    if interaction_data.mouse_movement_count < 10:
        score += 30
        indicators.append('No meaningful mouse interaction')
    
    # No scrolling on long email
    if interaction_data.email_scroll_distance == 0 and interaction_data.email_height > 1000:
        score += 25
        indicators.append('Did not scroll through content')
    
    # No hover on suspicious elements
    if not interaction_data.hovered_on_sender:
        score += 15
        indicators.append('Did not examine sender details')
    
    # Clicked first link without exploring
    if interaction_data.clicked_first_link_only:
        score += 20
        indicators.append('Clicked first link without exploration')
    
    # Minimal page visibility time
    if interaction_data.page_visible_time < 10:
        score += 20
        indicators.append('Page barely visible (background tab?)')
    
    return {
        'has_minimal_engagement': score >= 50,
        'engagement_score': 100 - score,  # Inverse for reporting
        'indicators': indicators
    }
```

#### No Verification Attempts
```python
def detect_no_verification(interaction_data):
    """
    User makes no attempt to verify email/link legitimacy.
    """
    verification_actions = [
        interaction_data.hovered_on_sender,
        interaction_data.hovered_on_url,
        interaction_data.clicked_sender_details,
        interaction_data.right_clicked_link,
        interaction_data.navigated_back,
        interaction_data.opened_new_tab
    ]
    
    verification_count = sum(1 for action in verification_actions if action)
    
    return {
        'performed_verification': verification_count > 0,
        'verification_count': verification_count,
        'verification_actions': get_actions_performed(verification_actions),
        'interpretation': 'No verification attempted' if verification_count == 0 else 'Some verification performed'
    }
```

### Signal 3: Data Quality

#### Obviously Fake Credentials
```python
def detect_fake_credentials(form_data):
    """
    User enters obviously fake or nonsensical credentials.
    """
    indicators = []
    
    # Check username/email
    if form_data.username:
        if form_data.username.lower() in ['test', 'fake', 'dummy', 'asdf', '123', 'xxx']:
            indicators.append('Obvious fake username')
        
        if len(set(form_data.username)) == 1:  # All same character
            indicators.append('Repetitive username pattern')
        
        if form_data.username == 'aaaa' or form_data.username == '1111':
            indicators.append('Keyboard mashing username')
    
    # Check password
    if form_data.password:
        if form_data.password.lower() in ['password', 'fake', 'test', '123', 'asdf']:
            indicators.append('Obvious fake password')
        
        if len(form_data.password) < 3:
            indicators.append('Unrealistically short password')
        
        if len(set(form_data.password)) == 1:
            indicators.append('Repetitive password pattern')
    
    # Check if username == password
    if form_data.username and form_data.password:
        if form_data.username == form_data.password:
            indicators.append('Username and password identical')
    
    return {
        'appears_fake': len(indicators) > 0,
        'fake_indicators': indicators,
        'confidence': min(len(indicators) * 30, 100)
    }
```

#### Inconsistent Data Entry
```python
def detect_inconsistent_data(form_data, user_profile):
    """
    Entered data inconsistent with user's real profile.
    """
    inconsistencies = []
    
    # Email doesn't match user's actual email pattern
    if form_data.email and user_profile.email:
        if not emails_similar(form_data.email, user_profile.email):
            inconsistencies.append({
                'field': 'email',
                'detail': 'Entered email different from actual email'
            })
    
    # Name doesn't match
    if form_data.name and user_profile.name:
        if not names_similar(form_data.name, user_profile.name):
            inconsistencies.append({
                'field': 'name',
                'detail': 'Entered name different from actual name'
            })
    
    # Department doesn't match
    if form_data.department and user_profile.department:
        if form_data.department != user_profile.department:
            inconsistencies.append({
                'field': 'department',
                'detail': 'Wrong department entered'
            })
    
    return {
        'has_inconsistencies': len(inconsistencies) > 0,
        'inconsistency_count': len(inconsistencies),
        'inconsistencies': inconsistencies,
        'interpretation': 'User knowingly entered fake information'
    }
```

### Signal 4: Historical Context

#### Declining Performance
```python
def detect_declining_performance(user_history):
    """
    User performance degrading over time (possible fatigue/resistance).
    """
    if len(user_history.simulations) < 5:
        return {'insufficient_data': True}
    
    # Split history into early and recent
    early_sims = user_history.simulations[:len(user_history.simulations)//2]
    recent_sims = user_history.simulations[len(user_history.simulations)//2:]
    
    early_pass_rate = sum(1 for s in early_sims if s.passed) / len(early_sims)
    recent_pass_rate = sum(1 for s in recent_sims if s.passed) / len(recent_sims)
    
    decline = early_pass_rate - recent_pass_rate
    
    return {
        'performance_declining': decline > 0.3,  # 30% decline
        'early_pass_rate': early_pass_rate,
        'recent_pass_rate': recent_pass_rate,
        'decline_magnitude': decline,
        'interpretation': 'Possible training fatigue or resistance development'
    }
```

#### Pattern Change After Consequence
```python
def detect_post_consequence_pattern_change(user_history):
    """
    User behavior changes after receiving training or consequences.
    """
    # Find consequence events (mandatory training, manager notification, etc.)
    consequence_events = [e for e in user_history.events if e.type == 'consequence']
    
    if not consequence_events:
        return {'no_consequences': True}
    
    patterns = []
    for consequence in consequence_events:
        before_sims = get_simulations_before(user_history, consequence.date)
        after_sims = get_simulations_after(user_history, consequence.date, days=30)
        
        if len(before_sims) < 2 or len(after_sims) < 2:
            continue
        
        before_avg_time = calculate_avg_time(before_sims)
        after_avg_time = calculate_avg_time(after_sims)
        
        before_fail_rate = calculate_fail_rate(before_sims)
        after_fail_rate = calculate_fail_rate(after_sims)
        
        patterns.append({
            'consequence_type': consequence.type,
            'consequence_date': consequence.date,
            'time_change': after_avg_time - before_avg_time,
            'fail_rate_change': after_fail_rate - before_fail_rate,
            'interpretation': classify_pattern_change(after_avg_time, after_fail_rate, before_avg_time, before_fail_rate)
        })
    
    return {
        'has_pattern_changes': len(patterns) > 0,
        'patterns': patterns
    }
```

### Signal 5: Sentiment and Feedback

#### Negative Feedback Analysis
```python
def analyze_feedback_sentiment(feedback_text):
    """
    Analyze user feedback for resistance sentiment.
    """
    if not feedback_text:
        return {'no_feedback': True}
    
    # Resistance keywords and phrases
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
            detected_sentiments.append({
                'category': category,
                'matched_phrases': matches,
                'severity': calculate_sentiment_severity(matches, text_lower)
            })
    
    # Overall sentiment
    has_resistance_sentiment = len(detected_sentiments) > 0
    
    return {
        'has_resistance_sentiment': has_resistance_sentiment,
        'sentiment_categories': detected_sentiments,
        'overall_sentiment': 'negative' if has_resistance_sentiment else 'neutral',
        'resistance_score': sum(s['severity'] for s in detected_sentiments)
    }
```

### Signal 6: Organizational Context

#### Peer Influence
```python
def detect_peer_influence(user, organization_data):
    """
    Check if user's department/team shows collective resistance patterns.
    """
    user_department = user.department
    department_users = get_department_users(organization_data, user_department)
    
    # Calculate department resistance rate
    resistance_count = sum(1 for u in department_users if u.shows_resistance)
    resistance_rate = resistance_count / len(department_users)
    
    # Check for clustered resistance (same time period)
    recent_resistance_dates = [
        u.last_resistance_date for u in department_users 
        if u.shows_resistance and u.last_resistance_date
    ]
    
    # If multiple people in same department resistant around same time
    date_clustering = analyze_date_clustering(recent_resistance_dates)
    
    return {
        'department_resistance_rate': resistance_rate,
        'department_resistance_count': resistance_count,
        'has_clustered_resistance': date_clustering['is_clustered'],
        'cluster_window_days': date_clustering['window_days'],
        'interpretation': 'Possible peer influence or shared sentiment' if resistance_rate > 0.3 else 'Individual behavior'
    }
```

---

## Comprehensive Resistance Scoring

```python
def calculate_resistance_score(user_data, interaction_data, historical_data):
    """
    Calculate overall resistance likelihood score.
    """
    score = 0
    contributing_factors = []
    
    # Temporal signals (25% weight)
    too_fast = detect_too_fast_pattern(interaction_data.timing)
    if too_fast['has_too_fast_pattern']:
        score += 25
        contributing_factors.append(f"Too fast pattern (confidence: {too_fast['confidence']}%)")
    
    # Interaction signals (25% weight)
    minimal = detect_minimal_engagement(interaction_data)
    if minimal['has_minimal_engagement']:
        score += 25
        contributing_factors.append(f"Minimal engagement (score: {minimal['engagement_score']}/100)")
    
    # Data quality signals (20% weight)
    fake_creds = detect_fake_credentials(interaction_data.form_data)
    if fake_creds['appears_fake']:
        score += 20
        contributing_factors.append(f"Fake credentials detected")
    
    # Historical signals (20% weight)
    fail_fast = detect_fail_fast_pattern(historical_data)
    if not fail_fast.get('insufficient_data') and fail_fast['has_fail_fast_pattern']:
        score += 20
        contributing_factors.append(f"Fail fast pattern ({fail_fast['fast_fail_rate']:.0%} rate)")
    
    # Sentiment signals (10% weight)
    if interaction_data.feedback:
        sentiment = analyze_feedback_sentiment(interaction_data.feedback)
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
    
    return {
        'resistance_score': score,
        'resistance_level': level,
        'shows_resistance': score >= 40,
        'contributing_factors': contributing_factors,
        'recommendation': recommendation,
        'confidence': calculate_confidence_from_factors(contributing_factors)
    }
```

---

## Intervention Strategies

### For Active Resistance

**Immediate Actions:**
- One-on-one conversation with manager
- Understand root cause of resistance
- Address concerns about training approach
- Explain value proposition clearly

**Long-term Changes:**
- Reduce simulation frequency
- Improve simulation realism
- Provide more engaging training content
- Recognize and reward engagement

### For Passive Resistance

**Immediate Actions:**
- Send personalized reminder of training importance
- Provide success stories from peers
- Offer flexible training schedule
- Simplify training requirements

**Long-term Changes:**
- Make training more relevant to role
- Reduce overall training burden
- Gamify engagement
- Provide immediate feedback and recognition

### For Gaming Behavior

**Immediate Actions:**
- Private discussion about behavior
- Clarify training objectives
- Explain detection capabilities
- Reset expectations

**Long-term Changes:**
- Improve detection sophistication
- Vary simulation patterns
- Remove perverse incentives
- Focus on learning, not metrics

### For Learned Helplessness

**Immediate Actions:**
- Provide confidence-building resources
- Offer simplified scenarios
- Celebrate small successes
- Assign mentor or buddy

**Long-term Changes:**
- Gradual difficulty progression
- More coaching and support
- Positive reinforcement emphasis
- Break down skills into manageable pieces

---

## Reporting

### Individual Resistance Report

```json
{
  "user_id": "user-123",
  "assessment_date": "2025-01-15",
  
  "resistance_analysis": {
    "resistance_score": 65,
    "resistance_level": "medium",
    "shows_resistance": true,
    "confidence": 0.75
  },
  
  "contributing_factors": [
    "Too fast pattern (confidence: 85%)",
    "Minimal engagement (score: 30/100)",
    "Fake credentials detected",
    "Negative feedback sentiment"
  ],
  
  "signal_breakdown": {
    "temporal_signals": {
      "score": 25,
      "details": "Completed simulation in 45 seconds (avg: 180s)"
    },
    "interaction_signals": {
      "score": 25,
      "details": "Minimal mouse movement, no verification attempts"
    },
    "data_quality_signals": {
      "score": 20,
      "details": "Entered 'asdf' / '1234' as credentials"
    },
    "historical_signals": {
      "score": 15,
      "details": "80% of past simulations failed quickly"
    },
    "sentiment_signals": {
      "score": 10,
      "details": "Feedback: 'These are a waste of time'"
    }
  },
  
  "historical_context": {
    "total_simulations": 10,
    "fast_fail_rate": 0.8,
    "performance_trend": "declining",
    "recent_consequences": ["mandatory_training"]
  },
  
  "recommendations": [
    "Schedule one-on-one discussion with manager",
    "Understand root cause of disengagement",
    "Consider reducing simulation frequency",
    "Provide personalized coaching"
  ]
}
```

### Organization Resistance Dashboard

```json
{
  "organization_id": "org-456",
  "assessment_period": "2025-01",
  "total_users": 500,
  
  "resistance_summary": {
    "users_showing_resistance": 75,
    "resistance_rate": 0.15,
    "high_resistance_count": 15,
    "medium_resistance_count": 60,
    "low_resistance_count": 425
  },
  
  "resistance_trends": {
    "current_month": 0.15,
    "previous_month": 0.12,
    "trend": "increasing",
    "trend_magnitude": 0.03
  },
  
  "resistance_types": {
    "active_resistance": {"count": 20, "percentage": 0.04},
    "passive_resistance": {"count": 35, "percentage": 0.07},
    "gaming_behavior": {"count": 10, "percentage": 0.02},
    "learned_helplessness": {"count": 10, "percentage": 0.02}
  },
  
  "departmental_analysis": [
    {
      "department": "Engineering",
      "resistance_rate": 0.25,
      "primary_type": "active_resistance",
      "avg_resistance_score": 72
    },
    {
      "department": "Sales",
      "resistance_rate": 0.08,
      "primary_type": "passive_resistance",
      "avg_resistance_score": 45
    }
  ],
  
  "common_feedback_themes": [
    {"theme": "training_fatigue", "mentions": 25},
    {"theme": "unrealistic_scenarios", "mentions": 18},
    {"theme": "time_constraints", "mentions": 15}
  ],
  
  "recommendations": [
    "Review Engineering department training approach",
    "Consider reducing simulation frequency organization-wide",
    "Improve scenario realism based on feedback",
    "Implement recognition program for engaged users"
  ]
}
```

---

## Privacy and Ethical Considerations

### Transparency
- Inform users that resistance detection is in place
- Explain how resistance signals are used
- Provide access to individual resistance scores

### Fair Use
- Use resistance scores to improve training, not punish
- Focus on understanding root causes
- Offer support and alternatives
- Avoid punitive consequences for resistance

### Accuracy Limitations
- Resistance detection is probabilistic, not definitive
- Technical issues can mimic resistance
- Cultural differences affect interaction patterns
- Neurodiversity considerations

### Intervention Ethics
- Private, supportive conversations
- Respect user feedback and concerns
- Adapt training to user needs
- Measure intervention effectiveness

---

## Integration Points

### With Timing Detection
- Timing patterns primary signal for resistance
- Combined analysis increases accuracy
- Cross-validate signals

### With Campaign Management
- Adjust campaign frequency based on resistance
- Personalize scenarios for resistant users
- Exempt high-resistance users temporarily

### With Training System
- Route resistant users to alternative training
- Provide additional support resources
- Track intervention effectiveness

### With Reporting
- Include resistance metrics in dashboards
- Alert on sudden resistance increases
- Trend analysis over time

---

## Implementation Checklist

- [ ] Resistance detection algorithms implemented
- [ ] Historical analysis pipeline created
- [ ] Feedback sentiment analysis configured
- [ ] Scoring system calibrated with pilot data
- [ ] Intervention workflows defined
- [ ] Manager notification system created
- [ ] Privacy documentation updated
- [ ] User consent includes resistance detection
- [ ] Dashboard visualizations created
- [ ] Support resources prepared

---

**Document Status:** ✅ COMPLETE  
**Next Steps:** Implement resistance detection pipeline and intervention workflows
