---
name: contractor-leadgen-meta-research-notes
description: Sourced research notes on Meta (FB/IG) lead generation for US residential home-services contractors, 2025-2026
type: doc
created: 2026-12-03
status: active
---

# Meta (Facebook/Instagram) lead generation for US residential home-services contractors (2025–2026)

Research date: 2026-12-03. About 16 search/fetch calls. Source labels used below: **[Meta primary]** = Meta's own Help Center, developer docs or business news; **[benchmark]** = a published dataset with a stated sample; **[vendor claim]** = marketing from a company that sells ads, software or call handling; **[secondary]** = a blog repeating another source; **[unverified]** = could not trace to a primary source. The single most important finding for setup is in Q1/Q5: **Meta classes "housing repairs" as a Housing Special Ad Category**, which forces a 15-mile minimum radius and removes ZIP, age and gender targeting. That changes the usual "10-mile radius" advice for contractors.

## Q1. Form types: Instant Forms (More volume vs Higher intent), landing pages, Click-to-Messenger, call ads

### Takeaway
Instant Forms produce cheaper leads with less intent; "Higher intent" adds a review screen and is the standard first fix for poor quality. Landing pages give more room to qualify but there is **no rigorous, home-services-specific public comparison** of Instant Forms vs landing pages vs Messenger vs call ads. Meta's own claims favour Instant Forms; agency claims favour landing pages. Judge every option on cost per *qualified/booked* lead, not CPL.

### Cited Findings
- Meta offers three Instant Form types: More volume (default), Higher intent, and Rich creative. Higher intent "focuses on securing very intentional leads" — [Meta Business Help Center: About instant form types](https://www.facebook.com/business/help/252352181957512) [Meta primary, undated page, live 2026-12]
- Higher intent adds a review step where the person confirms their answers before submitting — [Meta developer guide, as cited by Wevion](https://wevion.ai/en/blog/meta-higher-intent-instant-forms/) [secondary]; same description in [Qwestyon](https://www.qwestyon.com/blog/why-are-my-meta-lead-form-leads-so-bad-7-fixes-that-usually-improve-quality) [vendor]
- Higher intent reportedly runs only on Facebook and Instagram mobile feeds — [AdsUploader, 2026](https://adsuploader.com/blog/facebook-instant-form) [secondary]; same claim at [Hey Sage](https://www.heysage.com.au/facebook-lead-ads-vs-landing-page) [agency]. Not confirmed on a Meta page this session.
- A Meta-published business post says "a recent study showed a 20% reduction in cost per qualified lead when using Instant Forms over traditional website forms". The post gives no sample, industry or method — [Meta for Business: Create More Valuable Leads Than Ever with Meta's Instant Forms (April 2024)](https://www.facebook.com/business/news/create-more-valuable-leads-than-ever-with-metas-instant-forms) [Meta primary, self-interested]
- One benchmark site lists Meta lead forms for Home Services at $28.40 CPL / 11.2% fill rate, and optimized landing pages at $31.40 CPL / 4.1% fill rate with a "quality 7.8/10" score. It also claims Higher intent "reduces volume by 20–30%" — [Benchmarketing.org, "2026"](https://www.benchmarketing.org/benchmarks/meta-ads/lead-gen) [**unverified**: no sample or methodology shown, and the quality score is undefined. Do not use as a benchmark.]
- A widely repeated figure: Instant Form leads convert to appointment at about 2%, against about 17% for landing-page leads from the same campaigns. This is **B2B** data from Involve Digital, relayed by [Grow With Sakib](https://growwithsakib.com/meta-lead-ads/) [secondary, agency; not home services]
- Agency consensus (opinion, not data): use Instant Forms when the sale happens on the phone and you can call back fast, and landing pages when buyers need proof or pricing first. Judge both "on cost per qualified lead, never cost per lead" — [Hey Sage](https://www.heysage.com.au/facebook-lead-ads-vs-landing-page) [agency, AU]; contractor-specific version of the same view at [ContractorClick video](https://www.facebook.com/contractorclick/videos/facebook-instant-forms-vs-landing-pages-which-gets-contractors-better-leadsif-yo/2550146485464041/) [agency]
- Prefilled instant forms let people submit "in two taps with a number they stopped using in 2019"; price-checkers type fake numbers — [Heyflow](https://heyflow.com/blog/how-to-stop-fake-leads-from-meta-lead-ads/) [vendor of landing-page funnels, so biased against Instant Forms]
- Messenger vs forms: practitioner opinion only ("Messenger feels more personal and usually filters people faster through conversation") — [Quora thread](https://www.quora.com/Which-is-the-best-method-for-Facebook-ads-lead-generation-Messenger-or-Facebook-form-1) [anecdote]
- Phone calls from paid social: Invoca reports the share of calls that are "phone leads" by channel and sub-industry. For **paid social**, HVAC is 47% and plumbing 25% (paid search: HVAC 39%, plumbing 32%) — [Invoca Home Services Lead Conversion Benchmarks Report 2026](https://www.invoca.com/reports/the-invoca-home-services-lead-conversion-benchmarks-report-2026) [vendor benchmark; the metric's definition was not visible in the excerpt]

### Inferences
- For a contractor that answers the phone within minutes, a Higher-intent Instant Form with 2–3 qualifying questions is the low-friction default. A landing page or a conditional-logic form fits high-ticket jobs (remodel, roof replacement) where people need to self-qualify.
- Meta's 20% claim and agencies' landing-page claims are both self-interested. The honest position is "test both on cost per booked appointment".

### Gaps
- No published, methodologically described comparison of Click-to-Messenger, Click-to-Call/call ads and Instant Forms **for home services** was found, so CPL and booking rate by format are unknown.
- Whether Higher intent is currently limited to mobile feeds is not confirmed on a Meta page.

## Q2. Lead-quality filters (Higher intent, qualifying questions, conditional logic, phone verification, CRM feedback)

### Takeaway
Meta natively supports every main filter: Higher intent review screen, custom qualifying questions, **conditional logic** that can route or screen out non-qualifying answers, **OTP phone verification by SMS/WhatsApp**, and **Conversion Leads optimization** that feeds CRM outcomes back to the algorithm. The size of each effect comes from Meta or vendors; no independent tests were found.

### Cited Findings
- Conditional logic in Instant Forms "changes what question or landing page a person sees next based on their answer in real time" and can "filter out leads that don't meet your criteria and direct different categories of leads to specific landing pages". Available only when creating in Ads Manager — [Meta Help: Use conditional logic in instant forms to qualify your leads](https://www.facebook.com/business/help/3373123166040766) [Meta primary]
- OTP phone verification: you can enable a one-time passcode, sent by WhatsApp or SMS, that people must enter before submitting. Meta says it "filters out fake leads such as spam bots and bad actors" and gets "the most current mobile phone number" — [Meta Help: Enable the SMS verification feature](https://www.facebook.com/business/help/898260175547909) [Meta primary]. **Contradiction:** Heyflow states "you cannot run network validation or an OTP step inside the instant form" — [Heyflow](https://heyflow.com/blog/how-to-stop-fake-leads-from-meta-lead-ads/) [vendor]. Meta's own page shows this is out of date or wrong.
- Conversion Leads (CRM/Conversions API feedback): Meta's April 2024 post reportedly says instant form campaigns optimized for conversion leads through a CRM connected by CAPI "cut cost per quality lead by 15% and increased quality lead conversions by 44% on average". Meta's stated fit criteria: ≥200 leads/month, a target stage that 1–40% of leads reach within 28 days, and daily uploads — [Wevion summarising Meta](https://wevion.ai/en/blog/meta-conversion-leads-optimization/) [secondary of a Meta claim; the 15%/44% figures were not visible in my fetch of the Meta post, so treat as **unverified**]. Meta's own page on this: [Meta: Connect your CRM to Conversions API](https://www.facebook.com/business/generate-leads/conversions-api-for-crm) [Meta primary, marketing]
- "30–50% improvement in lead quality with only a 10–20% CPL increase" from switching to Conversion Leads — [Grow With Sakib citing Wevion](https://growwithsakib.com/meta-lead-ads/) [**vendor claim**, no sample]
- Practitioner advice that repeats across sources: switch More volume → Higher intent, add one or two qualifying questions, and accept lower volume — [Reddit r/FacebookAds](https://www.reddit.com/r/FacebookAds/comments/1r85lc5/how_to_boost_lead_quality_with_facebook_instant/) [anecdote]; [Qwestyon](https://www.qwestyon.com/blog/why-are-my-meta-lead-form-leads-so-bad-7-fixes-that-usually-improve-quality) [vendor]
- Heyflow's recommended stack: phone network validation at entry, SMS OTP "where lead value justifies it", and qualifying questions "that reject rather than record". It also notes that the Instant Form **Lead event fires on submit regardless of answers**, so Meta optimizes toward disqualified submitters unless answers are filtered or fed back — [Heyflow](https://heyflow.com/blog/how-to-stop-fake-leads-from-meta-lead-ads/) [vendor; the event behaviour is plausible but not confirmed by Meta here]

### Inferences
- Recommended qualifying set for contractors: homeowner (yes/no, conditional end if "renter"), service ZIP (screens out-of-area leads, which matters more given the 15-mile Housing SAC minimum radius in Q5), project type, and timeline (emergency / this month / 1–3 months / researching). Budget questions suit remodeling but probably cut volume for repair trades. Asking homeowner status is a lead-qualification question, not ad targeting, but ask counsel before using it to *exclude* people in a Housing SAC campaign (fair-housing sensitivity, unverified).
- Conversion Leads needs about 200 leads/month, which a small single-location contractor at about $43 CPL (≈$8.6k/month) may not reach. CRM feedback is therefore more realistic for multi-location or higher-spend accounts.

### Gaps
- No independent A/B data on how much OTP or Higher intent changes booked-appointment rate for home services.
- Meta's learning-phase threshold (commonly quoted as ~50 optimization events per ad set per week) was not fetched this session, so it is **unverified** here.

## Q3. Speed-to-lead: what the evidence actually says

### Takeaway
The classic "100x" figure comes from a **2007**, six-company, InsideSales.com-sponsored analysis of B2B web leads. It measures **contact** (100x, 5 vs 30 min) and **qualification** (21x), and explicitly **not close rates**. It is not peer-reviewed. The 2011 HBR follow-up mainly documents how slowly firms respond. Neither is home-services data. Home-services-specific evidence is about **answering and booking calls** (ServiceTitan, Invoca), and it shows large losses at the answer and ask-for-the-booking steps.

### Cited Findings
- 2007 InsideSales.com/MIT Lead Response Management study (Dr. James Oldroyd): the odds of *contacting* a lead called within 5 minutes vs 30 minutes drop 100 times, and the odds of *qualifying* drop 21 times. After 20 hours, extra dials "hurt" the ability to contact. Wed/Thu were the best days; 4–6 pm was best for contact — [original study PDF](https://25649.fs1.hubspotusercontent-na2.net/hub/25649/file-13535879-pdf/docs/mit_study.pdf); [MarketingSherpa copy dated 11-1-07](https://content.marketingsherpa.com/heap/DG07SFSlides/LeadResponseManagementReport.pdf) [primary, vendor-sponsored]
- Provenance: the study used six companies' InsideSales.com call data, was presented on 16 Oct 2007 at MarketingSherpa's B2B Demand Generation Summit, and states "This study did not address close ratios". The popular "21x more likely to convert" quote is a misreading of "qualify" — [CO Consulting trace, 2026](https://christopholivierconsulting.com/speed-to-lead-statistics/) [secondary, careful]
- One home-services vendor calls these "two peer-reviewed studies" — [MadeForBuilders](https://madeforbuilders.com/en-US/blog/the-5-minute-rule-lead-response-time/) [vendor]. **This is inaccurate:** the 2007 work is a sponsored industry study and the 2011 piece is an HBR magazine article, not a peer-reviewed journal paper.
- 2011 HBR, "The Short Life of Online Sales Leads" (Oldroyd, McElheran, Elkington), audited 2,241 US companies. As reported secondarily: median response time 42 hours and only 37% responded within an hour — [HBR article](https://hbr.org/2011/03/the-short-life-of-online-sales-leads) via [MadeForBuilders](https://madeforbuilders.com/en-US/blog/the-5-minute-rule-lead-response-time/) [secondary; the HBR text was not fetched, so treat the exact figures as unverified]
- Caveat: these studies time form submission to first outbound call. That differs from inbound phone leads, where "speed" is answering the ring — [MadeForBuilders](https://madeforbuilders.com/en-US/blog/the-5-minute-rule-lead-response-time/)
- Home-services calls: **52%** of calls are answered by a person (73% for calls over 30 seconds). 38% of answered calls from digital marketing are leads, 45% of those convert to a booking on the call, and 55% of businesses never ask the caller to book — [Invoca 2026 report](https://www.invoca.com/reports/the-invoca-home-services-lead-conversion-benchmarks-report-2026) (July 2026) and [Centro summary](https://centrocdx.com/home-services-call-booking-rate/) [vendor benchmark; Invoca sells call tracking]
- Missed-call figures conflict: CallRail 2025 reports 14% of home-services calls missed, while Invoca reports 27% "based on 'thousands' of calls without a sample size, period or sampling frame" — [Claire Research, 2026](https://www.letsaskclaire.com/research/home-services-call-to-job-gap-2026) [secondary that traces sources]. Popular stats such as "85% never call back" and "62% of HVAC calls after hours" have **no locatable primary source** (same source).
- ServiceTitan call booking rates (2022 data report, 3,000+ US/Canada trade businesses): average 42%; plumbing 43%, electrical 41%, HVAC 38%; shops with fewer than 5 technicians 24% vs 59% for 25+ — [Centro](https://centrocdx.com/home-services-call-booking-rate/), [FieldCamp citing ServiceTitan](https://fieldcamp.ai/ai-receptionist/after-hours-call-statistics/) [platform data, vendor]. A newer ServiceTitan figure: top performers (90th revenue percentile) book 62% vs 39% for others, trailing year to Jan 2026 — [Claire Research](https://www.letsaskclaire.com/research/home-services-call-to-job-gap-2026)
- "41% of jobs booked online in home services come in after business hours" — attributed to CallRail March 2026 by [PipelineOn](https://pipelineon.com/blog/after-hours-lead-response-home-service/) [secondary of a vendor stat]. ServiceTitan 2025 reportedly puts 9.8–14.1% of residential HVAC calls outside Mon–Fri 8–5 — [Blue Machines](https://bluemachines.ai/industries/book/hvac) [vendor, secondary]. These two measure different things (online bookings vs calls).

### Inferences
- For OROVA's narrative, the defensible claim is: "Speed raises the odds of *reaching* a web lead (2007 study, B2B), and in home services about half of calls never reach a human and most businesses don't ask for the booking (Invoca 2026, vendor)". Do not claim speed multiplies *closes* or *bookings* by a fixed factor.
- The size gap (24% vs 59% booking) suggests small contractors lose leads mainly to handling capacity, which is the problem an AI first responder addresses. That is an inference, not a measured effect of AI.

### Gaps
- No rigorous (independent, peer-reviewed) study of response time vs booked rate for **home-services Meta form leads** was found.
- The "average home-services lead response time in 2025–26" figures on vendor blogs (e.g. "over 5 hours") had no traceable methodology and were excluded.

## Q4. Offers and angles per trade, and risky offers

### Takeaway
Credible offers are tied to real, time-bound triggers: pre-season tune-ups, replacement before peak, roof inspections after documented storms, water-heater and frozen-pipe repair in winter, and panel/EV work. **Federal tax-credit claims are now risky or false:** 25C and 25D ended for property placed in service after 2025-12-31, and the 30C EV-charger credit ended after 2026-06-30. Roofing "we cover your deductible" offers are illegal in some states and can be treated as insurance fraud. Financing offers likely trigger Meta's financial-products Special Ad Category.

### Cited Findings
- HVAC: run pre-season tune-up offers "with a real deadline" (the calendar), and "buy replacement demand while it is cheap": homeowners research replacement in shoulder months and buy under duress at peak. Maintenance plans are best sold in shoulder season. At peak, "if you cannot install for three weeks, stop buying installation clicks and buy repair" — [Plumbing & HVAC SEO (plumberseo.net)](https://www.plumberseo.net/hvac-marketing-ideas/) [agency, Google-Ads-based data]
- Plumbing: searches for "frozen pipe repair" and "water heater repair" typically peak November–January — [San Luis Obispo Tribune business story](https://www.sanluisobispo.com/news/business/article314758614.html) [news, summarizing search data]
- Roofing/storm: about 5,432 hail events in 2025, and severe hail on 20%+ of roofs in 16 states — attributed to NOAA and Verisk 2025 by [Blue Machines](https://bluemachines.ai/industries/book/hvac) [vendor, secondary; **unverified** against NOAA/Verisk]
- Electrical panel upgrades and plumbing failures are repair-driven, so less rate-sensitive than big-ticket remodels — [RenoLeadz](https://blog.renoleadz.com/seasonality-renovation-leads/) [vendor, **Canadian** market]
- Federal credits: **25C** (energy-efficient home improvement, e.g. heat pumps) is not allowed for property placed in service after 2025-12-31. **25D** (residential clean energy) is not allowed for expenditures after 2025-12-31, and installation completed after that date counts as after. **30C** (EV charger / refueling property) is not allowed for property placed in service after 2026-06-30 — [IRS OBBB FAQ](https://www.irs.gov/newsroom/faqs-for-modification-of-sections-25c-25d-25e-30c-30d-45l-45w-and-179d-under-public-law-119-21-139-stat-72-july-4-2025-commonly-known-as-the-one-big-beautiful-bill-obbb); [H.R.1 enrolled text §70505](https://www.govinfo.gov/content/pkg/BILLS-119hr1enr/xhtml/BILLS-119hr1enr.html) [primary]
- Roofing deductibles: "Absorbing, waiving or rebating a homeowner's deductible can be treated as insurance fraud, even in states without a roofing-specific law". Some state laws ban advertising that promises to "cover," "handle" or "take care of" the deductible — [MannyPay](https://www.mannypay.io/beyond-the-swipe/industries/contractors/can-roofers-waive-the-deductible-state-laws-and-penalties/) [vendor explainer]. Texas is cited as prohibiting it in a contractor group post — [N. Texas roofers group](https://www.facebook.com/groups/ntxroofers/posts/2079304118858274/) [**unverified**; statute not fetched]
- Financing ads: under a Special Ad Category, any location must include at least a 15-mile radius and location exclusions are not allowed — [Alaminko: Meta ads with financing](https://alaminko.com/meta-ads-financing-special-ad-category/) [agency; consistent with the Meta developer doc in Q5]
- "Free" offers: the FTC's Guide Concerning Use of the Word "Free" (16 CFR Part 251) governs "free" claims tied to a purchase — [eCFR 16 CFR 251](https://www.ecfr.gov/current/title-16/chapter-I/subchapter-B/part-251) [primary; **not fetched this session**. Report-writer should not quote specifics from it.]

### Inferences
- Safe-angle shortlist: HVAC = pre-season tune-up / "get on the schedule before peak" / replacement estimate in shoulder season; Roofing = inspection after a specific, verifiable local storm (no deductible promises, no "free roof"); Plumbing = water-heater replacement and winter freeze prep; Electrical = panel capacity check / EV charger install (no federal-credit claims after 2026-06-30; local utility rebates only if verified per market); Remodeling = design consultation with price-range anchoring to screen low budgets.
- Any ad or AI-drafted copy that cites "30% federal tax credit" for heat pumps, solar, or EV chargers is now inaccurate for new installs. This matters for any client copy OROVA drafts.

### Gaps
- No Meta-specific, per-trade data shows which offer type lowers cost per *booked* job.
- State/utility rebate programs (e.g. IRA-funded state HEEHRA/HOMES rebates) were not researched. Their status varies by state and should be treated as unverified per market.

## Q5. Seasonality, geo/radius targeting, starting budgets

### Takeaway
Seasonality is strong and trade-specific: HVAC peaks in summer with a second peak in October, plumbing emergencies spike in winter, roofing runs spring to summer and after storms, and interior remodels are steadier. **Radius:** Meta's Housing Special Ad Category explicitly includes "housing repairs", so contractor ads are very likely subject to it. That means a **minimum 15-mile radius** around any city/address/pin, no ZIP targeting, no location exclusions, ages fixed 18–65+, and no gender targeting. Generic "10–15 mile radius" agency advice predates or ignores this. No sourced data on starting daily budgets was found.

### Cited Findings
- Meta's Housing Special Ad Category covers ads that "promote or directly link to a housing opportunity or related service, including … homeowners insurance, mortgage insurance, mortgage loans, **housing repairs** and home equity or appraisal services" — [Meta Help: How to choose a Special Ad Category](https://www.facebook.com/business/help/298000447747885) [Meta primary]
- Under Housing/Employment/Financial SACs: "Location selection must include all areas equal or larger than 15 mile … radius for the US and Canada"; `zips` are not supported; there are no location exclusions or detailed-targeting exclusions; ages are fixed 18–65+; gender cannot be chosen; lookalikes must pass an `is_eligible_for_sac_campaigns` check — [Meta for Developers: Special Ad Categories](https://developers.facebook.com/documentation/ads-commerce/marketing-api/audiences/special-ad-category) [Meta primary]. The Help Center adds that a city target expands to a 15-mile radius around its center — [Meta Help: About audiences for housing, employment and financial ads](https://www.facebook.com/business/help/2220749868045706) [Meta primary]
- A contractor compliance guide reaches the same reading: "Meta's definition of housing ads includes housing repairs; Special ad categories remove age, gender and ZIP targeting and require a 15-mile minimum radius" — [Elev8 Operations](https://www.elev8operations.com/guides/meta-ads-compliance-contractors) [agency]
- Agency radius norm, which **conflicts** with the SAC minimum: "A 10 to 15 mile radius around the service area usually balances reach and relevance for most trades. Dense urban markets can often narrow" — [WeakSpot](https://weakspot.io/post/facebook-ads-for-home-service-businesses-full-guide) [agency]
- HVAC seasonality (Google Ads, 83 managed accounts, CPL by month): Nov 2025 $63.71 (cheapest), Mar 2026 $66.12, May 2026 $67.89, Jul 2026 $84.03, Sep 2025 $97.72. July indexes 1.20 vs the annual average, Mar–Apr 0.89, and October 1.15 ("second peak"). Leads cost about 30% more in peak summer than late fall — [plumberseo.net](https://www.plumberseo.net/hvac-marketing-ideas/) [agency; **Google Ads, not Meta**]
- Renovation seasonality (Canada): Roofing strongest Mar–Jul; bathroom remodels Jan–Apr and Sep–Dec; basements Jan–Apr and Sep–Mar; Mar–Apr is a "quote flood" with mixed quality (more shopping) — [RenoLeadz 2026](https://blog.renoleadz.com/seasonality-renovation-leads/) [vendor; **Canadian**, directional only for the northern US]
- ServiceTitan HVAC heat-wave effect: calls +20%, jobs +25%, revenue +55% on heat-wave days (~800 HVAC shops) — via [Blue Machines](https://bluemachines.ai/industries/book/hvac) [vendor, secondary]

### Inferences
- Treat SAC Housing as the **default assumption** for contractor lead ads, especially repair or remodel ads. Use in-form ZIP qualification to reject out-of-area leads, since the targeting can't be narrower than 15 miles. Whether a pure "AC tune-up" ad must be categorized is an interpretation question, and Meta's review can enforce it either way.
- Budget arithmetic only (not a benchmark): at the WordStream 2026 Home & Home Improvement average of $42.95 CPL, $30/day ≈ 0.7 leads/day ≈ 21 leads/month. Meta's Conversion Leads guidance (≥200 leads/month, Q2) implies about $8.6k/month at that CPL.

### Gaps
- **No sourced, methodology-backed data on typical starting daily budgets** for contractor Meta campaigns. Agency pages that quote "$20–$50/day" were not found with data behind them, so none are reported.
- No Meta-specific monthly CPL seasonality for any trade. The only month-by-month data is Google Ads (agency).

## Q6. Benchmark CPL and lead-to-appointment/close rates per trade

### Takeaway
The only large, Meta-specific public benchmark (WordStream/LocaliQ) reports a **single "Home & Home Improvement" category, not per trade**: $42.95 CPL, 5.32% click-to-lead CVR, $2.18 CPC for 2026, vs $41.26 CPL in 2025. Per-trade CPLs (roofing $228, HVAC ~$128, plumbing $129, GC $166, electrical $94) are **Google Search**, not Meta. Per-trade lead-to-booking rates come from ServiceTitan *phone* data (38–43%), not Meta form leads. No credible public per-trade Meta CPL or Meta-lead close rate was found.

### Cited Findings
**Meta-specific (WordStream/LocaliQ)**
- 2026 edition (published Sept 2026): Home & Home Improvement lead campaigns averaged CTR 2.14%, CPC $2.18, conversion rate 5.32% (among the lowest of the industries) and **CPL $42.95** (third-highest, up 4.10% YoY). All-industry figures: CTR 2.70%, CPC $1.80, CVR 8.54%, CPL $27.39. Traffic campaigns for Home & Home Improvement: CTR 1.76%, CPC $0.63 — [WordStream Facebook Ads Benchmarks 2026](https://www.wordstream.com/blog/facebook-ads-benchmarks-2026) [benchmark; vendor-owned]
- Sample/method: 1,892 US campaigns, 1 Apr 2025–30 Jun 2026. The all-industry figure is described as a **median**; the advertisers are LocaliQ clients, "which skews towards local services with simple offers" — [Octo Agency](https://www.octoagency.io/blog/facebook-ads-cost-per-lead/) [secondary]. Elev8 flags that the industry rows are "averages" while the all-industry figure is a median, so comparisons are directional — [Elev8 Operations](https://www.elev8operations.com/guides/facebook-ads-statistics-for-contractors-2026) [secondary]. WordStream's own page labels the figures "average".
- Conflict: one agency reports the Home & Home Improvement CVR as 5.22%, "fell 36% YoY" — [Webtonic](https://www.webtonic.io/blog/general-contracting-remodeling-meta-ads-statistics) [agency]. The primary WordStream page says **5.32%**; use the primary.
- 2025 edition: Home & Home Improvement lead campaigns CPC $2.23, **CPL $41.26**; all-industry lead CTR 2.59%, CPC $1.92, CVR 7.72%, CPL $27.66, from "over 1,000" campaigns — [WordStream Facebook Ads Benchmarks 2025](https://www.wordstream.com/blog/facebook-ads-benchmarks-2025) [benchmark]
- Other sources disagree widely on all-industry Facebook CPL. For one industry, WordStream reports $13.74 and Focus Digital $51.90 — [Octo Agency](https://www.octoagency.io/blog/facebook-ads-cost-per-lead/) [secondary]

**Google Search per-trade (for comparison only, NOT Meta)**
- LocaliQ 2025 search benchmarks: 3,211 US Google/Microsoft campaigns, Apr 2024–Mar 2025, median CPC $7.85, CVR 7.33%, CPL $90.92 — [PipelineOn](https://pipelineon.com/blog/home-service-marketing-benchmarks/) [secondary of LocaliQ]. Per-trade CPL: AC install/repair $127.74; Heating & furnaces $129.02; Plumbing $129.02; Electricians $93.69; Roofing & gutters $228.15; Construction & contractors (general) $165.67; Handyman $54.05. CPL rose for 69% of home-services businesses (avg +10.51% YoY) — [LocaliQ 2025 Home Services Search Benchmarks](https://localiq.com/blog/home-services-search-advertising-benchmarks/) [benchmark]
- WordStream Google Ads 2026 (13,474 US campaigns, Apr 2025–Mar 2026): Home & Home Improvement search CPL $90.92, which is about 2.1x the Meta figure — [Elev8 Operations](https://www.elev8operations.com/guides/facebook-ads-statistics-for-contractors-2026) [secondary]
- HVAC Google Ads CPL from 83 managed accounts: top quartile $65.44, median $95.90, bottom quartile $144.90 ("a lead means a tracked call or form, not a booked job") — [plumberseo.net](https://www.plumberseo.net/hvac-marketing-ideas/) [single agency; not a benchmark]

**Lead → appointment / close**
- Phone booking rate (ServiceTitan 2022, 3,000+ businesses): all trades 42%; plumbing 43%; electrical 41%; HVAC 38%; garage door 31% — [Centro](https://centrocdx.com/home-services-call-booking-rate/) [platform data]. Newer: 62% for top performers vs 39% for others (trailing year to Jan 2026) — [Claire Research](https://www.letsaskclaire.com/research/home-services-call-to-job-gap-2026)
- Invoca 2026: 45% of qualified phone leads convert to a booking on the call — [Invoca](https://www.invoca.com/reports/the-invoca-home-services-lead-conversion-benchmarks-report-2026) [vendor]
- One worked example (PipelineOn): "Twelve of those inquiries become first-time paying customers, a 24% rate" — [PipelineOn](https://pipelineon.com/blog/home-service-marketing-benchmarks/) [illustrative example, **not a benchmark**]
- An unnamed dataset in a vendor blog: "Average CPL $53, average book rate 43.9%, closed ROAS 7.84x" — [PipelineOn](https://pipelineon.com/blog/after-hours-lead-response-home-service/) [**unverified**; source and channel unclear]

### Inferences
- A defensible planning range for a single-trade Meta lead campaign is "around $40–45 CPL as the published category average, wide variance by trade and market". Roofing and remodeling will likely run above it and repair trades below, by analogy to the Google per-trade spread. That spread pattern is an **inference**, not Meta data.
- Meta form leads are colder than inbound calls, so expect their lead-to-appointment rate to sit below ServiceTitan's 38–43% *phone* booking rates. No public figure quantifies the gap for home services. The B2B 2% vs 17% figure (Q1) shows how wide the gap can be in other verticals.

### Gaps
- **No published per-trade Meta CPL** (HVAC vs roofing vs plumbing vs electrical vs remodeling) with a stated sample.
- **No published Meta-form-lead → appointment or → close rate** for home services with a methodology.
- Trade publications (ACHR News, Contracting Business, Remodeling, Roofing Contractor) were not reached within the tool budget. No trade-press data was found or reported.
