# 11. CRO, Statistical A/B Testing, CRM/Retention, Referrals, and RevOps

## Contents
1. [Landing Page and Form Conversion Optimization (`CRO`)](#1-landing-page-and-form-conversion-optimization-cro)
2. [Statistically Rigorous `A/B` Test Design and Analysis](#2-statistically-rigorous-ab-test-design-and-analysis)
3. [`Deliverability` Engineering and `Lifecycle / CRM` Messaging](#3-deliverability-engineering-and-lifecycle--crm-messaging)
4. [Product Onboarding (`MPTV`) and Dual-Track `Churn Prevention`](#4-product-onboarding-mptv-and-dual-track-churn-prevention)
5. [`Referral` and `Affiliate` Programs: Unit Math and Anti-Fraud](#5-referral-and-affiliate-programs-unit-math-and-anti-fraud)
6. [`RevOps`, 2D Lead Scoring, `SLA`, and Safe `Outbound`](#6-revops-2d-lead-scoring-sla-and-safe-outbound)
7. [Target-Country Legal Verification](#7-target-country-legal-verification)

---

## 1. Landing Page and Form Conversion Optimization (`CRO`)

Start every funnel audit by isolating **two bottlenecks**: the *absolute* leak (step losing the largest raw headcount) and the *relative* leak (step with the steepest percentage drop-off). Audit landing pages top-down by impact weight:
1) 5-second value clarity; 2) Ad-to-page `Message Match`; 3) Specific, high-contrast primary `CTA`; 4) Scannability and visual hierarchy; 5) Contextual proof directly beside points of friction; 6) Explicit objection handling; 7) Removal of technical and cognitive friction.

### High-Converting Form Standard
- Every non-essential field cuts conversion by `5–15%`: ask strictly for what is required to execute the very next step.
- Single-column layout, persistent visible `<label>` above each input (never vanishing `placeholder`-only labels!), mobile-appropriate keyboards (`type="email"`, `inputmode="numeric"`), and inline validation triggered `onBlur` rather than mid-keystroke on the first character.
- Split unavoidable multi-field flows into `2–3` logical steps with a progress indicator (low-friction choices first, contact details last).

---

## 2. Statistically Rigorous `A/B` Test Design and Analysis

### Metric Hierarchy and Pre-Registered Hypothesis
Lock before launch: **1 decision-making `Primary` metric**, **diagnostic `Secondary` metrics**, and **`Guardrail` metrics** (refund rate, unsubscribes, JS/API error rates, page latency).

### Exact Sample Size and `MDE` Formulas
1. **Proportions / Conversion Rates (two-sided $Z$-test, `50/50` split, significance $\alpha$, power $1-\beta$):**
   $$n_{\text{per variant}} = \frac{\left(z_{1-\alpha/2}\sqrt{2p_0(1-p_0)} + z_{1-\beta}\sqrt{p_0(1-p_0) + p_1(1-p_1)}\right)^2}{(p_1 - p_0)^2}$$
   where $p_0$ is baseline conversion, $p_1 = p_0(1 + \text{MDE}_{\text{rel}})$, $\Delta = |p_1 - p_0|$. At standard $\alpha = 0.05$ ($z_{0.975}=1.96$) and $80\%$ power ($z_{0.80}=0.8416$), quick approximation: $n \approx \frac{15.7 \cdot \bar{p}(1-\bar{p})}{\Delta^2}$.
   *(Example: detecting a lift from `2.0%` to `2.4%` ($\text{MDE}_{\text{rel}} = +20\%$) requires **~21,200 visitors per variant** — NEVER 500 or 1,000!).*
2. **Continuous Revenue Metrics (`ARPU`, `AOV` — Welch's $t$-test):**
   $$n_{\text{per variant}} = \frac{2(z_{1-\alpha/2} + z_{1-\beta})^2 \sigma^2}{\Delta_{\text{abs}}^2}$$
3. **Minimum Detectable Effect (`MDE`) Given Fixed Traffic $n$ per Arm:**
   $$\Delta_{\text{abs}} \approx (z_{1-\alpha/2} + z_{1-\beta})\sqrt{\frac{2p_0(1-p_0)}{n}}$$
4. **Unequal Traffic Split Multiplier** (treatment share $w_T$, control $1 - w_T$):
   $$N_{\text{total}}(w_T) = \frac{n_{\text{50/50}}}{2 \cdot w_T(1 - w_T)}$$
   *(A cautious `90/10` ramp requires **$2.78\times$ more total traffic and runtime** than a `50/50` split!).* Whenever testing $K > 2$ arms simultaneously, apply multiple-testing correction (Holm–Bonferroni or Dunnett: $\alpha' = \alpha / (K - 1)$).

### Statistical Validity Defenses
- **Check #0 Before Reading Any Outcome — `SRM` (`Sample Ratio Mismatch`):** run a $\chi^2$ check comparing observed user counts per arm against the configured split. If $p_{\text{SRM}} < 0.001$, assignment, redirects, or bot filtering is broken — **invalidate the test immediately**.
- **`No Peeking` Rule:** in fixed-horizon tests, never stop the moment $p < 0.05$ appears mid-run (doing so inflates false-positive rates from 5% to `25–30%+`). If early stopping is needed, configure valid `Sequential Testing / mSPRT` boundaries upfront.
- **Full-Cycle Runtime & `CUPED`:** run in full 7-day weekly increments (minimum `7–14 days`, cap at `6–8 weeks`); apply pre-experiment covariate adjustment (`CUPED`) to reduce variance on mature user bases. State $p$-values accurately: the probability of observing a delta at least as extreme *assuming the true effect is zero* — never *"the probability the null hypothesis is true"*.

---

## 3. `Deliverability` Engineering and `Lifecycle / CRM` Messaging

### Mailbox Engineering Standard
1. **Authentication & Subdomain Isolation:** aligned **`SPF` + `DKIM` ($\ge 2048$-bit key) + `DMARC` (minimum `p=none` with `rua` reporting, ramping to `quarantine/reject`)**. Isolate transactional receipts/OTP codes, opt-in marketing broadcasts, and outbound prospecting onto separate subdomains/IPs so a promotional complaint spike can never block password resets or invoices.
2. **Hard Mailbox Provider Thresholds:** mandatory one-click unsubscribe headers per **`RFC 8058`** (`List-Unsubscribe` + `List-Unsubscribe-Post: List-Unsubscribe=One-Click`), opt-out processing in `< 24–48h`, and spam complaint rate strictly **`< 0.1%`** (hard blocking ceiling: **`0.3%`**).
3. **Mail Proxy & Bot Filtering (`Apple Mail Privacy Protection` & Corporate Scanners):** `Open Rates` are artificially inflated by proxy image pre-fetching, and enterprise security gateways auto-click links within seconds of delivery. Drive engagement segmentation and `Sunset Policies` off **verified human clicks, product logins, and purchases** — never raw "opens" alone! Keep HTML payload `< 102 KB` (preventing Gmail clipping) and test `Dark Mode` rendering.

### Lifecycle Trigger Architecture (`1 Message = 1 Job = 1 Primary CTA`)
- **Welcome & Activation:** event-driven suppression (if the user already completed Step 2 in-app, automatically suppress the Step-2 reminder email).
- **Retention & Expansion:** monthly value-realized recaps, proactive outreach on usage drops, gentle upgrade nudges at `80–90%` quota utilization; for `E-commerce` — `RFM` cohorts, replenishment timing, browse/cart abandonment (strictly for consented contacts!).
- **Billing & Win-Back:** monthly-to-annual upgrade prompts for tenured cohorts, `Dunning` recovery, and reason-matched `30 / 60 / 90-day` `Win-Back` notes tied to shipped fixes.

---

## 4. Product Onboarding (`MPTV`) and Dual-Track `Churn Prevention`

### `Minimum Path to Value (MPTV)`
1. Map every click between signup and first realized value, **cutting or deferring** non-essential friction (multi-screen surveys, profile avatars, 15-tooltip UI tours).
2. If deferring email verification, allow sandbox exploration immediately, but **hard-block external team invites, public share URLs, and billing until `email` is verified** (prevents abuse as a spam relay).
3. Validate candidate `Aha-moments` using non-overlapping time windows (Days `1–7` actions $\rightarrow$ Week `4+` cohort survival) and confirm causality via `A/B` experiments.

### Missing-Data-Safe `Health Score (0–100)`
Normalize usage, support, team-seat, and data-export signals to `0–100` and **re-weight strictly across observed telemetry**:
$$\text{Health Score} = \frac{\sum_{i \in \text{observed}} w_i \cdot s_i}{\sum_{i \in \text{observed}} w_i}$$
Always surface `Signal Coverage %` alongside the score; never impute missing telemetry as `0` or `100`!

### Track 1: `Voluntary Churn` — Ethical `Cancel Flow` ($\le 2$ Screens)
Allow **at most 2 fast screens** between clicking "Cancel Subscription" and final confirmation, keeping an equally prominent confirm-cancellation button on every screen (zero forced phone calls or multi-tier discount gauntlets!):
- **Screen 1:** single-choice exit reason (`5–7` clear options).
- **Screen 2 — Reason-Matched Save Offer:**
  - *"Taking a break / seasonal"* $\rightarrow$ `1–3 month` subscription pause (with a transparent reminder 7 days before resumption);
  - *"Too expensive"* $\rightarrow$ right-sized downgrade tier (showing preserved data/features) or one-time `20–30%` bridge for `2–3 months` (cooldown-gated against repeat discount gaming);
  - *"Hard to set up (tenure < 30 days)"* $\rightarrow$ concierge onboarding call / setup guide instead of a useless discount;
  - *"Technical bugs"* $\rightarrow$ priority engineering escalation + service credit;
  - *"Project ended / company closed"* $\rightarrow$ instant graceful confirmation with 1-click reactivation later.

### Track 2: `Involuntary Churn` (`30–50%` of All Subscription Churn!)
Smart payment recovery (`Dunning`) delivers the highest-leverage retention ROI:
1. **`Pre-Dunning`:** expiring-card alerts `15–30 days` ahead; pre-renewal notices `3–7 days` before annual charges.
2. **Decline-Code Routing:** on **`Hard Declines`** (stolen/closed/revoked card), **halt automated retries immediately** (card-network penalties!) and request a new payment method; on **`Soft Declines`** (insufficient funds, daily cap, issuer timeout), schedule `3–4` smart retries timed to weekday mornings and **typical local payroll/payday dates in the target country**.
3. **Supportive Copy & Security:** helpful non-threatening notices + `7–14 day Grace Period` without data deletion; secure direct card-update links via short-lived single-use tokens that never expose customer PII on screen prior to authentication.

---

## 5. `Referral` and `Affiliate` Programs: Unit Math and Anti-Fraud

### Viral Loop and Contribution-Margin Reward Ceiling Math
- **Viral Coefficient & Multiplier:**
  $$K = p_{\text{sharers}} \times i_{\text{invites per sharer}} \times c_{\text{invitee conversion}}, \qquad \text{Viral Multiplier (for } K < 1\text{)} = \frac{1}{1 - K}$$
  Optimize **viral cycle time $c_t$**: compressing $c_t$ from 30 days to 5 days compounds growth far faster than marginal bumps in $K$.
- **Maximum Referral Reward Ceiling (Correcting a Widespread Industry Error!):** the combined real cost of referrer reward, friend discount, and platform fees **must stay below target `CAC`** anchored on the referred cohort's **contribution-margin `LTV`**:
  $$\text{CAC}_{\text{ref}} = \text{Cost}(\text{Referrer Reward}) + \text{Cost}(\text{Friend Incentive}) + c_{\text{ops}} \le \frac{\text{LTV}_{\text{referred}} \times m}{(\text{LTV}/\text{CAC})_{\min}}$$
  Evaluate overall program profitability via **incremental `iCAC` and margin `ROI`**, netting out organic word-of-mouth cannibalization (buyers who would have referred or joined organically anyway).

### Three-Layer Referral & Affiliate Anti-Fraud
1. *Structural:* release payouts strictly **after verified payment clears the refund window (`14–45 day Hold Period`)** with automatic chargeback `Clawbacks`; for customer referrals, favor in-product account credits/months (costed at `COGS`, unattractive to cash-out bot rings).
2. *Technical:* block self-referrals across matching payment cards, device fingerprints, `IP` subnets, and disposable email domains.
3. *Partner Search & Coupon Governance (`Affiliates`):* contractually ban and monitor **partner `Brand Bidding` on your trademarked search terms**, `Cookie Stuffing`, and last-second checkout hijacking by coupon-extension scrapers (tuck promo-code inputs behind a discreet expandable link).

---

## 6. `RevOps`, 2D Lead Scoring, `SLA`, and Safe `Outbound`

### Separating `Inbound` vs `Outbound` Lifecycles + 2D Lead Scoring
1. Track separate state machines for inbound (`Subscriber → Lead → MQL → SQL → Opportunity → Customer`) and outbound (`Targeted → In Sequence → Replied → Positive → Meeting Held → Opportunity`), protecting prospect ownership if an outbound-warmed account subsequently submits a web form.
2. **Never collapse `Fit` and `Engagement` into a single 1D score!** Otherwise a student downloading 10 ebooks hits `MQL` with zero buying authority. Use a **2D matrix `Fit Grade (A / B / C / D) × Engagement Level (1 / 2 / 3 / 4)`**: route to sales strictly when both axes clear threshold (`A1–A2`, `B1`), apply time-decay to stale activity, validate thresholds on `Point-in-Time Holdouts`, and filter out automated email-scanner opens/clicks.
3. **Unified `Speed-to-Lead SLA` & Fail-Open Enrichment:** enforce one consistent response target (`5–15 minutes` for high-intent demo requests during business hours) across playbooks, CRM routing, and alerts; cap third-party form-enrichment API calls with a hard `2–3s` timeout so vendor downtime never blocks form submission.

### `Seeds / Nets / Spears` Pipeline Balance and Modern `B2B Outbound`
- Diversify pipeline across **`Seeds`** (customer retention, word-of-mouth, case studies), **`Nets`** (inbound marketing), and **`Spears`** (targeted account outbound; qualify via `ANUM` early $\rightarrow$ `MEDDIC` in active deals).
- **Modern Outbound Hygiene (STRICTLY in jurisdictions and segments where cold B2B outreach is lawful!):** retire 2015 spam tropes (*"Quick question", "Who handles X at [Company]?"*) and 100-email/day blasts. Standard: isolated warmed secondary domains, **`20–30` account-researched emails/day per inbox** anchored on a real company trigger, plain concise copy free of heavy attachments, and instant global suppression upon any opt-out.

---

## 7. Target-Country Legal Verification

Before launching `CRO` flows, lifecycle broadcasts, `Cancel Flows`, referral programs, or `Outbound`, verify against target-country law:
- legality of cold `B2B` outreach via `email`/phone/messengers (in many jurisdictions — including Russia, the EU, and Canada — unsolicited promotional messages without prior consent are unlawful even to corporate addresses!);
- statutory online subscription cancellation rules, pro-rata/unused-period refund rights, and bans on charging revoked payment cards;
- mandatory ad disclosure labels on affiliate/referral links and tax/payout compliance when compensating individual referrers/affiliates.
