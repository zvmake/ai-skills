# 10. Paid Media, Performance Creatives, SMM, Creators, and Community

## Contents
1. [`Paid Media`: Economic Readiness and Campaign Architecture](#1-paid-media-economic-readiness-and-campaign-architecture)
2. [`Kill / Keep / Scale` Decision Math and Small-Sample Statistics](#2-kill--keep--scale-decision-math-and-small-sample-statistics)
3. [Performance `Ad Creative` Production and Diagnostic System](#3-performance-ad-creative-production-and-diagnostic-system)
4. [Organic `SMM`, Short-Form Video, `Outlier` Analysis, and Executive Brand](#4-organic-smm-short-form-video-outlier-analysis-and-executive-brand)
5. [Influencer Marketing, `UGC` Engines, and Channel / Newsletter Seedings](#5-influencer-marketing-ugc-engines-and-channel--newsletter-seedings)
6. [Community-Led Growth (`CLG`): Go/No-Go Gate, Models, and Honest ROI](#6-community-led-growth-clg-gono-go-gate-models-and-honest-roi)
7. [Target-Country Legal Verification](#7-target-country-legal-verification)

---

## 1. `Paid Media`: Economic Readiness and Campaign Architecture

### Foundational Paid Acquisition Rules
1. **Separate `Brand` from `Non-Brand`:** never blend branded search or warm retargeting into the same campaign or target `CPA / ROAS` as cold prospecting. Govern scaling decisions strictly by **cold `Non-Brand CPA / iROAS`** and total net contribution dollars, never blended vanity `ROAS`.
2. **`Offline Conversion Import` Feedback Loop:** in `B2B`, services, and trial-based SaaS, optimizing ad algorithms on raw clicks or cheap top-of-funnel lead forms trains platforms to hunt junk leads. Pipe verified downstream CRM/billing milestones (`SQL / Paid` with contribution-margin values) back into ad networks automatically; for `B2B`, add rapid 3-axis sales lead scoring (`Urgency 0–3 + Budget 0–3 + ICP Fit 0–3 = 0..9`), pausing ad sets averaging `< 5/9` after 20 scored leads.
3. **Search & Shopping Intent Ladder (Isolated Budgets):**
   - Own Brand (defend SERP real estate at capped bids; verify lift via holdout);
   - High-intent commercial non-brand queries & product feeds / marketplace retail media;
   - Competitor & "alternative to" queries (routed to a candid comparison page);
   - Problem/informational queries (only when backed by a proven nurture funnel).
   *Enable broad match and automated targeting only once a campaign sustains $\ge 30$ qualified conversions/month, imports downstream conversion values, and enforces strict negative keyword / placement exclusion lists.*
4. **Paid Social & Algorithmic Feed Architecture (`80 / 20`):**
   - In modern algorithmic ad platforms, **the creative itself is the primary targeting** (filtering the right buyer via hook and scenario on broad audiences).
   - Allocate **80% of budget** to a stable evergreen scaling campaign of proven winners and **20%** to an isolated creative sandbox, capping active ads so each receives statistically meaningful delivery:
     $$\text{Max Active Ads} \approx \left\lfloor \frac{\text{Daily Budget} \times 14}{2 \times \text{Target CPA (or TCPL)}} \right\rfloor$$

---

## 2. `Kill / Keep / Scale` Decision Math and Small-Sample Statistics

### Guarding Against Premature Pausing on Small Samples
With `0` conversions across $N$ clicks, the 95% upper confidence bound on true conversion rate is approximately $3 / N$:
- `10` clicks and `0` conversions rules out only $\text{CVR} \ge 26\%$;
- `30` clicks rules out $\text{CVR} \ge 10\%$;
- `50` clicks rules out $\text{CVR} \ge 6\%$;
- `100` clicks rules out $\text{CVR} \ge 3\%$.
If your breakeven conversion rate is `2%`, an ad with 25 clicks and zero leads is **`Unmeasured`**, not a proven loser!

### Weekly Decision Tree (Evaluated After `Conversion Lag` Maturation)
Let $T$ be your CRM-verified `Target CPA / TCPL`:
1. **Spend $< 3 \times T$:** insufficient signal — **Hold** (at $3 \times T$ with zero conversions, the risk of killing a true on-target winner drops below 5%).
2. **Spend $\ge 3 \times T$ with `0` qualified conversions:** **`Kill`** the concept.
3. **Raw conversions arrive, but CRM qualification rate is low (`< 40%`):** add explicit qualification friction inside the creative copy and form (block free personal webmail in `B2B`, add 1–2 qualifying questions).
4. **Qualified cost $\le T$ sustained over $\ge 14$ days ($\ge 5$ conversions):** **`Scale`**, increasing budget smoothly by **no more than `+15–20%` every 3–5 days** (jumping `+50–100%` resets algorithmic learning and spikes `CPA`), and never edit live winning ad copy in place (duplicate instead).
5. **`Creative Fatigue` Early Warning:** when cold-audience frequency climbs past `3.0–3.5` (or `5.0–6.0` in retargeting) alongside a `30%+` `CTR` drop from peak, queue fresh visual hooks before `CPA` breaks ceiling.

### Six-Step Account Drop Triage Sequence
Diagnose performance drops strictly in order: `1. Spend & Auction (CPM) → 2. Traffic (CTR/CPC) → 3. CRM Conversions → 4. Creative Fatigue → 5. Landing Page Speed & Checkout → 6. Tracking Integrity`. If tracking is broken, output **`INVESTIGATE TRACKING`** and freeze all bid/budget edits! Always report **Account Health** separately from **Data Completeness** (`Unknown ≠ Failing`).

---

## 3. Performance `Ad Creative` Production and Diagnostic System

1. **`Grounded Inputs` Only:** build every creative concept at the intersection of `Segment × Motivation × Angle × Format`, anchored directly to verbatim customer reviews, recurring ad-comment objections, or sales call transcripts. Never fabricate stats or quotes.
2. **Two-Mode Creative Roadmap:**
   - *`Exploration`:* test genuinely distinct value angles and formats (test at least **3 distinct executions** of an angle before declaring the angle dead);
   - *`Scaling`:* shoot visually distinct opening `0–3s` hooks around proven winning scripts (so ad algorithms do not deduplicate them as identical visual hashes) + 20% wildcard angles.
3. **Three-Channel `0–3s` Video Hook and Metric-Based Repair:**
   - Align three non-redundant channels in seconds `0–3`: **Visual pattern interrupt + Spoken opening line + Bold on-screen headline**, followed seamlessly by seconds `3–15` (`On-Ramp`) delivering on the hook's exact promise.
   - *Surgical Video Repair Matrix:*
     - Weak `Thumbstop (3s View Rate)` $\rightarrow$ replace only the first 3 seconds' visual and caption;
     - Steep `Hold Rate (3s → 15s)` drop-off $\rightarrow$ tighten the `On-Ramp` transition and cut throat-clearing intros;
     - Strong watch time, weak `CTR` $\rightarrow$ sharpen offer specificity, proof, and closing CTA;
     - High `CTR`, poor landing-page conversion $\rightarrow$ fix `Message Match` between ad promise and hero section.
4. **Vertical Video (`9:16`, `1080×1920`) Safe Zone Spec:** keep all captions and critical visuals inside the central **`720×1200 px` safe zone** (`220 px` top margin, `500 px` bottom margin, `180 px` side margins so platform UI overlays never clip text). Fake OS notifications and deceptive UI buttons are strictly banned.

---

## 4. Organic `SMM`, Short-Form Video, `Outlier` Analysis, and Executive Brand

- **Content Pillars & Algorithmic Signals:** balance 3–5 topic pillars keeping hard-sell posts **$\le 5\text{–}10\%$**. Modern feeds rank distribution primarily on **`Saves`, `DM Shares`, dwell/watch completion, and profile taps**, penalizing hides and blocks. Avoid cheap engagement bait (*"Comment YES below!"*).
- **Mathematical `Outlier Analysis`:** scan niche peers for posts outperforming **that same creator's own 20-post format median by `2–5x+`**. Extract the underlying structural hook/tension and adapt it to your genuine domain expertise without plagiarizing.
- **Staged New Video Account Ramp:** 3–5 days of authentic platform engagement → 1 daily video until a repeatable format drives qualified profile clicks → gradual step-up to 2–3 daily posts spaced $\ge 3\text{–}4$ hours apart.
- **Founder / Executive Led Social:** match cadence to realistic weekly speaker bandwidth (`Time-to-Output Match`: 2 sharp practitioner teardowns every week for a year beats burning out after 10 days of daily ghostwritten fluff). Never run browser auto-comment bots on personal profiles — they trigger account bans.

---

## 5. Influencer Marketing, `UGC` Engines, and Channel / Newsletter Seedings

### Seven Creator Collaboration Models
1) Dedicated sponsorships & channel seedings; 2) Niche newsletter & podcast host-read spots; 3) Performance affiliate (`CPA / RevShare`); 4) Micro-creator product seeding; 5) Long-term brand ambassadors; 6) **`UGC` Creator Pipeline** for organic & paid creative testing; 7) **`Whitelisting / Spark / Partnership Ads`** running paid media through the creator's handle with 3–6 month usage rights cleared upfront.

### Fair-Pricing Math and Anti-Fraud Vetting
- **Unit-Economics `Max Fee` Ceiling:**
  $$\text{Max Fee} = \text{Expected Verified Views} \times CR_{\text{click}} \times CR_{\text{paid}} \times \text{Target CPA} + \text{Creative Licensing Value}$$
- **True `Effective CPM` for Timed Channel Seedings (e.g., Telegram channels with post-deletion windows):**
  Anchor reach strictly on the **median of 10–20 organic posts older than 7 days** (excluding viral outliers and paid cross-promos) adjusted by placement retention factor $k_{\text{window}}$ ($k \approx 0.50$ for `1/24` 24-hour deletion, $0.62$ for `48h`, $0.92$ for `7d`):
  $$\text{Effective CPM} = \frac{\text{Placement Price}}{\text{Median Views} \times k_{\text{window}}} \times 1000$$
- **7-Point Creator / Channel Anti-Fraud Audit:** (1) smooth subscriber growth free of sawtooth bot injections; (2) natural hourly view decay curve (not 90% in minute 10 followed by a flatline); (3) substantive on-topic comments; (4) reasonable ad-to-organic ratio across last 20 posts; (5) no circular bot-farm cross-linking; (6) for email newsletters, price strictly off **verified historical sponsor clicks** (never `Open Rate` inflated by mail privacy proxies!); (7) **repeat sponsor rate** (the single strongest signal of real ROI).
- **Four-Layer Creator Attribution:** unique `UTM` link + creator promo code + dedicated landing page + post-signup *"How did you hear about us?"* prompt (never rely on fabricated `Earned Media Value — EMV`).

---

## 6. Community-Led Growth (`CLG`): Go/No-Go Gate, Models, and Honest ROI

- **Strict Pre-Launch `Go / No-Go` Gate:** do not launch an owned community if buyers purchase once every 3 years and forget the category, or if you lack a dedicated internal owner with at least `5–10 hours/week`. A ghost-town community actively hurts sales conversion.
- **Four Community Archetypes:** peer product support, complex-workflow co-creation, professional craft/learning, or curated executive peer circle. Anchor the room around **members' shared craft and career status**, never company announcements.
- **Stage Evolution:** `0–100 members` — hand-picked founding peers & 1-on-1 seeding; `100–1,000` — weekly rituals and onboarding paths; `1,000+` — topic channels and empowering the top `1–5%` super-contributors. Healthy vitals: `DAU/MAU > 20%`, `> 60%` of posts initiated by members rather than staff, zero unanswered questions past `24h`.
- **Controlling `Self-Selection Bias` in Community `ROI`:** because your happiest users naturally join communities at higher rates, naively comparing `Member LTV vs Non-Member LTV` wildly overstates community lift. Measure **within-cohort retention/expansion deltas pre- vs post-join**, support `Ticket Deflection`, and member-referred signups.

---

## 7. Target-Country Legal Verification

Before launching paid media, creatives, social accounts, or creator campaigns, verify against target-country law (detailed in Module `01`):
- legality of the ad/social platform itself in the target jurisdiction (no ad spend on legally banned/restricted networks);
- mandatory pre-publication ad registration and creator contract reporting (obtaining disclosure tokens prior to posting, exact statutory disclosure wording, advertiser tax/corporate details, monthly impression/act filings, and statutory online ad levies), plus creator media-licensing rules;
- commercial music sync rights, written likeness/voice releases for paid usage, and synthetic AI-media disclosures;
- vertical-specific ad restrictions (healthcare, supplements, financial services, real estate, minors, etc.).
