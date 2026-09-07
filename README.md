# PhishYou: AI-Driven Social Engineering Simulation Platform

![PhishYou Badge](https://img.shields.io/badge/Alibaba%20Cloud%20AI%20Hackathon-2026-blue)
![Node.js](https://img.shields.io/badge/Node.js-20%2B-green)
![License](https://img.shields.io/badge/License-MIT-green)

> **Hackathon MVP:** PhishYou turns a security-simulation brief into an AI-assisted email campaign. An organization provides campaign context, the connected LLM helps initiate and run the campaign, messages are sent to approved targets, and recipient interactions—including replies—can drive context-aware follow-up responses.

**PhishYou** is an AI-driven social-engineering simulation platform for authorized security-awareness testing. Our vision is to move beyond static phishing templates toward controlled, context-aware simulations that help organizations understand how people interact with realistic social-engineering scenarios.

The platform is designed around a simple principle: **your infrastructure, your data, your keys, and your rules.**

> ⚠️ **Authorized use only.** PhishYou is intended for legitimate, consented security-awareness exercises involving approved organizations, systems, and target populations.

---

## 🎯 The Problem

Human behavior remains one of the hardest parts of organizational security to test.

Traditional awareness simulations often rely on fixed templates and predefined flows. They can measure whether someone clicked a link, but they struggle to simulate the dynamic nature of modern social engineering—where context changes, conversations continue, and an attacker adapts to what a person says.

Organizations need a safer way to test these scenarios without losing control over:

- Campaign context and authorization
- AI and provider credentials
- Target lists and data
- Message delivery
- Interaction monitoring
- Auditability and follow-up

## 💡 Our Vision

**PhishYou aims to make security simulations adaptive rather than static.**

An authorized campaign operator should be able to describe a scenario in natural language, provide the relevant organizational context, and allow an AI-assisted campaign engine to help translate that brief into a controlled simulation.

The broader product vision includes:

- Context-aware campaign orchestration
- Multi-turn AI-assisted interactions
- Behavioral and engagement analysis
- Configurable campaign intensity
- Multi-channel simulations
- After-action reporting and training recommendations
- Strong consent, audit, and organizational controls

Not every item in this vision is part of the current hackathon MVP. The implementation status below makes that distinction explicit.

---

# 🚀 What We Have Built — Hackathon MVP

The current MVP focuses on the core AI-powered campaign loop:

```text
Campaign Context
       ↓
Connected LLM
       ↓
AI-Assisted Campaign Initiation
       ↓
Sophisticated Context-Aware Emails
       ↓
Approved Target List
       ↓
Interaction Monitoring
       ↓
Recipient Reply?
   ↙              ↘
 No                Yes
 ↓                  ↓
Record activity   LLM generates a
                  context-aware reply
```

## 1. 🔌 LLM Integration

PhishYou includes an option to connect an LLM to the platform.

The LLM becomes part of the campaign workflow rather than being used only as a standalone text generator. Campaign context can be supplied to the AI when an authorized operator wants to initiate a campaign.

That context can include the purpose and scenario of the simulation, enabling the campaign flow to be tailored to the operator's brief.

## 2. 💬 AI-Assisted Campaign Initiation

Instead of requiring the operator to manually construct every message, the campaign can be initiated through an AI-assisted workflow.

The operator provides the relevant campaign context, and the connected LLM uses that context to help initiate the campaign and generate appropriate email content for the authorized simulation.

## 3. ✉️ Context-Aware Email Generation and Delivery

Once a campaign is initiated, the AI-generated content is used to create sophisticated, context-aware emails for the approved target population.

The MVP focuses on email as the implemented campaign channel.

## 4. 👁️ Target Interaction Monitoring

PhishYou monitors how targets interact with the campaign after messages are delivered.

This interaction layer is a critical part of the MVP because the campaign is not treated as a one-time send. Recipient activity becomes part of the campaign record and can inform the next stage of the interaction.

## 5. 🔄 AI-Powered Reply Handling

If a target replies to a campaign email, the LLM can generate a context-aware response based on the ongoing conversation and the campaign context.

This creates the foundation for a more realistic multi-turn simulation:

1. A campaign is initiated with context.
2. AI-assisted content is generated and delivered.
3. Target interactions are monitored.
4. If a recipient replies, the conversation context is passed back into the AI workflow.
5. The LLM generates an appropriate contextual response for the simulation.

### Why this matters

This is the core differentiator of the MVP. The system moves beyond a single static email and demonstrates the potential for an AI-assisted, conversational security-awareness simulation.

---

# ✨ Feature Status

| Capability | Status | Notes |
|---|---|---|
| LLM connection/integration | ✅ Implemented in MVP | Used in the campaign workflow |
| AI-assisted campaign initiation | ✅ Implemented in MVP | Campaign context is provided to the LLM |
| Context-aware email generation | ✅ Implemented in MVP | Core campaign capability |
| Email delivery workflow | ✅ Implemented in MVP | Used for the current campaign flow |
| Target interaction monitoring | ✅ Implemented in MVP | Monitors engagement with the campaign |
| AI handling of recipient replies | ✅ Implemented in MVP | Supports context-aware conversational follow-up |
| Multi-turn email conversations | 🧪 MVP foundation | Enabled through AI reply handling |
| Multi-channel campaigns | 🔭 Planned | Vision includes WhatsApp, LinkedIn, Instagram, SMS, and voice |
| Behavioral psychology engine | 🔭 Planned | Part of the broader product vision |
| Persistence tiers | 🔭 Planned | Aggressive, Balanced, and Cautious are proposed configurations |
| After-Action Reports | 🔭 Planned | Intended for post-campaign analysis |
| Voice simulation / Qwen TTS | 🔭 Planned | Not represented as a current MVP capability |
| Full enterprise compliance tooling | 🔭 Planned | Vision-stage architecture and controls |

**Legend:** ✅ implemented in the current MVP · 🧪 partially established/foundation exists · 🔭 planned or future scope

---

# 🏗️ MVP Architecture

The current product concept follows a self-controlled architecture:

```text
┌──────────────────────────────────────────────────────┐
│              Authorized Organization                 │
│                                                      │
│   Web UI / Dashboard                                 │
│          │                                           │
│          ▼                                           │
│   Campaign Context + Target Selection                │
│          │                                           │
│          ▼                                           │
│   Campaign Orchestration Layer                       │
│          │                                           │
│          ├───────────────┐                           │
│          ▼               ▼                           │
│     Connected LLM    Email Workflow                  │
│          │               │                           │
│          └───────┬───────┘                           │
│                  ▼                                   │
│          Authorized Targets                          │
│                  │                                   │
│                  ▼                                   │
│         Interaction Monitoring                       │
│                  │                                   │
│          Reply / Response Event                      │
│                  │                                   │
│                  ▼                                   │
│       Context-Aware AI Follow-up                     │
└──────────────────────────────────────────────────────┘
```

### Design Principle

The architecture is intended to keep the organization in control of the campaign environment, provider credentials, and operational rules. External AI or email providers may still process requests when their services are used.

---

# 📖 How the MVP Works

## Step 1: Connect an LLM

An authorized operator connects the LLM used by the campaign workflow and configures the required credentials.

## Step 2: Provide Campaign Context

The operator describes the approved simulation scenario.

For example:

```text
Run an authorized security-awareness simulation for an approved department.

Campaign theme: invoice-related social engineering.
Audience: pre-approved targets only.
Tone: realistic but within the organization's approved rules.
```

The campaign context gives the AI the information it needs to participate in campaign initiation and follow-up.

## Step 3: Initiate the Campaign

The LLM-assisted workflow uses the supplied context to help create and initiate the campaign.

For the current MVP, the primary implementation is an **email-based simulation**.

## Step 4: Deliver and Monitor

Campaign messages are delivered to approved targets, and the platform monitors how recipients interact with the campaign.

## Step 5: Handle Replies

When a recipient replies, the relevant conversation and campaign context can be passed back into the LLM workflow.

The AI can then generate a context-aware response, allowing the simulation to continue as a controlled multi-turn interaction.

---

# 🌍 Product Roadmap

The hackathon MVP proves the core loop. The broader PhishYou vision expands from there.

## Phase 1 — Current MVP

- [x] LLM integration
- [x] AI-assisted campaign initiation
- [x] Context-aware email generation
- [x] Email campaign delivery
- [x] Interaction monitoring
- [x] AI-assisted handling of recipient replies

## Phase 2 — Campaign Intelligence

- [ ] Rich campaign analytics
- [ ] Behavioral and engagement analysis
- [ ] Configurable campaign intensity
- [ ] Campaign templates and reusable scenarios
- [ ] Expanded audit history
- [ ] After-action reporting

## Phase 3 — Multi-Channel Simulation

- [ ] WhatsApp simulations
- [ ] LinkedIn scenarios
- [ ] Instagram direct-message scenarios
- [ ] SMS / smishing scenarios
- [ ] Voice simulations
- [ ] Qwen TTS experimentation where appropriate

## Phase 4 — Enterprise Controls

- [ ] Organization-wide campaign governance
- [ ] Configurable consent and approval workflows
- [ ] Role-based access control
- [ ] Data-retention controls
- [ ] Policy gap analysis
- [ ] Training recommendations

---

# 🛡️ Ethical Framework

PhishYou is designed for **authorized security-awareness testing**, not unauthorized access or deception.

Every deployment should establish clear organizational controls around:

### Consent and Approval

- Campaigns should have explicit organizational authorization.
- Target populations should be approved before campaign execution.
- Sensitive roles should be handled according to organizational policy.
- Campaign boundaries should be defined before launch.

### Auditability

Campaign operations should be traceable so an organization can understand:

- Who initiated a campaign
- Which targets were authorized
- What scenario was approved
- When messages and follow-ups occurred

### Psychological Safety

The purpose of a simulation is to improve resilience and awareness—not to shame or punish individuals.

Campaign results should be used to identify training opportunities and systemic security gaps.

---

# 🔐 Data and Privacy Direction

The project's architecture emphasizes organizational control over sensitive campaign information.

Depending on the deployment configuration, organizations should understand exactly where the following information is processed and stored:

- Campaign metadata
- Target information
- Interaction events
- AI prompts and conversation context
- Provider credentials and API keys

The project vision favors minimizing unnecessary data collection and keeping campaign data under organizational control wherever the deployment architecture allows.

---

# 🧰 Technology Direction

The repository describes the following technology direction:

| Area | Technology / Direction |
|---|---|
| AI / LLM | Configurable LLM integration; Alibaba Qwen is part of the project direction |
| Database | SQLite in the documented local architecture |
| Backend | Node.js + Express API |
| Frontend | React + Vite dashboard |
| Delivery | Email in the current MVP |
| Future channels | Messaging, social platforms, SMS, and voice |
| Deployment | Organization-controlled / self-hosted direction |

> Implementation details can evolve as the project develops. The **MVP Feature Status** section above is the source of truth for what is currently represented as achieved.

---

# 🚀 Setup

## Prerequisites

- Node.js 20+
- npm
- Credentials for an LLM provider when enabling AI campaign orchestration
- SMTP/IMAP credentials when connecting a real mailbox for outbound delivery and inbound reply monitoring

## First-time setup

```bash
git clone https://github.com/gux-htm/PhishYou.git
cd PhishYou
./setup.sh
./run.sh
```

`setup.sh` installs backend and frontend dependencies, creates `backend/.env` when needed, initializes the SQLite schema, and runs production builds for both applications.

`run.sh` starts the backend and frontend together. Stop both with `Ctrl+C`.

Open `http://localhost:5173` after the servers start. The backend health endpoint is `http://localhost:4000/health`.

## LLM setup

After registration and sign-in:

1. Open **Tool Settings → LLM**.
2. Enter the provider, model, endpoint, and API key.
3. Test the connection and save it.
4. Return to **Command** to create a campaign conversation.

LLM credentials entered through the UI are persisted in the application's local configuration store. `backend/.env` can still provide host-level values for deployments that manage secrets outside the application.

## Email connector

Configure email from **Tool Settings → Email**. SMTP is used for outbound campaign messages and IMAP is used for inbound reply monitoring. For local development, leave the connector unconfigured until you are ready to connect an authorized mailbox.

## Useful commands

```bash
# Re-run database initialization
npm --prefix backend run init-db

# Build backend only
npm --prefix backend run build

# Build frontend only
npm --prefix frontend run build

# Start backend only
npm --prefix backend run dev

# Start frontend only
npm --prefix frontend run dev
```

# 📁 Project Structure

```text
backend/            Express API, SQLite persistence, campaign agent, LLM and email services
frontend/           React + Vite application
PHISHYOU_SPECS/     Product and architecture specifications
setup.sh            First-time installation and initialization
run.sh              Local full-stack runner
```

The MVP is implemented as a full-stack application with separate frontend and backend applications, while the specifications document the broader product direction.

---

# 🤝 Team & Attribution

**PhishYou** is developed by the **BiSecT Security Research Team** at Emerson University:

- **Gulraiz Khan** — Lead Architect & Product
- **Omais Faheem** — Core Development
- **Ateeq Ur Rehman** — Security & Testing

Developed for the **Alibaba Cloud AI Hackathon 2026** under the **Bano Qabil initiative**.

---

# 🧪 Testing & Validation

Before a demo or deployment, validate the implemented campaign loop with the application's current services:

- LLM connection and configuration
- Campaign initiation from the Command workflow
- Context-aware email generation
- SMTP delivery through an authorized mailbox
- IMAP inbound reply monitoring
- Reply correlation and context continuity
- AI-assisted follow-up handling
- SQLite persistence and campaign event tracking
- Frontend and backend production builds

The setup scripts and npm commands above are the authoritative starting point for the current repository.

---

# ❓ FAQ

### What is PhishYou?

PhishYou is an AI-driven platform for authorized social-engineering and security-awareness simulations. The current MVP focuses on AI-assisted email campaigns and context-aware reply handling.

### What has the MVP actually achieved?

The current MVP demonstrates LLM integration, AI-assisted campaign initiation, sophisticated context-aware email generation and delivery, interaction monitoring, and AI-generated contextual responses when recipients reply.

### Is PhishYou already a complete multi-channel enterprise platform?

No. Multi-channel delivery, advanced behavioral analytics, persistence tiers, voice simulation, comprehensive after-action reports, and broader enterprise controls are part of the product vision and roadmap rather than all being claimed as current MVP functionality.

### Does PhishYou support AI conversations?

The MVP establishes a conversational workflow for email replies: when a recipient responds, the relevant context can be used by the LLM to generate a context-aware follow-up.

### Is it intended for real phishing?

No. PhishYou should only be used for explicitly authorized security-awareness exercises involving systems, accounts, sender identities, and targets that the organization is permitted to test.

---

# 📝 Hackathon Value Proposition

**PhishYou demonstrates how LLMs can transform security-awareness simulations from static templates into controlled, context-aware interactions.**

The MVP's central innovation is the AI-driven campaign loop:

> **Describe the scenario → let AI help initiate the campaign → deliver context-aware emails → monitor interaction → respond intelligently when the conversation continues.**

That creates a foundation for a future platform where organizations can run more realistic, measurable, and adaptable security-awareness exercises while maintaining clear authorization and governance.

---

# 📄 License

PhishYou is released under the **MIT License**. See `LICENSE` for details.

---

# 🔗 Resources

- **GitHub Repository:** https://github.com/gux-htm/phishyou
- **Alibaba Qwen:** https://www.alibabacloud.com/en/qwen
- **OWASP:** https://owasp.org/
- **SANS Institute:** https://www.sans.org/

---

# ⚠️ Disclaimer

**PhishYou is a security-awareness and simulation tool.**

Use it only:

- With explicit organizational authorization
- Against systems and targets you own or have permission to test
- With approved sender identities and provider accounts
- In compliance with applicable laws, regulations, and organizational policies
- For legitimate training, research, or security-testing purposes

Unauthorized use to deceive, intercept, access, or harm people or systems is prohibited.

---

## **PhishYou: Making Organizations More Resilient Through Smarter, Authorized Simulations.**

*Developed for the Alibaba Cloud AI Hackathon 2026 | BiSecT Security Research Team, Emerson University*
