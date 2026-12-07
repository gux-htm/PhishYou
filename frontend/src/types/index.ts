export type Role = "admin" | "trainer" | "auditor" | "participant";
export type Language = "en" | "ur";
export type Phase = "baseline" | "followup";
export interface User {
  id: string;
  name: string;
  email: string;
  role: Role;
  active: boolean;
  department_id: string | null;
  must_change_password: boolean;
}
export interface Organization {
  id: string;
  slug: string;
  name: string;
  demo: boolean;
  retention_days: number;
  audit_retention_days: number;
}
export interface AuthSession {
  user: User;
  organization: Organization;
  csrf_token: string;
}
export interface Policy {
  id: string;
  title: string;
  source: string;
  section: string;
  text: string;
  version: number;
  status: string;
  author_id: string;
}
export interface MessageContent {
  subject: string;
  sender: string;
  body: string;
  attachment: string;
  verification: string;
  replies: string[];
  debrief: string;
  lesson: string;
}
export interface Scenario {
  id: string;
  title: string;
  objective: string;
  difficulty: "introductory" | "standard" | "advanced";
  suspicious: boolean;
  verification_required: boolean;
  policy_id: string | null;
  variants: Record<Language, Record<Phase, MessageContent>>;
  status: string;
  version: number;
  author_id: string;
}
export interface Evidence {
  action: string;
  at: string;
}
export interface AssessmentItem {
  scenario_id: string;
  objective: string;
  subject: string;
  suspicious: boolean;
  classified: boolean;
  classification_correct: boolean;
  verification_correct: boolean;
  verification_required: boolean;
  verified: boolean;
  reported: boolean;
  points: number;
  seconds_to_report: number | null;
  evidence: Evidence[];
  debrief: string;
  lesson: string;
  policy: Policy | null;
}
export interface Assessment {
  rubric: string;
  description: string;
  score: number | null;
  status: string;
  items: AssessmentItem[];
  objectives: string[];
}
export interface Exercise {
  id: string;
  assignment_id: string;
  phase: Phase;
  language: Language;
  status: string;
  deadline: string;
  created_at: string;
  result?: Assessment;
  coached_at?: string | null;
  messages?: SimMessage[];
  server_time?: string;
}
export interface SimMessage {
  id: string;
  subject: string;
  body: string;
  sender: string | null;
  attachment: string | null;
  verification: string | null;
  replies: string[];
  can_reply: boolean;
  actions: string[];
  classified: boolean;
}
export interface Campaign {
  id: string;
  name: string;
  status: string;
  due_at: string;
  authorized: boolean;
  author_id: string;
  approved_by: string | null;
  demo_fixture?: { key: string; synthetic_preapproval: boolean } | null;
  scenario_ids?: string[];
  assignments?: Assignment[];
}
export interface Assignment {
  id: string;
  campaign_id: string;
  user_id: string;
  consent: string;
  coached_at: string | null;
  campaign?: Campaign;
  participant?: User;
  exercises: Exercise[];
}
export interface Ratio {
  numerator: number;
  denominator: number;
  percent: number | null;
}
export interface TrainingReport {
  campaigns: Campaign[];
  assignments: number;
  active_learners: number;
  active_campaigns: number;
  completed_exercises: number;
  started_exercises: number;
  incomplete_exercises: number;
  classification: Ratio;
  reporting: Ratio;
  false_positives: Ratio;
  verification: Ratio;
  completion: Ratio;
  coaching: Ratio;
  paired_count: number;
  mean_change: number | null;
  pairs: {
    assignment_id: string;
    baseline: number;
    followup: number;
    change: number;
  }[];
  exercises: Exercise[];
  detector?: DetectorSummary;
  note: string;
}
export type DetectorLabel = "suspicious" | "legitimate";
export interface DetectorMetrics {
  count: number;
  accuracy: number;
  balanced_accuracy: number;
  macro_f1: number;
  confusion_matrix: {
    true_positive: number;
    true_negative: number;
    false_positive: number;
    false_negative: number;
  };
  per_class: Record<
    DetectorLabel,
    { precision: number; recall: number; f1: number; count: number }
  >;
}
export interface DetectorMetricPair {
  model: DetectorMetrics | null;
  rules: DetectorMetrics | null;
  family_count?: number;
  template_group_count?: number;
  sufficient?: boolean;
  class_counts?: Partial<Record<DetectorLabel, number>>;
}
export interface DetectorPrediction {
  id: string;
  exercise_id: string;
  scenario_id: string;
  language: Language;
  phase: Phase;
  model_version: string;
  model_digest: string;
  input_digest: string;
  threshold: number;
  model_score: number;
  predicted_label: DetectorLabel;
  rules_version: string;
  rules_label: DetectorLabel;
  rules_signals: string[];
  ground_truth: {
    label: DetectorLabel;
    provenance: string;
    scenario_version: number;
    family_id: string;
    review_id: string | null;
    review_scope: string | null;
  };
  learner_decision: DetectorLabel | null;
  learner_evidence: Evidence[];
  subject: string;
  policy: Policy | null;
  disagreement: boolean | null;
  created_at: string;
}
export interface DetectorSession {
  exercise_id: string;
  predictions: DetectorPrediction[];
  limitations: string[];
  educational_score_unchanged: number | null;
}
export interface DetectorSummary {
  campaign_id?: string;
  eligible_exercises: number;
  analyzed_exercises: number;
  eligible_messages: number;
  analyzed_messages: number;
  total_saved_predictions: number;
  total: number;
  offset: number;
  limit: number | null;
  predictions: DetectorPrediction[];
  model_version: string | null;
  model_digest: string | null;
  disagreements: number;
  model: DetectorMetrics | null;
  rules: DetectorMetrics | null;
  limitations: string[];
}
export interface DetectorBenchmark {
  kind: "synthetic";
  threshold: number;
  family_counts: Record<string, number>;
  message_counts: Record<string, number>;
  overall: DetectorMetricPair;
  languages: Record<Language, DetectorMetricPair>;
  limitations: string[];
}
export interface DetectorStatus {
  available: boolean;
  reason?: string;
  model_version?: string;
  model_digest?: string;
  threshold?: number;
  dataset_version?: string;
  rules_version?: string;
  score_description?: string;
  packaged_benchmark?: DetectorBenchmark;
  limitations: string[];
}
export interface DetectorEvaluation {
  id: string;
  kind: "synthetic" | "reviewed";
  model_version: string;
  model_digest: string;
  dataset_version: string;
  dataset_digest: string;
  threshold: number;
  counts: Record<string, unknown>;
  metrics: {
    sufficient: boolean;
    overall: DetectorMetricPair | null;
    languages: Record<Language, DetectorMetricPair>;
  };
  limitations: string[];
  created_at: string;
}
export interface AuditRecord {
  id: string;
  actor_id: string | null;
  action: string;
  subject_id: string | null;
  created_at: string;
  details: Record<string, unknown>;
}
export interface AIConfig {
  enabled: boolean;
  provider: "openrouter" | "qwen";
  model: string;
  daily_limit: number;
  input_price: number | null;
  output_price: number | null;
  price_version: number;
  api_key_set: boolean;
}
export interface AIUsage {
  requests: {
    id: string;
    kind: string;
    model: string;
    status: string;
    latency_ms: number | null;
    input_tokens: number | null;
    output_tokens: number | null;
    cost_usd: number | null;
    cost_basis: string;
    created_at: string;
  }[];
  request_count: number;
  known_cost_usd: number;
  unknown_cost_requests: number;
  completed_exercises: number;
  campaign_cost_per_completed_exercise: number | null;
  general_administration_cost_usd: number;
  note: string;
}
