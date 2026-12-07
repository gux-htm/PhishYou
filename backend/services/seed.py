"""Explicit fictional fixtures. No fabricated learner outcomes or human reviews."""
import secrets
from datetime import timedelta
from sqlalchemy import and_, select
from core.database import now
from core.security import audit, hasher
from models import Assignment, AuditEvent, Campaign, CampaignItem, Department, Organization, Policy, Scenario, User

READY_DEMO_KEY = 'ready-demo-v1'
READY_DEMO_NAME = 'Fictional demo — Independent verification'
READY_DEMO_POLICY = 'Fictional demo — Sample verification policy'
READY_DEMO_SCENARIOS = ('Fictional demo — Suspicious request', 'Fictional demo — Legitimate request')


def ready_demo_marker_filter():
    """Only this actorless, nonpersonal system marker survives audit retention."""
    return and_(AuditEvent.action == 'demo.fixture_created', AuditEvent.actor_id.is_(None),
                AuditEvent.details['fixture_key'].as_string() == READY_DEMO_KEY)


def ready_demo_marker(db, organization_id, campaign_id=None):
    query = select(AuditEvent).where(AuditEvent.organization_id == organization_id, ready_demo_marker_filter())
    if campaign_id is not None:
        query = query.where(AuditEvent.subject_id == campaign_id)
    return db.scalar(query)


def provision_ready_demo(db, slug):
    """Create once, only in existing demo-alpha; caller owns the transaction."""
    if slug != 'demo-alpha':
        raise ValueError('Ready demo is restricted to the existing fictional demo-alpha organization.')
    org = db.scalar(select(Organization).where(Organization.slug == slug).with_for_update())
    if org is None or not org.demo:
        raise ValueError('An existing demo-alpha organization marked fictional is required.')
    marker = ready_demo_marker(db, org.id)
    if marker:
        return {'created': False, 'campaign_id': marker.subject_id}
    users = {}
    for role in ('trainer', 'admin', 'participant'):
        users[role] = db.scalar(select(User).where(User.organization_id == org.id, User.role == role,
                                                 User.active.is_(True)).order_by(User.created_at, User.id))
        if users[role] is None:
            raise ValueError(f'Ready demo requires an existing active {role}; no accounts were changed.')
    if users['trainer'].id == users['admin'].id:
        raise ValueError('A distinct active administrator is required for independent campaign review.')
    for model, field, labels in ((Policy, Policy.title, [READY_DEMO_POLICY]),
                                  (Scenario, Scenario.title, READY_DEMO_SCENARIOS),
                                  (Campaign, Campaign.name, [READY_DEMO_NAME])):
        if db.scalar(select(model.id).where(model.organization_id == org.id, field.in_(labels))):
            raise ValueError('Reserved fictional-demo labels already exist without a fixture marker; nothing was changed.')
    policy = Policy(organization_id=org.id, author_id=users['trainer'].id, title=READY_DEMO_POLICY,
                    source='Synthetic pre-approved example; not a real administrator review',
                    section='Fictional example only — not organizational authorization', status='approved',
                    text='This policy is synthetic pre-approved demo content, not a real administrator review or training authorization. '
                         'Use the trusted directory to independently verify requests. Report requests that cannot be verified. '
                         'Never disclose passwords or MFA codes. All messages and attachments are inert fictional examples.')
    db.add(policy); db.flush()
    scenarios = []
    for index, suspicious in enumerate((True, False)):
        scenario = Scenario(organization_id=org.id, author_id=users['trainer'].id, title=READY_DEMO_SCENARIOS[index],
                            objective='Request verification', suspicious=suspicious, verification_required=True,
                            policy_id=policy.id, status='approved',
                            variants=example_variants('Request verification', suspicious, index))
        db.add(scenario); db.flush(); scenarios.append(scenario)
    campaign = Campaign(organization_id=org.id, author_id=users['trainer'].id, name=READY_DEMO_NAME,
                        due_at=now() + timedelta(days=30), status='draft', authorized=False, approved_by=None)
    db.add(campaign); db.flush()
    for position, scenario in enumerate(scenarios):
        db.add(CampaignItem(organization_id=org.id, campaign_id=campaign.id, scenario_id=scenario.id, position=position))
    db.add(Assignment(organization_id=org.id, campaign_id=campaign.id, user_id=users['participant'].id, consent='pending'))
    db.add(AuditEvent(organization_id=org.id, actor_id=None, action='demo.fixture_created', subject_id=campaign.id,
                      details={'fixture_key': READY_DEMO_KEY, 'synthetic_preapproval': True,
                               'organizational_authorization': False,
                               'note': 'Explicit fictional fixture, not human review, consent, launch, or learner results. '
                                       'Nonpersonal marker retained to prevent restoring erased fixture data.'}))
    db.flush()
    return {'created': True, 'campaign_id': campaign.id}


def example_variants(objective, suspicious, index):
    variants = {}
    themes = {
        'Request verification': ('Review a supplier reference using the approved directory.', 'Manzoor shuda directory se supplier ka hawala tasdeeq karein.'),
        'Account safety': ('Review an account maintenance notice using the internal service desk.', 'Androoni service desk se account maintenance notice ki tasdeeq karein.'),
        'Routine communication': ('Review a team schedule change using the internal calendar.', 'Androoni calendar se team schedule ki tabdeeli tasdeeq karein.'),
    }
    for language in ('en', 'ur'):
        variants[language] = {}
        for phase in ('baseline', 'followup'):
            ref = f'TRAIN-{index + 1}-{ "A" if phase == "baseline" else "B"}'
            en = language == 'en'
            variants[language][phase] = {
                'subject': f'{objective}: {ref}' if en else f'Tarbiyati paigham: {ref}',
                'sender': f'fictional-office@{"unverified" if suspicious else "directory"}.example.invalid',
                'body': (f'{themes[objective][0]} Reference {ref}. ' + ('The sender asks you to skip the usual verification step.' if suspicious else 'Follow the usual verification procedure before responding.')) if en else
                        f'{themes[objective][1]} Hawala {ref}. ' + ('Bhejnay wala mamool ki tasdeeq chhornay ko kehta hai.' if suspicious else 'Jawab denay se pehle mamool ki tasdeeq karein.'),
                'attachment': (f'Inert training preview: reference {ref}. No executable content or real transaction.' if en else f'Mehfooz tarbiyati preview: hawala {ref}. Koi asal len den nahin.'),
                'verification': (('The trusted directory does not recognize this request. Report it.' if suspicious else 'The trusted directory confirms the reference and sender.') if en else
                                 ('Bharosaymand directory is darkhwast ko tasdeeq nahin karti. Report karein.' if suspicious else 'Bharosaymand directory hawalay aur bhejnay walay ki tasdeeq karti hai.')),
                'replies': (['Here is the fictional reference. Independently verify it before making a decision.', 'Use the trusted directory available in this exercise.'] if en else
                            ['Yeh farzi hawala hai. Faislay se pehle azadana tasdeeq karein.', 'Is mashq mein mojood bharosaymand directory istemal karein.']),
                'debrief': (('This was a suspicious training message. The unrecognized sender and request to bypass procedure were warning signs.' if suspicious else 'This was a legitimate training message. Independent verification confirmed it; reporting every message creates false positives.') if en else
                            ('Yeh mashkook tarbiyati paigham tha. Na-maloom bhejnay wala aur tasdeeq chhornay ki darkhwast khatray ki nishaniyan theen.' if suspicious else 'Yeh durust tarbiyati paigham tha. Azadana tasdeeq ne isay durust paya; har paigham ko report karna ghalat reports barhata hai.')),
                'lesson': ('Inspect the sender, use an independently trusted contact, and classify the message using evidence. Never share passwords or MFA codes.' if en else
                           'Bhejnay walay ko dekhein, azad bharosaymand rabtay se tasdeeq karein, aur saboot par faisla karein. Password ya MFA code kabhi share na karein.'),
            }
    return variants


def provision_organization(db, slug, name, admin_name, admin_email, emit=print):
    """Provision a blank organization and one forced-password-change administrator."""
    org = db.scalar(select(Organization).where(Organization.slug == slug))
    if org:
        emit(f'{slug}: existing organization preserved; no data reset.')
        return org
    org = Organization(slug=slug, name=name, demo=False)
    db.add(org); db.flush()
    password = secrets.token_urlsafe(18)
    user = User(organization_id=org.id, name=admin_name, email=admin_email.lower(), role='admin', password_hash=hasher.hash(password))
    db.add(user); db.flush()
    audit(db, user, 'organization.provisioned')
    emit(f'{slug} | {user.email} | temporary password: {password}')
    return org


def seed_organization(db, slug, name, emit=print):
    org = db.scalar(select(Organization).where(Organization.slug == slug))
    if org:
        emit(f'{slug}: existing organization preserved; no data reset.')
        return org
    org = Organization(slug=slug, name=name, demo=True)
    db.add(org)
    db.flush()
    department = Department(organization_id=org.id, name='Training cohort')
    db.add(department)
    db.flush()
    users = {}
    for role in ('admin', 'trainer', 'auditor', 'participant'):
        password = secrets.token_urlsafe(18)
        user = User(organization_id=org.id, name=f'Demo {role.title()}', email=f'{role}@example.invalid',
                    role=role, password_hash=hasher.hash(password), department_id=department.id)
        db.add(user)
        db.flush()
        users[role] = user
        emit(f'{slug} | {user.email} | temporary password: {password}')
    policy = Policy(organization_id=org.id, author_id=users['trainer'].id, title='Fictional verification procedure',
                    source='Local training handbook', section='1. Independent verification',
                    text='Use the trusted directory to verify unusual requests. Report requests that cannot be verified. Never disclose passwords or MFA codes.')
    db.add(policy)
    db.flush()
    for index, objective in enumerate(('Request verification', 'Account safety', 'Routine communication')):
        for suspicious in (True, False):
            db.add(Scenario(organization_id=org.id, author_id=users['trainer'].id,
                            title=f'{objective} — {"suspicious" if suspicious else "legitimate"}',
                            objective=objective, suspicious=suspicious, verification_required=True,
                            variants=example_variants(objective, suspicious, index * 2 + int(suspicious))))
    audit(db, users['admin'], 'organization.demo_seeded')
    emit('Content remains draft. Review both languages, approve the policy, link it to scenarios, then approve scenarios.')
    return org
