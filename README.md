# GLASS BOX — The Auditable Hiring Decision Layer

**Team**: ArchiTechs  
**Hackathon**: Code O'Clock  
**Problem Statement 5**: De-biasing the Hiring Process  

> *"Don't just trust the hiring recommendation. See the evidence. Challenge the decision. Reveal identity only when needed. Audit what happens next."*

**Core Product Workflow**:
> **HIDE → RANK → EXPLAIN → CHALLENGE → REVEAL → AUDIT**

---

## 1. Product Story & Key Features

Glass Box is engineered from first principles as an auditable, blind screening decision layer with **zero external or paid APIs**.

```
JOB DESCRIPTION
      │
      ▼
RESUME UPLOAD
      │
      ▼
IDENTITY & PII ISOLATION (Masked)
      │
      ▼
BLIND SCREENING (Job-Relevant Evidence Only)
      │
      ▼
EXPLAINABLE RANKING (70% Skills + 30% Experience)
      │
      ▼
DECISION X-RAY (Counterfactual Proxy Sensitivity)
      │
      ▼
CONTROLLED IDENTITY REVEAL (Candidate Unmasking)
      │
      ▼
RECRUITER OVERRIDE AUDITOR (Fisher's Exact Test & Divergence Tracking)
```

### Architectural Principles:
1. **Blind Screening & Identity Isolation**:
   - **Decision Features** *(Used for Ranking)*: Verified technical skills overlap, years of experience, and resume evidence snippets.
   - **Identity & Audit Attributes** *(Isolated in Secure Store; Masked from Ranker)*: Name, email, phone, location/ZIP, college institution/tier, and employment gap duration.
2. **Deterministic & Explainable Scorer**:
   - Explicit formula: $\text{final\_score} = 0.7 \times \text{skill\_ratio} + 0.3 \times \min(\text{exp} / \text{min\_exp}, 1.0)$.
   - Decomposes every score into matched skills, missing skills, and exact mathematical point contributions.
3. **Decision X-Ray (Counterfactual Proxy-Sensitivity Testing)**:
   - Evaluates whether perturbing audit-only attributes while holding qualifications constant alters the recommendation.
   - Verdicts: **`PROXY-STABLE`** (*"Changing tested audit attributes did not change this recommendation."*) or **`POTENTIAL PROXY SENSITIVITY`**.
4. **Controlled Identity Reveal**:
   - Names and PII remain masked during initial screening (`Candidate #01`, `Candidate #02`).
   - Recruiter can unmask candidate identity on-demand for later-stage evaluation via the `[ Reveal Identity ]` action.
5. **Override Auditor & Decision Divergence**:
   - Evaluates recruiter overrides against system recommendations across proxy groups using **Fisher's exact test** ($p < 0.05$ flags statistical disparity).
   - Tracks **Decision Divergence** (whether recruiter decisions change after identity exposure).

---

## 2. Quick Start & Startup Sequence

### Prerequisites
- Python 3.10+
- Node.js 18+ and npm

### 1. Backend Startup
```bash
# In project root:
pip install -r requirements.txt

# Start FastAPI server on port 8000
uvicorn api:app --reload --port 8000
```
- API Docs: `http://localhost:8000/docs`
- Health Check: `http://localhost:8000/health`

### 2. Frontend Startup
```bash
# In frontend directory:
cd frontend
npm install
npm run dev
```
- Web Application UI: `http://localhost:5173`

---

## 3. The Signature 2-Minute Demo (For Judges)

1. **Step 1: Open Landing Page** (`http://localhost:5173`)
   - Show the Glass Box landing page: *"See through the hiring decision."*
   - Click **`[ Load Controlled Demo ]`** (instantly loads 20 candidates and initializes blind screening).
2. **Step 2: Blind Screening Dashboard**
   - Point out the active status: **`🔒 BLIND SCREENING ACTIVE`**.
   - Show candidates listed blindly as **`Candidate #01`**, **`Candidate #02`**, etc. (Names, contact info, and photos are masked).
   - Highlight that ranking is based **strictly on job-relevant skills & experience**.
3. **Step 3: Decision Inspector**
   - Click **`[ Inspect ]`** on **Candidate #02** (Rank #3, 91% Match).
   - Show the exact breakdown: Skills Match (88%), Experience (100%), and extracted resume evidence snippets.
4. **Step 4: Decision X-Ray**
   - Inside the inspector, click **`[ Open Decision X-Ray ]`**.
   - Show the **Controlled Perturbation Matrix**: perturbing Employment Gap (`18m` $\rightarrow$ `0m`) and College Tier (`Tier 3` $\rightarrow$ `Tier 1`) results in $\Delta \text{score} = 0$ and $\Delta \text{rank} = 0$.
   - Highlight the **`PROXY-STABLE`** verdict banner.
5. **Step 5: Controlled Identity Reveal**
   - Click **`[ Reveal Identity ]`** $\rightarrow$ Candidate #02 is revealed as **Marcus Vance** (`marcus.vance@example.com`, Detroit, MI).
6. **Step 6: Recruiter Decision & Override Logging**
   - Click **`[ Reject Candidate ]`** $\rightarrow$ the system alerts: *"You are overriding the system recommendation."*
   - Select reason *"Resume or interview discrepancy"* and click **`Confirm Decision`**.
7. **Step 7: Override Auditor & Decision Divergence**
   - Switch to the **`Override Auditor`** tab $\rightarrow$ click **`[ Run Audit Test ]`**.
   - Inspect the **$2 \times 2$ Contingency Table**, override-away rates, and **Fisher's exact test $p$-value** ($p = 0.000583$).
   - Show the **Identity Reveal Audit** tracking post-reveal decision changes.
   - Conclude with the core workflow: **HIDE → RANK → EXPLAIN → CHALLENGE → REVEAL → AUDIT**.

---

## 4. Responsible AI Disclosures

1. **Signals, Not Proof**:
   Counterfactual score shifts and statistical disparities are investigative review signals; they do not constitute legal proof of discrimination.
2. **Controlled Synthetic Demonstration Data**:
   The prototype utilizes a labeled controlled synthetic dataset to safely demonstrate auditing capabilities.
3. **Human Primacy**:
   Glass Box supports human decision-makers with transparency; it never automates final employment decisions.
