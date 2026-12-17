# AI Architecture Motion Studio — Third-Party Vendor Risk Management (TPRM) Visualizer

![HTML5 + SVG Motion Engine](https://img.shields.io/badge/HTML5_%2B_SVG-Motion_Engine-0ea5e9?style=for-the-badge)
![Python 3.13+](https://img.shields.io/badge/Python-3.13%2B-3776ab?style=for-the-badge&logo=python&logoColor=white)
![127/127 Tests Passing](https://img.shields.io/badge/Tests-127%2F127_Passing-1b5e20?style=for-the-badge)
![0-Hallucination Guardrails](https://img.shields.io/badge/Guardrails-0--Hallucination-b26a00?style=for-the-badge)
![OIDC + Cosign CI/CD](https://img.shields.io/badge/CI%2FCD-OIDC_%2B_Cosign-4a0007?style=for-the-badge)

- **[Launch Local Interactive Motion Diagram (`http://127.0.0.1:8090/vendor_risk_auditor_flow.html`)](http://127.0.0.1:8090/vendor_risk_auditor_flow.html)** *(Requires local preview server running below)*
- **[Diagram Source (`src/vendor_risk_auditor_flow.html`)](src/vendor_risk_auditor_flow.html)**
- **[Flagship Engine (`jayzamindar/vendor-risk-auditor`)](https://github.com/jayzamindar/vendor-risk-auditor)**
- **[Enterprise AI Blueprint (`jayzamindar/enterprise-ai-agent-blueprint`)](https://github.com/jayzamindar/enterprise-ai-agent-blueprint)**

### 1-Command Quick Launch

Run this single command from the repository root to start the local Python preview server and open the interactive animation in your browser:

```powershell
python src/preview_server.py
```

---

## 1. Executive Overview

**AI Architecture Motion Studio** is an interactive HTML5, SVG, and JavaScript architectural visualizer built to demonstrate how the Third-Party Vendor Risk Management (TPRM) engine (`vendor-risk-auditor`) ingests, verifies, and governs high-risk enterprise compliance documents in real time.

Instead of relying on static box-and-arrow slides, this motion studio animates a live workflow:

- **Live Document Flow:** Animates an 80-page Service Organization Control 2 (SOC 2) Type II & Data Processing Addendum (`SOC2.pdf`) traveling through a 5-stage zero-trust AI pipeline.
- **4-Tier Traffic-Light Governance:** Branches decisions into automated approval, conditional addendum approval, Human-in-the-Loop (HITL) pause, or fail-closed quarantine.
- **Zero-Hallucination Determinism:** Demonstrates how Python's `GuardrailEngine` overwrites IAM, DLP, and rollback payloads deterministically rather than trusting raw LLM output.
- **Production-Grade Verification:** Backed by 127 passing automated tests (>= 90% branch coverage), deterministic guardrails, and OpenID Connect (OIDC)-signed CI/CD container releases.

---

## 2. Plain-English Acronym & Full-Form Reference

| Acronym | Full Form | Plain-English Meaning |
| :--- | :--- | :--- |
| **TPRM** | Third-Party Risk Management | The security and legal vetting process before a company onboards an external software vendor. |
| **SOC 2 Type II** | Service Organization Control 2 (Type II) | Independent AICPA audit report proving a vendor's security controls work effectively over time (typically 6–12 months). |
| **DPA / SCC / BAA** | Data Processing Addendum / Standard Contractual Clauses / Business Associate Agreement | Binding legal contracts governing customer Personally Identifiable Information (PII), cross-border EU data (GDPR), and Protected Health Information (PHI/HIPAA). |
| **RAG & RRF** | Retrieval-Augmented Generation & Reciprocal Rank Fusion | Grounding AI answers in exact document quotes by combining keyword search (SQLite FTS5) and vector similarity (`numpy`, `k=60`). |
| **MCP & A2A** | Model Context Protocol & Agent-to-Agent Protocol | MCP (`stdio`/SSE) connects AI models to tools/data; A2A connects peer enterprise agents safely with SSRF and cycle guards. |
| **HITL & SoD** | Human-in-the-Loop & Separation of Duties | Pausing elevated-risk decisions (Risk 3–4) for human approval where the approver cannot be the requester (`reviewer_id != requester_id`). |
| **HMAC-SHA256 & TTL** | Hash-Based Message Authentication Code & Time-to-Live | Cryptographic signature sealing every decision plan with a <= 300s (5-minute) expiration window to block tampering and replay attacks. |
| **SQLite WAL & MVCC** | Write-Ahead Logging & Multi-Version Concurrency Control | Allows lock-free concurrent reads while serializing writes safely via per-operation `FileLock` inside a single lightweight container. |

---

## 3. Step-by-Step Pipeline Walkthrough (Stages 01–05 + 4-Tier Governance)

### Stage 01 — Isolated PDF Sandbox (`ingestion/pdf_worker.py`)

- **What Happens:** When a vendor submits an 80-page SOC 2 Type II or compliance PDF, the gateway enforces a strict 10MB incoming payload ceiling (`HTTP 413` on breach) and derives tenant identity server-side via `X-Principal-Key`.
- **Why It Matters:** The PDF is opened inside a disposable 512MB child worker process (`pypdf`, 30s timeout, max 500 pages / 2M chars) inside a non-root (`UID 10001`), read-only container. Encrypted files, embedded JavaScript, XFA forms, and decompression ("zip") bombs are blocked (`HOSTILE_OR_MALFORMED_DOCUMENT`) before the main application ever touches the data.

### Stage 02 — Hybrid RAG Grounding (`reasoner/rag.py`)

- **What Happens:** Extracted text is normalized (Unicode NFKC), stripped of PII/PHI and prompt-injection delimiters (`<system>`, `<instructions>`), fingerprinted with SHA-256, and indexed using SQLite FTS5 lexical search + `numpy` cosine vector search fused via Reciprocal Rank Fusion (RRF `k=60`).
- **Why It Matters:** Every compliance claim must point to an exact, page-numbered character span (>= 12 characters) inside the tenant's isolated records (`WHERE tenant_id = ?`). A negation-window detector catches fine-print traps (such as *"does not encrypt data at rest"*), failing closed (`UNGROUNDED_CITATION`) if any claim is ungrounded.

### Stage 03 — 3-Tier Resilient AI Reasoner (`reasoner/client.py`)

- **What Happens:** Sanitized telemetry and verified citations are evaluated by **Tier 1:** Google Gemini (`gemini-3.8-flash-high`, `thinkingBudget=2048`, `maxOutputTokens=8192`) using constrained OpenAPI 3.0 / frozen Pydantic v2 schema decoding and a tenant-scoped semantic cache (`cosine >= 0.96`).
- **Why It Matters:** If the primary cloud model hits a rate limit, network outage, or approaches the 2048MB container RAM watchdog (1750MB trigger), the system cascades automatically to **Tier 2:** OpenRouter (Qwen 2.5 Coder 32B) and then **Tier 3:** 100% Offline Deterministic Python Rules (< 500ms)—guaranteeing zero downtime.

### Stage 04 — Deterministic GuardrailEngine (`guardrails/quarantine.py`)

- **What Happens:** Python's `GuardrailEngine` never trusts raw LLM output. It validates the proposed decision against a strict 6-action `ActionType` allowlist, verifies hard compliance floors (AES-256 at rest, TLS 1.2+ in transit, SOC 2 <= 365 days, bridge letters <= 90 days), and deterministically overwrites IAM, DLP, and rollback payloads in Python.
- **Why It Matters:** Eliminates AI hallucinations and unauthorized command synthesis completely while enforcing Separation of Duties (`reviewer_id != requester_id`) for elevated risks.

### Stage 05 — Cryptographic Audit Ledger & CI/CD Provenance (`ledger/store.py`)

- **What Happens:** Every approved or blocked plan is sealed with a canonical JSON HMAC-SHA256 signature (<= 300s anti-replay TTL) and appended to a SHA-256 hash-chained SQLite WAL `decision_ledger` protected by SQLite `BEFORE UPDATE` / `BEFORE DELETE` abort triggers.
- **Why It Matters:** Provides a tamper-evident 7-year (2,555-day) audit trail for external regulators, paired with automated GitHub Actions CI/CD (`ruff`, `mypy`, 127/127 `pytest` passing, SPDX SBOM, and keyless Sigstore `cosign` OIDC container signing).

### 4-Tier Traffic-Light Governance Outcomes

| Tier | Risk Level | Action | Governance Outcome |
| :--- | :--- | :--- | :--- |
| ![GREEN](https://img.shields.io/badge/GREEN-Auto--Approve-1b5e20?style=flat-square) | Risk 1–2 | `APPROVE_VENDOR_STANDARD` | Valid SOC 2 (<= 365d), AES-256, and TLS 1.2+ verified; sealed and committed automatically. |
| ![YELLOW](https://img.shields.io/badge/YELLOW-Addendum-b26a00?style=flat-square) | Risk 2–3 | `APPROVE_WITH_DPA_ADDENDUM` | Approved conditionally with required GDPR Standard Contractual Clauses (SCCs) or HIPAA BAA attached. |
| ![RED](https://img.shields.io/badge/RED-HITL_Pause-c62828?style=flat-square) | Risk 3–4 | `RESTRICT_VENDOR_DATA_SCOPE` | Execution pauses in `hitl_checkpoints` (<= 300s TTL) until a separate human security reviewer signs off via `POST /v1/plans/{id}/resume` (`reviewer_id != requester_id`). |
| ![QUARANTINE](https://img.shields.io/badge/QUARANTINE-Block-4a0007?style=flat-square) | Risk 4–5 | `QUARANTINE_VENDOR_ONBOARDING` | Triggered by hostile PDFs, ungrounded citations, negation traps, or policy breaches; grants zero vendor permissions. |

---

## 4. 60-Second Video Interview Screen-Share Playbook (Color-Matched to the Moving Graphic)

Use these color-matched cues while sharing the live animation on Zoom or Microsoft Teams:

### 0–15s — Opening Hook (Show Auto-Demo Loop)

![0-15s Opening Hook](https://img.shields.io/badge/0--15s-Opening_Hook_(Auto--Demo)-0ea5e9?style=for-the-badge)

> "Most enterprise AI prototypes fail in production because they trust an LLM's raw output with sensitive approvals. I built Vendor Risk Auditor as a zero-trust, 5-stage pipeline inside a 2048MB container where the LLM can only propose structured intent—never execute actions."

### 15–30s — Click `GREEN`: Auto-Approve

![15-30s GREEN Auto-Approve](https://img.shields.io/badge/15--30s-GREEN%3A_Auto--Approve-1b5e20?style=for-the-badge)

> "When a vendor's SOC 2 Type II report is under 365 days old with AES-256 and TLS 1.3 verified by exact character-offset RAG citations, Python's `GuardrailEngine` deterministically builds the IAM/DLP payload, seals it with an HMAC-SHA256 signature, and commits it to a 7-year hash-chained ledger."

### 30–45s — Click `RED`: HITL Pause

![30-45s RED HITL Pause](https://img.shields.io/badge/30--45s-RED%3A_HITL_Pause-c62828?style=for-the-badge)

> "For Risk 3–4 findings, execution pauses in an HMAC-sealed SQLite checkpoint. A second reviewer with a different principal ID must approve via an atomic compare-and-swap API call—enforcing strict Separation of Duties."

### 45–60s — Click `QUARANTINE`: Block

![45-60s QUARANTINE Block](https://img.shields.io/badge/45--60s-QUARANTINE%3A_Block-4a0007?style=for-the-badge)

> "If a PDF contains embedded JavaScript, a decompression bomb, or a negation trap like 'does not encrypt at rest,' the pipeline fails closed immediately and grants zero vendor access—and even if cloud LLMs go down, our 3-tier cascade falls back to offline Python rules in under 500ms."

---

## 5. Principal Architect Trade-Off Defenses

| Architectural Decision | Why Chosen Over Common Alternatives |
| :--- | :--- |
| **Deterministic Python Payload Overwriting** vs. LLM-Generated Commands | LLMs are probabilistic and prone to syntax drift or privilege escalation (`*` wildcards). Mapping a strict 6-value `ActionType` Enum to pure Python templates guarantees zero-hallucination execution. |
| **SQLite WAL + `numpy` Hybrid RAG** vs. External Vector DB (Pinecone/Postgres) | Fits cleanly inside a single 2048MB non-root container with zero external database ops overhead, while WAL mode gives lock-free MVCC reads and per-operation `FileLock` serializes writes safely. |
| **Disposable 512MB Child Worker (`pypdf`)** vs. In-Process PDF Parsing | Untrusted vendor PDFs can contain zip bombs or malicious XFA/JavaScript. Isolating parsing in a spawned child process with hard memory, page, and timeout caps protects the main API gateway from OOM crashes. |
| **3-Tier AI Cascade (Gemini -> OpenRouter -> Rules)** vs. Single-Model Retries | Retrying a failing API indefinitely adds latency and cost. Cascading immediately on HTTP errors, token/cost caps, or 1750MB RAM pressure guarantees 100% evaluation uptime. |

---

## 6. Hard System Limits & Production Metrics Cheat Sheet

| Control / Metric | Production Value | Enforcement Module |
| :--- | :--- | :--- |
| **Container Memory Ceiling / Watchdog** | 2048MB hard cap (1750MB fallback trigger) | `config.py` / `reasoner/client.py` |
| **Isolated PDF Sandbox Limits** | 512MB RAM, <= 2 workers, 30s timeout, 500 pages, 2M chars | `ingestion/pdf_worker.py` |
| **Incoming Payload Ceiling** | 10MB (10,485,760 bytes; streaming chunk counter -> `HTTP 413`) | `mcp/server_sse.py` |
| **RAG Citation Grounding** | SQLite FTS5 + `numpy` RRF (`k=60`), `len >= 12` span + negation check | `reasoner/rag.py` / `guardrails/quarantine.py` |
| **Cryptographic Seal & Audit Retention** | Canonical JSON HMAC-SHA256, <= 300s TTL, 2,555-day (7-yr) chain | `guardrails/` / `ledger/store.py` |
| **Automated Quality & CI/CD Gates** | 127/127 tests passing, >= 90% coverage, SPDX SBOM + `cosign` OIDC | `.github/workflows/` / `pyproject.toml` |

---

## 7. Cross-Industry Adaptations (Banking, Global Shipping & Logistics, Healthcare & Insurance)

Because the underlying blueprint separates universal zero-trust governance (sandboxed ingestion, citation-grounded RAG, deterministic guardrails, Separation-of-Duties HITL, and hash-chained audit ledgers) from domain rules, the exact same engine adapts across regulated industries:

| Industry Domain | Documents & Data Ingested (Stage 01–02) | Deterministic Guardrails & Risk Floors (Stage 03–04) | 4-Tier HITL & Audit Outcome (Stage 05) |
| :--- | :--- | :--- | :--- |
| **Banking & Financial Services** | Commercial loan packets, AML/KYC filings, wire-transfer memos, and credit underwriting PDFs | Enforces OFAC/sanctions checks, debt-to-income thresholds, dual-control wire limits, and zero-hallucination fee/rate calculations | ![GREEN](https://img.shields.io/badge/GREEN-1b5e20?style=flat-square) Auto-clear low-risk KYC renewal<br>![RED](https://img.shields.io/badge/RED-c62828?style=flat-square) Dual-officer sign-off on high-value credit exceptions<br>![QUARANTINE](https://img.shields.io/badge/QUARANTINE-4a0007?style=flat-square) Block sanctions or unverified source-of-funds docs |
| **Global Shipping & Maritime Logistics** | Bills of Lading (BoL), customs manifests, hazmat declarations, and carrier insurance certificates | Verifies IMO hazmat codes, port-of-origin embargo rules, customs tariff classifications, and weight/container limits | ![GREEN](https://img.shields.io/badge/GREEN-1b5e20?style=flat-square) Auto-clear standard bonded freight<br>![YELLOW](https://img.shields.io/badge/YELLOW-b26a00?style=flat-square) Approve with customs bond addendum<br>![QUARANTINE](https://img.shields.io/badge/QUARANTINE-4a0007?style=flat-square) Hold misdeclared hazmat or sanctioned vessel cargo |
| **Healthcare & Insurance Claims** | Prior-authorization requests, clinical intake PDFs, EOBs, and HIPAA Business Associate Agreements | Redacts PHI automatically, enforces formulary/coverage rules, checks clinical citation spans, and blocks unverified treatment codes | ![GREEN](https://img.shields.io/badge/GREEN-1b5e20?style=flat-square) Auto-approve routine in-network claims<br>![RED](https://img.shields.io/badge/RED-c62828?style=flat-square) Route complex medical necessity cases to licensed nurse reviewer<br>![QUARANTINE](https://img.shields.io/badge/QUARANTINE-4a0007?style=flat-square) Block duplicate or ungrounded billing codes |

---

## 8. Repository Structure & Related Open-Source Projects

```text
ai-architecture-motion-studio/
├── src/
│   ├── vendor_risk_auditor_flow.html   # Self-contained interactive HTML5 + SVG + JS motion diagram
│   └── preview_server.py               # Zero-dependency Python local HTTP server (port 8090)
├── exports/                            # Local folder for recorded 12s LinkedIn MP4/GIF demos
├── docs/                               # Architecture notes and visual assets
├── .gitignore
└── README.md
```

- **Flagship TPRM Engine:** [jayzamindar/vendor-risk-auditor](https://github.com/jayzamindar/vendor-risk-auditor)
- **Enterprise AI Governance Blueprint:** [jayzamindar/enterprise-ai-agent-blueprint](https://github.com/jayzamindar/enterprise-ai-agent-blueprint)
