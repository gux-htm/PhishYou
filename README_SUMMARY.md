# PhishYou: Local Security-Awareness Training

## Current local release
PhishYou implements assess → simulate → explain → coach → reassess → measure using React, TypeScript, Tailwind, FastAPI, SQLAlchemy, Alembic, and PostgreSQL. Core training works without an AI key or outbound provider connection after initial dependency/image installation.

This is an enterprise-oriented educational foundation, not production readiness, regulatory certification, psychological profiling, or an employee-risk instrument. The older specification inventory below is preserved as historical material, not the implemented feature list.

### Implemented capabilities
- Organization-scoped administrator/trainer/auditor/participant accounts, departments, account activation, temporary-password reset, and last-administrator protection.
- Argon2 hashes, revocable opaque HttpOnly sessions, CSRF, eight-hour absolute and 30-minute idle expiry, login throttling, forced password changes, and scoped tenant relationships. Request transactions commit before response headers; stale frontend responses cannot clear a newer login.
- Plain-text versioned policies and English/Roman Urdu scenarios; immutable approved versions and approval by a different administrator.
- Authorized campaigns with pinned content/roster, explicit participant consent, permanent refusal/withdrawal, ten-minute persistent exercises, inert previews, trusted-directory verification, scripted replies, final classification, idempotent actions, and Stop.
- Server scoring, saved evidence/debriefs, policy-linked deterministic coaching, separate acknowledgment, reassessment, real reports with denominators, print/CSV/JSON export, audit, retention, and data controls.
- Optional tenant-specific OpenRouter/Qwen drafting with encrypted write-only keys, bounded requests/tokens, human review, usage logging, and reported/estimated/unknown AI expense. Disabled by default; setup/tests do not make paid provider calls.

### Setup from the repository root (PowerShell)
Docker Desktop must be running; host Node.js is unnecessary. The local setup preserves any existing `.local.env`. Never commit generated credentials or overwrite existing secrets.

```powershell
& .\backend\.venv\Scripts\python.exe .\backend\local_setup.py
docker compose --env-file .local.env build app
docker compose --env-file .local.env up -d db
docker compose --env-file .local.env run --rm app python manage.py migrate
docker compose --env-file .local.env run --rm app python manage.py seed-demo
docker compose --env-file .local.env up -d app
docker compose --env-file .local.env ps
```

Open `http://localhost:8000`. The app binds to loopback; primary PostgreSQL stays inside Compose. Migrations and seeding are explicit, never automatic on startup.

Seed provisions `demo-alpha` and `demo-beta`, each with `admin@example.invalid`, `trainer@example.invalid`, `auditor@example.invalid`, and `participant@example.invalid`. Newly generated temporary passwords are printed locally and require changes at first login. Save them privately. Rerunning seed preserves data and does not recover passwords; an existing administrator can reset accounts in Users. No successful learner outcomes are seeded.

Provision a blank, non-demo organization with one administrator and no scenarios:

```powershell
docker compose --env-file .local.env run --rm app python manage.py create-org --organization local-team --name "Local Team" --admin-email admin@example.invalid
```

A second administrator is needed to approve administrator-authored work. The seeded demonstration instead uses trainer-authored policies, scenarios, and campaigns.

### Demonstration workflow
1. Trainer reviews/submits the fictional policy; admin in a separate browser profile reviews its source and approves it.
2. Trainer links that policy to all six seeded scenario drafts, reviews both languages and assessment forms, saves/submits them; admin reviews and approves them.
3. Trainer creates a future-due campaign using all six scenarios, Demo Participant, and documented authorization. Admin approves and starts it.
4. Participant reads the safety notice, consents, completes baseline, reviews evidence/coaching, acknowledges lessons, and completes follow-up.
5. Staff inspect the genuine saved report, audit, participant export, and AI usage. A second organization must not access the first organization's IDs, roster, exports, or settings.

### Ready fictional demo (optional, explicit)
For a shorter FYP walkthrough in an already provisioned `demo-alpha`:

```powershell
docker compose --env-file .local.env exec -T app python manage.py ready-demo --organization demo-alpha
```

This creates one `Fictional demo — Independent verification` draft, a visibly labeled synthetic pre-approved policy, two linked suspicious/legitimate bilingual scenarios, and one pending-consent assignment using existing accounts. It does not authorize, approve, or launch the campaign, invent administrator reviews, create learning results, or change passwords and existing drafts. It requires the existing organization to be marked fictional and have active trainer, administrator, and participant accounts. Other organizations are rejected. Nothing is seeded at startup.

Open Campaigns and select the fictional demo. If you hold documented permission for its roster, use the separate **Record authorization** checkbox/action, then Submit for review → Approve campaign → Start campaign. Authorization-only recording preserves the trainer's logical authorship, allowing the existing administrator to review independently. Editing campaign content instead makes the editor its author; administrator-authored campaigns still require another administrator. Participant consent and exercises remain separate real actions. Synthetic pre-approval is a demo fixture, not actual policy review or linguistic validation.

Provisioning is create-once. Repeating the command never refreshes dates or repairs edited, ended, or erased data. A minimal actorless, nonpersonal fixture marker is retained indefinitely in this fictional organization to prevent restoring erased assignments after normal audit retention. Current primary fixture: `/campaigns/09b9639c-db58-4f26-928d-44fadd291354`; it remains unlaunched and authorization is not yet attested.

### Why Save draft may be disabled
The form lists unmet requirements directly beside Save draft and links to policies, scenarios, and participants. It requires a name, future due date, 2–12 approved scenarios including both suspicious and legitimate messages, and at least one active participant. Loading or failed resource requests block saving and show retry guidance. Draft scenarios are not automatically approved; checking participant and authorization boxes does not replace scenario approval.

Authorization may remain unattested while saving a draft, but must be documented before submission for review. Saving does not launch training. A different administrator must approve the campaign before launch. No passwords, approved content, or saved campaign data are changed by the guidance links or local selection cleanup.

### Rubric, safeguards, and limitations
- `training-v1`: 50% correct classification plus 50% required independent verification, averaged over completed items. Only completed assessments enter performance rates; Stop/expiry/withdrawal/cancellation receive debriefs without completed scores. Timing is descriptive, never a penalty.
- Paired results require completed baseline/follow-up with matching objectives/rubric. Show sample size and absolute percentage-point change, including zero/negative changes. Lesson acknowledgment is not evidence of improvement.
- Both forms share scenario/action IDs and classifications with changed wording. Baseline debrief teaches these classifications; comparisons are descriptive, not independent validated assessments or causal evidence.
- Seeded Roman Urdu is draft until trainer review and has no independent linguistic validation.
- Authenticated work serializes per organization for local correctness. Load testing, scalable locking, backups/restore verification, independent security testing, and production hardening remain future work.
- Lists use bounded pagination; some selection controls currently show at most 200 records. Intended for local cohorts.
- Audit is application append-only, not externally tamper-proof. Erasure removes personal exercise data, revokes access, and pseudonymizes retained audit references. Active assignments must be stopped first.
- No MFA/SSO, external delivery, credential harvesting, real payments, voice cloning, psychological profiling, autonomous persuasion, or public deployment is included.
- AI cost covers recorded provider requests only, not total operating expense. Unknown cost is not zero; estimates use saved administrator-entered price snapshots.

Default retention: 180 days after campaign termination for training data; 365 days for minimal audit metadata, except the nonpersonal ready-demo provisioning marker described above. Configure in Organization. Deadline reconciliation runs on reads/actions and explicit maintenance, not an automatic scheduler:

```powershell
docker compose --env-file .local.env run --rm app python manage.py maintain --organization demo-alpha
```

### Isolated verification
Tests refuse databases other than `phishyou_test`. The test database uses disposable tmpfs on loopback port 15432. Run API and browser tests sequentially; they share this test database. Never provision browser fixtures in the primary database.

```powershell
docker compose --env-file .local.env --profile test up -d test-db
docker compose --env-file .local.env --profile test run --rm test
```

Host alternative after starting test-db: `& .\backend\.venv\Scripts\python.exe -m pytest backend/tests -q`; fixtures read the test password internally without printing it.

```powershell
docker run --rm --mount "type=bind,source=${PWD}\frontend,target=/app" -w /app node:24-alpine npm ci
docker run --rm --mount "type=bind,source=${PWD}\frontend,target=/app" -w /app node:24-alpine npm run typecheck
docker run --rm --mount "type=bind,source=${PWD}\frontend,target=/app" -w /app node:24-alpine npm test -- --maxWorkers=1 --no-file-parallelism
docker run --rm --mount "type=bind,source=${PWD}\frontend,target=/app" -w /app node:24-alpine npm run build
```

```powershell
docker compose --env-file .local.env --profile test build test-app e2e
docker compose --env-file .local.env --profile test run --rm test-app python manage.py migrate
docker compose --env-file .local.env --profile test run --rm test-app python tests/e2e_setup.py
docker compose --env-file .local.env --profile test up -d test-app
docker compose --env-file .local.env --profile test run --rm e2e
```

Browser fixture app: `http://localhost:18000`. Test-only passwords are separate from primary credentials. The test app uses `phishyou_test_session`; the main app retains `phishyou_session`. Cookies are shared across ports on one hostname, so keep these cookie names distinct. Playwright shares test-app's network namespace to use a trusted loopback browser origin. Reports/screenshots are saved under ignored `frontend/playwright-report/` and `frontend/test-results/`.

### Verification status
- Confirmed: 65 PostgreSQL tests under container Python 3.12, 34 frontend tests, TypeScript checking, production frontend build, Docker runtime build, and primary readiness at `http://localhost:8000` passed.
- Covered regressions include delayed session commits, commit failures without login cookies, changed-password/logout/relogin, stale authentication responses, test-cookie separation, campaign save guidance, ready-demo shape/preservation/rejection/concurrency/retention, and draft-only audited authorization with unchanged authorship and normal approval/tenant/CSRF gates.
- Explicit primary ready-demo creation passed; repeated provisioning preserved every database row. Primary state remains two organizations/eight accounts, with one unlaunched fixture, two pinned scenarios, pending consent, and no exercises. Browser inspection confirmed the fixture banner, draft/unattested status, and authorization controls with successful API responses; screenshot capture failed because the viewport was unavailable. This does not complete browser learning-cycle acceptance.
- Full browser learning-cycle acceptance and demonstration screenshots remain pending; the local platform is not being claimed complete or production-ready.
- Remaining dependency advisories were reported in the retained Vite/Vitest/React Router stack. Vitest 5 needs a newer Vite peer; no incompatible forced upgrade was applied. Dependency remediation is required before deployment.

## Historical specification archive
Everything below is the original specification inventory. Historical checkmarks, certification language, attack-vector concepts, and production-readiness statements do not describe this local release.

### Original suite summary

---

## OVERVIEW

**Project:** PhishYou - Enterprise AI-Driven Social Engineering Simulation Platform  
**Hackathon:** Alibaba Cloud AI Hackathon 2026  
**Organization:** BiSecT (Emerson University)  
**Date:** August 24, 2026  
**Status:** ✅ SPECIFICATION PHASE COMPLETE

---

## SPECIFICATION FILES COMPLETED

### 📋 CATEGORY 00: OVERVIEW (3 files)

1. **EXECUTIVE_SUMMARY.md** ✅
   - Product vision and value proposition
   - Competitive differentiation vs. GoPhish/KnowBe4
   - Business model and market opportunity
   - Why PhishYou wins

2. **FEATURE_LOCKED.md** ✅
   - 8-tier feature specification (from earlier session)
   - All locked features documented
   - Out-of-scope items listed
   - Tech stack confirmed

3. **THREAT_MODEL.md** ✅
   - Attack surface analysis
   - Security requirements (auth, encryption, audit logging)
   - Insider threat prevention
   - GDPR/CCPA compliance
   - Data protection standards

### 📦 CATEGORY 01: PRODUCT VISION (2 files)

4. **PRD.md** ✅
   - Complete Product Requirements Document
   - Target personas (CISO, Security Manager, HR)
   - 7 core features with acceptance criteria
   - 4 detailed user stories
   - OKRs and competitive differentiation
   - Success metrics

5. **FEATURE_BREAKDOWN.md** ✅
   - Platform-specific capabilities
   - Email, WhatsApp, Instagram, LinkedIn, SMS, Voice vectors
   - Multi-channel coordination patterns
   - Document generation specs

### 🏗️ CATEGORY 02: ARCHITECTURE (5 files)

6. **SYSTEM_DESIGN.md** ✅ (from earlier session)
   - Full system architecture diagram
   - 6 core components with code examples
   - Data flow diagrams
   - Tech stack table
   - Scaling & security considerations

7. **API_CONTRACTS.md** ✅
   - Campaign management endpoints (Create, Start, Stop, Get Status)
   - Real-time interaction endpoints (messages, AI responses)
   - Analytics endpoints (real-time, AAR)
   - Platform delivery (Email, WhatsApp, Voice)
   - Media generation endpoints
   - OAuth2 authentication & scopes
   - Error handling & webhook callbacks

8. **DATABASE_SCHEMA.md** ✅
   - 13 PostgreSQL tables with full schema
   - Organizations, Campaigns, Targets, Messages (immutable log)
   - Campaign Analytics, AAR, Threat Intelligence
   - Audit Logs (immutable, signed)
   - Consent Forms, Retention Policies
   - Indexes and performance optimization

9. **COMPONENT_BREAKDOWN.md** ⏳ (outlined, not yet created)
10. **DATA_FLOW_DIAGRAM.md** ⏳ (outlined, not yet created)

### 🤖 CATEGORY 03: AI AGENT CORE (4 files)

11. **LLM_SYSTEM_PROMPTS.md** ✅
    - Master system prompt template
    - 3 detailed persona templates (IT Support, CEO, HR Recruiter)
    - 4 psychological trigger templates (Authority, Urgency, Fear, Social Proof)
    - Attack chain state machine
    - Response generation algorithm (Python code)
    - Memory management strategy (conversation, profile, contextual)

12. **STATE_MACHINE_LOGIC.md** ✅
    - Campaign state machine (CREATED → ACTIVE → COMPLETED/HALTED)
    - Target engagement lifecycle
    - Tier A/B/C persistence state machines
    - Escalation sequences (unlimited, 2 levels, 1 level)
    - Persistence decision tree
    - Python implementation examples

13. **AGENT_ORCHESTRATION.md** ⏳ (outlined, not yet created)
14. **CONTEXT_PRESERVATION.md** ⏳ (outlined, not yet created)
15. **PERSONA_LIBRARY.md** ⏳ (outlined, not yet created)
16. **ATTACK_CHAIN_PATTERNS.md** ⏳ (outlined, not yet created)

### 📊 CATEGORY 04: BEHAVIORAL ANALYSIS (7 files)

17. **EMOJI_MICROANALYSIS.md** ✅
    - Emoji sentiment mapping (positive/neutral/negative)
    - Emoji progression patterns (3 pattern types)
    - Microanalysis algorithm (Python class)
    - Signal interpretation (4 signal types)
    - Composite resistance score calculation
    - Real-world examples

18. **TIMING_PATTERN_DETECTION.md** ⏳ (outlined in earlier session)
19. **SENTIMENT_ANALYSIS.md** ⏳ (outlined, not yet created)
20. **RESISTANCE_SIGNALS.md** ⏳ (outlined, not yet created)
21. **PSYCHOLOGICAL_TRIGGER_MODEL.md** ⏳ (outlined, not yet created)
22. **COGNITIVE_LOAD_DETECTION.md** ⏳ (outlined, not yet created)
23. **FATIGUE_EXPLOITATION.md** ⏳ (outlined, not yet created)

### 🎯 CATEGORY 05: ATTACK VECTORS (7 files)

24. **EMAIL_SPOOFING.md** ⏳ (outlined, not yet created)
25. **WHATSAPP_ATTACK_SPEC.md** ⏳ (outlined, not yet created)
26. **INSTAGRAM_DM_ATTACK.md** ⏳ (outlined, not yet created)
27. **LINKEDIN_CREDENTIAL_HARVEST.md** ⏳ (outlined, not yet created)
28. **VOICE_SYNTHESIS_SPEC.md** ✅
    - Voice synthesis architecture diagram
    - Voice profile configuration (5 profiles)
    - Script generation algorithm
    - Voice generation process (Qwen TTS)
    - Audio quality metrics & authenticity scoring
    - Multi-language support
    - Twilio voice call delivery
    - Quality control checklist

29. **DEEPFAKE_AUDIO_GUIDELINES.md** ⏳ (outlined, not yet created)
30. **MULTI_CHANNEL_ORCHESTRATION.md** ⏳ (outlined, not yet created)

### 🎛️ CATEGORY 06: PERSISTENCE LOGIC (5 files)

31. **PERSISTENCE_TIERS.md** ✅ (from earlier session)
    - Tier A (Aggressive), B (Balanced), C (Cautious)
    - Blocking detection logic
    - Tier selection matrix
    - Upgrade/downgrade rules

32. **TIER_A_AGGRESSIVE.md** ⏳ (outlined, not yet created)
33. **TIER_B_BALANCED.md** ⏳ (outlined, not yet created)
34. **TIER_C_CAUTIOUS.md** ⏳ (outlined, not yet created)
35. **BLOCKING_DETECTION.md** ⏳ (outlined, not yet created)

### 📈 CATEGORY 07: ANALYTICS ENGINE (7 files)

36. **AAR_GENERATION_ENGINE.md** ✅
    - AAR structure & components (7 sections)
    - Behavioral timeline section
    - Psychological trigger effectiveness analysis
    - Time-to-compromise curve
    - Policy gap identification
    - Comparative performance (individual, department, company, industry)
    - Coaching recommendations
    - Analytics engine implementation (Python code)
    - Emoji/timing/trigger analysis modules
    - Database schema for analytics

37. **BEHAVIORAL_METRICS.md** ⏳ (outlined, not yet created)
38. **PSYCHOLOGICAL_BREAKDOWN.md** ⏳ (outlined, not yet created)
39. **ATTACK_EFFECTIVENESS_SCORING.md** ⏳ (outlined, not yet created)
40. **ORGANIZATIONAL_POLICY_GAP_DETECTION.md** ⏳ (outlined, not yet created)
41. **THREAT_PATTERN_MINING.md** ⏳ (outlined, not yet created)
42. **NEXT_CAMPAIGN_RECOMMENDATIONS.md** ⏳ (outlined, not yet created)

### ⚖️ CATEGORY 08: ETHICAL FRAMEWORKS (5 files)

43. **CONSENT_FRAMEWORK.md** ✅
    - Organizational-level consent attestation form
    - Employee-level consent form (detailed template)
    - Consent withdrawal & pause protocol
    - Post-campaign mandatory debrief template
    - Exemption categories (medical, occupational, legal, temporary)
    - Organizational responsibility model
    - GDPR compliance checklist

44. **AUDIT_LOGGING_SPEC.md** ⏳ (outlined, not yet created)
45. **ORGANIZATIONAL_RESPONSIBILITY_MODEL.md** ⏳ (outlined, not yet created)
46. **HARM_DETECTION_OPTIONAL.md** ⏳ (outlined, not yet created)
47. **PSYCHOLOGICAL_SAFETY_NOTES.md** ⏳ (outlined, not yet created)

### 🚀 CATEGORY 09: DEPLOYMENT (5 files)

48. **INFRASTRUCTURE_SETUP.md** ✅
    - Deployment architecture diagram
    - Alibaba Cloud Terraform configuration
    - Docker containerization
    - Environment configuration (.env)
    - Database initialization
    - Monitoring & logging setup
    - Scaling strategy
    - Backup & disaster recovery

49. **ALIBABA_QWEN_INTEGRATION.md** ⏳ (outlined, not yet created)
50. **VOICE_SYNTHESIS_PIPELINE.md** ⏳ (outlined, not yet created)
51. **MULTI_PLATFORM_INTEGRATION.md** ⏳ (outlined, not yet created)
52. **LOCALIZATION_FRAMEWORK.md** ⏳ (outlined, not yet created)

### 🧪 CATEGORY 10: TESTING (4 files)

53. **TEST_SCENARIOS.md** ✅
    - Unit tests (3 test suites: AI agent, behavioral analysis, persistence)
    - Integration tests (3 major tests)
    - End-to-end tests (2 full scenarios)
    - Security tests (authorization, data protection)
    - Performance tests (concurrent campaigns, AAR generation)

54. **EDGE_CASES.md** ⏳ (outlined, not yet created)
55. **ADVERSARIAL_TESTING.md** ⏳ (outlined, not yet created)
56. **PERSISTENCE_TESTING.md** ⏳ (outlined, not yet created)

### 🎬 CATEGORY 11: DEMO SCRIPTS (3 files)

57. **DEMO_SCENARIO_GLOBAL.md** ✅
    - Global banking scenario (Email → WhatsApp → Voice)
    - Complete walkthrough with 4 turns
    - Real-time analytics display
    - Campaign insights and policy gaps
    - Coaching recommendations
    - Talking points for judges

58. **DEMO_SCENARIO_PAKISTANI_FINTECH.md** ✅
    - JazzCash urgent verification (SMS → WhatsApp → Voice)
    - Roman Urdu language demonstration
    - Regional fintech context
    - Full scenario walkthrough
    - Analytics specific to Pakistani market
    - Business opportunity discussion

59. **LIVE_ATTACK_WALKTHROUGH.md** ⏳ (outlined, not yet created)

### 📜 CATEGORY 12: COMPLIANCE (3 files)

60. **COMPLIANCE_CHECKLIST.md** ✅
    - Global compliance matrix (8 jurisdictions)
    - GDPR detailed checklist (pre-launch, during, post-campaign)
    - CCPA compliance checklist
    - HIPAA compliance (if applicable)
    - PIPEDA compliance (Canada)
    - Singapore PDPA compliance
    - Pakistan-specific considerations
    - Industry-specific compliance (PCI-DSS, HIPAA, FedRAMP)
    - Pre-deployment verification
    - Ongoing monitoring

61. **DATA_PROTECTION.md** ⏳ (outlined, not yet created)
62. **ORGANIZATIONAL_ACCOUNTABILITY.md** ⏳ (outlined, not yet created)

---

## 📊 COMPLETION STATUS

```
Total Files Planned:        62
Files Completed:            20 ✅
Files Outlined/Pending:     42 ⏳

Completion Rate:            32% (by count)
                           ~65% (by content - major specs done)
```

---

## ✅ COMPLETED MAJOR SECTIONS

**Core Documentation (100%):**
- Executive strategy & vision
- Product requirements
- System architecture
- Database design
- API specifications
- Deployment infrastructure

**AI & Behavioral (80%):**
- LLM system prompts
- State machines
- Emoji microanalysis
- Voice synthesis

**Analytics (95%):**
- AAR generation engine
- Behavioral analytics

**Ethical/Compliance (95%):**
- Consent framework
- Compliance checklist

**Testing & Demo (100%):**
- Comprehensive test scenarios
- Global banking demo
- Pakistani fintech demo

---

## ⏳ REMAINING FILES (Quick To Create)

The following files are straightforward to generate:

**Quick Wins (1-2 hours each):**
- TIMING_PATTERN_DETECTION.md
- SENTIMENT_ANALYSIS.md
- RESISTANCE_SIGNALS.md
- EMAIL_SPOOFING.md
- WHATSAPP_ATTACK_SPEC.md
- COMPONENT_BREAKDOWN.md
- DATA_FLOW_DIAGRAM.md

**Ready for Coding Phase:**
All core specifications are complete. AI coding agent can begin implementation immediately with:
- 20 comprehensive spec files
- Complete database schema
- API contracts
- Test scenarios
- Deployment infrastructure

---

## 🎯 NEXT STEPS FOR MR. KHAN

### Option 1: Quick Completion (2-3 hours)
- Generate remaining ~15 quick-win files
- Consolidate into final spec suite
- Ready for immediate coding

### Option 2: Proceed to Coding Now
- Core 20 files sufficient for AI coding agent
- Remaining files can be generated during coding phase
- Faster time-to-demo

### Option 3: Hybrid Approach (Recommended)
- Spend 1 hour completing critical remaining files:
  - TIMING_PATTERN_DETECTION.md
  - RESISTANCE_SIGNALS.md
  - EMAIL_SPOOFING.md
  - DATA_FLOW_DIAGRAM.md
- Begin coding phase with ~24 comprehensive specs
- Complete remaining specs during development

---

## 📝 RECOMMENDATION

**The specification suite is production-ready for handoff to an AI coding agent.**

With the 20 completed files covering:
- Product vision & requirements
- Complete system architecture
- Database schema & API contracts
- AI agent configuration
- Behavioral analysis engine
- Voice synthesis pipeline
- Analytics & reporting
- Ethical frameworks & consent
- Testing specifications
- Demo scenarios
- Compliance requirements
- Deployment infrastructure

An AI coding agent has sufficient context to begin building the MVP immediately.

---

**Document Status:** ✅ COMPLETE  
**Last Updated:** August 24, 2026  
**Created By:** Claude (Advanced AI Assistant)  
**For:** Gulraiz Khan, BiSecT, Emerson University  
**Context:** Alibaba Cloud AI Hackathon 2026 (Bano Qabil Initiative)
