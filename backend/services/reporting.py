"""Reports derived exclusively from persisted completed assessments."""
from statistics import mean
from core.security import public, scoped
from models import Assignment, Campaign, Exercise, User
from services.campaigns import reconcile_campaign
from services.detector import observations_summary


def ratio(n, d):
    return {'numerator': n, 'denominator': d, 'percent': round(n * 100 / d, 2) if d else None}


def report(db, user, campaign_id=None, participant_id=None):
    campaigns = list(db.scalars(scoped(db, Campaign, user.organization_id)))
    if campaign_id:
        campaigns = [c for c in campaigns if c.id == campaign_id]
    for campaign in campaigns:
        reconcile_campaign(db, campaign, user)
    ids = [c.id for c in campaigns]
    query = scoped(db, Assignment, user.organization_id).where(Assignment.campaign_id.in_(ids))
    if participant_id:
        query = query.where(Assignment.user_id == participant_id)
    assignments = list(db.scalars(query))
    exercises = list(db.scalars(scoped(db, Exercise, user.organization_id).where(Exercise.assignment_id.in_([a.id for a in assignments]))))
    completed = [e for e in exercises if e.status == 'completed' and e.result]
    items = [item for e in completed for item in e.result['items']]
    suspicious = [i for i in items if i['suspicious']]
    legitimate = [i for i in items if not i['suspicious']]
    required = [i for i in items if i['verification_required']]
    paired = []
    for assignment in assignments:
        phases = {e.phase: e for e in completed if e.assignment_id == assignment.id}
        if 'baseline' in phases and 'followup' in phases:
            baseline, followup = phases['baseline'], phases['followup']
            if baseline.rubric == followup.rubric and baseline.result['objectives'] == followup.result['objectives']:
                paired.append({'assignment_id': assignment.id, 'baseline': baseline.result['score'], 'followup': followup.result['score'],
                               'change': round(followup.result['score'] - baseline.result['score'], 2)})
    return {'campaigns': [public(c) for c in campaigns], 'assignments': len(assignments),
            'active_learners': len({a.user_id for a in assignments if any(e.assignment_id == a.id for e in exercises)}),
            'active_campaigns': sum(c.status == 'running' for c in campaigns),
            'completed_exercises': len(completed), 'started_exercises': len(exercises),
            'incomplete_exercises': len(exercises) - len(completed),
            'classification': ratio(sum(i['classification_correct'] for i in items), len(items)),
            'reporting': ratio(sum(i['reported'] for i in suspicious), len(suspicious)),
            'false_positives': ratio(sum(i['reported'] for i in legitimate), len(legitimate)),
            'verification': ratio(sum(i['verified'] for i in required), len(required)),
            'completion': ratio(len(completed), len(exercises)),
            'coaching': ratio(sum(bool(a.coached_at) for a in assignments), sum(e.phase == 'baseline' for e in completed)),
            'paired_count': len(paired), 'mean_change': round(mean(p['change'] for p in paired), 2) if paired else None,
            'pairs': paired, 'exercises': [public(e) for e in exercises],
            'detector': observations_summary(db, user, assignments, exercises),
            'note': 'Educational observations, not psychological risk estimates. Only completed assessments enter rates. Timing is descriptive. Paired changes do not establish causation.'}
