# 03. Unit Economics, CMO Financial Math, and Budgeting

## Contents
1. [Foundational Rules of CMO Financial Math](#1-foundational-rules-of-cmo-financial-math)
2. [Contribution Margin Cascade (`CM1 / CM2 / CM3`) and Breakeven Thresholds](#2-contribution-margin-cascade-cm1--cm2--cm3-and-breakeven-thresholds)
3. [Customer Acquisition Cost (`CAC`), Lifetime Value (`LTV`), and `Payback`](#3-customer-acquisition-cost-cac-lifetime-value-ltv-and-payback)
4. [Marketing Efficiency Metrics: `ROMI` vs `ROAS` vs `MER` vs `iROAS`](#4-marketing-efficiency-metrics-romi-vs-roas-vs-mer-vs-iroas)
5. [Scientific Marketing Budget Planning (4-Step Revenue Bridge)](#5-scientific-marketing-budget-planning-4-step-revenue-bridge)
6. [Channel Budget Allocation Under Capacity Ceilings and Diminishing Returns](#6-channel-budget-allocation-under-capacity-ceilings-and-diminishing-returns)
7. [Classic Mathematical Errors Every CMO Must Catch](#7-classic-mathematical-errors-every-cmo-must-catch)
8. [Target-Country Legal Verification](#8-target-country-legal-verification)

---

## 1. Foundational Rules of CMO Financial Math

1. **`Compute, Don't Eyeball`:** run all cohort tables, funnels, budgets, and scenario models via exact scripts or formulas with cross-checked totals, guarding against division by zero (when `Customers = 0` and `Spend > 0`, `CAC = ∞` — a direct net loss, **never `0`!**).
2. **Strip Indirect Taxes from Revenue:** VAT / GST / Sales Tax never belongs to the business. Every calculation starts from **`Net Revenue`** (**after deducting indirect taxes, cancellations, `Refunds`, and `Chargebacks`**).
3. **`Match Observation Windows`:** when the sales cycle is $L$ days, never divide this month's ad spend by deals closed this month without cohort lag adjustment (either match month-$t$ lead cohorts against closed revenue over window $t + L$, or use a sufficiently long rolling window when spend is steady).

---

## 2. Contribution Margin Cascade (`CM1 / CM2 / CM3`) and Breakeven Thresholds

Evaluating marketing return on top-line revenue while ignoring variable costs is the #1 cause of bankruptcy in scaling companies.

- **`Gross Margin` (`CM1` — Gross Profit):**
  $$\text{Gross Profit} = \text{Net Revenue} - \text{COGS}$$
  $$\text{GM\%} = \frac{\text{Gross Profit}}{\text{Net Revenue}}$$
  *(`COGS` includes: landed product/manufacturing cost, cloud hosting / LLM-inference compute per active customer, and App Store / Google Play / marketplace take rates).*
- **`CM2` (Pre-Marketing Contribution Margin — especially critical for E-commerce and physical goods):**
  $$\text{CM2} = \text{Gross Profit} - \text{Payment Processing Fees} - \text{Pick/Pack, Shipping, and Returns Handling}$$
- **`CM3` (Net Contribution Margin After Marketing):**
  $$\text{CM3} = \text{CM2} - \text{Marketing Spend}$$

### Advertising `Breakeven Thresholds`
Let $m$ denote pre-marketing contribution margin percentage ($\text{CM2\%}$ for physical goods, or $\text{GM\%}$ net of payment fees for software/services):
- **First-Order `Breakeven ROAS`:**
  $$\text{Breakeven ROAS} = \frac{1}{m}$$
  *(Example: at margin $m = 25\%$, a campaign running at $\text{ROAS} = 3.0\text{x}$ loses money on every order because breakeven requires $\text{ROAS} = 4.0\text{x}$!).*
- **Maximum First-Order `Breakeven CPA`:**
  $$\text{Breakeven CPA}_1 = \text{AOV}_{\text{net}} \times m$$
- **Reverse Bid Ceiling Chain for Lead Generation:**
  $$\text{Target CPL} = \text{Target CAC} \times CR_{\text{Lead} \to \text{Customer}}, \qquad \text{Max CPC} = \text{Target CPL} \times CR_{\text{Click} \to \text{Lead}}$$

---

## 3. Customer Acquisition Cost (`CAC`), Lifetime Value (`LTV`), and `Payback`

### Three Distinct `CAC` Definitions — Never Conflate Them

| Metric | Formula | Decision Scope |
|---|---|---|
| **`Fully-Loaded Blended CAC`** | $\frac{\text{Total Marketing \& Acquisition Sales Cost (ad spend + payroll + agencies + tools + production)}}{\text{Total New Paying Customers in Period (per CRM)}}$ | Overall business health, `LTV:CAC`, CEO / CFO / Board reporting |
| **`Paid Channel CAC`** | $\frac{\text{Direct Spend in Specific Paid Channel (incl. fees/levies)}}{\text{New Paying Customers Attributed to That Channel}}$ | Day-to-day cross-channel comparison and budget reallocation |
| **`Marginal / Incremental CAC` (`iCAC`)** | $\frac{\Delta \text{Spend}}{\Delta \text{Incremental New Customers}}$ | Deciding whether to scale spend in a channel (captures saturation and organic cannibalization) |

### Contribution-Margin `LTV` (Gross Profit Only!)
- **Steady-State Subscription Formula (constant monthly churn $c_{\text{mo}}$):**
  $$\text{LTV}_{\text{margin}} = \frac{\text{ARPU}_{\text{mo}} \times m}{c_{\text{mo}}}$$
  *(Warning: convert monthly churn to annual churn strictly via compounding $c_{\text{yr}} = 1 - (1 - c_{\text{mo}})^{12}$, **NEVER** $c_{\text{mo}} \times 12$!).*
- **Cohort `LTV` Over Horizon $T$ (recommended gold standard, since early-month churn is virtually always higher than late-month churn):**
  $$\text{LTV}_T = \sum_{t=1}^{T} \left( \text{ARPU}_t \times m_t \times S(t) \right)$$
  where $S(t)$ is the actual surviving (or repeat-purchasing in e-commerce) fraction of the cohort in period $t$. Under high churn or early-stage history, cap the horizon at $T = 12\text{–}24\text{ months}$ instead of extrapolating infinite customer lifetimes.

### `LTV : CAC` Ratio and `CAC Payback Period`
- **Target Corridor:** $\frac{\text{LTV}_{\text{margin}}}{\text{Fully-Loaded CAC}} \ge 3.0\text{x}$. Anything $< 1.0\text{x}$ destroys capital on every customer acquired.
- **`Payback Period` (in months):**
  - *Uniform monthly billing:* $\text{Payback} = \frac{\text{CAC}}{\text{ARPU}_{\text{mo}} \times m}$.
  - *Cohort-exact (accounting for front-loaded churn):* smallest month $n$ where cumulative cohort gross profit $\sum_{t=1}^{n} \text{ARPU}_t \cdot m_t \cdot S(t) \ge \text{CAC}$.
  - *Business-Specific Calibration (never copy arbitrary benchmarks blindly):* acceptable `Payback` is bounded by the company's `Cash Runway`. For bootstrapped firms and D2C/E-commerce, safe payback is **Day-1 / first order or 1–3 months**; for well-capitalized low-churn B2B, **up to 12–18 months** (provided it remains well below average customer lifetime and creates no working-capital crunch).

---

## 4. Marketing Efficiency Metrics: `ROMI` vs `ROAS` vs `MER` vs `iROAS`

| Metric | Exact Formula | What It Measures & Key Caveat |
|---|---|---|
| **`ROAS`** (Return on Ad Spend) | $\frac{\text{Attributed Revenue}}{\text{Ad Spend}}$ | Gross revenue per unit of ad spend. **Ignores margin and is easily inflated by retargeting and brand search.** |
| **`ROMI` / `Marketing ROI`** | $\frac{\text{Attributed Contribution Profit (CM2)} - \text{Total Marketing Cost}}{\text{Total Marketing Cost}} \times 100\%$ | True return on marketing investment ($\text{ROMI} > 0\%$ is profitable; $< 0\%$ is net-negative). |
| **`MER`** (Marketing Efficiency Ratio) | $\frac{\text{Total Business Net Revenue}}{\text{Total Marketing Spend}}$ | Attribution-proof executive efficiency ratio. Minimum viable floor: $\text{MER}_{\min} = \frac{1}{m - \tau}$, where $\tau$ is required pre-overhead operating margin. |
| **`aMER`** (Acquisition MER) | $\frac{\text{Net Revenue from NEW Customers ONLY}}{\text{Total Acquisition Spend}}$ | Separates true new-customer acquisition health from milking the existing loyal base. |
| **`iROAS` / `iCPA`** (Incremental) | $\text{iROAS} = \frac{\text{Revenue}_{\text{test}} - \text{Revenue}_{\text{control (holdout)}}}{\text{Ad Spend}}$ | **The sole measure of true causality** — revenue genuinely created above organic baseline purchases. |
| **`SaaS Magic Number`** *(for recurring B2B)* | $\frac{(\text{Quarterly Recurring Revenue}_t - \text{Quarterly Recurring Revenue}_{t-1}) \times 4}{\text{Total Sales \& Marketing Cost}_{t-1}}$ | Recurring-revenue capital efficiency (numerator must be annualized from quarterly net new ARR!). Healthy scaling benchmark: `> 0.75`. |

---

## 5. Scientific Marketing Budget Planning (4-Step Revenue Bridge)

Never size a marketing budget solely from desired net revenue growth while forgetting that part of the existing customer base will churn during the year! Use the **4-Step `Revenue Bridge`**:

1. **Step 1. Retained Revenue from Existing Base:**
   $$\text{Retained Revenue} = \text{Baseline Annual Revenue}_0 \times \text{NRR}_{\text{base}}$$
   *(where $\text{NRR}_{\text{base}}$ is Net Revenue Retention of existing cohorts net of churn and expansion; for non-subscription businesses, $\text{Retained} = \text{Expected Repeat Revenue from Prior Cohorts}$).*
2. **Step 2. True `New Revenue Gap`:**
   $$\text{Gap} = \max\left(0,\; \text{Target Revenue}_1 - \text{Retained Revenue}\right)$$
3. **Step 3. Required New Customers (adjusted for mid-year acquisition timing and Year-1 survival):**
   $$N_{\text{new}} = \left\lceil \frac{\text{Gap}}{\text{Expected Year-1 Net Revenue Recognized per New Customer}} \right\rceil$$
4. **Step 4. Base and Buffer-Protected Budget:**
   $$\text{Budget}_{\text{base}} = N_{\text{new}} \times \text{Expected Fully-Loaded CAC} \times k_{\text{levies}}, \qquad \text{Budget}_{\text{total}} = \text{Budget}_{\text{base}} \times (1 + b_{\text{exp}})$$
   where $k_{\text{levies}}$ captures non-recoverable indirect taxes/ad levies/agency fees, and $b_{\text{exp}} = 0.10\dots0.20$ funds experimentation and conversion variance.

### Reverse Funnel Decomposition (`Pipeline Math`)
Work backward from $N_{\text{new}}$ using verified historical stage conversion rates:
$$\text{Opportunities} = \frac{N_{\text{new}}}{\text{Win Rate}}, \quad \text{SQL} = \frac{\text{Opportunities}}{CR_{\text{SQL}\to\text{Opp}}}, \quad \text{MQL} = \frac{\text{SQL}}{CR_{\text{MQL}\to\text{SQL}}}$$
When sizing `SDR / AE` headcount, always factor in **new-hire `Ramp Time` (2–4 months)** and keep **unique prospects contacted** strictly separate from **total emails/touches sent** ($N_{\text{emails}} = N_{\text{prospects}} \times \bar{k}_{\text{steps per sequence}}$).

---

## 6. Channel Budget Allocation Under Capacity Ceilings and Diminishing Returns

You cannot scale your cheapest channel to infinity in a spreadsheet: high-intent search volume, narrow niches, and organic channels hit physical `Channel Capacity Ceilings`.

1. For every channel, document: (a) current contribution-margin `LTV:CAC` and `Payback`, (b) efficiency trend over the last 2–3 periods (`improving / stable / degrading`), and (c) realistic monthly customer ceiling before `Marginal CAC` spikes.
2. Fill the acquisition plan sequentially: fund channels with the strongest `Payback` and `LTV:CAC` **strictly up to their capacity ceiling**, then allocate remaining gap to the next-best channels (applying a $+15\text{–}35\%$ `CAC` degradation penalty whenever scaling spend aggressively).
3. If the combined capacity of all profitable channels falls short of required $N_{\text{new}}$, surface the **channel capacity deficit** transparently to leadership (requiring a new channel/product/geography launch or a revised revenue target) rather than fabricating spreadsheet fiction.
4. Present **3 internally consistent scenarios**:
   - *Conservative* (lower-bound conversions, elevated `CAC`, full `Ramp Time`) — basis for fixed-cost and hiring commitments;
   - *Base / Realistic* — primary operating plan;
   - *Aggressive* — more customers unlocked by tapping pricier yet still contribution-positive demand layers (higher spend and higher `Marginal CAC`, maximizing total gross profit dollars!).

---

## 7. Classic Mathematical Errors Every CMO Must Catch

- **Multiplying `MQL` count by customer `CAC`** when sizing channel budgets (inflates budget by $1 / CR_{\text{MQL}\to\text{Won}}$ — multiply `MQL`s by `CPL`, or customers by `CAC`).
- **Computing `Profit = Revenue - Ad Spend`** whenever `COGS > 0`.
- **Subsidizing this month's acquisition cohort with gross profit from legacy cohorts** (hides value-destroying acquisition behind loyal existing customers).
- **Blending paid brand search and retargeting with cold prospecting** under a single average target `CPA / ROAS`.
- **Confusing percentage points (`+1 pp`: from `2%` to `3%`, a `1.5x` lift) with relative percentages (`+20%`: from `2.0%` to `2.4%`)** when modeling `CRO` revenue impact.

---

## 8. Target-Country Legal Verification

When building financial models and budgets, check against target-jurisdiction law:
- **Indirect taxes and statutory ad levies:** VAT / GST / Sales Tax rates (is input VAT on ad spend recoverable under the company's tax regime?), mandatory online advertising levies, or cross-border digital services / `Withholding Taxes` ("Google tax") on foreign ad platforms and MarTech vendors.
- **FX controls and cross-border settlement:** currency conversion spreads, FX volatility buffers, and legal/operational ability to pay international ad networks and SaaS tools.
- **Fiscalization and billing compliance:** costs and fees for mandatory real-time online fiscal receipts, local payment rails, and statutory consumer refunds.
