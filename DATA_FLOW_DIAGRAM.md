# Data Flow Diagram Specification

**Document Version:** 1.0  
**Last Updated:** January 2025  
**Status:** Specification Complete

---

## Overview

This document provides comprehensive data flow diagrams for PhishYou, illustrating how data moves through the system across different workflows, components, and security boundaries.

---

## System Context Diagram (Level 0)

```
┌─────────────────────────────────────────────────────────────────┐
│                        External Systems                          │
└─────────────────────────────────────────────────────────────────┘
                                 │
                    ┌────────────┼────────────┐
                    │            │            │
                    ▼            ▼            ▼
            ┌───────────┐  ┌──────────┐  ┌──────────┐
            │  SendGrid │  │ OpenAI   │  │  Auth    │
            │  (Email)  │  │ (AI Gen) │  │ Provider │
            └─────┬─────┘  └────┬─────┘  └────┬─────┘
                  │             │             │
                  │             │             │
    ══════════════╪═════════════╪═════════════╪══════════════
                  │             │             │
                  ▼             ▼             ▼
         ┌────────────────────────────────────────────┐
         │                                            │
         │            PhishYou Platform               │
         │                                            │
         │  ┌──────────┐  ┌──────────┐  ┌─────────┐ │
         │  │ Backend  │  │ Frontend │  │Database │ │
         │  │   API    │◄─┤   SPA    │  │  (PG)   │ │
         │  └────┬─────┘  └──────────┘  └────┬────┘ │
         │       │                            │      │
         │       └────────────────────────────┘      │
         │                                            │
         └────────────────────────────────────────────┘
                           │
                           │
    ═══════════════════════╪═══════════════════════════
                           │
                           ▼
                  ┌─────────────────┐
                  │      Users       │
                  ├─────────────────┤
                  │ • Administrators│
                  │ • Staff Members │
                  │ • Learners      │
                  │ • Managers      │
                  └─────────────────┘
```

---

## Campaign Creation and Launch Flow (Level 1)

```
┌─────────┐
│  Staff  │
│  User   │
└────┬────┘
     │
     │ 1. Create Campaign
     │    POST /api/v1/campaigns
     │    {name, scenarios, users, schedule}
     ▼
┌─────────────────────┐
│   Campaign Router   │
│  campaigns.py       │
└─────────┬───────────┘
          │
          │ 2. Validate & Store
          │
          ▼
     ┌─────────┐         ┌──────────────┐
     │Database │◄────────┤ Validation   │
     │campaigns│         │ • Permissions │
     └────┬────┘         │ • Org scope  │
          │              │ • User limits │
          │              └──────────────┘
          │
          │ 3. Campaign Stored
          │
          ▼
┌─────────────────────┐
│  Assignment         │
│  Creation Service   │
└─────────┬───────────┘
          │
          │ 4. Create Assignments
          │    for each user
          │
          ▼
┌─────────────────────┐         ┌───────────────┐
│   assignments       │         │  Unique IDs   │
│   table             │◄────────┤  Tracking URLs│
└─────────┬───────────┘         └───────────────┘
          │
          │ 5. Launch Campaign
          │
          ▼
┌─────────────────────┐
│  Email Service      │
│  email_service.py   │
└─────────┬───────────┘
          │
          │ 6. Queue Emails
          │
          ▼
┌─────────────────────┐
│   email_queue       │
│   table             │
└─────────┬───────────┘
          │
          │ 7. Process Queue
          │
          ▼
┌─────────────────────┐         ┌──────────────┐
│   SendGrid API      │◄────────┤ Template     │
│                     │         │ Rendering    │
└─────────┬───────────┘         └──────────────┘
          │
          │ 8. Deliver Email
          │
          ▼
     ┌─────────┐
     │  User   │
     │ Mailbox │
     └─────────┘
```

---

## Email Interaction Flow (Level 1)

```
┌─────────┐
│  User   │
└────┬────┘
     │
     │ 1. Opens Email
     │    (Tracking pixel loads)
     │
     ▼
┌─────────────────────────────┐
│  GET /track/open/{msg_id}   │
│  tracking pixel endpoint    │
└────────────┬────────────────┘
             │
             │ 2. Log Open Event
             │
             ▼
        ┌──────────┐
        │email_    │
        │tracking  │
        │table     │
        └────┬─────┘
             │
             │ 3. Update Assignment
             │
             ▼
        ┌──────────┐
        │assignment│
        │status    │
        └──────────┘
             
             
┌─────────┐
│  User   │
└────┬────┘
     │
     │ 4. Clicks Link
     │    https://phishyou.training/land?sid=xxx&mid=yyy
     │
     ▼
┌──────────────────────────────┐
│  Landing Page Load           │
│  GET /land                   │
└────────────┬─────────────────┘
             │
             │ 5. Log Click Event
             │
             ▼
        ┌──────────┐
        │email_    │
        │tracking  │
        └────┬─────┘
             │
             │ 6. Load Scenario
             │
             ▼
        ┌──────────┐         ┌────────────────┐
        │scenarios │◄────────┤ Template       │
        │table     │         │ Engine         │
        └────┬─────┘         └────────────────┘
             │
             │ 7. Render Page
             │
             ▼
        ┌──────────┐         ┌────────────────┐
        │Landing   │◄────────┤ Tracking JS    │
        │Page HTML │         │ Injected       │
        └────┬─────┘         └────────────────┘
             │
             │ 8. Display to User
             │
             ▼
        ┌──────────┐
        │User sees │
        │fake site │
        └──────────┘
```

---

## Form Submission and Assessment Flow (Level 1)

```
┌─────────┐
│  User   │
└────┬────┘
     │
     │ 1. Enters Data
     │    (username, password, etc.)
     │
     ▼
┌──────────────────────────────┐
│  Frontend Tracking           │
│  timing_tracker.js           │
└────────────┬─────────────────┘
             │
             │ 2. Capture Interactions
             │    • Field timing
             │    • Mouse movements
             │    • Keystrokes pattern
             │
             ▼
        ┌──────────────┐
        │ Local Buffer │
        └────┬─────────┘
             │
             │ 3. Submit Form
             │    POST /simulate/submit
             │
             ▼
┌──────────────────────────────┐
│  Submission Handler          │
│  learning.py                 │
└────────────┬─────────────────┘
             │
             ├─── 4a. Store Submission
             │
             ▼
        ┌──────────┐
        │simulation│
        │_data     │
        └──────────┘
             
             │
             ├─── 4b. Analyze Timing
             │
             ▼
        ┌──────────────┐         ┌────────────────┐
        │Timing        │◄────────┤• Anomaly detect│
        │Analysis      │         │• Pattern match │
        │Engine        │         │• Baseline comp │
        └────┬─────────┘         └────────────────┘
             │
             │
             ├─── 4c. Detect Resistance
             │
             ▼
        ┌──────────────┐         ┌────────────────┐
        │Resistance    │◄────────┤• Too fast?     │
        │Detection     │         │• Fake data?    │
        │Engine        │         │• No engagement?│
        └────┬─────────┘         └────────────────┘
             │
             │
             └─── 5. Comprehensive Score
                  │
                  ▼
             ┌──────────────┐
             │ Risk Score   │
             │ Calculation  │
             └────┬─────────┘
                  │
                  │ 6. Update Assignment
                  │
                  ▼
             ┌──────────────┐
             │ assignments  │
             │ • status     │
             │ • score      │
             │ • failed_at  │
             └────┬─────────┘
                  │
                  │ 7. Trigger Actions
                  │
                  ▼
             ┌──────────────┐         ┌────────────────┐
             │Consequence   │────────►│• Send email    │
             │Engine        │         │• Assign training│
             └──────────────┘         │• Notify manager│
                                      └────────────────┘
```

---

## AI Content Generation Flow (Level 1)

```
┌─────────┐
│  Staff  │
└────┬────┘
     │
     │ 1. Request AI Generation
     │    POST /api/v1/ai/generate
     │    {scenario_type, context, target_audience}
     │
     ▼
┌──────────────────────────────┐
│  AI Router                   │
│  ai.py                       │
└────────────┬─────────────────┘
             │
             │ 2. Check Consent
             │
             ▼
        ┌──────────────┐
        │organizations │
        │ai_enabled    │
        └────┬─────────┘
             │
             │ 3. If Consent = False
             │
             ▼
        ┌──────────────┐
        │Local Template│◄───── Offline Mode
        │Generation    │       (No external API)
        └────┬─────────┘
             │
             │
             │ 4. If Consent = True
             │
             ▼
┌──────────────────────────────┐
│  AI Generation Service       │
└────────────┬─────────────────┘
             │
             │ 5. Build Prompt
             │
             ▼
        ┌──────────────┐         ┌────────────────┐
        │Prompt        │◄────────┤• Safety rules  │
        │Engineering   │         │• Phishing specs│
        │              │         │• Tone guidance │
        └────┬─────────┘         └────────────────┘
             │
             │ 6. Call OpenAI API
             │
             ▼
┌──────────────────────────────┐
│  OpenAI API                  │
│  gpt-4-turbo                 │
└────────────┬─────────────────┘
             │
             │ 7. Receive Content
             │
             ▼
        ┌──────────────┐         ┌────────────────┐
        │Content       │◄────────┤• Profanity scan│
        │Validation    │         │• Safety check  │
        │              │         │• Quality review│
        └────┬─────────┘         └────────────────┘
             │
             │ 8. Store Generated Content
             │
             ▼
        ┌──────────────┐
        │ai_generation_│
        │log table     │
        └────┬─────────┘
             │
             │ 9. Return to User
             │
             ▼
        ┌──────────────┐
        │  Frontend    │
        │  Display     │
        └──────────────┘
```

---

## Learning and Training Flow (Level 1)

```
┌─────────┐
│ Learner │
└────┬────┘
     │
     │ 1. Access Training
     │    GET /api/v1/learning/modules
     │
     ▼
┌──────────────────────────────┐
│  Learning Router             │
│  learning.py                 │
└────────────┬─────────────────┘
             │
             │ 2. Check Assignment
             │
             ▼
        ┌──────────────┐
        │assignments   │
        │• user_id     │
        │• status      │
        └────┬─────────┘
             │
             │ 3. Load Assigned Modules
             │
             ▼
┌──────────────────────────────┐
│  Training Module Service     │
└────────────┬─────────────────┘
             │
             ├─── 4a. Theory Module
             │
             ▼
        ┌──────────────┐         ┌────────────────┐
        │Content       │◄────────┤• Text          │
        │Delivery      │         │• Video         │
        │              │         │• Interactive   │
        └────┬─────────┘         └────────────────┘
             │
             │
             ├─── 4b. Practice Module
             │
             ▼
        ┌──────────────┐         ┌────────────────┐
        │Simulated     │◄────────┤• Safe examples │
        │Phishing      │         │• Hover practice│
        │Examples      │         │• URL analysis  │
        └────┬─────────┘         └────────────────┘
             │
             │
             └─── 4c. Assessment
                  │
                  ▼
             ┌──────────────┐         ┌────────────────┐
             │Quiz/Test     │◄────────┤• Multiple choice│
             │              │         │• Scenario based│
             └────┬─────────┘         │• Practical test│
                  │                   └────────────────┘
                  │
                  │ 5. Submit Answers
                  │    POST /api/v1/learning/submit
                  │
                  ▼
             ┌──────────────┐
             │Auto-grading  │
             │Engine        │
             └────┬─────────┘
                  │
                  │ 6. Calculate Score
                  │
                  ▼
             ┌──────────────┐
             │training_     │
             │completion    │
             │table         │
             └────┬─────────┘
                  │
                  │ 7. Update Status
                  │
                  ▼
             ┌──────────────┐
             │assignments   │
             │status=       │
             │'completed'   │
             └────┬─────────┘
                  │
                  │ 8. Certificate
                  │
                  ▼
             ┌──────────────┐
             │Generate      │
             │Certificate   │
             └──────────────┘
```

---

## Reporting and Analytics Flow (Level 1)

```
┌─────────┐
│Manager/ │
│ Admin   │
└────┬────┘
     │
     │ 1. Request Report
     │    GET /api/v1/reports/campaign/{id}
     │
     ▼
┌──────────────────────────────┐
│  Reports Router              │
│  reports.py                  │
└────────────┬─────────────────┘
             │
             │ 2. Query Data Sources
             │
             ├────────┬────────┬────────┬────────┐
             │        │        │        │        │
             ▼        ▼        ▼        ▼        ▼
        ┌────────┬────────┬────────┬────────┬────────┐
        │campaigns│assign- │email_  │timing_ │simula- │
        │        │ments   │tracking│events  │tion    │
        └────┬───┴────┬───┴────┬───┴────┬───┴────┬───┘
             │        │        │        │        │
             └────────┴────────┴────────┴────────┘
                           │
                           │ 3. Aggregate Data
                           │
                           ▼
                  ┌──────────────────┐
                  │Analytics Engine  │
                  └────────┬─────────┘
                           │
                           ├─── 4a. Calculate Metrics
                           │
                           ▼
                      ┌──────────┐
                      │• Click   │
                      │  rates   │
                      │• Open    │
                      │  rates   │
                      │• Fail    │
                      │  rates   │
                      └────┬─────┘
                           │
                           ├─── 4b. Identify Trends
                           │
                           ▼
                      ┌──────────┐
                      │• Time    │
                      │  series  │
                      │• Cohort  │
                      │  analysis│
                      │• Patterns│
                      └────┬─────┘
                           │
                           ├─── 4c. Risk Scoring
                           │
                           ▼
                      ┌──────────┐
                      │• High    │
                      │  risk    │
                      │  users   │
                      │• Dept    │
                      │  scores  │
                      └────┬─────┘
                           │
                           │ 5. Generate Report
                           │
                           ▼
                  ┌──────────────────┐
                  │Report Formatter  │
                  └────────┬─────────┘
                           │
                           ├─── JSON (API)
                           │
                           ├─── PDF Export
                           │
                           └─── CSV Export
                                │
                                │ 6. Return to User
                                │
                                ▼
                           ┌─────────┐
                           │Dashboard│
                           │Display  │
                           └─────────┘
```

---

## Authentication and Authorization Flow (Level 1)

```
┌─────────┐
│  User   │
└────┬────┘
     │
     │ 1. Login Request
     │    POST /api/v1/auth/login
     │    {email, password}
     │
     ▼
┌──────────────────────────────┐
│  Auth Router                 │
│  auth.py                     │
└────────────┬─────────────────┘
             │
             │ 2. Validate Credentials
             │
             ▼
        ┌──────────────┐         ┌────────────────┐
        │users table   │◄────────┤Argon2 Password │
        │              │         │Verification    │
        └────┬─────────┘         └────────────────┘
             │
             │ 3. If Valid
             │
             ▼
┌──────────────────────────────┐
│  Token Generation            │
└────────────┬─────────────────┘
             │
             │ 4. Create Session
             │
             ▼
        ┌──────────────┐         ┌────────────────┐
        │sessions      │◄────────┤• JWT token     │
        │table         │         │• Expiry time   │
        └────┬─────────┘         │• CSRF token    │
             │                   └────────────────┘
             │
             │ 5. Return Tokens
             │
             ▼
        ┌──────────────┐
        │  Client      │
        │  Storage     │
        └────┬─────────┘
             │
             │ 6. Subsequent Requests
             │    Authorization: Bearer <token>
             │
             ▼
┌──────────────────────────────┐
│  Middleware                  │
│  security.py                 │
└────────────┬─────────────────┘
             │
             ├─── Verify Token
             │
             ▼
        ┌──────────────┐
        │JWT Validation│
        └────┬─────────┘
             │
             ├─── Load User Context
             │
             ▼
        ┌──────────────┐         ┌────────────────┐
        │users +       │         │• user_id       │
        │organizations │────────►│• org_id        │
        │              │         │• role          │
        └──────────────┘         │• permissions   │
                                 └────────────────┘
             │
             ├─── Check Permissions
             │
             ▼
        ┌──────────────┐
        │Authorization │
        │Rules         │
        └────┬─────────┘
             │
             │ If Authorized
             │
             ▼
        ┌──────────────┐
        │  Process     │
        │  Request     │
        └──────────────┘
```

---

## Data Storage Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                     PostgreSQL Database                      │
├─────────────────────────────────────────────────────────────┤
│                                                              │
│  ┌────────────────────────────────────────────────────┐    │
│  │            Core Tables                             │    │
│  ├────────────────────────────────────────────────────┤    │
│  │  • organizations     - Organization accounts       │    │
│  │  • users            - User accounts & profiles     │    │
│  │  • sessions         - Active user sessions         │    │
│  └────────────────────────────────────────────────────┘    │
│                                                              │
│  ┌────────────────────────────────────────────────────┐    │
│  │           Campaign Tables                          │    │
│  ├────────────────────────────────────────────────────┤    │
│  │  • campaigns        - Campaign definitions         │    │
│  │  • scenarios        - Phishing scenarios           │    │
│  │  • assignments      - User-campaign assignments    │    │
│  └────────────────────────────────────────────────────┘    │
│                                                              │
│  ┌────────────────────────────────────────────────────┐    │
│  │            Email Tables                            │    │
│  ├────────────────────────────────────────────────────┤    │
│  │  • email_queue      - Outbound email queue         │    │
│  │  • email_tracking   - Open/click events            │    │
│  └────────────────────────────────────────────────────┘    │
│                                                              │
│  ┌────────────────────────────────────────────────────┐    │
│  │          Interaction Tables                        │    │
│  ├────────────────────────────────────────────────────┤    │
│  │  • timing_events    - Timing analysis data         │    │
│  │  • simulation_data  - Form submissions             │    │
│  │  • resistance_flags - Resistance indicators        │    │
│  └────────────────────────────────────────────────────┘    │
│                                                              │
│  ┌────────────────────────────────────────────────────┐    │
│  │           Learning Tables                          │    │
│  ├────────────────────────────────────────────────────┤    │
│  │  • training_modules - Training content             │    │
│  │  • module_progress  - User progress tracking       │    │
│  │  • assessments      - Quiz/test results            │    │
│  └────────────────────────────────────────────────────┘    │
│                                                              │
│  ┌────────────────────────────────────────────────────┐    │
│  │            Audit Tables                            │    │
│  ├────────────────────────────────────────────────────┤    │
│  │  • audit_log        - System audit trail           │    │
│  │  • consent_records  - User consent tracking        │    │
│  │  • ai_generation_log - AI usage logs               │    │
│  └────────────────────────────────────────────────────┘    │
│                                                              │
└─────────────────────────────────────────────────────────────┘
```

---

## Security Boundaries

```
┌─────────────────────────────────────────────────────────────┐
│                      Public Internet                         │
└──────────────────────────────┬──────────────────────────────┘
                               │
                               │ HTTPS/TLS
                               │
                     ┌─────────▼─────────┐
                     │   Load Balancer   │
                     └─────────┬─────────┘
                               │
    ═══════════════════════════╪═══════════════════════════
    │                 DMZ / Public Zone                    │
    ═══════════════════════════╪═══════════════════════════
                               │
                     ┌─────────▼─────────┐
                     │   Web Server      │
                     │   (FastAPI)       │
                     └─────────┬─────────┘
                               │
                     ┌─────────┴─────────┐
                     │                   │
            Authentication        Authorization
                     │                   │
                     └─────────┬─────────┘
                               │
    ═══════════════════════════╪═══════════════════════════
    │              Application Zone                        │
    ═══════════════════════════╪═══════════════════════════
                               │
                     ┌─────────▼─────────┐
                     │  Business Logic   │
                     │  (Routers/Services│
                     └─────────┬─────────┘
                               │
                               │
    ═══════════════════════════╪═══════════════════════════
    │               Data Zone                              │
    ═══════════════════════════╪═══════════════════════════
                               │
                     ┌─────────▼─────────┐
                     │   Database        │
                     │   (PostgreSQL)    │
                     │   • Encrypted     │
                     │   • Access control│
                     └───────────────────┘
                     
                     
    ═══════════════════════════╪═══════════════════════════
    │          External Services Zone                      │
    ═══════════════════════════╪═══════════════════════════
                               │
                     ┌─────────┴─────────┐
                     │                   │
              ┌──────▼──────┐    ┌──────▼──────┐
              │  SendGrid   │    │   OpenAI    │
              │  (Email)    │    │   (AI Gen)  │
              │             │    │             │
              │ • API Key   │    │ • API Key   │
              │ • Rate Limit│    │ • Rate Limit│
              └─────────────┘    │ • Consent   │
                                 └─────────────┘
```

---

## Data Privacy Flow

```
┌─────────┐
│  User   │
└────┬────┘
     │
     │ 1. Personal Data Collected
     │    • Email address
     │    • Name (optional)
     │    • Department (optional)
     │    • Interaction data
     │
     ▼
┌──────────────────────────────┐
│  Consent Gate                │
└────────────┬─────────────────┘
             │
             │ 2. Check Consent
             │
             ▼
        ┌──────────────┐
        │consent_      │
        │records       │
        └────┬─────────┘
             │
             ├─── If Consent Given
             │
             ▼
        ┌──────────────┐         ┌────────────────┐
        │Store with    │◄────────┤• Encryption    │
        │Full Detail   │         │• Organization  │
        │              │         │  isolation     │
        └────┬─────────┘         └────────────────┘
             │
             │
             ├─── For External Services
             │
             ▼
        ┌──────────────┐         ┌────────────────┐
        │Additional    │◄────────┤AI: Consent req │
        │Consent Check │         │Email: Implicit │
        └────┬─────────┘         └────────────────┘
             │
             │
             └─── Data Retention
                  │
                  ▼
             ┌──────────────┐
             │Auto-delete   │
             │after period  │
             │(90-365 days) │
             └──────────────┘
                  │
                  │
             ┌────▼─────────┐
             │Anonymize     │
             │or Delete     │
             └──────────────┘
```

---

## Error Handling Flow

```
┌─────────────┐
│Any Component│
└──────┬──────┘
       │
       │ Error Occurs
       │
       ▼
┌──────────────────┐
│Exception Handler │
└────────┬─────────┘
         │
         ├─── Log Error
         │
         ▼
    ┌────────┐         ┌────────────────┐
    │audit   │◄────────┤• Timestamp     │
    │_log    │         │• User context  │
    └────────┘         │• Stack trace   │
                       │• Request data  │
                       └────────────────┘
         │
         ├─── Sanitize for User
         │
         ▼
    ┌──────────────┐
    │Remove:       │
    │• Stack traces│
    │• DB details  │
    │• API keys    │
    │• User IDs    │
    └────┬─────────┘
         │
         │ Return Safe Message
         │
         ▼
    ┌──────────────┐
    │  User sees:  │
    │ "An error    │
    │  occurred"   │
    └──────────────┘
```

---

## Implementation Notes

### Data Flow Principles

1. **Unidirectional Flow**: Data flows in one direction through layers
2. **Layer Separation**: Clear boundaries between presentation, logic, data
3. **Security at Boundaries**: Validate at every boundary crossing
4. **Audit Everything**: Log all state changes and sensitive operations
5. **Fail Securely**: Errors should not expose sensitive information

### Performance Considerations

1. **Database Indexing**: Index frequently queried fields
2. **Caching**: Cache expensive calculations (campaign stats, baselines)
3. **Async Operations**: Use async for I/O-bound operations (email, AI)
4. **Batch Processing**: Queue and batch email sends
5. **Pagination**: Paginate large result sets

### Monitoring Points

1. **Request Rate**: Monitor API request patterns
2. **Error Rate**: Track error rates per endpoint
3. **Response Time**: Measure endpoint latency
4. **Queue Depth**: Monitor email queue backlog
5. **External API**: Track third-party API health

---

## Diagram Legend

```
┌─────────┐
│ Process │  - Action or processing step
└─────────┘

┌─────────┐
│Database │  - Data storage
│  Table  │
└─────────┘

   ───►     - Data flow direction

   ════     - Security/trust boundary

   ├───     - Multiple parallel flows

   ◄───►    - Bidirectional flow
```

---

**Document Status:** ✅ COMPLETE  
**Next Steps:** Use these diagrams for system documentation and developer onboarding
