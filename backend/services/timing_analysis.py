"""Timing pattern detection and analysis service."""
from datetime import datetime
from typing import Dict, List, Any, Optional
import statistics


class TimingAnalysisService:
    """Service for analyzing timing patterns and detecting anomalies."""
    
    def __init__(self):
        pass
    
    def detect_automated_tool(self, timing_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Detect if interaction was performed by an automated security tool.
        
        Returns:
            {
                'is_automated': bool,
                'confidence': int (0-100),
                'indicators': List[Dict]
            }
        """
        score = 0
        indicators = []
        
        # Very fast open after send (< 5 seconds)
        time_to_open = timing_data.get('time_to_open_seconds', float('inf'))
        if time_to_open < 5:
            score += 40
            indicators.append({
                'signal': 'instant_open',
                'severity': 'high',
                'detail': f'Opened in {time_to_open:.1f}s (< 5s minimum)',
                'score': 40
            })
        
        # Instant click after open (< 1 second)
        time_to_click = timing_data.get('time_to_click_seconds', float('inf'))
        if time_to_click < 1:
            score += 40
            indicators.append({
                'signal': 'instant_click',
                'severity': 'high',
                'detail': f'Clicked in {time_to_click:.1f}s after open',
                'score': 40
            })
        
        # Instant page bounce (< 2 seconds)
        page_dwell = timing_data.get('page_dwell_seconds', float('inf'))
        if page_dwell < 2:
            score += 30
            indicators.append({
                'signal': 'instant_bounce',
                'severity': 'high',
                'detail': f'Page dwell only {page_dwell:.1f}s',
                'score': 30
            })
        
        # No mouse movement detected
        mouse_count = timing_data.get('mouse_movement_count', 0)
        if mouse_count == 0:
            score += 20
            indicators.append({
                'signal': 'no_mouse_movement',
                'severity': 'medium',
                'detail': 'No mouse movement detected',
                'score': 20
            })
        
        return {
            'is_automated': score >= 70,
            'confidence': min(score, 100),
            'indicators': indicators,
            'score': score
        }
    
    def detect_user_awareness(self, timing_data: Dict[str, Any], user_history: Optional[Dict] = None) -> Dict[str, Any]:
        """
        Detect if user is aware this is a simulation.
        
        Returns:
            {
                'likely_aware': bool,
                'confidence': int (0-100),
                'behavior_type': str,
                'indicators': List[Dict]
            }
        """
        score = 0
        indicators = []
        
        # Suspiciously fast but not automated (5-30 seconds)
        time_to_open = timing_data.get('time_to_open_seconds', 0)
        if 5 < time_to_open < 30:
            score += 20
            indicators.append({
                'signal': 'suspiciously_fast_open',
                'severity': 'medium',
                'detail': f'Very fast open time: {time_to_open:.1f}s',
                'score': 20
            })
        
        # Very quick click (1-10 seconds, rushed to fail fast)
        time_to_click = timing_data.get('time_to_click_seconds', 0)
        if 1 < time_to_click < 10:
            score += 25
            indicators.append({
                'signal': 'rushed_click',
                'severity': 'medium',
                'detail': f'Very fast click: {time_to_click:.1f}s',
                'score': 25
            })
        
        # Instant page exit without interaction (2-10 seconds)
        page_dwell = timing_data.get('page_dwell_seconds', 0)
        form_touched = timing_data.get('form_field_count', 0) > 0
        if 2 < page_dwell < 10 and not form_touched:
            score += 30
            indicators.append({
                'signal': 'quick_exit_no_interaction',
                'severity': 'high',
                'detail': f'Exited in {page_dwell:.1f}s without interaction',
                'score': 30
            })
        
        # Compare to user history if available
        if user_history:
            avg_time_to_click = user_history.get('avg_time_to_click', 0)
            if avg_time_to_click > 0 and time_to_click > 0:
                ratio = avg_time_to_click / time_to_click
                if ratio > 3:  # 3x faster than usual
                    score += 20
                    indicators.append({
                        'signal': 'historical_anomaly',
                        'severity': 'medium',
                        'detail': f'{ratio:.1f}x faster than user average',
                        'score': 20
                    })
        
        # Classify behavior type
        behavior_type = self._classify_awareness_behavior(timing_data, score)
        
        return {
            'likely_aware': score >= 50,
            'confidence': min(score, 100),
            'behavior_type': behavior_type,
            'indicators': indicators,
            'score': score
        }
    
    def detect_stress_indicators(self, interaction_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Detect stress or uncertainty in user interaction patterns.
        
        Returns:
            {
                'has_stress_indicators': bool,
                'indicator_count': int,
                'indicators': List[Dict],
                'stress_score': int
            }
        """
        indicators = []
        
        # Long hesitation before credential fields
        time_before_password = interaction_data.get('time_before_password_field', 0)
        if time_before_password > 10:
            indicators.append({
                'type': 'hesitation',
                'field': 'password',
                'duration_seconds': time_before_password,
                'severity': 'medium',
                'interpretation': 'User paused before entering sensitive data'
            })
        
        # Multiple form field revisions
        field_edit_count = interaction_data.get('field_edit_count', 0)
        if field_edit_count > 2:
            indicators.append({
                'type': 'revision',
                'count': field_edit_count,
                'severity': 'low',
                'interpretation': 'User corrected entries multiple times'
            })
        
        # Erratic mouse movement
        mouse_velocity_variance = interaction_data.get('mouse_velocity_variance', 0)
        threshold = 200  # Adjust based on calibration
        if mouse_velocity_variance > threshold:
            indicators.append({
                'type': 'erratic_movement',
                'variance': mouse_velocity_variance,
                'severity': 'medium',
                'interpretation': 'Unusual mouse movement pattern'
            })
        
        # Calculate stress score
        stress_score = self._calculate_stress_score(indicators)
        
        return {
            'has_stress_indicators': len(indicators) > 0,
            'indicator_count': len(indicators),
            'indicators': indicators,
            'stress_score': stress_score
        }
    
    def calculate_anomaly(self, current_timing: Dict[str, Any], baseline: Dict[str, Any]) -> Dict[str, Any]:
        """
        Compare current timing against baseline using z-score.
        
        Returns:
            {
                'is_anomaly': bool,
                'z_scores': Dict[str, float],
                'severity': float
            }
        """
        z_scores = {}
        
        metrics = ['time_to_open', 'time_to_click', 'page_dwell_time']
        
        for metric in metrics:
            current = current_timing.get(f'{metric}_seconds', 0)
            mean = baseline.get(f'avg_{metric}', 0)
            std_dev = baseline.get(f'std_{metric}', 1)
            
            if std_dev > 0:
                z_score = abs((current - mean) / std_dev)
            else:
                z_score = 0
            
            z_scores[metric] = z_score
        
        # Flag if any z-score > 2 (more than 2 standard deviations)
        anomaly_detected = any(z > 2 for z in z_scores.values())
        severity = max(z_scores.values()) if z_scores else 0
        
        return {
            'is_anomaly': anomaly_detected,
            'z_scores': z_scores,
            'severity': severity
        }
    
    def calculate_comprehensive_score(self, timing_data: Dict[str, Any], user_history: Optional[Dict] = None) -> Dict[str, Any]:
        """
        Calculate comprehensive timing anomaly score combining all detections.
        
        Returns:
            {
                'anomaly_score': int (0-100),
                'is_automated': bool,
                'is_aware': bool,
                'has_stress': bool,
                'primary_concern': str,
                'all_indicators': List[Dict]
            }
        """
        # Run all detection algorithms
        automated = self.detect_automated_tool(timing_data)
        awareness = self.detect_user_awareness(timing_data, user_history)
        stress = self.detect_stress_indicators(timing_data)
        
        # Combine scores (automated tools are highest priority)
        if automated['is_automated']:
            anomaly_score = automated['confidence']
            primary_concern = 'automated_tool'
        elif awareness['likely_aware']:
            anomaly_score = awareness['confidence']
            primary_concern = 'user_awareness'
        elif stress['has_stress_indicators']:
            anomaly_score = stress['stress_score']
            primary_concern = 'stress_indicators'
        else:
            anomaly_score = 0
            primary_concern = 'normal_behavior'
        
        # Collect all indicators
        all_indicators = []
        all_indicators.extend(automated.get('indicators', []))
        all_indicators.extend(awareness.get('indicators', []))
        all_indicators.extend(stress.get('indicators', []))
        
        return {
            'anomaly_score': anomaly_score,
            'is_automated': automated['is_automated'],
            'is_aware': awareness['likely_aware'],
            'has_stress': stress['has_stress_indicators'],
            'primary_concern': primary_concern,
            'all_indicators': all_indicators,
            'detailed_results': {
                'automated_detection': automated,
                'awareness_detection': awareness,
                'stress_detection': stress
            }
        }
    
    def _classify_awareness_behavior(self, timing_data: Dict[str, Any], score: int) -> str:
        """Classify the type of awareness behavior."""
        page_dwell = timing_data.get('page_dwell_seconds', 0)
        form_touched = timing_data.get('form_field_count', 0) > 0
        
        if 2 < page_dwell < 10 and not form_touched:
            return 'aware_verification'  # Quickly checked and exited
        elif score > 60:
            return 'aware_gaming'  # Intentionally failing
        elif score > 40:
            return 'possible_awareness'  # Suspicious but not certain
        else:
            return 'normal_behavior'
    
    def _calculate_stress_score(self, indicators: List[Dict]) -> int:
        """Calculate overall stress score from indicators."""
        severity_weights = {
            'low': 20,
            'medium': 40,
            'high': 60
        }
        
        total = sum(severity_weights.get(ind['severity'], 0) for ind in indicators)
        return min(total, 100)


class BaselineService:
    """Service for calculating and managing timing baselines."""
    
    def __init__(self):
        pass
    
    def calculate_user_baseline(self, timing_events: List[Dict[str, Any]]) -> Dict[str, Any]:
        """
        Calculate baseline timing metrics for a user based on historical events.
        
        Args:
            timing_events: List of timing event dictionaries
            
        Returns:
            Baseline metrics dictionary
        """
        if not timing_events or len(timing_events) < 3:
            return {
                'insufficient_data': True,
                'sample_count': len(timing_events) if timing_events else 0
            }
        
        # Extract timing values
        time_to_open_values = [e['time_to_open_seconds'] for e in timing_events if e.get('time_to_open_seconds')]
        time_to_click_values = [e['time_to_click_seconds'] for e in timing_events if e.get('time_to_click_seconds')]
        page_dwell_values = [e['page_dwell_seconds'] for e in timing_events if e.get('page_dwell_seconds')]
        
        baseline = {
            'sample_count': len(timing_events),
            'sufficient_data': True
        }
        
        # Calculate statistics for each metric
        for metric_name, values in [
            ('time_to_open', time_to_open_values),
            ('time_to_click', time_to_click_values),
            ('page_dwell', page_dwell_values)
        ]:
            if len(values) >= 2:
                baseline[f'avg_{metric_name}'] = statistics.mean(values)
                baseline[f'std_{metric_name}'] = statistics.stdev(values) if len(values) > 1 else 0
                baseline[f'{metric_name}_p50'] = statistics.median(values)
                
                if len(values) >= 4:
                    sorted_values = sorted(values)
                    baseline[f'{metric_name}_p75'] = statistics.quantiles(values, n=4)[2]
                    baseline[f'{metric_name}_p90'] = sorted_values[int(len(sorted_values) * 0.9)]
            else:
                baseline[f'avg_{metric_name}'] = None
                baseline[f'std_{metric_name}'] = None
        
        return baseline
    
    def calculate_organization_baseline(self, all_timing_events: List[Dict[str, Any]]) -> Dict[str, Any]:
        """
        Calculate organization-wide baseline for comparison.
        """
        return self.calculate_user_baseline(all_timing_events)


# Singleton instances
timing_analysis_service = TimingAnalysisService()
baseline_service = BaselineService()
