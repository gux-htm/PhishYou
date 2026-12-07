"""Deterministic training rubric. Timing never implies psychological state."""
from core.database import aware

RUBRIC = 'training-v1'


def assess(scenarios, events, started, status, language, phase, policies):
    items = []
    for scenario in scenarios:
        history = [e for e in events if e.scenario_id == scenario.id]
        choice = next((e for e in history if e.action in ('report', 'legitimate')), None)
        verified = any(e.action == 'verify' for e in history)
        correct = bool(choice and (choice.action == 'report') == scenario.suspicious)
        verification_ok = bool(choice and (verified or not scenario.verification_required))
        message = scenario.variants[language][phase]
        policy = policies.get(scenario.policy_id)
        citation = {'title': policy.title, 'version': policy.version, 'section': policy.section, 'source': policy.source, 'text': policy.text} if policy else None
        items.append({'scenario_id': scenario.id, 'objective': scenario.objective, 'subject': message['subject'],
                      'suspicious': scenario.suspicious, 'classified': bool(choice), 'classification_correct': correct,
                      'reported': bool(choice and choice.action == 'report'), 'verified': verified,
                      'verification_required': scenario.verification_required, 'verification_correct': verification_ok,
                      'points': 50 * int(correct) + 50 * int(verification_ok),
                      'seconds_to_report': round((aware(choice.created_at) - aware(started)).total_seconds(), 2) if choice and choice.action == 'report' else None,
                      'evidence': [{'action': e.action, 'at': aware(e.created_at).isoformat()} for e in history],
                      'debrief': message['debrief'], 'lesson': message['lesson'], 'policy': citation})
    return {'rubric': RUBRIC, 'description': '50% correct classification + 50% required verification. Educational rubric, not a validated risk score.',
            'score': round(sum(i['points'] for i in items) / len(items), 2) if status == 'completed' and items else None,
            'status': status, 'items': items, 'objectives': sorted({s.objective for s in scenarios})}
