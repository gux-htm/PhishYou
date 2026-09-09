<div align="center">

<img src="https://img.shields.io/badge/BiSecT_SECURITY_RESEARCH-0B1220?style=for-the-badge" alt="BiSecT Security Research" />

# PhishYou

### Realistic conversations. Stronger security awareness.

AI-assisted social-engineering simulations for authorized security testing.

<p>
  <img src="https://img.shields.io/badge/Alibaba_Cloud_AI_Hackathon-2026-FF6A00?style=flat-square" alt="Alibaba Cloud AI Hackathon 2026" />
  <img src="https://img.shields.io/badge/Stage-Hackathon_MVP-8B5CF6?style=flat-square" alt="Hackathon MVP" />
  <img src="https://img.shields.io/badge/Node.js-20%2B-339933?style=flat-square&logo=nodedotjs&logoColor=white" alt="Node.js 20 or later" />
  <img src="https://img.shields.io/badge/License-MIT-22C55E?style=flat-square" alt="MIT License" />
</p>

<p>
  <a href="#overview">Overview</a> &nbsp;·&nbsp;
  <a href="#the-mvp">MVP</a> &nbsp;·&nbsp;
  <a href="#quick-start">Quick start</a> &nbsp;·&nbsp;
  <a href="#roadmap">Roadmap</a> &nbsp;·&nbsp;
  <a href="#team">Team</a>
</p>

**Your infrastructure. Your data. Your keys. Your rules.**

</div>

---

> [!IMPORTANT]
> **Built for authorized simulations.** Use PhishYou only for explicitly approved security-awareness exercises involving permitted organizations, systems, sender identities, and target populations.

## Overview

Traditional phishing simulations often end at a click. Real social engineering evolves through context, conversation, and follow-up.

**PhishYou brings that conversational dimension to controlled security-awareness testing.** An operator provides an approved campaign brief, a connected LLM helps generate email content, and recipient interactions—including replies—can inform context-aware follow-ups.

The hackathon MVP demonstrates this core email workflow. Advanced analytics, additional channels, and enterprise governance remain on the roadmap.

| Context-led campaigns | Conversations that continue | Organizational control |
| :--- | :--- | :--- |
| Turn an approved scenario into AI-assisted email content. | Use campaign and conversation context to generate follow-up replies. | Configure your providers, credentials, target population, and campaign rules. |

## The MVP

### One brief. A connected campaign loop.

```mermaid
flowchart LR
    A[Approved campaign brief] --> B[Connected LLM]
    B --> C[Generate and deliver email]
    C --> D[Approved recipients]
    D --> E[Monitor interactions]
    E --> F{Recipient replies?}
    F -->|No| G[Record activity]
    F -->|Yes| H[Generate contextual follow-up]
    H --> D

    classDef context fill:#172554,stroke:#60A5FA,color:#EFF6FF
    classDef ai fill:#2E1065,stroke:#A78BFA,color:#F5F3FF
    classDef activity fill:#052E2B,stroke:#2DD4BF,color:#F0FDFA
    class A,D context
    class B,H ai
    class C,E,F,G activity
```

### What works today

| Capability | Status | What it does |
| :--- | :---: | :--- |
| **LLM integration** | ✅ MVP | Connects a language model to the campaign workflow. |
| **AI-assisted initiation** | ✅ MVP | Uses the operator’s campaign context to help initiate a simulation. |
| **Context-aware emails** | ✅ MVP | Generates email content tailored to the approved brief. |
| **Email delivery** | ✅ MVP | Delivers campaign messages through the email workflow. |
| **Interaction monitoring** | ✅ MVP | Records recipient engagement with the campaign. |
| **AI reply handling** | ✅ MVP | Generates contextual responses to recipient replies. |
| **Multi-turn conversations** | 🧪 Foundation | Establishes the conversational loop through reply handling. |

**The key idea:** a simulation can continue after the first message, using the conversation’s context to inform the next response.

## Architecture

The project follows an organization-controlled, self-hosted direction, with configurable AI and email services.

```mermaid
flowchart TB
    subgraph ORG[Organization-controlled deployment]
        UI[Web dashboard] --> BRIEF[Campaign context and target selection]
        BRIEF --> ENGINE[Campaign orchestration]
        ENGINE <--> STORE[(SQLite persistence)]
        ENGINE --> EMAIL[Email workflow]
        EVENTS[Interaction monitoring] --> ENGINE
    end

    ENGINE <-->|Prompts and conversation context| LLM[Configured LLM provider]
    EMAIL -->|Outbound email via SMTP| TARGETS[Approved recipients]
    TARGETS -->|Inbound replies via IMAP| EVENTS

    classDef app fill:#172554,stroke:#60A5FA,color:#EFF6FF
    classDef ai fill:#2E1065,stroke:#A78BFA,color:#F5F3FF
    classDef data fill:#052E2B,stroke:#2DD4BF,color:#F0FDFA
    class UI,BRIEF,ENGINE,EMAIL,EVENTS app
    class LLM ai
    class STORE,TARGETS data
```

*Conceptual architecture. External AI and email providers may process requests and campaign information when their services are used.*

| Layer | Technology direction |
| :--- | :--- |
| **Frontend** | React + Vite |
| **Backend** | Node.js + Express |
| **Persistence** | SQLite |
| **AI** | Configurable LLM integration; Alibaba Qwen is part of the project direction |
| **Email** | SMTP delivery + IMAP reply monitoring |
| **Deployment** | Organization-controlled / self-hosted |

## Quick start

### 1 · Install and launch

**Requirements:** Node.js 20+, npm, and a shell that can run the supplied `.sh` scripts. Have LLM credentials ready when enabling AI orchestration, and SMTP/IMAP credentials when connecting an authorized mailbox.

```bash
git clone https://github.com/gux-htm/PhishYou.git
cd PhishYou
./setup.sh
./run.sh
```

| Service | Local address |
| :--- | :--- |
| Dashboard | [localhost:5173](http://localhost:5173) |
| Backend health | [localhost:4000/health](http://localhost:4000/health) |

`setup.sh` installs dependencies, creates `backend/.env` when needed, initializes SQLite, and builds both applications. `run.sh` starts the frontend and backend together. Stop them with `Ctrl+C`.

### 2 · Connect your providers

After registration and sign-in:

1. Open **Tool Settings → LLM**.
2. Enter the provider, model, endpoint, and API key.
3. Test the connection and save it.
4. Open **Tool Settings → Email** to configure SMTP delivery and IMAP reply monitoring.
5. Return to **Command** to create a campaign conversation.

LLM credentials entered in the UI are saved in the application’s local configuration store. Deployments can also supply host-level values through `backend/.env`. For local development, the email connector can remain unconfigured until an authorized mailbox is ready.

### 3 · Describe an approved scenario

```text
Purpose: Authorized security-awareness simulation.
Theme: Invoice-related social engineering.
Audience: Pre-approved department and recipients only.
Tone: Realistic and within the organization's approved rules.
```

The AI-assisted workflow uses the brief to help initiate the email campaign. After delivery, PhishYou monitors interactions and can use incoming replies to generate context-aware follow-ups.

<details>
<summary><strong>Development commands</strong></summary>

```bash
# Initialize the database again
npm --prefix backend run init-db

# Build each application
npm --prefix backend run build
npm --prefix frontend run build

# Start each development server separately
npm --prefix backend run dev
npm --prefix frontend run dev
```

</details>

<details>
<summary><strong>Project structure</strong></summary>

```text
PhishYou/
├── backend/          Express API, SQLite, campaign agent, LLM and email services
├── frontend/         React + Vite dashboard
├── PHISHYOU_SPECS/   Product and architecture specifications
├── setup.sh          Installation, initialization, and builds
└── run.sh            Local full-stack runner
```

The frontend and backend implement the MVP. The specifications describe the broader product direction.

</details>

<details>
<summary><strong>Pre-demo validation checklist</strong></summary>

Validate the current implementation with your configured services:

- [ ] LLM configuration and connection
- [ ] Campaign initiation from **Command**
- [ ] Context-aware email generation
- [ ] SMTP delivery through an authorized mailbox
- [ ] IMAP inbound reply monitoring
- [ ] Reply correlation and conversation continuity
- [ ] AI-assisted follow-up handling
- [ ] SQLite persistence and campaign event tracking
- [ ] Frontend and backend production builds

This checklist describes checks to perform; it is not a record of completed test results.

</details>

## Roadmap

| Phase | Focus | Scope | Status |
| :--- | :--- | :--- | :---: |
| **01** | **Core campaign loop** | LLM connection, campaign initiation, email generation and delivery, monitoring, reply handling | ✅ MVP |
| **02** | **Campaign intelligence** | Rich analytics, behavioral and engagement analysis, reusable scenarios, expanded audit history, after-action reporting | Planned |
| **03** | **Additional channels** | WhatsApp, LinkedIn, Instagram, SMS, voice, and Qwen TTS experimentation | Planned |
| **04** | **Enterprise controls** | Campaign governance, consent and approval workflows, role-based access, retention controls, policy gap analysis, training recommendations | Planned |

Configurable campaign intensity—including proposed **Aggressive**, **Balanced**, and **Cautious** tiers—and a behavioral psychology engine are also part of the future vision.

> [!NOTE]
> Multi-channel delivery, voice simulation, advanced behavioral tooling, comprehensive reports, and full enterprise compliance tooling are **planned capabilities**, not completed MVP features.

## Responsible use & data

PhishYou’s purpose is to improve awareness and organizational resilience. Results should support training and reveal systemic gaps, rather than shame or punish individuals.

| Principle | Deployment expectation |
| :--- | :--- |
| **Authorization** | Obtain explicit organizational approval and define campaign boundaries before launch. |
| **Approved scope** | Use permitted systems, sender identities, provider accounts, and recipient populations. Handle sensitive roles according to policy. |
| **Traceability** | Establish records of who initiated a campaign, what was approved, which targets were included, and when messages and follow-ups occurred. |
| **Data control** | Understand where campaign metadata, target information, interaction events, prompts, conversations, and provider credentials are stored and processed. |
| **Data minimization** | Limit unnecessary collection and retain organizational control wherever the deployment allows. |

These are deployment expectations and design principles. Expanded governance and compliance tooling remain on the roadmap.

Use the platform only for legitimate training, research, or security testing, in accordance with applicable laws and organizational policies. Unauthorized use to deceive, intercept, access, or harm people or systems is prohibited.

## FAQ

<details>
<summary><strong>What does the MVP demonstrate?</strong></summary>

An AI-assisted email campaign loop: connect an LLM, provide an approved brief, generate and deliver contextual emails, monitor interactions, and generate context-aware responses to recipient replies.

</details>

<details>
<summary><strong>Does it support AI conversations?</strong></summary>

The MVP establishes a conversational foundation for email. Incoming replies can be passed to the LLM with relevant campaign and conversation context to generate a follow-up.

</details>

<details>
<summary><strong>Is this a complete multi-channel enterprise platform?</strong></summary>

No. The current MVP focuses on email. Additional channels, advanced analytics, persistence tiers, voice simulations, comprehensive reports, and broader enterprise controls are future scope.

</details>

<details>
<summary><strong>Does self-hosting keep all information local?</strong></summary>

The project favors organization-controlled infrastructure, but external AI and email providers may process requests when configured. Data handling depends on the deployment and selected services.

</details>

## Team

Developed by the **BiSecT Security Research Team** at **Emerson University**.

| Team member | Role |
| :--- | :--- |
| **Gulraiz Khan** | Lead Architect & Product |
| **Omais Faheem** | Core Development |
| **Ateeq Ur Rehman** | Security & Testing |

Built for the **Alibaba Cloud AI Hackathon 2026** under the **Bano Qabil initiative**.

## Resources & license

[GitHub repository](https://github.com/gux-htm/phishyou) · [Alibaba Qwen](https://www.alibabacloud.com/en/qwen) · [OWASP](https://owasp.org/) · [SANS Institute](https://www.sans.org/)

Released under the **MIT License**. See [LICENSE](LICENSE) for details.

---

<div align="center">

**PhishYou**

Smarter simulations. More resilient organizations.

<sub>BiSecT Security Research Team · Alibaba Cloud AI Hackathon 2026</sub>

</div>
