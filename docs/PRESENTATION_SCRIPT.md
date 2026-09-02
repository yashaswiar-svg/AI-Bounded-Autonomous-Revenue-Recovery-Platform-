# 🎙️ REVIVE AI — 2-to-3 Minute Live Hackathon Presentation Script

**Speaker Role**: Presenter / Demo Operator  
**Target Duration**: 2 Minutes 45 Seconds  
**Setup**: Screen showing `http://localhost:5173` with backend running.

---

## ⏱️ MINUTE 0:00 - 0:35 | The Hook & The Problem

**(Action: Presenter stands facing judges with the REVIVE AI Dashboard visible on screen)**

> **PRESENTER**:  
> "Good morning, judges! Every year, SaaS companies and online businesses lose over **15% of their recurring revenue**—not because customers canceled, but because payments *involuntarily fail*. Cards expire, bank gateways time out, or accounts experience temporary insufficient funds.
>
> Traditional dunning systems send generic spam emails or blindly retry cards until banks permanently block them. Operations teams are drowning in manual spreadsheets trying to figure out which cases to pursue.
>
> Meet **REVIVE AI**—the autonomous revenue recovery platform built on one core tagline: **Detect. Decide. Recover.**"

---

## ⏱️ MINUTE 0:35 - 1:20 | Live Demo Scenario 1: Autonomous Detection & Recovery

**(Action: Presenter points to the Dashboard Top Metric Cards)**

> **PRESENTER**:  
> "Looking at our live executive dashboard right here: REVIVE has identified **₹24.8 Lakhs** of revenue at risk across failed payment transactions. Our Machine Learning model predicts an expected recovery of **₹15.2 Lakhs**, and we have already recovered **₹12.4 Lakhs** in actual cash!
>
> Let’s look at a live case. I’ll open our **Recovery Cases Queue** and select high-value case **#RR-1024**."

**(Action: Presenter clicks on Case `#RR-1024` to open Recovery Case Details)**

> **PRESENTER**:  
> "Notice what REVIVE has done automatically:
> 1. **Detection**: It flagged a failed payment of **₹4,999** for customer *Sharma Enterprises*.
> 2. **Diagnosis**: Our AI Diagnosis agent analyzed the gateway telemetry and identified the failure root cause as *INSUFFICIENT_FUNDS*.
> 3. **Scoring**: Our Random Forest model scored this case with an **85% recovery probability**.
>
> Now watch what happens when I click **Retry Payment**."

**(Action: Presenter clicks `Retry Payment` button on screen)**

> **PRESENTER**:  
> "The action executes against our simulated gateway. **Boom! Payment Recovered!** Status changes instantly to `RECOVERED`, ₹4,999 is added to our actual recovered revenue, and a permanent, immutable audit entry is written to the ledger."

---

## ⏱️ MINUTE 1:20 - 2:05 | Live Demo Scenario 2: Bounded Autonomy & Policy Override

**(Action: Presenter navigates back to Recovery Cases and selects Case `#RR-1088`)**

> **PRESENTER**:  
> "Now, here is what truly separates REVIVE from unconstrained AI agents: **Bounded Autonomy**.
>
> Let's open case **#RR-1088**. Here, the customer's payment has already failed 3 times. The AI recommendation engine suggests *RETRY_PAYMENT*.
>
> But look at our **Policy Engine Card** right here on screen!
>
> The Policy Engine evaluates our 7 deterministic business guardrails. Because rule 3 dictates a hard ceiling of 3 retries, **the Policy Engine REJECTS the AI's proposal** and overrides it to `ESCALATE_HUMAN`!
>
> In REVIVE: **The AI recommends, but the Policy Engine decides.** An LLM can never hallucinate an illegal retry or spam a customer."

---

## ⏱️ MINUTE 2:05 - 2:45 | Batch Recovery, Auditability & Closing

**(Action: Presenter clicks 'Dashboard' then clicks 'Run Recovery Batch' button)**

> **PRESENTER**:  
> "Finally, scale. Finance teams can't process cases one by one. Watch as I click **Run Recovery Batch**.
>
> In just one click, REVIVE processes 100 eligible open cases through our state machine: diagnosing failures, enforcing policy rules, executing retries, and returning an instant summary reconciliation.
>
> Every single step—from detection to diagnosis, policy check, execution, and financial outcome—is captured in our audit log.
>
> REVIVE doesn't just predict revenue loss. It finds recoverable revenue, executes safe recovery actions, and proves the financial return.
>
> Thank you, and we're ready for your questions!"

**(Action: Presenter pauses for judge QA)**
