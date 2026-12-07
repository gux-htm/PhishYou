import { StrictMode } from 'react';
import { fireEvent, render, screen, waitFor } from '@testing-library/react';
import { beforeEach, expect, it, vi } from 'vitest';
import { MemoryRouter } from 'react-router-dom';
import { LearnerDetector, ModelRulesMetrics, PredictionList, DetectorReportView } from './components/detector/DetectorViews';
import Detector, { CampaignDetector } from './pages/Detector';
import { AuthProvider } from './context/AuthContext';
import { setCsrf } from './services/api';
import type { DetectorPrediction, DetectorSummary } from './types';

const prediction: DetectorPrediction = {
  id: 'saved', exercise_id: 'exercise', scenario_id: 'scenario', language: 'en', phase: 'baseline',
  model_version: 'offline-v1', model_digest: 'digest', input_digest: 'input', threshold: .5, model_score: .72,
  predicted_label: 'suspicious', rules_version: 'rules-v1', rules_label: 'legitimate', rules_signals: [],
  ground_truth: { label: 'legitimate', provenance: 'scenario-author; not independently label-reviewed', scenario_version: 1, family_id: 'family', review_id: null, review_scope: null },
  learner_decision: 'legitimate', learner_evidence: [], subject: 'Fictional message', policy: null,
  disagreement: true, created_at: '2026-01-01T00:00:00Z',
};
const sessionResult = { exercise_id: 'exercise', predictions: [prediction], limitations: ['Synthetic; not real-world validation.'], educational_score_unchanged: 100 };
const summary: DetectorSummary = {eligible_exercises: 2, analyzed_exercises: 1, eligible_messages: 4, analyzed_messages: 1, total_saved_predictions: 1, total: 1, offset: 0, limit: 20, predictions: [prediction], model_version: 'offline-v1', model_digest: 'digest', disagreements: 1, model: null, rules: null, limitations: ['Repeated exposures are not independent validation.']};
const response = (data: unknown, status = 200) => ({ok: status < 400, status, json: async () => data});
let fetchMock: ReturnType<typeof vi.fn>;
beforeEach(() => { fetchMock = vi.fn(); vi.stubGlobal('fetch', fetchMock); setCsrf('csrf-test'); });

it('shares one post-completion request across StrictMode effect replays', async () => {
  fetchMock.mockResolvedValue(response(sessionResult));
  render(<StrictMode><LearnerDetector exerciseId="exercise"/></StrictMode>);
  expect(await screen.findByText('Fictional message')).toBeInTheDocument();
  expect(fetchMock).toHaveBeenCalledTimes(1);
  expect(fetchMock).toHaveBeenCalledWith('/api/v1/learning/sessions/exercise/detector', expect.objectContaining({method: 'POST', body: '{}', credentials: 'same-origin'}));
  expect(screen.getByText(/Not reliable confidence/)).toBeInTheDocument();
  expect(screen.getByText(/not independently label-reviewed/)).toBeInTheDocument();
});

it('keeps educational results visible on unavailable/consent errors and retries explicitly', async () => {
  fetchMock.mockResolvedValueOnce(response({error: 'Offline detector unavailable.'}, 503)).mockResolvedValueOnce(response({error: 'Current consent required.'}, 409)).mockResolvedValueOnce(response(sessionResult));
  render(<><p>Educational score: 100%</p><LearnerDetector exerciseId="exercise"/></>);
  expect(await screen.findByRole('alert')).toHaveTextContent('unavailable');
  expect(screen.getByText('Educational score: 100%')).toBeInTheDocument();
  fireEvent.click(screen.getByRole('button', {name: 'Retry local comparison'}));
  await waitFor(() => expect(screen.getByRole('alert')).toHaveTextContent('Current consent'));
  fireEvent.click(screen.getByRole('button', {name: 'Retry local comparison'}));
  expect(await screen.findByText('Fictional message')).toBeInTheDocument();
  expect(fetchMock).toHaveBeenCalledTimes(3);
});

it('ignores stale responses when navigating between exercises', async () => {
  let resolve!: (value: unknown) => void;
  fetchMock.mockImplementationOnce(() => new Promise(r => {resolve = r;})).mockResolvedValueOnce(response({...sessionResult, exercise_id: 'next', predictions: []}));
  const view = render(<LearnerDetector exerciseId="exercise"/>);
  view.rerender(<LearnerDetector exerciseId="next"/>);
  expect(await screen.findByText('No saved detector comparisons yet.')).toBeInTheDocument();
  resolve(response(sessionResult));
  await waitFor(() => expect(screen.queryByText('Fictional message')).not.toBeInTheDocument());
});

it('shows honest insufficient evidence and empty prediction states', () => {
  render(<><ModelRulesMetrics data={{model: null, rules: null, family_count: 1, class_counts: {suspicious: 1}}} title="Reviewed benchmark"/><PredictionList predictions={[]}/></>);
  expect(screen.getByText('Insufficient evidence for headline metrics.')).toBeInTheDocument();
  expect(screen.getByText(/Reviewed families: 1/)).toBeInTheDocument();
  expect(screen.getByText('No saved detector comparisons yet.')).toBeInTheDocument();
});

it('separates coverage and learner disagreement from educational improvement', () => {
  render(<DetectorReportView report={summary}/>);
  expect(screen.getByText('1/2')).toBeInTheDocument();
  expect(screen.getByText('1/4')).toBeInTheDocument();
  expect(screen.getByText(/does not change educational scores/)).toBeInTheDocument();
});

it('auditors see unavailable status and insufficient reviewed evidence without mutation controls', async () => {
  fetchMock.mockImplementation(async (url: string) => {
    if (url.endsWith('/auth/session')) return response({user: {id: 'auditor', role: 'auditor', must_change_password: false}, organization: {id: 'org'}, csrf_token: 'test'});
    if (url.endsWith('/detector/status')) return response({available: false, reason: 'Missing packaged model.', limitations: []});
    return response([{id: 'evaluation', kind: 'reviewed', model_version: 'v1', model_digest: 'digest', dataset_digest: 'dataset', counts: {examples: 0}, metrics: {sufficient: false, overall: null, languages: {en: {model: null, rules: null, sufficient: false}, ur: {model: null, rules: null, sufficient: false}}}, limitations: []}]);
  });
  render(<MemoryRouter><AuthProvider><Detector/></AuthProvider></MemoryRouter>);
  expect(await screen.findByText('Missing packaged model.')).toBeInTheDocument();
  expect(await screen.findByText('Operator-attested reviewed benchmark')).toBeInTheDocument();
  expect(screen.queryByRole('button', {name: 'Evaluate explicitly reviewed baselines'})).not.toBeInTheDocument();
});

it('campaign analysis handles errors and bounded explicit retries', async () => {
  let failed = true;
  fetchMock.mockImplementation(async (url: string, options: RequestInit) => {
    if (url.endsWith('/auth/session')) return response({user: {id: 'trainer', role: 'trainer', must_change_password: false}, organization: {id: 'org'}, csrf_token: 'test'});
    if (options?.method === 'POST') {
      if (failed) { failed = false; return response({error: 'Offline detector unavailable.'}, 503); }
      return response({processed_exercises: 1, created_predictions: 2});
    }
    return response(summary);
  });
  render(<MemoryRouter><AuthProvider><CampaignDetector/></AuthProvider></MemoryRouter>);
  const button = await screen.findByRole('button', {name: 'Analyze eligible completed assessments'});
  fireEvent.click(button);
  expect(await screen.findByRole('alert')).toHaveTextContent('unavailable');
  fireEvent.click(button);
  expect(await screen.findByText('Processed 1 exercises; saved 2 new predictions.')).toBeInTheDocument();
  expect(fetchMock.mock.calls.filter(([, options]) => options?.method === 'POST')).toHaveLength(2);
});
