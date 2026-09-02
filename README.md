# REVIVE — AI Revenue Recovery Platform

Tagline: **Detect. Decide. Recover.**

REVIVE is an autonomous, bounded AI revenue recovery platform designed to identify failed payments, diagnose root causes, recommend recovery actions, enforce strict policy guardrails, execute retries, and measure actual recovered revenue.

---

## 🏆 Hackathon Presentation & Pitch Deck Assets
- **Pitch Deck (10 Slides)**: [docs/PITCH_DECK.md](file:///c:/Users/Yashaswi%20A%20R/Downloads/ai%20revenue%20recovery/revive-ai/docs/PITCH_DECK.md)
- **2-3 Min Presentation Script**: [docs/PRESENTATION_SCRIPT.md](file:///c:/Users/Yashaswi%20A%20R/Downloads/ai%20revenue%20recovery/revive-ai/docs/PRESENTATION_SCRIPT.md)

---

## 🏗️ Architecture Overview

```text
                                  REVIVE AI PLATFORM
                                           │
                   ┌───────────────────────┴───────────────────────┐
                   │                                               │
             FRONTEND DASHBOARD                             FASTAPI BACKEND
             React 18 + TypeScript + Vite                   Python 3.11 + SQLAlchemy
             Tailwind CSS + Recharts                        REST API + Pydantic v2
                   │                                               │
                   │                               ┌───────────────┴───────────────┐
                   │                               │                               │
                   │                        ML PREDICTION                   BOUNDED AI AGENTS
                   │                        Random Forest                   Detection, Diagnosis,
                   │                        Recoverability Scoring          Recovery & Escalation
                   │                               │                               │
                   │                               └───────────────┬───────────────┘
                   │                                               │
                   │                                         POLICY ENGINE
                   │                                         Rule 1-7 Deterministic Safety
                   │                                               │
                   │                                         ACTION EXECUTION
                   │                                         Payment & Outreach Simulators
                   │                                               │
                   └───────────────────────────────┬───────────────┘
                                                   ↓
                                           SQLITE / POSTGRES DB
                                                   ↓
                                           IMMUTABLE AUDIT TRAIL
```

---

## 🌟 Key Features

1. **Revenue Risk Detection**: Detects failed payments, subscription lapses, and invoice drop-offs.
2. **ML Recovery Intelligence**: Random Forest model predicting recoverability probability and expected recovery value in Indian Rupees (`₹`).
3. **Bounded AI Agents**:
   - `DetectionAgent`: Identifies eligible failed payment cases.
   - `DiagnosisAgent`: Analyzes failure root causes (card expiry, insufficient funds, network timeouts).
   - `RecoveryAgent`: Proposes optimal recovery interventions.
   - `EscalationAgent`: Routes high-risk or policy-blocked cases for human review.
4. **Authoritative Policy Engine**:
   - Enforces 7 strict safety rules (max 3 retries, max 2 contacts, high-value ₹20,000 threshold, customer opt-out, workflow age limit).
   - **Policy Override**: Rejects unsafe AI recommendations and overrides them safely.
5. **Simulated Action Execution**: Real-time payment retries and multi-channel customer communications.
6. **Immutable Audit Trail & Metrics**: Complete chronological log of every decision and action. Actual recovered revenue reconciles 1:1 with database records.

---

## 🔒 Security & Safety Checklist

- [x] **No Secrets in Git**: Zero API keys or credentials hardcoded.
- [x] **No Frontend Key Exposure**: Backend secrets (`OPENAI_API_KEY`, `SECRET_KEY`, `DATABASE_URL`) isolated to backend `.env`.
- [x] **Security Headers**: `X-Content-Type-Options: nosniff`, `X-Frame-Options: DENY`, `Referrer-Policy: strict-origin-when-cross-origin`.
- [x] **CORS Protection**: Restricted to configured origins (`CORS_ORIGINS`).
- [x] **Rate Limiting**: Rate limits sensitive POST endpoints to 60 requests/minute per IP.
- [x] **State Idempotency**: Returns **HTTP 409 CONFLICT** if attempting to re-execute a `RECOVERED` case.
- [x] **PII Protection**: Credit card numbers masked (`**** 4821`), zero CVV storage.
- [x] **Prompt Injection Defense**: System policy overrides untrusted customer text inputs.

---

## 🎬 3-Minute Demo Walkthrough Sequence

1. **Dashboard Overview**: Open `http://localhost:5173`. View Total Revenue at Risk, Expected Recovery, Actual Recovered Revenue, and Recovery Rate.
2. **Select Priority Case**: Navigate to `/recovery` and select a high-value `OPEN` case (e.g. `RR-1024`).
3. **Review AI Diagnosis**: View root cause failure diagnosis and ML recovery probability.
4. **Policy Check Verification**: Inspect Policy Engine status.
5. **Execute Action**: Click `Retry Payment` to simulate gateway retry.
6. **Observe Outcome & Audit**: View `✓ ₹4,999 Recovered` banner and inspect full Audit Trail log.
7. **Policy Override Demo**: Select a case with `retry_count = 3`. View the **Policy Override Banner** where Policy Engine blocks AI recommendation and escalates to human review.
8. **1-Click Reset**: Click `Reset Demo State` in the top header to reset state instantly for the next presenter.

---

## 🚀 Quickstart Commands

### 1. Backend Setup & Test Suite
```bash
cd backend
python -m venv venv
.\venv\Scripts\python.exe -m pip install -r requirements.txt
python -m app.seed_demo
.\venv\Scripts\python.exe -m pytest
.\venv\Scripts\python.exe -m uvicorn app.main:app --reload
```

### 2. Frontend Setup & Build
```bash
cd frontend
npm install
npm test
npm run build
npm run dev
```

### 3. Full-Stack Docker Deployment
```bash
docker-compose up --build
```
Access Frontend at `http://localhost:5173` and Backend API at `http://localhost:8000`.

---

## 📊 Performance & Test Reconciliation Summary

- **Backend Pytest Suite**: 56 passed (100% pass rate)
- **Frontend Vitest Suite**: 3 passed (100% pass rate)
- **Frontend Build**: `✓ built in 7.11s` (0 errors)
- **Actual Recovered Revenue**: Reconciled directly with database records
