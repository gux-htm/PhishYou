import csv
import io
import json
from typing import Literal
from uuid import UUID
from fastapi import APIRouter, Depends
from fastapi.encoders import jsonable_encoder
from fastapi.responses import JSONResponse, Response
from core.database import get_db
from core.security import audit, lock_org, owned, staff
from models import Campaign
from services.reporting import report

router = APIRouter(prefix='/api/v1/reports', tags=['Reports'])


def safe_cell(value):
    text = str(value if value is not None else '')
    dangerous = text.startswith(('\t', '\r', '\n')) or text.lstrip().startswith(('=', '+', '-', '@'))
    return "'" + text if dangerous else text


@router.get('')
def overview(campaign_id: UUID | None = None, user=Depends(staff), db=Depends(get_db, scope='function')):
    lock_org(db, user)
    if campaign_id:
        owned(db, Campaign, campaign_id, user)
    return report(db, user, str(campaign_id) if campaign_id else None)


@router.get('/export')
def export(format: Literal['json', 'csv'] = 'json', campaign_id: UUID | None = None, user=Depends(staff), db=Depends(get_db, scope='function')):
    lock_org(db, user)
    if campaign_id:
        owned(db, Campaign, campaign_id, user)
    data = report(db, user, str(campaign_id) if campaign_id else None)
    audit(db, user, 'report.exported', str(campaign_id) if campaign_id else None, {'format': format})
    if format == 'json':
        return JSONResponse(jsonable_encoder(data), headers={'Content-Disposition': 'attachment; filename="training-report.json"'})
    output = io.StringIO(newline='')
    writer = csv.writer(output)
    writer.writerow(['Exercise', 'Phase', 'Status', 'Rubric', 'Score'])
    for exercise in data['exercises']:
        writer.writerow([safe_cell(v) for v in (exercise['id'], exercise['phase'], exercise['status'], exercise['rubric'], (exercise['result'] or {}).get('score'))])
    writer.writerow([])
    writer.writerow(['Saved offline detector comparisons — separate from educational scores; authored labels, repeated exposures, not independent validation'])
    writer.writerow(['Exercise', 'Scenario', 'Language', 'Phase', 'Model version', 'Model SHA256', 'Threshold', 'Uncalibrated model score',
                     'Prediction', 'Authored label', 'Label provenance', 'Learner decision', 'Rules label', 'Matched lexical signals', 'Input SHA256', 'Created at'])
    for prediction in data['detector']['predictions']:
        writer.writerow([safe_cell(v) for v in (prediction['exercise_id'], prediction['scenario_id'], prediction['language'], prediction['phase'],
                         prediction['model_version'], prediction['model_digest'], prediction['threshold'], prediction['model_score'], prediction['predicted_label'],
                         prediction['ground_truth']['label'], prediction['ground_truth']['provenance'], prediction['learner_decision'],
                         prediction['rules_label'], json.dumps(prediction['rules_signals']), prediction['input_digest'], prediction['created_at'])])
    return Response(output.getvalue(), media_type='text/csv', headers={'Content-Disposition': 'attachment; filename="training-report.csv"'})
