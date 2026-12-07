from uuid import UUID
from fastapi import APIRouter, Depends, Query
from core.database import get_db
from core.security import lock_org, owned, public, scoped, staff, user_public, writer
from models import ActionEvent, Assignment, Campaign, CampaignItem, Exercise, User
from schemas import AuthorizationIn, CampaignIn, TransitionIn
from services import campaigns

router = APIRouter(prefix='/api/v1/campaigns', tags=['Campaigns'])


@router.get('')
def listing(offset: int = Query(0, ge=0), limit: int = Query(100, ge=1, le=200), user=Depends(staff), db=Depends(get_db, scope='function')):
    lock_org(db, user)
    records = list(db.scalars(scoped(db, Campaign, user.organization_id).order_by(Campaign.created_at.desc()).offset(offset).limit(limit)))
    for record in records:
        campaigns.reconcile_campaign(db, record, user)
    return [public(x) for x in records]


@router.get('/{id}')
def detail(id: UUID, user=Depends(staff), db=Depends(get_db, scope='function')):
    lock_org(db, user)
    campaign = owned(db, Campaign, id, user)
    assignments = campaigns.reconcile_campaign(db, campaign, user)
    result = public(campaign)
    from services.seed import ready_demo_marker
    marker = ready_demo_marker(db, user.organization_id, campaign.id)
    result['demo_fixture'] = {'key': marker.details['fixture_key'], 'synthetic_preapproval': True} if marker else None
    result['scenario_ids'] = list(db.scalars(scoped(db, CampaignItem, user.organization_id).with_only_columns(CampaignItem.scenario_id).where(CampaignItem.campaign_id == campaign.id).order_by(CampaignItem.position)))
    result['assignments'] = []
    for assignment in assignments:
        exercises = list(db.scalars(scoped(db, Exercise, user.organization_id).where(Exercise.assignment_id == assignment.id)))
        result['assignments'].append({**public(assignment), 'participant': user_public(owned(db, User, assignment.user_id, user)),
                                      'exercises': [public(x) for x in exercises]})
    return result


@router.post('')
def create(payload: CampaignIn, user=Depends(writer), db=Depends(get_db, scope='function')):
    return campaigns.save(db, user, payload)


@router.put('/{id}')
def update(id: UUID, payload: CampaignIn, user=Depends(writer), db=Depends(get_db, scope='function')):
    return campaigns.save(db, user, payload, id)


@router.put('/{id}/authorization')
def authorization(id: UUID, payload: AuthorizationIn, user=Depends(writer), db=Depends(get_db, scope='function')):
    return campaigns.set_authorization(db, user, id, payload.authorized)


@router.post('/{id}/transition')
def transition(id: UUID, payload: TransitionIn, user=Depends(writer), db=Depends(get_db, scope='function')):
    return campaigns.transition(db, user, id, payload.action)


@router.get('/{id}/events')
def events(id: UUID, offset: int = Query(0, ge=0), limit: int = Query(100, ge=1, le=200), user=Depends(staff), db=Depends(get_db, scope='function')):
    campaign = owned(db, Campaign, id, user)
    query = scoped(db, ActionEvent, user.organization_id).join(Exercise, ActionEvent.exercise_id == Exercise.id).join(Assignment, Exercise.assignment_id == Assignment.id).where(Assignment.campaign_id == campaign.id).order_by(ActionEvent.created_at.desc()).offset(offset).limit(limit)
    return [public(x) for x in db.scalars(query)]
