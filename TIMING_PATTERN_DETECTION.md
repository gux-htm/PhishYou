# Timing Pattern Detection Specification

**Document Version:** 1.0  
**Last Updated:** January 2025  
**Status:** Specification Complete

---

## Overview

Timing pattern detection analyzes temporal behavioral patterns to identify suspicious or unnatural user interactions that may indicate awareness of phishing simulations, automated responses, or security tool interference.

## Purpose

Detect anomalous timing patterns that suggest:
- User awareness of simulation (rushing through or deliberate delay)
- Automated security tools intercepting emails/links
- Bot activity or scripted responses
- Copy-paste behavior vs. natural typing
- Stress indicators (hesitation, multiple attempts)

---

## Timing Metrics

### 1. Email Interaction Timing

#### Time to First Open
```
time_to_open = email_opened_at - email_sent_at
```

**Thresholds:**
- **< 5 seconds**: Likely automated security tool
- **5-30 seconds**: Very fast (highly suspicious or automated)
- **30 seconds - 2 minutes**: Fast (suspicious awareness)
- **2-10 minutes**: Normal quick response
- **10-60 minutes**: Normal delayed response
- **> 1 hour**: Normal background checking

#### Time to Click After Open
```
time_to_click = link_clicked_at - email_opened_at
```

**Thresholds:**
- **< 1 second**: Automated click (security tool)
- **1-5 seconds**: Instant click (suspicious)
- **5-15 seconds**: Very fast click (possible awareness)
- **15-60 seconds**: Fast click (normal for short email)
- **1-5 minutes**: Normal click (reading time)
- **> 5 minutes**: Careful reader or multi-tasking

#### Multiple Open Pattern
```
reopen_count = number of times email reopened
reopen_intervals = time between each open
```

**Indicators:**
- Multiple opens in < 10 seconds: Security scanning
- Reopens after long gaps: Verification behavior
- Consistent reopen intervals: Automated monitoring

### 2. Landing Page Interaction Timing

#### Page Dwell Time
```
dwell_time = page_exit_at - page_opened_at
```

**Thresholds:**
- **< 2 seconds**: Instant bounce (awareness or technical issue)
- **2-10 seconds**: Quick scan (possible awareness)
- **10-30 seconds**: Normal quick read
- **30-120 seconds**: Normal careful read
- **> 2 minutes**: Very careful or distracted

#### Form Field Timing

**Time to First Interaction:**
```
interaction_start = first_input_at - page_opened_at
```

**Per-Field Timing:**
```
field_duration = field_exit_at - field_enter_at
```

**Indicators:**
- Very fast form completion (< 5 seconds for all fields): Autofill or awareness
- Hesitation before credential fields: Legitimate caution
- Paste events: Copy-paste credentials (less suspicious)
- Typing speed analysis: Natural vs. scripted

#### Mouse Movement Patterns

**Hover Analysis:**
```
hover_events = [{x, y, timestamp, element}]
hover_duration = time spent hovering over elements
```

**Movement Velocity:**
```
velocity = distance / time_delta
acceleration = change in velocity over time
```

**Indicators:**
- No mouse movement before click: Bot behavior
- Erratic/jumpy movements: Stress or uncertainty
- Perfectly linear movements: Automated tool
- Natural curves and hesitation: Human behavior

### 3. Multi-Step Interaction Timing

#### Email → Landing → Submission Chain
```
total_simulation_time = final_action_at - email_sent_at

breakdown:
  - email_to_open: email_opened_at - email_sent_at
  - open_to_click: link_clicked_at - email_opened_at  
  - page_to_submit: form_submitted_at - page_opened_at
```

**Normal Flow Patterns:**
- **Fast Track (< 2 minutes)**: High confidence or awareness
- **Standard Flow (2-10 minutes)**: Normal user behavior
- **Careful Flow (10-30 minutes)**: Cautious or distracted user
- **Very Slow (> 30 minutes)**: Background tab, verification attempt

#### Time Between Related Events

**Verification Attempts:**
```
verification_gap = second_attempt_at - first_attempt_at
```

**Indicators:**
- Multiple attempts within seconds: Technical issue
- Multiple attempts with minutes gap: Verification behavior
- Single attempt with long delay: Careful consideration

---

## Detection Algorithms

### Algorithm 1: Automated Tool Detection

```python
def detect_automated_tool(timing_data):
    """
    Detect if interaction was automated security tool.
    """
    score = 0
    
    # Very fast open after send
    if timing_data.time_to_open < 5:
        score += 40
    
    # Instant click after open
    if timing_data.time_to_click < 1:
        score += 40
    
    # Multiple rapid reopens
    if timing_data.reopen_count > 3 and timing_data.avg_reopen_interval < 10:
        score += 30
    
    # Instant page bounce
    if timing_data.page_dwell_time < 2:
        score += 30
    
    # No mouse movement detected
    if not timing_data.has_mouse_movement:
        score += 20
    
    # Perfectly consistent intervals
    if timing_data.interval_variance < 0.1:
        score += 20
    
    return {
        'is_automated': score >= 70,
        'confidence': min(score, 100),
        'indicators': get_triggered_indicators(timing_data)
    }
```

### Algorithm 2: User Awareness Detection

```python
def detect_user_awareness(timing_data, user_history):
    """
    Detect if user is aware this is a simulation.
    """
    score = 0
    
    # Suspiciously fast but not automated
    if 5 < timing_data.time_to_open < 30:
        score += 20
    
    # Very quick click (rushed to fail fast)
    if 1 < timing_data.time_to_click < 10:
        score += 25
    
    # Instant page exit without interaction
    if 2 < timing_data.page_dwell_time < 10 and not timing_data.form_touched:
        score += 30
    
    # Unusual pattern compared to user history
    if user_history.avg_time_to_click / timing_data.time_to_click > 3:
        score += 20
    
    # Multiple verification attempts
    if timing_data.verification_attempts > 1:
        score += 15
    
    # Hovering over security indicators
    if timing_data.hovered_on_lock_icon or timing_data.hovered_on_url:
        score += 20
    
    return {
        'likely_aware': score >= 50,
        'confidence': min(score, 100),
        'behavior_type': classify_awareness_behavior(timing_data)
    }
```

### Algorithm 3: Natural Behavior Baseline

```python
def calculate_natural_baseline(user_history, organization_baseline):
    """
    Calculate expected timing patterns for natural behavior.
    """
    baseline = {
        'time_to_open': {
            'mean': user_history.avg_time_to_open or organization_baseline.avg_time_to_open,
            'std_dev': user_history.std_time_to_open or organization_baseline.std_time_to_open,
            'percentiles': calculate_percentiles(user_history.time_to_open_distribution)
        },
        'time_to_click': {
            'mean': user_history.avg_time_to_click or organization_baseline.avg_time_to_click,
            'std_dev': user_history.std_time_to_click or organization_baseline.std_time_to_click,
            'percentiles': calculate_percentiles(user_history.time_to_click_distribution)
        },
        'page_dwell_time': {
            'mean': user_history.avg_dwell_time or organization_baseline.avg_dwell_time,
            'std_dev': user_history.std_dwell_time or organization_baseline.std_dwell_time,
            'percentiles': calculate_percentiles(user_history.dwell_time_distribution)
        }
    }
    
    return baseline

def detect_anomaly(current_timing, baseline):
    """
    Compare current timing against baseline using z-score.
    """
    z_scores = {}
    
    for metric in ['time_to_open', 'time_to_click', 'page_dwell_time']:
        current = current_timing[metric]
        mean = baseline[metric]['mean']
        std_dev = baseline[metric]['std_dev']
        
        z_scores[metric] = abs((current - mean) / std_dev) if std_dev > 0 else 0
    
    # Flag if any z-score > 2 (more than 2 standard deviations)
    anomaly_detected = any(z > 2 for z in z_scores.values())
    
    return {
        'is_anomaly': anomaly_detected,
        'z_scores': z_scores,
        'severity': max(z_scores.values())
    }
```

### Algorithm 4: Stress Indicator Detection

```python
def detect_stress_indicators(interaction_data):
    """
    Detect stress or uncertainty in user interaction patterns.
    """
    indicators = []
    
    # Long hesitation before credential fields
    if interaction_data.time_before_password_field > 10:
        indicators.append({
            'type': 'hesitation',
            'field': 'password',
            'severity': 'medium',
            'interpretation': 'User paused before entering sensitive data'
        })
    
    # Multiple form field revisions
    if interaction_data.field_edit_count > 2:
        indicators.append({
            'type': 'revision',
            'count': interaction_data.field_edit_count,
            'severity': 'low',
            'interpretation': 'User corrected entries multiple times'
        })
    
    # Erratic mouse movement
    if interaction_data.mouse_velocity_variance > threshold:
        indicators.append({
            'type': 'erratic_movement',
            'variance': interaction_data.mouse_velocity_variance,
            'severity': 'medium',
            'interpretation': 'Unusual mouse movement pattern'
        })
    
    # Back-and-forth navigation
    if interaction_data.navigation_back_count > 0:
        indicators.append({
            'type': 'navigation_uncertainty',
            'count': interaction_data.navigation_back_count,
            'severity': 'high',
            'interpretation': 'User navigated back (verification attempt?)'
        })
    
    # Long idle periods
    idle_periods = [t for t in interaction_data.idle_times if t > 30]
    if idle_periods:
        indicators.append({
            'type': 'prolonged_idle',
            'durations': idle_periods,
            'severity': 'low',
            'interpretation': 'User paused for extended period'
        })
    
    return {
        'has_stress_indicators': len(indicators) > 0,
        'indicator_count': len(indicators),
        'indicators': indicators,
        'stress_score': calculate_stress_score(indicators)
    }
```

---

## Data Collection

### Frontend Tracking Script

```javascript
// timing_tracker.js

class TimingTracker {
    constructor(sessionId, messageId) {
        this.sessionId = sessionId;
        this.messageId = messageId;
        this.events = [];
        this.pageLoadTime = Date.now();
        this.mouseMovements = [];
        this.formInteractions = [];
        
        this.initializeTracking();
    }
    
    initializeTracking() {
        // Page visibility
        document.addEventListener('visibilitychange', () => {
            this.trackEvent('visibility_change', {
                hidden: document.hidden
            });
        });
        
        // Mouse movements (sampled)
        let lastMouseTrack = 0;
        document.addEventListener('mousemove', (e) => {
            const now = Date.now();
            if (now - lastMouseTrack > 100) { // Sample every 100ms
                this.mouseMovements.push({
                    x: e.clientX,
                    y: e.clientY,
                    timestamp: now
                });
                lastMouseTrack = now;
            }
        });
        
        // Form field interactions
        document.querySelectorAll('input, textarea').forEach(field => {
            field.addEventListener('focus', (e) => {
                this.trackFormEvent('field_focus', e.target);
            });
            
            field.addEventListener('blur', (e) => {
                this.trackFormEvent('field_blur', e.target);
            });
            
            field.addEventListener('paste', (e) => {
                this.trackFormEvent('field_paste', e.target);
            });
            
            field.addEventListener('input', (e) => {
                this.trackFormEvent('field_input', e.target);
            });
        });
        
        // Link clicks
        document.querySelectorAll('a').forEach(link => {
            link.addEventListener('click', (e) => {
                this.trackEvent('link_click', {
                    href: link.href,
                    text: link.textContent
                });
            });
        });
        
        // Page unload
        window.addEventListener('beforeunload', () => {
            this.sendTimingData();
        });
        
        // Periodic send (every 30 seconds)
        setInterval(() => this.sendTimingData(), 30000);
    }
    
    trackEvent(eventType, data = {}) {
        this.events.push({
            type: eventType,
            timestamp: Date.now(),
            timeFromLoad: Date.now() - this.pageLoadTime,
            data: data
        });
    }
    
    trackFormEvent(eventType, field) {
        this.formInteractions.push({
            type: eventType,
            fieldName: field.name,
            fieldType: field.type,
            timestamp: Date.now(),
            timeFromLoad: Date.now() - this.pageLoadTime
        });
    }
    
    calculateMouseMetrics() {
        if (this.mouseMovements.length < 2) return null;
        
        let totalDistance = 0;
        let velocities = [];
        
        for (let i = 1; i < this.mouseMovements.length; i++) {
            const prev = this.mouseMovements[i - 1];
            const curr = this.mouseMovements[i];
            
            const distance = Math.sqrt(
                Math.pow(curr.x - prev.x, 2) + 
                Math.pow(curr.y - prev.y, 2)
            );
            
            const timeDelta = (curr.timestamp - prev.timestamp) / 1000;
            const velocity = timeDelta > 0 ? distance / timeDelta : 0;
            
            totalDistance += distance;
            velocities.push(velocity);
        }
        
        return {
            totalDistance,
            avgVelocity: velocities.reduce((a, b) => a + b, 0) / velocities.length,
            velocityVariance: calculateVariance(velocities),
            movementCount: this.mouseMovements.length
        };
    }
    
    async sendTimingData() {
        const payload = {
            sessionId: this.sessionId,
            messageId: this.messageId,
            pageLoadTime: this.pageLoadTime,
            events: this.events,
            formInteractions: this.formInteractions,
            mouseMetrics: this.calculateMouseMetrics(),
            pageVisibleTime: calculateVisibleTime(this.events),
            userAgent: navigator.userAgent,
            screenResolution: `${screen.width}x${screen.height}`
        };
        
        // Send via beacon API (works even during page unload)
        navigator.sendBeacon('/api/v1/tracking/timing', JSON.stringify(payload));
        
        // Clear sent events
        this.events = [];
        this.formInteractions = [];
        this.mouseMovements = [];
    }
}

// Auto-initialize on page load
document.addEventListener('DOMContentLoaded', () => {
    const urlParams = new URLSearchParams(window.location.search);
    const sessionId = urlParams.get('sid');
    const messageId = urlParams.get('mid');
    
    if (sessionId && messageId) {
        window.timingTracker = new TimingTracker(sessionId, messageId);
    }
});
```

### Backend Storage Schema

```sql
-- Timing events table
CREATE TABLE timing_events (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    message_id VARCHAR(255) NOT NULL,
    session_id VARCHAR(255) NOT NULL,
    assignment_id UUID,
    campaign_id UUID,
    
    -- Email timing
    email_sent_at TIMESTAMP WITH TIME ZONE,
    email_opened_at TIMESTAMP WITH TIME ZONE,
    time_to_open_seconds NUMERIC,
    
    -- Click timing
    link_clicked_at TIMESTAMP WITH TIME ZONE,
    time_to_click_seconds NUMERIC,
    
    -- Page timing
    page_loaded_at TIMESTAMP WITH TIME ZONE,
    page_exit_at TIMESTAMP WITH TIME ZONE,
    page_dwell_seconds NUMERIC,
    page_visible_seconds NUMERIC,
    
    -- Interaction timing
    first_interaction_at TIMESTAMP WITH TIME ZONE,
    time_to_first_interaction_seconds NUMERIC,
    form_submitted_at TIMESTAMP WITH TIME ZONE,
    
    -- Mouse metrics
    mouse_movement_count INT,
    mouse_total_distance NUMERIC,
    mouse_avg_velocity NUMERIC,
    mouse_velocity_variance NUMERIC,
    
    -- Form metrics
    form_field_count INT,
    form_edit_count INT,
    form_paste_count INT,
    form_completion_seconds NUMERIC,
    
    -- Anomaly flags
    is_automated_tool BOOLEAN DEFAULT FALSE,
    is_user_aware BOOLEAN DEFAULT FALSE,
    has_stress_indicators BOOLEAN DEFAULT FALSE,
    anomaly_score NUMERIC,
    
    -- Raw event data
    events_json JSONB,
    form_interactions_json JSONB,
    
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    
    INDEX idx_message_id (message_id),
    INDEX idx_campaign_id (campaign_id),
    INDEX idx_timing_anomaly (anomaly_score DESC)
);

-- Timing baselines table
CREATE TABLE timing_baselines (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    organization_id UUID NOT NULL,
    user_id UUID,
    
    -- Baseline metrics
    avg_time_to_open NUMERIC,
    std_time_to_open NUMERIC,
    avg_time_to_click NUMERIC,
    std_time_to_click NUMERIC,
    avg_page_dwell NUMERIC,
    std_page_dwell NUMERIC,
    
    -- Percentiles
    time_to_open_p50 NUMERIC,
    time_to_open_p75 NUMERIC,
    time_to_open_p90 NUMERIC,
    time_to_click_p50 NUMERIC,
    time_to_click_p75 NUMERIC,
    time_to_click_p90 NUMERIC,
    
    -- Sample size
    sample_count INT,
    
    -- Time range
    baseline_start_date DATE,
    baseline_end_date DATE,
    
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    
    UNIQUE(organization_id, user_id)
);
```

---

## Reporting and Visualization

### Individual Timing Report

```json
{
  "assignment_id": "assign-123",
  "user_email": "user@company.com",
  "campaign_id": "campaign-456",
  
  "timing_summary": {
    "total_duration_seconds": 180,
    "email_to_open_seconds": 45,
    "open_to_click_seconds": 15,
    "page_dwell_seconds": 120,
    "time_to_first_interaction_seconds": 30
  },
  
  "anomaly_detection": {
    "is_automated_tool": false,
    "automated_tool_confidence": 15,
    "is_user_aware": true,
    "awareness_confidence": 65,
    "anomaly_flags": [
      "Very fast time to click (15s vs baseline 45s)",
      "Long page dwell without form interaction"
    ]
  },
  
  "behavior_classification": {
    "primary_pattern": "aware_verification",
    "confidence": 0.65,
    "indicators": [
      "Fast initial response",
      "Extended verification time",
      "No credential entry"
    ]
  },
  
  "comparison_to_baseline": {
    "user_baseline": {
      "time_to_open_z_score": -0.5,
      "time_to_click_z_score": -2.1,
      "page_dwell_z_score": 1.8
    },
    "organization_baseline": {
      "time_to_open_percentile": 40,
      "time_to_click_percentile": 10,
      "page_dwell_percentile": 85
    }
  },
  
  "mouse_analysis": {
    "total_movements": 450,
    "avg_velocity": 250,
    "velocity_variance": 150,
    "pattern": "natural_human",
    "confidence": 0.9
  },
  
  "stress_indicators": {
    "has_indicators": true,
    "count": 2,
    "indicators": [
      {
        "type": "hesitation",
        "field": "password",
        "duration_seconds": 12,
        "severity": "medium"
      },
      {
        "type": "navigation_back",
        "count": 1,
        "severity": "high"
      }
    ],
    "stress_score": 45
  }
}
```

### Campaign-Level Timing Analytics

```json
{
  "campaign_id": "campaign-456",
  "total_interactions": 150,
  
  "timing_distributions": {
    "time_to_open": {
      "mean": 180,
      "median": 120,
      "std_dev": 240,
      "percentiles": {
        "p25": 60,
        "p50": 120,
        "p75": 240,
        "p90": 480
      }
    },
    "time_to_click": {
      "mean": 45,
      "median": 30,
      "std_dev": 60,
      "percentiles": {
        "p25": 15,
        "p50": 30,
        "p75": 60,
        "p90": 120
      }
    }
  },
  
  "anomaly_summary": {
    "automated_tools_detected": 12,
    "automated_tools_percentage": 8.0,
    "aware_users_detected": 25,
    "aware_users_percentage": 16.7,
    "anomalous_patterns": 45,
    "anomalous_percentage": 30.0
  },
  
  "behavior_clusters": [
    {
      "cluster": "fast_clickers",
      "count": 40,
      "percentage": 26.7,
      "avg_time_to_click": 10,
      "characteristics": "Very fast click after open"
    },
    {
      "cluster": "careful_readers",
      "count": 50,
      "percentage": 33.3,
      "avg_time_to_click": 90,
      "characteristics": "Extended reading time"
    },
    {
      "cluster": "verifiers",
      "count": 30,
      "percentage": 20.0,
      "avg_time_to_click": 30,
      "characteristics": "Quick click but long page dwell"
    }
  ],
  
  "time_of_day_patterns": {
    "morning": {"count": 60, "avg_response_time": 150},
    "afternoon": {"count": 55, "avg_response_time": 200},
    "evening": {"count": 35, "avg_response_time": 300}
  }
}
```

---

## Integration with Other Detection Systems

### Combined Scoring

```python
def calculate_comprehensive_risk_score(timing_analysis, resistance_signals, context_data):
    """
    Combine timing analysis with other detection systems.
    """
    score = 0
    factors = []
    
    # Timing anomalies (40% weight)
    if timing_analysis['is_automated_tool']:
        score += 40
        factors.append('Automated tool detected')
    elif timing_analysis['is_user_aware']:
        score += timing_analysis['awareness_confidence'] * 0.4
        factors.append('User awareness detected')
    
    # Resistance signals (30% weight)
    if resistance_signals['shows_resistance']:
        score += resistance_signals['resistance_score'] * 0.3
        factors.append('Resistance behavior detected')
    
    # Context clues (20% weight)
    if context_data['unusual_device'] or context_data['unusual_location']:
        score += 20
        factors.append('Unusual context')
    
    # Historical behavior (10% weight)
    if context_data['historical_anomaly']:
        score += 10
        factors.append('Deviation from historical pattern')
    
    return {
        'comprehensive_score': min(score, 100),
        'risk_level': classify_risk(score),
        'contributing_factors': factors,
        'recommendation': get_recommendation(score, factors)
    }
```

---

## Privacy and Ethical Considerations

### Data Minimization
- Only collect timing data necessary for analysis
- Aggregate and anonymize where possible
- Automatic deletion after analysis period

### Transparency
- Inform users that interaction timing is tracked
- Explain purpose in consent documentation
- Provide access to individual timing reports

### Fairness
- Adjust thresholds for users with disabilities
- Account for assistive technology timing patterns
- Consider cultural differences in interaction speed

### Limitations
- Timing alone cannot definitively prove awareness
- Technical issues can mimic suspicious patterns
- Use timing as one input among many, not sole determinant

---

## Implementation Checklist

- [ ] Frontend tracking script deployed
- [ ] Backend API endpoints created
- [ ] Database schema migrated
- [ ] Baseline calculation job scheduled
- [ ] Anomaly detection algorithms implemented
- [ ] Real-time analysis pipeline configured
- [ ] Reporting dashboards created
- [ ] Alert system integrated
- [ ] Privacy documentation updated
- [ ] User consent includes timing tracking

---

**Document Status:** ✅ COMPLETE  
**Next Steps:** Implement timing collection and analysis pipeline
