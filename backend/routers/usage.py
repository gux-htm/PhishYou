from uuid import UUID
from fastapi import APIRouter, Depends, Query
from core.database import get_db
from core.security import owned, public, scoped, staff
from models import AIRequest, Assignment, Campaign, Exercise

router = APIRouter(prefix='/api/v1/usage', tags=['Usage'])


@router.get('')
def usage(campaign_id: UUID | None = None, offset: int = Query(0, ge=0), limit: int = Query(100, ge=1, le=200), user=Depends(staff), db=Depends(get_db, scope='function')):
    query = scoped(db, AIRequest, user.organization_id)
    completed_query = scoped(db, Exercise, user.organization_id).where(Exercise.status == 'completed')
    if campaign_id:
        owned(db, Campaign, campaign_id, user)
        query = query.where(AIRequest.campaign_id == str(campaign_id))
        completed_query = completed_query.join(Assignment, Exercise.assignment_id == Assignment.id).where(Assignment.campaign_id == str(campaign_id))
    rows = list(db.scalars(query.order_by(AIRequest.created_at.desc())))
    completed = len(list(db.scalars(completed_query)))
    known = sum(r.cost_usd for r in rows if r.cost_usd is not None)
    unknown = sum(r.cost_usd is None for r in rows)
    attributed = [r for r in rows if r.campaign_id]
    attributed_unknown = any(r.cost_usd is None for r in attributed)
    return {'requests': [public(r) for r in rows[offset:offset + limit]], 'request_count': len(rows),
            'known_cost_usd': known, 'unknown_cost_requests': unknown,
            'completed_exercises': completed,
            'campaign_cost_per_completed_exercise': sum(r.cost_usd or 0 for r in attributed) / completed if completed and not attributed_unknown else None,
            'general_administration_cost_usd': sum(r.cost_usd or 0 for r in rows if not r.campaign_id),
            'note': 'Costs cover recorded AI requests only, not total operating expense. Estimates use the saved price snapshot. Unknown costs are not zero. Per-exercise costs allocate campaign-tagged drafting across completed exercises.'}
