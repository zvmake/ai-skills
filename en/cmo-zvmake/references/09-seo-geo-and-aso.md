# 09. Search Marketing (SEO), Generative Search (GEO / AEO), Schema.org, and ASO

## Contents
1. [Five-Stage Multi-Engine `SEO` Audit](#1-five-stage-multi-engine-seo-audit)
2. [28-Day `Rankings Push`, International `hreflang`, and Local `SEO`](#2-28-day-rankings-push-international-hreflang-and-local-seo)
3. [Scalable Penalty-Safe `Programmatic SEO (pSEO)`](#3-scalable-penalty-safe-programmatic-seo-pseo)
4. [`Schema.org JSON-LD` Structured Data: Current Types and Security](#4-schemaorg-json-ld-structured-data-current-types-and-security)
5. [AI Answer & Agent Optimization (`GEO / AEO / Agent Readiness`)](#5-ai-answer--agent-optimization-geo--aeo--agent-readiness)
6. [Mobile App Store Optimization (`ASO`)](#6-mobile-app-store-optimization-aso)
7. [Target-Country Legal Verification](#7-target-country-legal-verification)

---

## 1. Five-Stage Multi-Engine `SEO` Audit

Audit strictly in dependency order (polishing keywords is pointless if pages are blocked from crawling or render an empty JS shell):

1. **`Crawlability & Indexation`:**
   - `robots.txt` (including query-parameter cleanup directives such as `Clean-param` for Yandex where applicable), `XML Sitemap` containing strictly canonical `200 OK` URLs;
   - click depth `<= 3` for money pages, zero orphan pages (`>= 3` contextual internal links to every new URL), clean `self-canonicals`, zero redirect chains, and zero `Soft-404` traps.
2. **Technical Rendering & Performance:**
   - core copy, headings, internal links, and prices delivered in initial server-rendered HTML (`SSR / SSG`) rather than relying solely on client-side JS;
   - `Core Web Vitals` thresholds: **`LCP < 2.5s`**, **`INP < 200ms`**, **`CLS < 0.1`**; mobile responsiveness and `HTTPS`.
3. **`On-Page & Commercial Factors`:**
   - strict `1 search-intent cluster = 1 canonical URL` mapping to prevent keyword cannibalization;
   - tight alignment across `Title` (core keyword meaning within the first 50 characters + click benefit, avoiding spammy stuffing that triggers search-engine title rewrites) + `H1` + `URL` + above-the-fold content;
   - for commercial queries (heavily weighted across both global and regional engines such as Yandex): assortment breadth, transparent pricing, stock availability, shipping/return terms, verifiable contact details, and task completion without pogo-sticking back to SERPs (`behavioral engagement signals`).
4. **`E-E-A-T` (Experience, Expertise, Authoritativeness, Trust):** named subject-matter authors, primary data citations, visible last-updated dates, and transparent legal entity details.
5. **Backlink & Citation Authority:** natural editorial backlinks, vertical directories, and original data-PR studies (strict ban on link farms and spammy PBNs).

---

## 2. 28-Day `Rankings Push`, International `hreflang`, and Local `SEO`

### 28-Day Search Console Quick-Win Protocol
Segment queries with existing impressions into 3 action buckets (after merging duplicate cannibalizing URLs via `301` redirects):
- **Striking Distance (Positions `8–20`):** benchmark your URL against the current top-3 across 5 axes (*intent format match, missing `H2` subtopics, data freshness, comparison tables/templates, and internal links from high-authority pages*). Allow `3–4 weeks` to measure movement; after 2 flat on-page iterations, stop wordsmithing — the gap is either link authority or page format.
- **High-Rank `CTR` Laggards (Positions `1–5` with below-curve `CTR`):** test rewriting **only** `Title` and `Meta Description` without altering body copy to isolate `CTR` lift cleanly.
- **Cusp of Top-3 (Positions `4–7` on commercial queries):** sharpen the upfront direct-answer block, comparison table, and contextual internal anchor links.

### International `SEO` (`hreflang`)
- Implement bidirectional return tags across every language/region variant **plus a `self-referencing` tag** and `x-default`.
- Use strictly valid `ISO 639-1` (language) + `ISO 3166-1 Alpha-2` (region — e.g., `en-GB`, never the invalid `en-UK`).
- Every localized URL must point its `canonical` **to itself** (pointing localized canonicals to the default-language URL wipes out indexation of translations!).
- **Never force automatic `IP` or `Accept-Language` redirects** — search crawlers crawl primarily from single regions and will be locked out of other locales; display a non-intrusive locale banner instead. Never index half-translated stub directories.

### Local `SEO` and Maps (Physical & Service-Area Models)
Optimize the three map-pack pillars (*Category & Service Relevance, Proximity, Prominence & Steady Review Velocity*):
- maintain 100% identical Name, Address, and Phone (`NAP`) across your site and every map directory in the target country;
- for mobile/service-area businesses without a public storefront, hide the residential street address and define service areas;
- never stuff keywords into your registered business title or buy fake reviews (triggers listing suspension).

---

## 3. Scalable Penalty-Safe `Programmatic SEO (pSEO)`

Database-driven page generation (`Integration A + B`, `X vs Y comparisons`, `Service in City Z`, `Templates for Role W`) succeeds only when engineered against `Thin Content / Doorway` penalties:

1. **Data Defensibility Pyramid:** power pages with proprietary benchmarks, aggregated product telemetry, or verified `UGC` rather than scraped public tables.
2. **Conditional Section Rendering Over Mad-Libs Token Swapping:** page layout blocks, insights, and metrics must dynamically adapt based on real entity attributes.
3. **Hard Quantitative Indexation Gates:**
   - automatically set `noindex` (or suppress generation) whenever an entity combination lacks sufficient inventory (e.g., `< 3–5` real listings/providers in a city or category);
   - canonicalize symmetric pairs (`/a-vs-b/` and `/b-vs-a/` must never spawn two duplicate pages!);
   - **enforce grammatical morphology (case, gender, and number agreement) in Russian and all inflected languages:** uninflected templates like *"доставка в Москва"* (*"delivery in [nominative noun]"*) trigger immediate quality demotions and destroy human trust.
4. **Pilot-Batch Rollout:** launch your **best 20–50 pages** first in a subfolder on the root domain using `Hub-and-Spoke` internal linking, verify indexation and user engagement over 3–4 weeks, and only then scale the full matrix.

---

## 4. `Schema.org JSON-LD` Structured Data: Current Types and Security

1. **Validate against the rendered DOM**, never raw `curl` alone (many frameworks inject `JSON-LD` client-side). Every marked-up value must appear visibly on the page.
2. **Distinguish Visual Rich Snippets from Semantic Entity Graphs:**
   - follow current search-engine deprecations: Google has retired visual `HowTo` snippets, sitelinks `SearchAction`, and commercial `FAQPage` dropdowns — **never promise stakeholders star ratings or FAQ accordions in SERPs from deprecated types**! Deploy `FAQPage` purely as machine-readable context for AI answer engines when genuine visible FAQs exist on the page;
   - build a connected entity graph via `@graph` and `@id`: `Organization` + `WebSite` + `BreadcrumbList` + primary entity (`Product` with `Offer`, `shippingDetails`, and `hasMerchantReturnPolicy`; `SoftwareApplication`; `Article` with verified author and `ISO 8601` timestamps; `LocalBusiness`; `Event`).
3. **Server-Side `XSS` Escaping:** whenever serializing `JSON.stringify(schema)` inside `<script type="application/ld+json">`, escape `<` as `\u003c` so user-supplied strings in titles or reviews can never prematurely close `</script>`.

---

## 5. AI Answer & Agent Optimization (`GEO / AEO / Agent Readiness`)

Generative search engines and AI assistants ground answers on live search indexes: verify site indexation across every retrieval backend feeding target AI tools (Google, Bing + `IndexNow` instant ping protocol, Brave, and regional search engines).

### Three Pillars of LLM Citation and Recommendation
1. **`Query Fan-Out` Coverage & `Claim Ledger`:** when a buyer asks a complex evaluation prompt, the AI decomposes it into sub-queries checking pricing, limits, integrations, security, and competitor trade-offs. Maintain a `Fact Family → Canonical URL` map and a single `Claim Ledger` so pricing, docs, and blog pages never state contradictory numbers.
2. **Extractable, High-Fact Structure:**
   - beneath every question-framed `H2 / H3`, place a **self-contained 40–60 word direct answer**, followed immediately by a structured comparison table or bullet list;
   - include dated statistics citing primary sources, expert quotes, and precise domain terminology (**keyword stuffing measurably lowers LLM citation rates!**);
   - upload accurate transcripts/captions for videos and speak the brand name and key takeaways aloud (AI pipelines index transcripts).
3. **The `Cited ≠ Recommended` Ladder & Third-Party Consensus:**
   - clean on-page structure earns *source citations*, but earning a spot on an AI's **shortlist of recommended products** depends on **independent third-party consensus** (review platforms, industry roundups, reputable media, practitioner forums, video reviews).
   - *Challenger Brand Trap:* publishing self-serving *"Top 10 Best Tools (Where We Are #1)"* posts on your own blog frequently backfires by feeding LLM retrievers competitor names while discounting your self-ranking. Instead, publish honest head-to-head workflow comparisons where you hold an objective edge, and systematically build third-party mentions.

### Technical `Agent Readiness`
- **Granular `robots.txt` Policy:** separate **AI search retrieval bots** (which drive live citations and referral clicks — never block these if you want AI search visibility) from **foundation-model training crawlers** (governed by your IP policy). Remember that any bot-specific `User-agent: <Bot>` block completely overrides the wildcard `*` block for that crawler!
- **Machine-Readable Discovery:** maintain a clean `/llms.txt` root index pointing to canonical docs, product overview, and live pricing in plain HTML/Markdown without aggressive CAPTCHA walls blocking public documentation.
- **Stochastic Visibility Measurement:** because LLM outputs are non-deterministic, benchmark a fixed non-branded prompt set across **3–5 clean independent runs per prompt** (tracking appearance frequency `k/n` and quarterly `Signal Score 0–100`), and include *"AI Assistant (ChatGPT, Perplexity, Claude, etc.)"* in your signup *"How did you hear about us?"* field since `>90%` of AI-influenced buyers arrive via delayed branded search or direct navigation.

---

## 6. Mobile App Store Optimization (`ASO`)

Calibrate audits to brand maturity first (a household giant with millions of ratings can use a pure brand title, whereas a challenger app needs every character of high-intent keyword space).

### Six Weighted `ASO` Levers
1. **Visual Conversion (`25%` weight):** the first 3 screenshots drive up to 90% of impression-to-install conversion (`1 frame = 1 bold readable benefit`, authentic UI, localized captions; preview videos must make sense muted).
2. **Title & Subtitle / Short Description (`20%`):** maximize character budgets placing the #1 high-intent keyword in `Title`; never waste space repeating identical words across `Title`, `Subtitle`, and the `App Store` `Keywords` field.
3. **Ratings & Review Operations (`20%`):** sustain **`>= 4.5★`** (slipping below `4.0★` crushes conversion and editorial featuring); trigger native in-app rating prompts strictly right after a completed user win; reply substantively to critical reviews without exposing customer PII.
4. **Long Description (`15%`):** unindexed for keyword search in the Apple `App Store` (optimize the first 3 lines above the fold for human persuasion), whereas **fully indexed** in `Google Play` and most regional Android stores (weave natural semantic coverage without keyword stuffing).
5. **Cross-Localization & Non-Latin UTF-8 Byte Math:** in stores capping hidden keyword fields by **bytes (`100 bytes` UTF-8)** rather than characters, Cyrillic, Arabic, and CJK characters consume **2–3 bytes each** (50 Cyrillic letters = already 100 bytes!). Leverage secondary indexed locales per storefront and major regional app stores in your target market.
6. **`Custom Product Pages (CPP) / Custom Store Listings` & `In-App Events`:** align dedicated store-listing variants with specific paid ad angles and search intents for seamless message match.

---

## 7. Target-Country Legal Verification

Across `SEO`, `GEO`, `pSEO`, and `ASO`, verify against target-country law:
- **Competitor trademarks in `Titles`, meta tags, `pSEO` comparison URLs, and app-store keyword fields:** ensure usage complies with local trademark, unfair-competition, and app-store rules.
- **Ban on incentivized reviews and fake ratings:** offering rewards for `5★` ratings violates both app-store/map policies (risking app removal) and consumer-protection statutes.
- **Mandatory age ratings, local data-residency disclosures, and statutory seller/developer details** on web footers and store listings in the target jurisdiction.
