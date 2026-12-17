AI Architecture Motion Studio — Third-Party Vendor Risk Management (TPRM) Visualizer

Live Local Interactive Diagram: Launch Interactive Motion Diagram (http://127.0.0.1:8090/vendor_risk_auditor_flow.html) (Requires local preview server running below) | Source File: src/vendor_risk_auditor_flow.html | Flagship Engine Repo: jayzamindar/vendor-risk-auditor

1-Command Quick Launch (Start the Local Interactive Webpage)

Run this single command from the repository root to start the local Python preview server and automatically open the interactive animation in your browser:
powershell
python src/preview_server.py
Use code with caution.

1. What This Project Does (Executive Overview)

AI Architecture Motion Studio is an interactive HTML5, SVG, and JavaScript architectural visualizer built to demonstrate how the Third-Party Vendor Risk Management (TPRM) Tool (vendor-risk-auditor) ingests, verifies, and governs high-risk enterprise compliance documents in real time.
Instead of relying on static box-and-arrow slides, this motion studio animates a live 80-page Service Organization Control 2 (SOC 2) Type II & Data Processing Addendum (SOC2.pdf) traveling through a 5-stage zero-trust AI pipeline and branching into a 4-tier Traffic-Light Human-in-the-Loop (HITL) governance gate—backed by 127 passing automated tests (>= 90% branch coverage), zero-hallucination deterministic guardrails, and OpenID Connect (OIDC)-signed CI/CD container releases.

2. Plain-English Acronym & Full-Form Reference


Acronym	Full Form	Plain-English Meaning in This Architecture
TPRM
	Third-Party Risk Management	The security and legal vetting process before a company onboards an external software vendor.
SOC 2 Type II
	Service Organization Control 2 (Type II)	Independent AICPA audit report proving a vendor's security controls work effectively over time (typically 6–12 months).
DPA / SCC / BAA
	Data Processing Addendum / Standard Contractual Clauses / Business Associate Agreement	Binding legal contracts governing customer Personally Identifiable Information (PII), cross-border EU data (GDPR), and Protected Health Information (PHI/HIPAA).
RAG & RRF
	Retrieval-Augmented Generation & Reciprocal Rank Fusion	Grounding AI answers in exact document quotes by combining keyword search (SQLite FTS5) and vector similarity (numpy, k=60).
MCP & A2A
	Model Context Protocol & Agent-to-Agent Protocol	MCP (stdio/SSE) connects AI models to tools/data; A2A connects peer enterprise agents safely with SSRF and cycle guards.
HITL & SoD
	Human-in-the-Loop & Separation of Duties	Pausing elevated-risk decisions (Risk 3–4) for human approval where the approver cannot be the requester (reviewer_id != requester_id).
HMAC-SHA256 & TTL
	Hash-Based Message Authentication Code & Time-to-Live	Cryptographic signature sealing every decision plan with a <= 300s (5-minute) expiration window to block tampering and replay attacks.
SQLite WAL & MVCC
	Write-Ahead Logging & Multi-Version Concurrency Control	Allows lock-free concurrent reads while serializing writes safely via per-operation FileLock inside a single lightweight container.


3. Step-by-Step Walkthrough of the Animated Pipeline


Stage 01 — Isolated PDF Sandbox (ingestion/pdf_worker.py)

• What Happens: When a vendor submits an 80-page Service Organization Control 2 (SOC 2) Type II or compliance PDF, the gateway enforces a strict 10MB incoming payload ceiling (HTTP 413 on breach) and derives tenant identity server-side via X-Principal-Key.
• Why It Matters: The PDF is opened inside a disposable 512MB child worker process (pypdf, 30s timeout, max 500 pages / 2M chars) inside a non-root (UID 10001), read-only container. Encrypted files, embedded JavaScript, XFA forms, and decompression ("zip") bombs are blocked (HOSTILE_OR_MALFORMED_DOCUMENT) before the main application ever touches the data.

Stage 02 — Hybrid Retrieval-Augmented Generation (RAG) Grounding (reasoner/rag.py)

• What Happens: Extracted text is normalized (Unicode NFKC), stripped of PII/PHI and prompt-injection delimiters (<system>, <instructions>), fingerprinted with SHA-256, and indexed using SQLite FTS5 lexical search + numpy cosine vector search fused via Reciprocal Rank Fusion (RRF k=60).
• Why It Matters: Every compliance claim must point to an exact, page-numbered character span (>= 12 characters) inside the tenant's isolated records (WHERE tenant_id = ?). A negation-window detector catches fine-print traps (such as "does not encrypt data at rest"), failing closed (UNGROUNDED_CITATION) if any claim is ungrounded.

Stage 03 — 3-Tier Resilient AI Reasoner (reasoner/client.py)

• What Happens: Sanitized telemetry and verified citations are evaluated by Tier 1: Google Gemini (gemini-3.8-flash-high, thinkingBudget=2048, maxOutputTokens=8192) using constrained OpenAPI 3.0 / frozen Pydantic v2 schema decoding and a tenant-scoped semantic cache (cosine >= 0.96).
• Why It Matters: If the primary cloud model hits a rate limit, network outage, or approaches the 2048MB container RAM watchdog (1750MB trigger), the system cascades automatically to Tier 2: OpenRouter (Qwen 2.5 Coder 32B) and then Tier 3: 100% Offline Deterministic Python Rules (< 500ms)—guaranteeing zero downtime.

Stage 04 — Deterministic GuardrailEngine (guardrails/quarantine.py)

• What Happens: Python's GuardrailEngine never trusts raw LLM output. It validates the proposed decision against a strict 6-action ActionType allowlist, verifies hard compliance floors (AES-256 at rest, TLS 1.2+ in transit, SOC 2 <= 365 days, bridge letters <= 90 days), and deterministically overwrites IAM, DLP, and rollback payloads in Python.
• Why It Matters: Eliminates AI hallucinations and unauthorized command synthesis completely while enforcing Separation of Duties (reviewer_id != requester_id) for elevated risks.

Stage 05 — Cryptographic Audit Ledger & CI/CD Provenance (ledger/store.py)

• What Happens: Every approved or blocked plan is sealed with a canonical JSON HMAC-SHA256 signature (<= 300s anti-replay TTL) and appended to a SHA-256 hash-chained SQLite WAL decision_ledger protected by SQLite BEFORE UPDATE / BEFORE DELETE abort triggers.
• Why It Matters: Provides a tamper-evident 7-year (2,555-day) audit trail for external regulators, paired with automated GitHub Actions CI/CD (ruff, mypy, 127/127 pytest passing, SPDX SBOM, and keyless Sigstore cosign OIDC container signing).

4-Tier Traffic-Light Human-in-the-Loop (HITL) Governance Outcomes

1. GREEN (Risk 1–2 — Auto-Approved): APPROVE_VENDOR_STANDARD — Valid SOC 2 (<= 365d), AES-256, and TLS 1.2+ verified; sealed and committed automatically.
2. YELLOW (Risk 2–3 — Approved with Addendum): APPROVE_WITH_DPA_ADDENDUM — Approved conditionally with required GDPR Standard Contractual Clauses (SCCs) or HIPAA BAA attached.
3. RED (Risk 3–4 — HITL Pause): RESTRICT_VENDOR_DATA_SCOPE — Execution pauses in hitl_checkpoints (<= 300s TTL) until a separate human security reviewer signs off via POST /v1/plans/{id}/resume (reviewer_id != requester_id).
4. QUARANTINE (Risk 4–5 — Fail-Closed Block): QUARANTINE_VENDOR_ONBOARDING — Triggered by hostile PDFs, ungrounded citations, negation traps, or policy breaches; grants zero vendor permissions.

4. Video Interview Screen-Share Playbook (60-Second Executive Pitch)

Use this exact script when sharing your screen with hiring managers or principal architects:
1. Opening Hook (0–15s — Show Auto-Demo Loop):"Most enterprise AI prototypes fail in production because they trust an LLM's raw output with sensitive approvals. I built Vendor Risk Auditor as a zero-trust, 5-stage pipeline inside a 2048MB container where the LLM can only propose structured intent—never execute actions."
2. Click GREEN: Auto-Approve (15–30s):"When a vendor's SOC 2 Type II report is under 365 days old with AES-256 and TLS 1.3 verified by exact character-offset RAG citations, Python's GuardrailEngine deterministically builds the IAM/DLP payload, seals it with an HMAC-SHA256 signature, and commits it to a 7-year hash-chained ledger."
3. Click RED: HITL Pause (30–45s):"For Risk 3–4 findings, execution pauses in an HMAC-sealed SQLite checkpoint. A second reviewer with a different principal ID must approve via an atomic compare-and-swap API call—enforcing strict Separation of Duties."
4. Click QUARANTINE: Block (45–60s):"If a PDF contains embedded JavaScript, a decompression bomb, or a negation trap like 'does not encrypt at rest,' the pipeline fails closed immediately and grants zero vendor access—and even if cloud LLMs go down, our 3-tier cascade falls back to offline Python rules in under 500ms."

5. Principal Architect Trade-Off Defenses (Interview Quick-Recall)


Architectural Decision	Why Chosen Over Common Alternatives
Deterministic Python Payload Overwriting vs. LLM-Generated Commands
	LLMs are probabilistic and prone to syntax drift or privilege escalation ("*" wildcards). Mapping a strict 6-value ActionType Enum to pure Python templates guarantees zero-hallucination execution.

    | SQLite WAL + numpy Hybrid RAG vs. External Vector DB (Pinecone/Postgres) | Fits cleanly inside a single 2048MB non-root container with zero external database ops overhead, while WAL mode gives lock-free MVCC reads and per-operation FileLock serializes writes safely. |
| Disposable 512MB Child Worker (pypdf) vs. In-Process PDF Parsing | Untrusted vendor PDFs can contain zip bombs or malicious XFA/JavaScript. Isolating parsing in a spawn child process with hard memory/page/timeout caps protects the main API gateway from OOM crashes. |
| 3-Tier AI Cascade (Gemini -> OpenRouter -> Rules) vs. Single-Model Retries | Retrying a failing API indefinitely adds latency and cost. Cascading immediately on HTTP errors, token/cost caps, or 1750MB RAM pressure guarantees 100% evaluation uptime. |

6. Hard System Limits & Production Metrics Cheat Sheet


Control / Metric	Production Value	Enforcement Module
Container Memory Ceiling / Watchdog	2048MB hard cap (1750MB fallback trigger)	config.py / reasoner/client.py
Isolated PDF Sandbox Limits	512MB RAM, <= 2 workers, 30s timeout, 500 pages, 2M chars	ingestion/pdf_worker.py
Incoming Payload Ceiling	10MB (10,485,760 bytes; streaming chunk counter -> HTTP 413)	mcp/server_sse.py
RAG Citation Grounding	SQLite FTS5 + numpy RRF (k=60), len >= 12 span + negation check	reasoner/rag.py / guardrails/quarantine.py
Cryptographic Seal & Audit Retention	Canonical JSON HMAC-SHA256, <= 300s TTL, 2,555-day (7-yr) chain	guardrails/ / ledger/store.py
Automated Quality & CI/CD Gates	127/127 tests passing, >= 90% coverage, SPDX SBOM + cosign OIDC	.github/workflows/ / pyproject.toml


7. How This Architecture Adapts Across Regulated Enterprise Domains

Because the underlying blueprint separates universal zero-trust governance (sandboxed ingestion, citation-grounded RAG, deterministic guardrails, Separation-of-Duties HITL, and hash-chained audit ledgers) from domain rules, the exact same engine can be deployed across other high-stakes industries:


Industry Domain	Documents & Data Ingested (Stage 01–02)	Deterministic Guardrails & Risk Floors (Stage 03–04)	4-Tier HITL & Audit Outcome (Stage 05)
Banking & Financial Services	Commercial loan packets, AML/KYC filings, wire-transfer memos, and credit underwriting PDFs	Enforces OFAC/sanctions checks, debt-to-income thresholds, dual-control wire limits, and zero-hallucination fee/rate calculations	Green: Auto-clear low-risk KYC renewal
Red: Dual-officer sign-off on high-value credit exceptions
Quarantine: Block sanctions or unverified source-of-funds docs
Global Shipping & Maritime Logistics	Bills of Lading (BoL), customs manifests, hazmat declarations, and carrier insurance certificates	Verifies IMO hazmat codes, port-of-origin embargo rules, customs tariff classifications, and weight/container limits	Green: Auto-clear standard bonded freight
Yellow: Approve with customs bond addendum
Quarantine: Hold misdeclared hazmat or sanctioned vessel cargo
Healthcare & Insurance Claims	Prior-authorization requests, clinical intake PDFs, EOBs, and HIPAA Business Associate Agreements	Redacts PHI automatically, enforces formulary/coverage rules, checks clinical citation spans, and blocks unverified treatment codes	Green: Auto-approve routine in-network claims
Red: Route complex medical necessity cases to licensed nurse reviewer
Quarantine: Block duplicate or ungrounded billing codes


8. Repository Structure & Related Projects
ai-architecture-motion-studio/
├── src/
│   ├── vendor_risk_auditor_flow.html   # Self-contained interactive HTML5 + SVG + JS motion diagram
│   └── preview_server.py               # Zero-dependency Python local HTTP server (port 8090)
├── exports/                            # Local folder for recorded 12s LinkedIn MP4/GIF demos
├── docs/                               # Architecture notes and visual assets
├── .gitignore
└── README.md

