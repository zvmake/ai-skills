# 07. Pricing, Packaging, Monetization, and Paywalls

## Contents
1. [Three Axes of Monetization and Gross Margin Protection](#1-three-axes-of-monetization-and-gross-margin-protection)
2. [Monetization Model Matrix Across All Business Types](#2-monetization-model-matrix-across-all-business-types)
3. [Tier Architecture (`Good-Better-Best`) and Entry Motion (`Freemium / Trial / Reverse Trial`)](#3-tier-architecture-good-better-best-and-entry-motion-freemium--trial--reverse-trial)
4. [Quantitative Pricing Research (`Van Westendorp`, `Gabor-Granger`, `MaxDiff / Conjoint`)](#4-quantitative-pricing-research-van-westendorp-gabor-granger-maxdiff--conjoint)
5. [International Price Localization (`PPP`), Discount Governance, and Safe Price Increases](#5-international-price-localization-ppp-discount-governance-and-safe-price-increases)
6. [Dual-Axis Pricing Page Audit (`Human UX` + `AI-Agent Readiness`)](#6-dual-axis-pricing-page-audit-human-ux--ai-agent-readiness)
7. [Ethical In-Product Paywall CRO (`Paywall & Upgrade`)](#7-ethical-in-product-paywall-cro-paywall--upgrade)
8. [Target-Country Legal Verification](#8-target-country-legal-verification)

---

## 1. Three Axes of Monetization and Gross Margin Protection

Pricing is the fastest lever on net profit, provided all three monetization axes are designed together:
1. **`Packaging`:** which capabilities, SKUs, or service levels belong in each tier.
2. **`Value Metric`:** *the exact unit* the customer pays for (per seat, transaction volume, active contacts, physical unit, resource saved, verified outcome). An ideal value metric scales directly with customer value received and is predictable before purchase.
3. **`Price Point`:** how much each unit costs.

### Pricing Corridor and `COGS Floor` Protection
- **Ceiling:** set by perceived economic value created for the buyer (standard `B2B` rule of thumb: price captures $\le 10\text{–}20\%$ of quantified value or cost savings delivered).
- **Reference Anchor:** price of the buyer's next-best alternative plus the value premium of your unique differentiation.
- **Hard Profitability Floor:** full marginal cost to serve (`COGS`, payment fees, fulfillment, returns, support).
  - *Critical Rule for AI Products and Compute-Heavy Services:* **never launch a `Flat-Rate Unlimited` tier without modeling `p95` consumption among `heavy users`!** Otherwise the top 5% power users will burn inference/compute tokens and drive gross margin negative across the entire tier — enforce fair-use caps, included credit pools, or hybrid usage billing.

---

## 2. Monetization Model Matrix Across All Business Types

| Business / Billing Model | How It Works | Core Design Rule |
|---|---|---|
| **`Seat / Tiered SaaS`** | Fixed feature tiers or per-user pricing | Never tax seats whose presence creates internal collaboration loops (offer free `Viewer` seats alongside paid `Creator/Admin` seats) |
| **`Usage / Credit / Outcome-Based` (Hybrid)** | Platform base fee + metered volume or resolved outcomes (standard for AI agents & infra) | Provide an upfront usage estimator, automated alerts at `80%` and `100%` quota, and a configurable `spend cap` to eliminate bill-shock anxiety |
| **`E-commerce / D2C / Retail`** | `SKU` architecture (traffic-driver entry items, core margin heroes, high-margin add-ons/consumables) | Drive `AOV` and per-order `CM2` via curated `Bundles`, multi-pack supply tiers (*"3-month supply"*), and a free-shipping threshold set `15–25%` above current median basket size |
| **`Marketplace` (`Take Rate / Listing / VAS`)** | Transaction commission (`Take Rate`), promoted listings, or supplier SaaS fee | Keep `Take Rate` safely below supplier margin and off-platform leakage cost (`Disintermediation Risk`); subsidize the scarcer side and monetize the side capturing scarce demand |
| **`Services & Consulting` (`Fixed / Retainer / Value Fee`)** | Fixed-scope project, ongoing retainer, or base fee + performance upside | Lock explicit `Scope` boundaries, risk buffers, and paid change-order rules, avoiding hourly billing traps that penalize speed and expertise |
| **`Hardware + SaaS`** | Upfront device sale + recurring software/consumables subscription | Never subsidize hardware deeply underwater upfront until subscription cohort retention and working capital are empirically proven |

---

## 3. Tier Architecture (`Good-Better-Best`) and Entry Motion (`Freemium / Trial / Reverse Trial`)

### Pricing Grid Principles (3–4 Tiers)
- Map each tier to a distinct buyer profile (`Starter → Core Growth → Scale / Enterprise`), differentiating across **usage scale and governance/security gates** (`SSO`, audit logs, `SLA`) rather than crippling core product usability.
- Visually highlight one recommended plan (while never covertly pre-selecting paid add-ons).
- Offer a financially grounded `15–20%` discount for annual prepayment (*"2 months free"* — substantially boosts upfront `Cash Flow` and cuts annual logo churn).

### Choosing the Free Entry Motion
- **`Freemium`:** viable only when marginal cost per free user is near zero (`COGS ≈ 0`), addressable market is massive, and usage triggers viral loops. Follow *"Hook, then limit"*: let free users build a habit, hitting natural caps on volume, history, or team collaboration.
- **`Free Trial` (cardless vs card-upfront):** evaluate strictly on end-to-end net conversion and margin per visitor (`Visitor → Paid`), never solely on `Trial → Paid`.
- **`Reverse Trial` (modern best-in-class default):** grant every new signup `7–14 days` of full `Pro` capabilities with no card required so they build real value, then gracefully downgrade unpaid users to the `Free` tier without deleting their created work.

---

## 4. Quantitative Pricing Research (`Van Westendorp`, `Gabor-Granger`, `MaxDiff / Conjoint`)

### 1. `Van Westendorp` Price Sensitivity Meter (`PSM`)
Ask target-segment respondents ($n \ge 150\text{–}300$ per segment) four exact questions:
1. At what price would this product feel **so cheap** that you would question its quality? (*Too Cheap — downward cumulative curve*).
2. At what price would you consider this product a **bargain** — great value for the money? (*Cheap / Good Value — downward curve*).
3. At what price does this product start to feel **expensive**, though you would still consider buying it? (*Expensive — upward curve*).
4. At what price would this product become **too expensive** for you to ever consider buying it? (*Too Expensive — upward curve*).

- Curve intersections bound the **Acceptable Price Range** from `PMC` (*Point of Marginal Cheapness*: *Too Cheap* $\times$ *Expensive*) to `PME` (*Point of Marginal Expensiveness*: *Too Expensive* $\times$ *Cheap*) around `OPP` (*Too Cheap* $\times$ *Too Expensive*).
- **Critical Mathematical Caveat:** `OPP` measures minimum price resistance — it is **NOT the revenue-maximizing or profit-maximizing price!** Always pair `PSM` with purchase-intent probability questions (**Newton–Miller–Smith `NMS` extension**) or `Gabor-Granger` to locate true gross-profit optima.

### 2. `Gabor-Granger` (Demand Curve and Gross-Profit Maximization)
Expose respondents to discrete price points $P_k$ and measure purchase probability $D(P_k)$. Optimal price maximizes **contribution profit**, not gross revenue:
$$P^* = \arg\max_{P_k} \; (P_k - c) \cdot D(P_k)$$
where $c$ is variable unit cost (`COGS` + variable transaction fees).

### 3. `MaxDiff` (`Best-Worst Scaling`) and `Choice-Based Conjoint`
- Use **`MaxDiff`** (picking the most and least valuable capability in sets of 4–5) to package features cleanly: **high value + broad appeal** → core product; **high willingness-to-pay among a subset** → upper tiers or paid add-ons; **low value across all buyers** → cut from the pricing table.
- Use **`Conjoint`** on larger samples to quantify joint trade-offs across bundle composition, brand, and price.

---

## 5. International Price Localization (`PPP`), Discount Governance, and Safe Price Increases

- **Currency and Purchasing-Power Parity (`PPP`) Localization:** displaying prices in local currency with trusted local payment methods materially lifts checkout conversion. For low-`COGS` digital products entering lower-purchasing-power markets, apply regional `PPP` multipliers (enforcing card-issuing/billing country verification rather than IP-only checks to prevent VPN arbitrage).
- **Currency-Agnostic Number Psychology:** instead of hardcoding US-centric dollar rules, apply universal scale perception: on relatively low ticket sizes in the local currency, percentage discounts (`-25%`) feel larger than small absolute currency amounts, whereas on high ticket sizes, absolute currency savings feel more concrete than percentages. Charm pricing suits mass retail; clean round numbers signal confidence in premium and B2B tiers.
- **Discount Discipline:** grant discounts strictly as a `give-get` exchange for concrete economic value (annual prepayment, multi-year commitment, volume, or a named B2B case study governed by `Deal Desk` approval tiers). Frequent unconditional promos train buyers to wait for sales and attract cohorts with `2x` higher churn.
- **Safe Price Increase Protocol:**
  1. Roll out new pricing to **new customers first** and measure conversion elasticity and net gross profit per visitor.
  2. Avoid **`permanent grandfathering`** — within 3 years it creates dozens of unmaintainable legacy SKUs and unprofitable accounts.
  3. Migrate existing cohorts in waves (starting with a 5–10% test slice): give transparent advance notice (`30–60 days`), recap the product value shipped since they joined, and offer either a temporary transition bridge (`3–6 months`) or the option to **lock in their legacy rate for 12 months by switching to annual billing now**.

---

## 6. Dual-Axis Pricing Page Audit (`Human UX` + `AI-Agent Readiness`)

1. **Axis 1 — Human UX (6 Checks):** 5-second clarity on which plan fits whom; `<= 3–4` tiers visible; value metric explained in plain language; feature comparison grouped into collapsible Jobs-to-be-Done categories rather than 60 ungrouped checkmarks; proof points and clear answers on refunds, taxes, and cancellation right beside the CTA; `Enterprise / Contact Sales` never hides self-serve pricing for SMB/mid-market tiers.
2. **Axis 2 — `AI-Agent Readiness` (LLM Search & Buying Agents):**
   - all prices, currency codes, usage caps, and tier inclusions rendered directly in **initial server-side HTML** (never trapped solely inside images or client-side JS Monthly/Annual toggle states);
   - valid `Product` / `Offer` `JSON-LD` structured data matching visible page text 1-to-1;
   - AI search retrieval crawlers permitted to index the pricing URL.

---

## 7. Ethical In-Product Paywall CRO (`Paywall & Upgrade`)

1. **`Value Before Paywall`:** trigger upgrade prompts at moments of high intent (clicking an advanced workflow, hitting `80% / 100%` of a transparent quota, or right after completing a high-value job), governed by strict `Frequency Caps` and dismissal cooldowns.
2. **`Graceful Downgrade` Instead of Data-Loss Ransom:** never threaten to delete user-created projects when a trial expires — transition expired accounts to `Read-Only` + export mode, gating only creation above the free limit.
3. **Correct Paywall A/B Test Denominator:** whenever testing paywall timing or visibility, evaluate strictly on **net retained gross profit across the entire randomized user cohort** (net of Cycle-1 refunds and cancellations) alongside free-user retention guardrails — never on `Upgrades / Paywall Impressions` (where changing exposure shifts the denominator!).

---

## 8. Target-Country Legal Verification

Before publishing prices, discounts, or checkout flows, verify against target-country law (detailed in Module `01`):
- whether VAT / GST and all mandatory fees must be included upfront in `B2C` storefront prices;
- whether the **30-day lowest prior price rule** governs strikethrough reference prices and discount announcements;
- compliance with font-size parity for total subscription charges, separate unchecked recurring-billing consent boxes, pre-renewal reminder notices, `<= 2-screen` online cancellation, statutory cooling-off rights, and mobile app-store billing rules;
- compliance with competition law (no price-fixing or unlawful discriminatory dynamic pricing) and local currency laws (e.g., bans on billing domestic residents in foreign currency).
