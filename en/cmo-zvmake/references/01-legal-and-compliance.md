# 01. Global Marketing Legal and Regulatory Compliance

## Contents
1. [Mandatory Pre-Action Jurisdiction Check Protocol](#1-mandatory-pre-action-jurisdiction-check-protocol)
2. [Axis 1: Ad Disclosure, Transparency, and Advertising Levies](#2-axis-1-ad-disclosure-transparency-and-advertising-levies)
3. [Axis 2: Personal Data, Cookies, Pixels, and Database Localization](#3-axis-2-personal-data-cookies-pixels-and-database-localization)
4. [Axis 3: Direct Communications (Email, SMS, Messengers, Calls)](#4-axis-3-direct-communications-email-sms-messengers-calls)
5. [Axis 4: Pricing, Tax Display, Discounts, Subscriptions, and Dark-Pattern-Free Cancellation](#5-axis-4-pricing-tax-display-discounts-subscriptions-and-dark-pattern-free-cancellation)
6. [Axis 5: Official Language, Signage, and Terms Localization](#6-axis-5-official-language-signage-and-terms-localization)
7. [Axis 6: Claim Substantiation, Comparisons, Superlatives, and Reviews](#7-axis-6-claim-substantiation-comparisons-superlatives-and-reviews)
8. [Axis 7: Generative AI, Intellectual Property, and Likeness Rights](#8-axis-7-generative-ai-intellectual-property-and-likeness-rights)
9. [Axis 8: Regulated Verticals, Age Ratings, and Promotional Contests](#9-axis-8-regulated-verticals-age-ratings-and-promotional-contests)
10. [Pre-Launch Legal Safety Checklist (for All Roles)](#10-pre-launch-legal-safety-checklist-for-all-roles)

---

## 1. Mandatory Pre-Action Jurisdiction Check Protocol

Marketing, advertising, consumer protection, and data privacy laws across virtually every country operate on the **extraterritorial targeting principle**: if an ad, website, app, broadcast, or checkout targets consumers in Country $X$, the laws of Country $X$ apply — even if the company is incorporated in Country $Y$.

### Legal Verification Algorithm Before Issuing Any Marketing Decision or Deliverable
1. **Lock the jurisdiction perimeter:**
   - Country of incorporation of the advertiser / data controller;
   - All target countries (and for federal states such as the US or Canada, the relevant states/provinces) whose residents are targeted by ads, websites, or sales;
   - Buyer type: individual consumer (`B2C`, maximum statutory protection) vs business entity (`B2B`).
   - *If the country is unknown from context:* never guess it from the chat language! Ask the user directly or wrap sensitive elements in an explicit `[LEGAL CHECK REQUIRED FOR TARGET JURISDICTION]` blocker.
2. **Identify the affected legal axes (from the 8 axes below)** for the specific task (for example: an influencer sponsorship touches Axes 1, 5, 6, and 8; a lead-magnet quiz with retargeting touches Axes 2, 3, and 8; a pricing page with a discount and free trial touches Axes 4 and 5).
3. **Perform an up-to-date verification of the target country's rules:**
   - Advertising, privacy, and AI regulations change every year. Whenever web search is available in the environment, **always verify the current statutory text and official regulator guidance for the target country as of today's date** using official legal databases and regulator portals (never relying solely on model memory).
   - If the environment is strictly offline or a national rule is ambiguous, apply the **`Strictest-Denominator Default`** and list the exact items requiring final sign-off by qualified local counsel.
4. **For multi-country launches:** either geo-split landing pages, consent forms, discount mechanics, and ad creatives by jurisdiction, or engineer a unified flow governed by the strictest standard among all countries in scope.

---

## 2. Axis 1: Ad Disclosure, Transparency, and Advertising Levies

Undisclosed native advertising (paid placements disguised as editorial content or personal reviews, hidden affiliate links) is unlawful across virtually all major jurisdictions.

### What Must Be Checked in the Target Country
1. **Mandatory pre-publication ad registration and tracking tokens:** must each creative, contract, and intermediary chain be registered in a state or authorized ad registry prior to publication, followed by monthly impression and invoice allocation reporting?
2. **Exact statutory label and placement:** what exact disclosure word is mandated by statute (are abbreviations or foreign-language equivalents prohibited?), where must it appear (above the "Read more" fold, overlaid on video/images, inside the click URL), and what advertiser details must be shown (legal name, tax ID/registration number, address/website)?
3. **Permitted platforms and creator/influencer licensing:**
   - Is advertising legally prohibited on platforms that are blocked, designated undesirable, or restricted in the target jurisdiction?
   - Must the creator/influencer be registered in a national registry of high-reach channels or hold a specific government media/advertising license?
4. **Special online advertising levies and taxes:** does the country impose a mandatory levy/contribution on online ad distribution or a `Digital Services Tax`, who in the chain is liable to remit it (advertiser, agency, publisher), and how must it be factored into the budget model (`k_levies`)?

### Illustrative Country Differences (Initial Navigation Benchmarks — Always Verify Current Law)
- **Russia:** mandatory registration of online ads via an Advertising Data Operator (ORD) into the Unified Register of Internet Advertising (ERIR) **prior to publication** with issuance of an `erid` token; disclosure strictly using the exact Russian word `"Реклама"` ("Advertising" — never substituting `Adv`, `Promo`, or `"Партнёрский материал"`) plus advertiser details (legal name + INN/OGRN or a website containing them); monthly reporting of acts and impression statistics; mandatory quarterly statutory levies on online ad distribution; strict ban on placing ads on blocked/undesirable platforms or with large channels exceeding the statutory audience threshold that are not listed in the regulator's official registry.
- **European Union and United Kingdom:** ad transparency under `Digital Services Act (DSA Art. 26)` (who paid, on whose behalf, and key targeting parameters; complete ban on behavioral ad targeting based on special-category sensitive data or directed at minors); prominent upfront creator disclosure (`Anzeige` / `Werbung` in Germany under `UWG`, `Ad` in the UK under the `CAP/ASA` Code — never buried inside a hashtag cloud).
- **United States and Canada:** `FTC Endorsement Guides (16 CFR Part 255)` and `Competition Bureau Ad Standards` — clear and conspicuous disclosure of any material connection (payment, barter, gifted product, affiliate commission, equity stake) in the visible portion of the post/video (`#ad`, `Paid partnership`, both spoken and visual disclosure in video).
- **Middle East (e.g., UAE / Saudi Arabia):** mandatory active media-regulator license/permit for any influencer accepting commercial sponsorships or barter, plus strict adherence to public decency standards in creatives.
- **China:** PRC Advertising Law — strict labeling with `广告` (advertising) and heightened joint liability of platforms and brand ambassadors for product truthfulness.

---

## 3. Axis 2: Personal Data, Cookies, Pixels, and Database Localization

Every marketing stack (analytics tags, ad pixels, lead forms, quizzes, CDPs/CRMs, contact enrichment, customer-list retargeting) processes personal data (PII), including `IP address`, `cookie ID`, `device ID`, and hashed `email/phone` (`SHA-256` is pseudonymization, **not** anonymization — it remains personal data!).

### What Must Be Checked in the Target Country
1. **Database localization and cross-border data transfers:**
   - Does local law require initial recording, storage, and processing of citizens' personal data exclusively on servers physically located inside the country?
   - Is it lawful to load foreign cloud tag managers, analytics trackers, external CDN fonts, chat/CAPTCHA widgets, or foreign CRMs on the website without prior regulator notification/approval and statutory cross-border transfer mechanisms?
2. **Cookie and tracker consent regime (`Opt-In` vs `Opt-Out`):**
   - **Strict `Opt-In` (EU/EEA `GDPR + ePrivacy`, UK `UK GDPR + PECR`, Brazil `LGPD`, Russia `152-FZ`, Canada/Quebec `Law 25`, etc.):** firing ad pixels or non-essential analytics trackers prior to explicit user consent in a Consent Management Platform (`CMP`) is **prohibited**; "Accept" and "Reject" buttons must have equal visual prominence without manipulative design; consent signals (e.g., `Consent Mode v2` with all 4 signals `ad_storage`, `analytics_storage`, `ad_user_data`, `ad_personalization`, or a local CMP) must default to `denied`.
   - **`Opt-Out` and universal opt-out signals (United States — `CCPA/CPRA` and state privacy laws):** mandatory `"Do Not Sell or Share My Personal Information"` link (where sending identifiers to ad networks for cross-context behavioral retargeting constitutes `sharing/sale`) plus automatic honoring of the browser **Global Privacy Control (`GPC`)** signal.
3. **Granular, freely given form consents:**
   - All consent checkboxes must default to unchecked (`checked = false`).
   - Consent to process personal data to fulfill the user's request/contract must be separated from consent to receive marketing communications and consent to share data (including hashed emails) with ad partners (`Custom Audiences`). Never block a purchase or core service if the user declines a marketing checkbox.
4. **Ban on covert form scraping and unlawful deanonymization:**
   - **Strictly prohibited:** capturing unsubmitted `email`/phone/quiz inputs via `beforeunload` or `input` listeners and transmitting them to a server before the user explicitly clicks submit with consent.
   - **Strictly prohibited:** using person-level IP deanonymization tools to identify individual website visitors without prior consent in `Opt-In` jurisdictions (EU, UK, Canada, Russia, etc.; only company-level corporate subnet matching may be evaluated where permitted by local law).
5. **Special-category / sensitive data (health, biometrics, finances, minors):**
   - Quiz or survey answers concerning symptoms, sleep, weight, pregnancy, diagnoses, religion, or intimate life constitute **sensitive personal data subject to heightened protection**. Passing them in URLs, `dataLayer`, ad pixels, or third-party ad platforms is **strictly prohibited**!

---

## 4. Axis 3: Direct Communications (Email, SMS, Messengers, Calls)

| Jurisdictional Regime | Country Examples | Rule for Commercial Broadcasts and Calls |
|---|---|---|
| **Strict Prior `Opt-In`** (including B2B or with narrow statutory carve-outs) | Russia (`Art. 18 Federal Law 38-FZ`), EU (`ePrivacy + GDPR`), Germany/Austria/Switzerland (`Double Opt-In` evidentiary standard), Canada (`CASL`), Australia (`Spam Act`), India (`DPDP`) | Any promotional email, SMS, messenger message, or automated/telemarketing call is lawful **only with prior, specific, and provable recipient consent** (retaining an audit log: `timestamp`, `IP`, exact consent wording, source). Support tickets, a past purchase without marketing consent (in jurisdictions like Russia), or a publicly listed email **do not** grant permission to send ads. |
| **`Opt-Out` for Commercial Email + Strict `Opt-In` for SMS/Calls** | United States (`CAN-SPAM` for email + `TCPA` and `DNC` registries for calls and SMS) | Cold B2B commercial email is permissible with non-deceptive subject lines, a valid physical postal address, and a working free opt-out; however, autodialed calls, prerecorded voice drops, and marketing SMS without prior express written consent under `TCPA` carry statutory per-message penalties. |

- **Ban on "Refer-a-Friend" server-sent spam:** in referral programs, the platform must never autonomously send promotional emails/SMS to a friend's contact entered by a user without the recipient's consent; the safe pattern is generating a personal share link/code for the user to send directly.
- **Global mailbox-provider technical compliance:** properly aligned `SPF`, `DKIM`, and `DMARC`, one-click unsubscribe headers per `RFC 8058` (`List-Unsubscribe` + `List-Unsubscribe-Post`), and keeping spam complaints `< 0.1%` (hard enforcement ceiling: `0.3%`).

---

## 5. Axis 4: Pricing, Tax Display, Discounts, Subscriptions, and Dark-Pattern-Free Cancellation

### 5.1. Tax Display and All-In Pricing (`Drip Pricing Ban`)
- **B2C in VAT/GST jurisdictions (EU, UK, Russia, CIS, Australia, Latin America, etc.):** prices displayed on product cards, landing pages, and B2C ads must by law be the **final tax-inclusive price incorporating all mandatory fees**. Adding VAT or mandatory service fees only at the final checkout step is unlawful.
- **United States and Canada (Sales Tax / GST+PST):** state/local sales tax depends on the buyer's exact address and is calculated at checkout, but all mandatory seller-imposed fees must be included in the upfront advertised price (`FTC Rule on Unfair or Deceptive Fees`).
- **Unit/periodic price framing ("just X per day" on annual billing):** the full upfront charge amount and billing cadence must appear immediately adjacent in **an equally prominent and high-contrast font** as the daily/monthly breakdown (required by consumer protection statutes and Apple App Store / Google Play policies).

### 5.2. Lawful Discounts and Strikethrough Reference Prices
- **Ban on fictitious strikethrough prices:** inflating a price right before a sale or inventing a fake "was" price for a new product with no bona fide sales history at that price is illegal across all major jurisdictions.
- **30-day lowest prior price rule (EU `Omnibus Directive Art. 6a` and analogous national laws):** whenever a price reduction on goods is announced, the seller must display the lowest actual price charged during the **30 days** preceding the promotion.
- **Promotion dates and terms:** any discount ad must state the validity period, eligibility conditions, and where to read the full terms.

### 5.3. Subscriptions, Paid-Conversion Free Trials, and Frictionless Cancellation
The following `Dark Patterns` are strictly prohibited:
1. **Hidden auto-renewal and `Opt-Out` add-ons:** enrolling users into a recurring subscription or paid insurance/add-on via a pre-checked box or tiny low-contrast print beneath a "Start Free Trial" button. Before card capture, display prominently: `0 [CURRENCY]` due today, trial duration, **exact date and full amount of the first recurring charge**, billing frequency, and how to cancel, plus a separate unchecked consent box for recurring billing where required.
2. **Obstructed online cancellation (`Roach Motel` / `Click-to-Cancel`):** if a subscription is purchased online, the user must be able to cancel it **online without calling an agent, chatting with support, or navigating multi-step mazes** (e.g., Germany mandates a direct `Kündigungsbutton`; the US, EU, and Russia enforce straightforward electronic cancellation rules). An ethical `Cancel Flow` is **at most 2 screens** (1 exit-reason question + 1 tailored save offer alongside an equally prominent "Cancel Subscription" button).
3. **Charging deleted or revoked payment methods:** once a consumer deletes a saved card or revokes recurring-billing consent, the billing token must be deactivated immediately (for instance, Russian consumer law explicitly prohibits charging previously deleted payment credentials for recurring subscriptions).
4. **Statutory withdrawal and refund rights (`Cooling-off` / unilateral termination):** honor mandatory local refund statutes (e.g., the 14-day statutory right of withdrawal in the EU; the consumer's right under Art. 32 of the Russian Consumer Protection Law to terminate a service contract at any time subject only to documented actual expenses incurred, unless another lawful statutory contract model applies).

---

## 6. Axis 5: Official Language, Signage, and Terms Localization

In many jurisdictions, using a foreign language without an equally prominent translation into the official state language in ads, storefront signage, UI buttons, and consumer disclosures is **expressly prohibited by statute**:
- **Russia:** mandatory use of the state (Russian) language in advertising and public consumer information (signage, wayfinding, labels, consumer-facing website disclosures — foreign words like `Sale`, `Open`, `Shop`, `VIP` without Russian text of equal visual prominence and placement are permitted only for officially registered trademarks).
- **France (`Loi Toubon`), Canada / Quebec (`Bill 96 / Charter of the French Language`), Poland, Kazakhstan (mandatory bilingual rules under the Languages and Advertising Laws), MENA countries (Arabic), etc.:** mandatory translation/localization of English ad slogans, interfaces, and consumer terms into the legally mandated language(s).

---

## 7. Axis 6: Claim Substantiation, Comparisons, Superlatives, and Reviews

1. **Superlatives ("Best", "#1", "Fastest", "Only"):**
   - In **China**, absolute superlatives in advertising are banned outright (`Advertising Law Art. 9`).
   - In **the EU, US, UK, Russia, and most jurisdictions**, words like "best / first / #1 / fastest" are unlawful without an explicit disclosure in the same layout citing **the exact comparison criterion and an independent, verifiable study/ranking naming the research body and date**. Without such proof, replace superlatives with specific, verifiable product facts.
2. **Comparative advertising and `Battlecards`:**
   - Public comparisons against a named competitor must compare objective, material, and verifiable attributes without distorting facts, disparaging/denigrating the competitor's reputation, or unlawfully bidding on/displaying competitor trademarks where prohibited as unfair competition.
3. **Reviews, ratings, and case studies (`Fake Reviews & Typicality`):**
   - AI-generated/fabricated reviews, paid positive ratings, and selective review gating (publishing only 5★ while suppressing genuine 1–3★ reviews) are strictly illegal.
   - When an ad or case study highlights an exceptional financial or health/physical outcome, jurisdictions such as the US (`FTC Endorsement Guides`) require clearly disclosing whether the result is typical or stating the generally expected outcome.
4. **Environmental claims (`Anti-Greenwashing`):** vague claims such as "eco-friendly", "green", or "carbon neutral" without certified lifecycle substantiation (especially under the EU `Empowering Consumers for the Green Transition Directive` and UK `Green Claims Code`) are prohibited.

---

## 8. Axis 7: Generative AI, Intellectual Property, and Likeness Rights

1. **AI content and deepfake disclosure:** verify mandatory synthetic-media labeling rules (e.g., `EU AI Act Art. 50` and major ad/video platform policies require labeling realistic AI-generated images/video/voices of people or events and informing users when they are interacting with an AI chatbot).
2. **Right of publicity, image, and voice protection (`Right of Publicity` / Civil Code likeness rights):** never use the photo, video, cloned voice, or name of a real person (customer, employee, public figure) in advertising without written release/consent.
3. **Commercial asset licensing:** commercial ads require commercial licenses for fonts, music (social-platform audio libraries cleared for personal Reels/TikToks frequently **lack commercial synchronization licenses** for brand accounts and paid ads!), stock media, and third-party trademarks/interfaces (`trade dress`).

---

## 9. Axis 8: Regulated Verticals, Age Ratings, and Promotional Contests

Heightened statutory regimes (ranging from outright channel bans and mandatory licensing to fixed-percentage warning disclaimers and age ratings `0+ / 6+ / 12+ / 16+ / 18+`) govern:
- **Healthcare, pharmaceuticals, dietary supplements, aesthetics, fitness/nutrition/sleep:** strict bans on guaranteeing cures, diagnosing conditions in ads, or presenting supplements/courses as medical treatments; mandatory contraindication warnings.
- **Finance, banking, lending, investments, insurance, crypto-assets:** mandatory disclosure of APR/total cost of credit and material terms, ban on promising guaranteed investment returns, and strict restrictions or bans on crypto promotions across multiple jurisdictions (UK `FCA`, EU `MiCA`, Russia, China, etc.).
- **Alcohol, tobacco/vapes, non-alcoholic lookalikes, gambling/betting, lotteries, weapons.**
- **Children's products and education:** ban on direct exhortations telling children to "ask your parents to buy", ban on behavioral ad targeting of minors, and verification of educational licensing requirements before promising diplomas or accredited qualifications.
- **Contests, sweepstakes, and giveaways (`Sweepstakes vs Lottery`):** a random prize draw conditioned on a purchase constitutes an illegal unlicensed lottery in many countries — always verify local promotional contest laws ("no purchase necessary" alternate method of entry where required), prize tax withholding, and official rules publication.

---

## 10. Pre-Launch Legal Safety Checklist (for All Roles)

Verify all 10 items before delivering final output:
- [ ] Target countries and audience status (`B2C / B2B`) were explicitly confirmed by the user rather than guessed from chat language.
- [ ] The ad/distribution platform is lawful in the target country, and creator registration/licensing rules have been verified.
- [ ] Mandatory ad disclosures (registration token/label/advertiser ID) and online advertising levies/taxes are accounted for.
- [ ] Copy, signage, and UI buttons comply with official-language laws; no unsubstantiated "best/#1" claims or unlawful comparisons remain.
- [ ] Pricing includes mandatory `B2C` taxes, strikethrough prices reflect genuine prior sales history (including the 30-day rule where applicable), and no fake timers are used.
- [ ] For subscriptions and trials, full recurring charges and dates are stated prominently upfront, checkboxes default to empty, and online cancellation takes `<= 2 screens`.
- [ ] Analytics, pixels, and databases comply with data-localization rules and `CMP` consent gates; zero sensitive data leaks to ad networks.
- [ ] All email/SMS/call flows have verified statutory consent (`Opt-In / Double Opt-In`), sender details, and 1-click unsubscribe.
- [ ] Commercial rights for music, fonts, and visuals — plus generative AI disclosures — are cleared.
- [ ] Industry-specific disclaimers and restrictions for regulated verticals are satisfied.
