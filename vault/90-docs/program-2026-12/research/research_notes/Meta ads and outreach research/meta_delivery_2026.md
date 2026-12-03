---
name: meta-delivery-2026
description: Research notes on Meta's ad delivery stack (Andromeda, GEM, Lattice) and what it means for small-business lead-gen ads, as of Dec 2026
type: doc
created: 2026-12-03
status: active
---

# Meta ad delivery and ranking for lead-gen campaigns (as of December 2026)

Research run 2026-12-03. Every claim carries its source and publication date. "Vendor" means the
publisher sells a Meta-ads product or agency service (their incentive is noted). Meta's own
performance numbers come without baselines or methods. They show direction, not what a given
account will see.

## 1. What Andromeda is, when it rolled out, and what changed since (esp. mid-2026 to Dec 2026)

### Takeaway
Meta's delivery runs in three stages. Andromeda handles retrieval: it builds a shortlist from every
eligible ad. GEM and Lattice handle ranking: they predict clicks, conversions and value. The auction
then picks the winner. Andromeda was announced in December 2024 and practitioners say the rollout
finished around October 2025. In October 2026 Meta rebuilt both ends of the pipeline. The 13 Oct
GEM update made one central model that teaches the smaller ranking models. The 28 Oct
next-generation Andromeda scores every eligible ad for each person, uses mixture-of-experts user
models and reads the order of each person's ad engagement. There is no new setting to turn on. The
change is in what the creative has to do.

### Cited Findings
**Original Andromeda (Dec 2024)**
- Meta describes Andromeda as its "personalized ads retrieval engine" built to support Advantage+ automation. It runs on NVIDIA Grace Hopper plus Meta's MTIA chips. Before it, retrieval used "limited personalization" and "numerous rule-based heuristics". — [Engineering at Meta, 2 Dec 2024](https://engineering.fb.com/2024/12/02/production-engineering/meta-andromeda-advantage-automation-next-gen-personalized-ads-retrieval-engine/) *(older than 2025, primary source, cited only for the baseline)*
- Retrieval narrows "tens of millions" of eligible ads to "a few thousand" candidates before ranking. The 2024 version raised model capacity 10,000x and improved recall by 6%. — summarised by [LocalAds, 5 Nov 2026](https://makelocalads.com/blog/meta-andromeda-2-0) *(vendor: AI ad-creative tool)*, citing Meta's 2024 post
- Rollout timing: agencies say it was "fully rolled out by October 2025", having started mid-2025. — [Jetfuel Agency, 3 Jul 2026](https://jetfuel.agency/metas-2026-algorithm-update-what-andromeda-changed-and-how-to-adapt-your-ads/) *(vendor: agency)*. Meta has published no official rollout-completion date that I could find, so the **completion date is unverified**.

**Next-generation Andromeda (28 Oct 2026; the industry calls it "Andromeda 2.0")**
- In production it "scores every eligible ad with near ranking-level model performance at retrieval scale" and surfaces the top candidates "at over one billion ads per second", 100x the 2024 system. — [Engineering at Meta, 28 Oct 2026](https://engineering.fb.com/2026/10/28/ml-applications/meta-andromeda-next-gen-ads-retrieval-gpu-co-design/)
- "Since 2025, Meta Andromeda has delivered a 2.4% increase in conversions on Facebook." — [Engineering at Meta, 28 Oct 2026](https://engineering.fb.com/2026/10/28/ml-applications/meta-andromeda-next-gen-ads-retrieval-gpu-co-design/). Another figure circulates: on the Q3 2026 earnings call (21 Oct 2026), Andromeda improvements reportedly "increased conversions by 1.4% on Facebook". — [Static Ad Templates timeline, ~Nov 2026](https://staticadtemplates.com/blog/meta-andromeda) *(vendor)*. The two figures likely cover different windows. I did not verify the 1.4% against a transcript.
- Architecture changes: an "ensemble of specialized user towers as experts" replaces the single user tower. Inputs are "sequential ad engagement events, user-cohort representations, LLM-derived semantic features, and cross-surface co-engagement signals". The ad tower encodes "real-time serving context". An MoE router activates only the most relevant experts per ad. It uses about 300x fewer inference FLOPs than the 2024 model. — [Engineering at Meta, 28 Oct 2026](https://engineering.fb.com/2026/10/28/ml-applications/meta-andromeda-next-gen-ads-retrieval-gpu-co-design/)
- Why Meta rebuilt it: "generative AI creative tools have helped advertisers rapidly create hundreds of millions of new ads, growing Meta's ads candidate pool to an unprecedented scale." — [Engineering at Meta, 28 Oct 2026](https://engineering.fb.com/2026/10/28/ml-applications/meta-andromeda-next-gen-ads-retrieval-gpu-co-design/)
- The 2024 system walked a hierarchical index and skipped whole branches. The 2026 system scores every eligible ad, so "a weak ad cannot hide behind a lucky grouping". Targeting still decides eligibility: Meta says the index keeps "the full fidelity of production targeting semantics". Neither engineering post mentions "Entity IDs", which is an agency term. Meta gave no go-live date. — [LocalAds, 5 Nov 2026](https://makelocalads.com/blog/meta-andromeda-2-0) *(vendor; quotes checked against the Meta post where possible)*

**GEM and Lattice (ranking side)**
- GEM (Generative Ads Recommendation Model) is the central foundation model on the ranking side. The 13 Oct 2026 update describes one central model learning across Facebook, Instagram and other surfaces, which passes what it learns down to the hundreds of smaller ranking models that serve ads. Meta claims +18.9% conversions and +12% CTR across surfaces and objectives, with no baseline or method given. — [LocalAds, 5 Nov 2026](https://makelocalads.com/blog/meta-andromeda-2-0), citing [Engineering at Meta, 13 Oct 2026](https://engineering.fb.com/2026/10/13/ml-applications/generative-ads-model-gem-scaling-frontier-ads-ai/) *(I did not fetch the GEM post directly)*; a [critique of the 18.9% claim](https://mintec.co/blog/meta-gem-ads-model/) notes it "has no baseline" *(vendor)*
- "Meta says campaigns with few conversions benefit most from what GEM learns." — [The Keyword, 1 Dec 2026](https://www.thekeyword.co/news/meta-gem-central-ads-model) *(search excerpt only; I did not find Meta's exact wording)*. This matters for low-volume local advertisers, but **the original Meta wording is unverified**.
- Q2 2026 earnings (July 2026): CFO Susan Li said changes to the user-behaviour models, combined with GEM, "increased ad clicks by 8.3%". — [Marketing Brew, 28 Sep 2026](https://www.marketingbrew.com/stories/meta-ad-creative-diversification-best-practices-advertiser-approach)
- Q1 2026 earnings: "Enhancements to Lattice's modeling and learning techniques, along with advances in our GEM model architecture, drove a more than 6% increase in conversion..." — [MLQ.ai earnings highlight, Q1 2026](https://mlq.ai/earnings/highlight/META-metas-ai-tools-enhance-ad-performance-f67bcc/) *(search excerpt, truncated)*
- Lattice is Meta's unified ranking architecture, introduced in 2023, which replaced many siloed prediction models. In March 2025 Meta for Business said it "increased ad quality by almost 12%". — [Static Ad Templates, ~Nov 2026](https://staticadtemplates.com/blog/meta-andromeda) *(vendor)*; [Jetfuel, 2026](https://jetfuel.agency/what-is-meta-lattice-how-metas-unified-ai-ad-model-changes-targeting-in-2026/) *(vendor)*
- A "Generative Recommender" (generative retrieval) reportedly launched on Facebook Feed per the Q3 2026 call, with a conversion lift of "nearly 2%" in targeted segments. Meta has published no engineering post on it yet. — [LocalAds, 5 Nov 2026](https://makelocalads.com/blog/meta-andromeda-2-0). **Unverified against a primary source.**
- Q3 2026 results (21 Oct 2026): average price per ad up 14% and ad impressions up 10%. — [Facebook post summarising Q3 results](https://www.facebook.com/brandmccurdy/posts/when-every-ad-costs-more-a-weak-ad-isnt-cheap-its-expensive-fix-the-creative-and/1744318260617565/) and [AdMake changelog, Oct 2026](https://admakeai.com/blog/meta-ads-updates-october-2026) *(weak sources; check against Meta's Q3 2026 earnings release before reuse)*

**Other mid-to-late-2026 product changes relevant to lead gen**
- Ad-set-level placement controls are being removed for the **Sales, Leads, App Promotion and Engagement** objectives (Meta announced this publicly around Oct 2026). Instead Meta recommends per-placement creative, placement "value rules" (bid adjustments, e.g. -90% for Audience Network) and account-level placement exclusions by objective. — [Jon Loomer, 27 Oct 2026](https://www.jonloomer.com/meta-placement-control-changes/), citing [Meta Business Help](https://www.facebook.com/business/help/1546753450586085/)
- Advantage+ Shopping has been replaced by **Advantage+ Sales**, which brings back ad sets, adds Advantage+ Audience with suggestions and exclusions, and allows up to 50 ads per ad set. "Similar streamlined Advantage+ setups exist for leads." — [Husbar, 12 Oct 2026](https://www.husbar.com/blog/meta-advantage-plus-campaigns-guide) *(vendor: agency; cites Jon Loomer)*
- Meta is testing "creative insights metrics" in the Insights API with a small number of agencies and resellers since June 2026. These are not widely available. — [Marketing Brew, 28 Sep 2026](https://www.marketingbrew.com/stories/meta-ad-creative-diversification-best-practices-advertiser-approach)

### Inferences
- The October 2026 retrieval change scores every ad on its own merits, and both stages now read richer user histories. That makes the creative's job harder: it has to signal clearly who the ad is for. This is an inference from Meta's architecture description, not a Meta claim about advertiser tactics.
- The +2.4%, +18.9% and +8.3% figures are platform-wide averages from Meta. A small local advertiser at $30–$100/day should not expect any particular lift from them.
- Ad-set placement controls are gone for Leads. Low-quality placement traffic has to be handled with value rules, account-level exclusions, or a better optimisation event, not by unticking placements.

### Gaps
- I found no official Meta date for when Andromeda finished rolling out, or when the Oct 2026 version went live.
- I could not fetch Meta's own business-news post "three new AI innovations in ads ranking" (business.meta.com could not be scraped), or the 13 Oct 2026 GEM engineering post directly.
- I found no Meta statement on whether any of these systems treat lead objectives differently from sales objectives.

## 2. Creative diversity: how many creatives and concepts, what counts as "different", refresh cadence, fatigue signals

### Takeaway
Meta's official line (Sept 2026) is "diversify your creative, test, and let the system optimize". It
will not say how its models group ads. Agencies report that Meta has told them the same person, look
or opening hook with only different overlay text counts as the same creative. Credible
practitioners warn small budgets against "20+ creatives per ad set". The workable range for a
$30–$100/day account is about 3–6 genuinely different concepts in one ad set. Add a new concept
roughly monthly, or when fatigue shows. Watch frequency against reach, and CPA against CTR, for
fatigue.

### Cited Findings
**Meta's position**
- Meta spokesperson Alisha Swinteck: "We don't get into the specifics of how our ranking models represent individual creative assets. Our guidance to advertisers is deliberately outcome-based (not model-specific), like 'diversify your creative, test, and let the system optimize.'" She called diversifying creative a "longstanding best practice". — [Marketing Brew, 28 Sep 2026](https://www.marketingbrew.com/stories/meta-ad-creative-diversification-best-practices-advertiser-approach)
- What counts as "different": per agency Billion Dollar Boy (Olivia Cripps), Meta clarified that its engines won't rank an ad as highly if it "has the same look as other creative from the advertiser or has the same opening hook", and "will see it as fundamentally the same ad". Example: two videos of the same person with different overlay text "would actually be considered the same creative." — [Marketing Brew, 28 Sep 2026](https://www.marketingbrew.com/stories/meta-ad-creative-diversification-best-practices-advertiser-approach) *(an agency reporting Meta's private guidance; Meta did not confirm the specifics on record)*

**How many creatives, and the budget caveat**
- "One of the most persistent misunderstandings… is the belief that uploading 20 or more creatives per ad set is universally beneficial… When creative supply dramatically outweighs available budget, learning slows, delivery fragments." Smaller brands should match creative volume to budget. Lower-funnel campaigns "could perform best with fewer concepts and more performance-oriented variants." Balance new concepts with variants of winning concepts. — [AdExchanger (Monica Shukla, Mile Marker), 28 Jan 2026](https://www.adexchanger.com/data-driven-thinking/what-metas-andromeda-update-actually-changes-and-what-it-doesnt/) *(agency op-ed)*
- "Run three to six genuinely different angles per ad set" (different problem, person or promise). They label this "our rule of thumb, not a Meta number". Ten colour swaps of one ad count as one idea. Plan creative as a sequence (hook, explain, prove, offer), because the 2026 Andromeda reads the order of a person's engagement. — [LocalAds, 5 Nov 2026](https://makelocalads.com/blog/meta-andromeda-2-0) *(vendor; the sequencing advice is their interpretation)*
- Creative testing volume by spend, from Foxwell Digital as tabulated by a third party: **$0–10k/month → about 1 new variant a month, or as ads fatigue ("one strong concept beats three starved ones")**; $10–25k → 3–4 a month; $25–50k → about 1 a week. — [Superscale, 2026](https://superscale.ai/learn/creative-testing-benchmarks/), citing [Foxwell Digital](https://www.foxwelldigital.com/blog/meta-ads-how-much-creative-is-needed-by-volume) *(I did not fetch or date the Foxwell original)*
- Higher-budget agency guidance: "minimum 6 meaningfully different creatives per ad set"; for accounts above $500/day, 15–20 active ads and 6+ new concepts a month. They also claim "brands testing 20+ new ads monthly see 65% higher ROAS" and that "creative quality now accounts for 56% of all campaign performance outcomes". — [Jetfuel, 3 Jul 2026](https://jetfuel.agency/metas-2026-algorithm-update-what-andromeda-changed-and-how-to-adapt-your-ads/) *(vendor; ecommerce-focused; the 65% and 56% figures have no source or method, so treat them as **unverified**)*
- 10–20 varied creatives for Advantage+ campaigns. — [Husbar, 12 Oct 2026](https://www.husbar.com/blog/meta-advantage-plus-campaigns-guide) *(vendor, no evidence given)*

**Refresh cadence and fatigue signals**
- Fatigue signals: frequency rising while reach plateaus. Practical thresholds: frequency **>3 for prospecting or >5 for retargeting** means consider broadening, cutting spend or refreshing. — [Search Engine Land, "Your ads are dying" (2025)](https://searchengineland.com/dying-ads-creative-fatigue-463690), as quoted by [Palmador, 2026](https://www.palmador.ai/blog/ad-creative-refresh-rate) *(I did not fetch the SEL original)*
- Narrow audiences fatigue in days, large audiences in weeks. — [Search Engine Land, Sep 2026](https://searchengineland.com/creative-targeting-fragmenting-meta-audiences-486368), as quoted by [Palmador, 2026](https://www.palmador.ai/blog/ad-creative-refresh-rate) *(secondary)*
- Practitioner refresh cadence: every 2–4 weeks for general paid social (agency guidance, Apr 2026). One agency framework says every 1–2 weeks for Meta prospecting. Another vendor gives a fatigue trigger of "CPA rise 40–50%, CTR decline 20%+". — [Palmador, 2026](https://www.palmador.ai/blog/ad-creative-refresh-rate); [Social Operator, 2026](https://socialoperator.ai/learn/creative-fatigue/) *(both vendors; the thresholds are rules of thumb)*
- The Oct 2026 Andromeda changes mean "refresh by idea, not by date": replace a fatigued angle with a new angle, not a recoloured copy. — [LocalAds, 5 Nov 2026](https://makelocalads.com/blog/meta-andromeda-2-0) *(vendor)*
- Under Andromeda, "creative gets picked up and exhausted with remarkable speed". — [AdExchanger, 28 Jan 2026](https://www.adexchanger.com/data-driven-thinking/what-metas-andromeda-update-actually-changes-and-what-it-doesnt/)

### Inferences
- For a local service business at $30–$100/day, start with one ad set, 3–5 distinct concepts and 1–2 variants of each. Distinct means a different pain, persona or proof type, a different first frame or hook, and ideally a different format (static, talking-head video, before/after). Text-only swaps of the same visual are probably wasted slots, given the Billion Dollar Boy account of Meta's guidance.
- At this spend (roughly $900–$3,000 a month), Foxwell's tier suggests about one new concept a month, plus a refresh when frequency passes about 3 with flat reach or CPL climbs. Every ad you add resets learning (see section 4), so add creative in batches.

### Gaps
- Meta has published no official number of creatives or concepts per ad set for 2026.
- I found no lead-gen-specific or local-business creative-volume study with a method. Most numeric creative guidance comes from ecommerce agencies.
- I found no official Meta creative-fatigue metric. The Insights API creative metrics are in limited testing.

## 3. Account structure: consolidation, Advantage+ leads, Advantage+ audience vs detailed targeting, placements, CBO/ABO, broad

### Takeaway
Everything points to consolidation. Meta's own October 2026 small-business guidance gives a formula:
max ad sets = weekly budget ÷ (cost per result × 50). At local-business budgets that almost always
means **one campaign and one ad set**. Advantage+ Audience and Advantage+ Placements are the
defaults, and placement removal is no longer allowed at ad-set level for Leads. The risk with lead
gen is quality, not volume. Automation chases cheap form fills, so firm audience controls (minimum
age, location), lead verification and a better conversion signal matter more than narrow
interests.

### Cited Findings
- Meta's 21 Oct 2026 small-business post ("Peak Season 2026: You Don't Beat The Auction. You Brief It.") gives this formula: total weekly budget ÷ (cost per result × 50) = the most ad sets the budget can support. Its advice is to take one learning phase rather than several, hold the campaign still, and measure it. Example: a $500/week budget at $10 CPL supports 1 ad set, and $1,500/week at $15 CPL supports 2. — [Gradezilla, 26 Oct 2026](https://gradezilla.org/meta-ads-learning-phase/), summarising [PPC Land, 25 Oct 2026](https://ppc.land/meta-says-ad-sets-under-50-weekly-conversions-cost-28-more-per-purchase/) *(Gradezilla sells courses; I did not read Meta's post directly)*
- Meta's Learning-limited fixes include "High auction overlap or too many ads at once → Combine ad sets and campaigns". Meta says many ads and ad sets each learn less, and combining similar ad sets combines learnings. — [Theory Road, 17 Nov 2026](https://www.theoryroad.com/insights/meta-ads-learning-phase), citing [Meta Business Help: About learning limited](https://www.facebook.com/business/help/269269737396981) *(agency)*
- "Meta now explicitly recommends fewer campaigns, broader targeting, and more creative inputs per ad set." — [Ciaran Finn, LinkedIn, ~early 2026](https://www.linkedin.com/posts/ciaran-finn_heres-everything-you-need-to-do-to-win-with-activity-7412911338970206208-oBcw) *(search excerpt; practitioner)*
- Advantage+ Audience and lead quality: Advantage+ Audience is the default for lead campaigns. Jon Loomer's view is that Advantage+ makes most sense with purchase optimisation, and that lead gen needs more caution because the form is a weaker proxy. Loomer has seen Advantage+ Audience shift lead budget toward cheap leads from people aged 65+, and Meta can ignore age maximums. — [BDGS Digital, 2 Dec 2026](https://bdgsdigital.com/resources/blog/meta-advantage-plus-lead-quality/) *(vendor: agency)*, citing [Jon Loomer on Advantage+ Leads](https://www.jonloomer.com/qvt/advantage-plus-leads-improvement/) *(Loomer page date not checked)*
- Meta claims early tests of **Advantage+ Leads** gave on average 10% lower cost per qualified lead. In October 2025 Meta announced lead-gen updates: SMS phone verification and a work-email requirement for instant forms, and a claim that a single Advantage+ lead campaign covering website and instant forms delivered **14–24% lower CPL** than website forms alone. That is a cost claim, not a quality claim. — [BDGS Digital, 2 Dec 2026](https://bdgsdigital.com/resources/blog/meta-advantage-plus-lead-quality/), citing [MarTech, Oct 2025](https://martech.org/meta-announces-lead-gen-product-upgrades-for-q5-yes-you-read-that-right/)
- Meta now shows a prompt in Leads campaigns: "You could get 11% lower cost per quality lead by using a lookalike." Meta hasn't explained the figure. Loomer suggests a lookalike of *qualified* leads when lead quality is the problem. — [Tofu Ads, ~Nov 2026](https://tofuads.com/resources/meta-lookalike-suggestion-leads-campaign), reporting Jon Loomer, 2 Nov 2026 *(secondary)*
- The best-documented Advantage+ Audience vs detailed-targeting test for leads is Loomer's from 2024. It favoured Advantage+ on registrations, only weakly against detailed targeting, and it sold a lead magnet, not a service. — [1920 Agency, 2026](https://1920agency.com/blog/advantage-plus-audience-vs-manual-lead-generation/) *(vendor; the underlying test is from 2024, older than the 2025–26 window)*
- Placements: Loomer recommends Advantage+ Placements "especially when optimizing for conversions". Problem placements show up mainly when optimising for link clicks or landing-page views (Audience Network) or reach and impressions (Facebook Reels). The exception is accounts that get very few conversions, where Meta tries placements erratically. Use the placement breakdown to prove a problem before acting. — [Jon Loomer, 27 Oct 2026](https://www.jonloomer.com/meta-placement-control-changes/)
- Advantage+ campaign budget (CBO): adding an ad set doesn't reset the others, but changing the campaign budget or the campaign bid strategy can push several ad sets back into learning at once. — [Theory Road, 17 Nov 2026](https://www.theoryroad.com/insights/meta-ads-learning-phase), citing Meta Business Help
- An agency view: lookalikes are "no longer a primary strategy" for most accounts, and broad plus diverse creative beats narrow targeting. — [Jetfuel, 3 Jul 2026](https://jetfuel.agency/metas-2026-algorithm-update-what-andromeda-changed-and-how-to-adapt-your-ads/) *(vendor, ecommerce-focused)*

### Inferences
- At $30–$100/day ($210–$700/week), the formula supports one ad set unless CPL is under about $4–$14. So the structure is one Leads campaign (or Advantage+ leads setup) with one ad set holding all creatives. CBO vs ABO hardly matters with one ad set.
- Use Advantage+ Audience with hard audience controls: service-area location, a realistic minimum age, and exclusions such as existing customers. Then check age, region and placement breakdowns against lead quality.
- With placement removal gone for Leads, the levers against junk placements are value rules and account-level exclusions. Change these only when the breakdown proves a problem.

### Gaps
- I found no 2026 controlled test of Advantage+ Audience vs detailed targeting for local service businesses.
- Meta's official spec for the "Advantage+ leads campaign" setup (what is locked, how many ads) was not confirmed from Meta directly in this pass.

## 4. Learning phase: exit threshold, minimum daily budgets, what resets learning, edit cadence

### Takeaway
The threshold is still **about 50 optimisation events per ad set in the 7 days after the last
significant edit** (Meta Business Help, as of November 2026). In October 2026 Meta added its own
claim that ad sets under about 50 conversions a week cost about 28% more per purchase (no method
published). The budget needed is about 7.14 × CPL per day. At $30–$100/day, an ad set exits learning
only if CPL is at most about $4–$14. Most local service accounts will sit in "Learning limited",
which Meta says is not a penalty. The practical answers are consolidation, few edits made in
batches, and possibly a higher-volume optimisation event.

### Cited Findings
- Meta: an ad set exits learning "usually after about 50 results in the week after the ad set's last significant edit". During learning, delivery is "less stable" and CPA is usually higher. Learning limited means the ad set is unlikely to reach about 50 events in that week. Meta calls it "not a penalty". — [Theory Road, 17 Nov 2026](https://www.theoryroad.com/insights/meta-ads-learning-phase), quoting [Meta: About the learning phase](https://www.facebook.com/business/help/112167992830700) and [About learning limited](https://www.facebook.com/business/help/269269737396981) as of Nov 2026
- 21 Oct 2026 Meta post: below about 50 conversions a week "the system is guessing", and ad sets under that threshold were "about 28% more expensive per purchase" in Meta's analysis. PPC Land notes there is no published sample size, period, vertical or budget control. — [Gradezilla, 26 Oct 2026](https://gradezilla.org/meta-ads-learning-phase/), via [PPC Land, 25 Oct 2026](https://ppc.land/meta-says-ad-sets-under-50-weekly-conversions-cost-28-more-per-purchase/). Note the figure is per *purchase*. I found no lead-specific version.
- Claims that the threshold fell to 10 events, or to 25 for some Advantage+ campaigns, come from tool vendors and "are not backed by public Meta documentation". — [Gradezilla, 26 Oct 2026](https://gradezilla.org/meta-ads-learning-phase/), citing PPC Land
- Budget arithmetic: daily budget about 7.14 × CPA. That is $71/day at a $10 CPL, $179/day at $25, and $357/day at $50. Meta does not publish a budget formula; this is arithmetic on the 50-event threshold. — [Theory Road, 17 Nov 2026](https://www.theoryroad.com/insights/meta-ads-learning-phase)
- Significant edits (Meta Business Help, Nov 2026). These **always** reset learning: any targeting change, any ad creative change, changing the optimisation event, adding a new ad, changing bid strategy, or pausing for 7+ days (resets on unpause). These **may** reset it, depending on size: budget amount, bid/cost/ROAS goal, spending limit. These **don't**: Advantage+ campaign budget redistributing spend, and adding a new ad set to an Advantage+ budget campaign. Meta's only budget example: $100→$101 is unlikely to reset, while $100→$1,000 may. — [Theory Road, 17 Nov 2026](https://www.theoryroad.com/insights/meta-ads-learning-phase), citing [Meta: significant edits](https://www.facebook.com/business/help/316478108955072)
- Meta publishes no percentage threshold for budget changes. The common "about 20%" figure is an agency rule of thumb (e.g. Jetfuel). — [Gradezilla, 26 Oct 2026](https://gradezilla.org/meta-ads-learning-phase/)
- Edit cadence: batch new ads, budget and audience changes on one day a week, and give an ad set a full week before judging it. — [Gradezilla, 26 Oct 2026](https://gradezilla.org/meta-ads-learning-phase/) *(practitioner, consistent with Meta's "one learning phase" advice)*
- Meta says testing new creative is essential and learning is necessary. The goal is fewer, bigger edits, not zero edits. — [Theory Road, 17 Nov 2026](https://www.theoryroad.com/insights/meta-ads-learning-phase)
- A Reddit thread gives the same arithmetic: at $10 CPL about $71/day, at $25 about $179/day. — [r/FacebookAds, 2026](https://www.reddit.com/r/FacebookAds/comments/1x95uwt/meta_needs_about_50_results_per_ad_set_per_week/) *(anecdotal, arithmetic only)*

### Inferences
- Local service CPLs in this niche are often well above $14, but I have not verified that here, and no benchmark source was fetched. If so, a $30–$100/day ad set optimised for leads will rarely exit learning. The useful goals are then (a) one ad set so every lead feeds one learner, (b) no daily tweaks, (c) creative added in batches, since each new ad resets learning. Meta's GEM claim that low-conversion campaigns benefit most from central learning offers some hope here, but it is unverified.
- Treat "Learning limited" at this budget as expected, not as failure. Judge on CRM outcomes (booked calls, qualified rate) over 2+ weeks.

### Gaps
- I found no Meta-published minimum daily budget for lead campaigns.
- I found no 2026 data on how much worse a learning-limited lead campaign performs at small budgets. The 28% is a Meta purchase figure with no method.

## 5. Optimisation choices: leads vs conversion leads (CRM-integrated) vs quality options

### Takeaway
Meta's lead-ad performance goals include **Maximize number of leads**, **Maximize number of
conversion/qualified leads** and **Maximize value of conversions**. The qualified/conversion-leads
goal requires Conversions API for CRM, sending lead stages back to Meta. Meta claims 21% lower cost
per quality lead versus plain leads. Third parties say it needs roughly 200–250 leads a month and
daily stage uploads. That is out of reach for a single $30–$100/day local account. The quality
levers within reach are form friction and verification (higher-intent forms, SMS verification),
firm audience controls, and sending a cleaner event through CAPI.

### Cited Findings
- Meta Business Help, "About performance goals for lead ads": the **Maximize number of qualified leads** goal "requires a Conversions API for CRM integration and can be used with both website forms and instant forms." "Lead ads that use Conversions API for CRM integration and the performance goal Maximize number of qualified leads for instant forms saw **21% lower cost per quality leads** compared to lead ads that used Maximize number of leads." **Maximize value of conversions** optimises toward high-value leads based on the conversion values you share. — [Meta Business Help Center](https://www.facebook.com/business/help/782657799338685) *(help page undated, © 2026; read from a search excerpt, not a full fetch)*
- There is a conflict on form-type support. LeadsBridge says the conversion leads goal "doesn't work with website forms, Messenger, or calls". Perspective says it "works with Meta instant forms only". The Meta help excerpt above says the qualified-leads goal works with both website and instant forms. — [LeadsBridge, n.d.](https://leadsbridge.com/blog/conversion-leads-optimization-facebook/) *(vendor: CRM-sync tool)*; [Perspective, 2026](https://www.perspective.co/article/conversion-leads-optimization) *(vendor)*. **Resolution: trust Meta's current help page. Older vendor pages may describe an earlier version.**
- Volume requirements: "around 200 leads a month and daily data uploads" ([LeadsBridge](https://leadsbridge.com/blog/conversion-leads-optimization-facebook/), vendor); "at least 200 leads a month" ([Perspective, 2026](https://www.perspective.co/article/conversion-leads-optimization), vendor); "roughly 250 leads per month… according to Meta's documentation" ([SalesGem](https://salesgem.io/blog/conversion-leads-optimization-crm/), vendor). **Meta's own current minimum is unverified.** I did not fetch Meta's developer doc.
- Learning for conversion leads "usually takes 2 to 4 weeks". — [LeadsBridge](https://leadsbridge.com/blog/conversion-leads-optimization-facebook/) *(vendor, undated; unverified)*
- Instant forms "usually get you the cheapest leads, but also the lowest quality ones." — [Perspective, 2026](https://www.perspective.co/article/conversion-leads-optimization) *(vendor opinion)*
- Quality levers inside Meta: SMS phone verification and work-email requirements on instant forms (announced Oct 2025). Send a cleaner conversion signal through CAPI (verified or qualified leads, not every raw submission). Set firm audience controls. Judge by booked-call or qualified rate, not CPL. — [BDGS Digital, 2 Dec 2026](https://bdgsdigital.com/resources/blog/meta-advantage-plus-lead-quality/) *(vendor: agency)*
- Lookalike of qualified leads or closed-won contacts when quality is the issue; Meta's in-product prompt claims 11% lower cost per quality lead. — [Tofu Ads, ~Nov 2026](https://tofuads.com/resources/meta-lookalike-suggestion-leads-campaign), reporting Jon Loomer 2 Nov 2026
- Optimising for low-intent events such as link clicks or landing-page views is where Meta leans into cheap, low-quality placements (Audience Network). — [Jon Loomer, 27 Oct 2026](https://www.jonloomer.com/meta-placement-control-changes/)
- Meta's 21 Oct 2026 brief frames campaign setup as three decisions: what to optimise for (volume or value), how hard to chase it (bid strategy), and how results are counted (attribution). Then measure with A/B tests or Conversion Lift. — [Gradezilla, 26 Oct 2026](https://gradezilla.org/meta-ads-learning-phase/), via PPC Land

### Inferences
- For a single $30–$100/day local account (roughly 5–40 leads a month at plausible CPLs; unverified estimate), CRM-based conversion-leads optimisation probably cannot reach the 200+ leads a month that third parties cite. Optimise for leads, and raise quality through the form: higher-intent form type, qualifying questions, SMS verification. If CAPI is available, consider sending only verified or qualified leads as the event, but that cuts event volume further below 50 a week.
- A website-form or instant-form choice is really a cost-vs-quality trade. Meta's 14–24% cheaper combined Advantage+ lead campaign is a cost claim. Track booked-call rate per form type in the CRM.
- Pooling across several clients' accounts does not pool Meta learning: each ad set learns separately. Any "agency scale" benefit would come from shared creative and process, not shared algorithm signal. This is an inference.

### Gaps
- I could not confirm Meta's current minimum lead volume for the conversion/qualified-leads goal from a Meta page.
- I found no published 2026 evidence on SMS verification's effect on lead quality or volume for local service businesses.
- I found no 2026 Meta benchmark for local-services CPL. One is needed to turn the learning-phase arithmetic into a concrete budget recommendation.
