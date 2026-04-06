# SOC 2 Copilot

**SOC 2 compliance evidence collection and workflow automation for startups.**

---

## The Problem

SOC 2 Type II audits cost **$30,000–$100,000** and take **6–12 months** without proper
preparation. Most startups scrambling for their first audit face the same nightmare:

- 20+ controls spread across Security, Availability, Confidentiality, Processing Integrity, and Privacy trust service criteria
- Evidence scattered across Google Drive, Confluence, Jira, Slack, and individual laptops
- No visibility into what's done, what's missing, or who owns what
- Auditors requesting the same documents repeatedly in different formats
- Last-minute panic that reveals months of missing evidence

**SOC 2 Copilot solves this** by giving your team a single command center to track every
control, collect and link evidence, assign ownership, and generate audit-ready reports
on demand.

---

## Features

- **25 pre-seeded SOC 2 Trust Service Criteria controls** across all five categories
- **Evidence tracking** — link documents, screenshots, configurations, and logs to each control
- **Task assignment** — distribute evidence collection work across engineering, security, HR, and DevOps teams with due dates
- **Readiness scoring** — real-time percentage showing how close you are to audit-ready
- **One-click report export** — Markdown report with every control, its status, all evidence items, and open tasks
- **SQLite backend** — zero infrastructure required; runs locally or on any server
- **REST API** — integrate with your existing tools or build a custom dashboard

---

## Tech Stack

| Layer | Technology |
|---|---|
| API Framework | FastAPI 0.111 |
| Runtime | Python 3.11+ |
| Database | SQLite (via built-in `sqlite3`) |
| Validation | Pydantic v2 |
| Server | Uvicorn (ASGI) |
| Config | python-dotenv |

---

## Installation

### Prerequisites

- Python 3.11 or higher
- `pip`

### Steps

```bash
# 1. Clone / navigate to the project directory
cd soc2-copilot

# 2. Create and activate a virtual environment
python -m venv .venv
source .venv/bin/activate       # Windows: .venv\Scripts\activate

# 3. Install dependencies
pip install -r requirements.txt

# 4. Configure environment variables
cp .env.example .env
# Edit .env and set COMPANY_NAME and AUDIT_TARGET_DATE

# 5. Start the server
uvicorn main:app --reload --port 8000
```

The API will be live at `http://localhost:8000`.
Interactive docs (Swagger UI) are available at `http://localhost:8000/docs`.

---

## API Usage Examples

### Check the service is running

```bash
curl http://localhost:8000/health
```

```json
{"status": "ok", "service": "soc2-copilot", "company": "Acme Corp"}
```

---

### List all SOC 2 controls

```bash
curl http://localhost:8000/controls
```

Filter by category:

```bash
curl "http://localhost:8000/controls?category=Security"
curl "http://localhost:8000/controls?category=Availability"
curl "http://localhost:8000/controls?status=not_started"
```

---

### View a specific control (e.g., CC6.1 Logical Access Controls)

```bash
curl http://localhost:8000/controls/CC6.1
```

```json
{
  "id": "CC6.1",
  "name": "CC6.1 - Logical Access Controls",
  "category": "Security",
  "status": "not_started",
  "description": "The entity implements logical access security software...",
  "requirement": "Access to information systems and data is restricted to authorized users..."
}
```

---

### Submit evidence for a control

```bash
curl -X POST http://localhost:8000/evidence \
  -H "Content-Type: application/json" \
  -d '{
    "control_id": "CC6.1",
    "evidence_type": "policy_document",
    "description": "Information Security Policy v2.3 — reviewed and signed off by CISO on 2024-03-15",
    "url": "https://drive.google.com/file/d/1abc123xyz/view",
    "collected_by": "alice@acmecorp.com"
  }'
```

```json
{
  "id": 1,
  "control_id": "CC6.1",
  "evidence_type": "policy_document",
  "description": "Information Security Policy v2.3 — reviewed and signed off by CISO on 2024-03-15",
  "url": "https://drive.google.com/file/d/1abc123xyz/view",
  "collected_by": "alice@acmecorp.com",
  "collected_at": "2024-04-06 14:23:11"
}
```

Submit a second piece of evidence (access review screenshot):

```bash
curl -X POST http://localhost:8000/evidence \
  -H "Content-Type: application/json" \
  -d '{
    "control_id": "CC6.1",
    "evidence_type": "screenshot",
    "description": "Okta RBAC configuration showing least-privilege groups and quarterly access review — Q1 2024",
    "url": "https://drive.google.com/file/d/1def456uvw/view",
    "collected_by": "bob@acmecorp.com"
  }'
```

---

### View all evidence for a control

```bash
curl http://localhost:8000/evidence/CC6.1
```

---

### Update a control's status

After evidence is collected and reviewed, mark it complete:

```bash
curl -X PUT http://localhost:8000/controls/CC6.1/status \
  -H "Content-Type: application/json" \
  -d '{"status": "complete"}'
```

Mark a control as in-progress:

```bash
curl -X PUT http://localhost:8000/controls/CC7.2/status \
  -H "Content-Type: application/json" \
  -d '{"status": "in_progress"}'
```

Valid status values: `not_started` | `in_progress` | `needs_review` | `complete`

---

### Assign a control to a team member

```bash
curl -X POST http://localhost:8000/tasks \
  -H "Content-Type: application/json" \
  -d '{
    "control_id": "A1.2",
    "assigned_to": "devops@acmecorp.com",
    "due_date": "2024-09-30",
    "notes": "Collect daily backup job logs and most recent restore test report. See runbook in Confluence."
  }'
```

---

### List all assigned tasks

```bash
curl http://localhost:8000/tasks
```

Filter by assignee:

```bash
curl "http://localhost:8000/tasks?assigned_to=devops@acmecorp.com"
```

---

### Get your overall readiness score

```bash
curl http://localhost:8000/report/readiness
```

```json
{
  "company": "Acme Corp",
  "overall_readiness_pct": 36.0,
  "summary": {
    "total_controls": 25,
    "complete": 9,
    "in_progress": 4,
    "needs_review": 2,
    "not_started": 10
  },
  "category_breakdown": [
    {"category": "Availability", "total": 3, "complete": 2, "readiness_pct": 66.7},
    {"category": "Confidentiality", "total": 2, "complete": 1, "readiness_pct": 50.0},
    {"category": "Privacy", "total": 3, "complete": 0, "readiness_pct": 0.0},
    {"category": "Processing Integrity", "total": 2, "complete": 1, "readiness_pct": 50.0},
    {"category": "Security", "total": 15, "complete": 5, "readiness_pct": 33.3}
  ]
}
```

---

### Export the full audit-readiness report

```bash
curl http://localhost:8000/report/export > audit_readiness_report.md
```

This generates a complete Markdown document with every control, its status,
all linked evidence, and your open task list — suitable for sharing with
your auditor, board, or enterprise customers doing vendor due diligence.

---

### Generate a report directly (no server required)

```bash
python report_generator.py audit_readiness_report.md
```

---

## Data Model

### Controls

Pre-seeded with 25 real SOC 2 Trust Service Criteria controls.

| Field | Type | Description |
|---|---|---|
| `id` | string | AICPA control ID (e.g., `CC6.1`) |
| `name` | string | Full control name |
| `category` | string | Trust service category |
| `description` | string | What the control covers |
| `requirement` | string | What evidence is required |
| `status` | enum | `not_started` / `in_progress` / `needs_review` / `complete` |

### Evidence

| Field | Type | Description |
|---|---|---|
| `id` | integer | Auto-increment |
| `control_id` | string | FK → controls.id |
| `evidence_type` | string | e.g., `policy_document`, `screenshot`, `audit_log` |
| `description` | string | Human-readable description |
| `url` | string | Link to the artifact |
| `collected_by` | string | Name/email of collector |
| `collected_at` | datetime | Timestamp of submission |

### Tasks

| Field | Type | Description |
|---|---|---|
| `id` | integer | Auto-increment |
| `control_id` | string | FK → controls.id |
| `assigned_to` | string | Name or email of assignee |
| `due_date` | date | ISO 8601 due date |
| `notes` | string | Instructions for the assignee |
| `status` | string | `open` / `closed` |

---

## Roadmap

- [ ] User authentication (JWT) and multi-company support
- [ ] Slack / email notifications for due tasks
- [ ] Auditor collaboration mode (read-only sharing links)
- [ ] Evidence file upload (store artifacts directly, not just links)
- [ ] Automated evidence collection integrations (AWS Config, GitHub, Okta, CrowdStrike)
- [ ] PDF report export
- [ ] Audit period date tracking (Type I vs. Type II observation windows)
- [ ] Custom control frameworks (ISO 27001, HIPAA, PCI DSS)

---

## Monetization

| Plan | Price | Description |
|---|---|---|
| **Starter** | $199/month | Single company, unlimited controls and evidence, full reporting |
| **Growth** | $499/month | Everything in Starter + auditor collaboration portal, read-only sharing links, Slack/email notifications |
| **Enterprise** | Custom | SSO, multi-company, automated integrations (AWS Config, Okta, GitHub), dedicated onboarding |

**Target customers:** Series A–B SaaS startups that need SOC 2 Type II to close enterprise deals.
The typical customer saves 200–400 hours of engineering and operations time over a 6-month
audit preparation cycle.

---

## License

MIT — see LICENSE for details.
