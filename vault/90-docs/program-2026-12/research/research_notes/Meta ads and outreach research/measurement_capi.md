---
name: measurement-capi
description: Research notes on Meta lead-gen measurement (Pixel, CAPI, CAPI for CRM, EMQ, UTMs, pipeline feedback, attribution) for small local service businesses, 2025-2026
type: doc
created: 2026-12-03
status: active
---

# Measurement for Meta lead-gen campaigns (local service businesses), 2025–2026

> **Method caveat (read first).** Researched 2026-12-03 in a cloud session where page fetching was blocked for every host tried (developers.facebook.com, stape.io, ppc.land, make.com). All findings below come from web-search result extracts of the cited pages, not from full-page reads. Meta's developer docs were indexed in the results, so the core Meta facts are attributable to Meta pages, but exact wording, page dates and edge cases were not read in full. Anything sourced only to a vendor, forum or blog is labelled as such; anything not found is labelled **unverified**. Re-check key numbers in Meta's docs before building.

## 1. Pixel + Conversions API: Instant Forms vs website leads, and "Conversion Leads" / CAPI for CRM

### Takeaway
Instant Form leads are captured on Meta, so no Pixel is needed to count the lead itself; the measurement work is sending *downstream* CRM stages back via **Conversions API for CRM**, which unlocks the **"Conversion leads"** performance goal (Instant Forms only, ~200 leads/month, daily uploads, target stage within 28 days, ≥60% lead coverage). Website leads need Pixel + server-side CAPI with deduplication. A zero-cost path exists (Zapier's free "Send Funnel Event" action or a self-written script calling the API), but a pure Google Sheet with no automation cannot send events by itself.

### Cited Findings
**Conversion Leads / CAPI for CRM requirements (Meta docs)**
- Meta's CRM integration guide lists three requirements: generate **at least 200 leads per month**, **upload data at least once per day**, and the lead stage you optimise for occurs **within 28 days** of lead generation. — [Meta: Conversions API for CRM Integration](https://developers.facebook.com/docs/marketing-api/conversions-api/conversion-leads-integration)
- An older Meta FAQ version cites **250 leads/month**; current pages say 200, so 200 appears current (conflict noted). — [Meta CAPI for CRM FAQ (older version)](https://developers.secure.facebook.com/docs/marketing-api/conversions-api/conversion-leads-integration/faq/); [Meta FAQ (current)](https://developers.facebook.com/documentation/ads-commerce/conversions-api/conversion-leads-integration/faq)
- **Lead Coverage ≥ 60%** (share of leads that have matching events uploaded), viewable via "View Reports" in the Settings tab of the CRM pixel/dataset. — [Meta: Implementing the CRM integration](https://developers.facebook.com/documentation/ads-commerce/conversions-api/conversion-leads-integration/crm-integration/3-implementing-the-crm-integration)
- The Conversion Leads goal is **currently only compatible with Facebook/Instagram Lead Ads (Instant Forms)**; page reported as updated 2025-12-17. — [Meta: Conversions API for CRM Integration](https://developers.facebook.com/documentation/ads-commerce/conversions-api/conversion-leads-integration)
- UI path: Ads Manager → Create → **Leads** objective → ad set **Conversion location: Instant forms** → performance goal "Conversion leads". **Not available through personal ad accounts or Lightweight Interfaces.** — [Meta: Getting started with integration](https://developers.facebook.com/documentation/ads-commerce/conversions-api/conversion-leads-integration/crm-integration/2-getting-started-with-integration)
- Setup requires a **CRM dataset in Events Manager**, which adds the Conversion Leads Optimization integration workflow. — [Meta: Getting started](https://developers.facebook.com/documentation/ads-commerce/conversions-api/conversion-leads-integration/crm-integration/2-getting-started-with-integration); third-party guide adds you select the CRM pixel as event source and pick the funnel stage — [Lilach Bullock](https://www.lilachbullock.com/meta-conversion-leads/)
- Meta's flow: Meta sends leads to the advertiser's CRM via Graph API; CRM returns events via Conversions API. — [Meta: Connecting your CRM with Lead Ads](https://developers.facebook.com/documentation/ads-commerce/conversions-api/conversion-leads-integration/crm-integration/1-connecting-your-crm-with-lead-ads)
- Meta FAQ: you can enable the optimisation during the learning period, but full gains may not appear until after training. — [Meta CAPI for CRM FAQ](https://developers.facebook.com/documentation/ads-commerce/conversions-api/conversion-leads-integration/faq)
- Reported uplift figures differ: Meta-cited ~15% lower cost per quality lead (Instant Forms + CRM via CAPI); Make cites a Meta A/B test of 1,031 advertisers (Jul 28–Aug 11, 2025) with **21% lower cost per quality lead** vs the standard Leads goal; Search Engine Land quotes 16% from a separate study. — [Meta CAPI for CRM docs](https://developers.facebook.com/docs/marketing-api/conversions-api/conversion-leads-integration); [Make blog](https://www.make.com/en/blog/meta-make-conversions-api-for-crm); [Search Engine Land](https://searchengineland.com/meta-new-lead-generation-tools-facebook-instgram-434411)
- A third-party guide recommends 2–4 weeks of learning before judging results (vendor opinion). — [LeadsBridge](https://leadsbridge.com/blog/conversion-leads-optimization-facebook)

**Payload (Meta payload spec)**
- Required: `event_name` (your stage name), `event_time` (must be **after** lead generation time or the event may be discarded), `action_source: "system_generated"`, `user_data.lead_id` (the 15–17 digit Meta Lead ID, **not hashed**; invalid lead_id → event rejected), `custom_data.event_source: "crm"`, `custom_data.lead_event_source: "<CRM name>"`. Events missing these are not recognised for Conversion Leads optimisation. Partners sending on behalf of advertisers add `partner_agent`. — [Meta: Payload Specification](https://developers.facebook.com/documentation/ads-commerce/conversions-api/conversion-leads-integration/payload-specification); [Meta: Implementing the CRM integration](https://developers.facebook.com/documentation/ads-commerce/conversions-api/conversion-leads-integration/crm-integration/3-implementing-the-crm-integration); [Meta: How to find the Lead ID](https://developers.facebook.com/docs/marketing-api/conversions-api/conversion-leads-integration/how-to-find-the-lead-id); [Meta: Salesforce webhooks guide](https://developers.facebook.com/documentation/ads-commerce/conversions-api/guides/salesforce-webhooks)
- Lead ID lives in the `id` field of the lead node when downloaded via webhook or Graph API. — [Meta: How to find the Lead ID](https://developers.facebook.com/documentation/ads-commerce/conversions-api/conversion-leads-integration/how-to-find-the-lead-id)
- Integration assumes the Meta Lead ID is stored in your CRM (standard Lead ID field or a custom field). — [Meta: Zapier prerequisites](https://developers.facebook.com/documentation/ads-commerce/conversions-api/conversion-leads-integration/zapier/prerequisites.md)
- A Zapier community post says hashed email/phone can be sent if the Lead ID is missing (forum claim, **unverified** for Conversion Leads optimisation eligibility). — [Zapier Community](https://community.zapier.com/how-do-i-3/can-we-connect-neodove-crm-with-zapier-using-apis-or-webhooks-and-send-lead-data-to-meta-capi-54109)

**No-cost setup options**
- **Zapier**: "Facebook Conversions" app with templates for Salesforce, HubSpot, Pipedrive, **Google Sheets** and webhooks; Meta documents a Zapier implementation path that avoids developer work. Zapier lists the **"Send Funnel Event" action as free for all Zapier users**; the "Send Lead Event" action is not described as free; a promo mentioned 100,000 free tasks/month for 6 months (marketing page; check current terms). — [Zapier: Meta Conversions API CRM](https://www.zapier.com/l/meta-conversions-api-crm); [Meta: Zapier implementation](https://developers.facebook.com/documentation/ads-commerce/conversions-api/conversion-leads-integration/zapier.md)
- **Make**: has a Meta Conversions API for CRM integration (blog dated 2025). Free-plan suitability **unverified** (page could not be fetched). — [Make blog](https://www.make.com/en/blog/meta-make-conversions-api-for-crm)
- **Meta Leads Center** (Business Suite, free): default stages Intake, Qualified, Converted, Lost, Not qualified; editable; stages are set manually; leads can be exported without a CRM. — [Lilach Bullock: Meta Leads Center](https://www.lilachbullock.com/meta-leads-center/); [LeadEnforce](https://leadenforce.com/blog/meta-leads-centre-manage-track-download-leads)
- Forum reports say Leads Center fires **no webhook on stage change** and exposes no public API for stages (user reports, not official). — [Make Community](https://community.make.com/t/how-can-i-detect-leads-center-pipeline-stage-in-make/112217); [n8n Community](https://community.n8n.io/t/need-help-in-building-automation-to-move-leads-from-meta-lead-center/115100)
- **Offline Conversions API** was discontinued (expected May 2025, with Graph API v16.0 expiry; Zapier cites May 1, 2025); offline events now go through the Conversions API with a dataset, `action_source: physical_store` for store events, and new offline event sets disabled. — [Zapier Help](https://help.zapier.com/hc/en-us/articles/26967162052493-Changes-impacting-Facebook-Offline-Conversions-users); [Meta: Offline events via CAPI](https://developers.facebook.com/docs/marketing-api/conversions-api/offline-events); [Segment](https://www.twilio.com/docs/segment/connections/destinations/catalog/facebook-offline-conversions)
- **Conversions API Gateway** (Events Manager → Settings → "Set up with Conversions API Gateway") runs on your own AWS EKS/ECS Express or GCP. — [Meta: CAPI Gateway setup](https://developers.facebook.com/documentation/ads-commerce/gateway-products/conversions-api-gateway/setup)
- For website leads Meta suggests a split option (e.g., PageView via Pixel; Lead via CAPI) or both to the same Pixel ID with deduplication. — [Meta: CAPI End-to-End Implementation](https://developers.facebook.com/docs/marketing-api/conversions-api/guides/end-to-end-implementation)

### Inferences
- **Volume gate is the binding constraint for a small local business.** A single plumber/roofer client rarely produces 200 Instant Form leads/month, so "Conversion leads" optimisation will often be unavailable or underpowered. Still send CRM stages anyway: it builds the dataset, gives lead-quality reporting, and positions the account to switch once volume allows (inference; Meta does not state a reporting-only benefit explicitly in what I read).
- **Cheapest robust path for a solo agency:** Instant Form → lead (with Meta Lead ID) into a Google Sheet (via Zapier/Make free tiers, or a small script on the Graph API leads endpoint) → stage column edited by the client → automation sends a CAPI event per stage change with `lead_id`, `event_source: crm`, `lead_event_source`. A self-hosted script calling the Graph API directly is $0 with no task caps (inference from the payload spec; needs a system-user access token, which is a credential change requiring owner approval under OROVA rules).
- Leads Center is fine as a free stage tracker but, per forum reports, cannot itself push stages to Meta; it would need manual re-entry into a sheet.
- CAPI Gateway likely incurs cloud hosting cost (inference; not stated) so it is not a $0 option.

### Gaps
- Exact current Ads Manager label wording ("Maximise number of conversion leads" vs "Conversion leads") could not be confirmed from a full page read — **unverified**.
- Minimum events *per stage* for the optimisation: not found. Meta FAQ only recommends **at least three stages** if possible (from search extract — [Meta FAQ](https://developers.facebook.com/documentation/ads-commerce/conversions-api/conversion-leads-integration/faq.md)).
- Whether a Google Sheet + Zapier free plan can sustain daily uploads at scale (Zapier free task limits) — not verified against current Zapier pricing.
- Whether Meta's native CRM partner list in Leads Center (HubSpot etc.) automatically sends stage events back for free — not confirmed.

## 2. Event Match Quality (EMQ)

### Takeaway
EMQ is Meta's 0–10 per-event score of how well the customer info you send can be matched to Meta accounts; it is driven by the number and quality of identifiers (hashed email/phone, external_id, fbc/fbp, IP/user agent). 6.0+ ("Good") is the common floor; 8.0+ ("Great") the practitioner target. It applies to Conversions API events, not Pixel-only setups.

### Cited Findings
- Meta defines EMQ as a score out of 10 indicating how effective the customer information sent from your server may be at matching event instances to a Meta account. — [Meta: Dataset Quality API](https://developers.facebook.com/docs/marketing-api/conversions-api/dataset-quality-api)
- Labels Poor / OK / Good / Great; one breakdown: Great ≥8.0, Good 6.0–7.9, OK 4.0–5.9 — [Usercentrics](https://usercentrics.com/knowledge-hub/improve-meta-event-match-quality-score/); another: Good 6–7, Great 8–10, Poor 0–2 — [Madgicx glossary](https://madgicx.com/glossary/event-match-quality)
- "Meta suggests 6/10 is healthy and sufficient" — [Cometly](https://www.cometly.com/post/what-is-a-good-event-match-quality-score-for-facebook-ads); contradicted in emphasis by guides calling 6.0 the floor and 8.0 the target — [CustomerLabs](https://customerlabs.com/blog/improve-your-event-match-quality-from-ok-to-great/); [Triple Whale](https://www.triplewhale.com/blog/event-match-quality.md)
- Scores are per event (Lead/Purchase usually matter most). — [Triple Whale](https://www.triplewhale.com/blog/event-match-quality.md)
- EMQ applies to Conversions API events; a Pixel-only setup has no EMQ score to improve (per guide citing Meta help). — [Elevar docs](https://docs.getelevar.com/docs/what-is-event-match-quality-score-in-facebook)
- Hashing rule: all customer information parameters must be **SHA-256 hashed except client IP address, client user agent, click ID (fbc) and browser ID (fbp)**; non-hashed ones are rejected. `em` and `ph` are "hashing required"; `external_id` "hashing recommended". Normalise and hash only once (client or server). — [Meta: Payload Helper](https://developers.facebook.com/documentation/ads-commerce/conversions-api/payload-helper); [Meta: Customer Information Parameters](https://developers.facebook.com/docs/marketing-api/conversions-api/parameters/customer-information-parameters); [Meta: Parameter Builder Library](https://developers.facebook.com/documentation/ads-commerce/conversions-api/parameter-builder-library)
- Practitioner guides on raising EMQ (Stape, LeadsBridge, CustomerLabs) — listed in search but not readable here. — [Stape](https://stape.io/blog/how-to-improve-event-match-quality-facebook); [LeadsBridge](https://leadsbridge.com/blog/meta-event-match-quality/)

### Inferences
- For Instant Form CRM events, matching is primarily via `lead_id`, so EMQ is less of a lever than for website leads; for website leads, capture fbc (from `fbclid`), fbp cookie, hashed email + phone, IP and user agent on the server to reach 6–8+.
- Normalise before hashing: lowercase/trim email; phone in digits with country code (exact Meta phone format **unverified** here).

### Gaps
- Meta's official weighting of individual parameters — not found; vendor guides differ.
- Whether EMQ is reported for CRM (`system_generated`) datasets the same way — **unverified**.

## 3. UTMs and Meta dynamic URL parameters → CRM/Sheet

### Takeaway
For website/landing-page leads, put a UTM string with Meta dynamic tokens in the ad's **URL parameters** field (Tracking section); capture them into hidden form fields and write them to the Sheet alongside `fbclid`. For Instant Forms, UTMs don't apply; carry attribution via the lead's own ad/campaign identifiers from the lead download/webhook, since macros reportedly do not resolve in Instant Form tracking parameters.

### Cited Findings
- Meta supports static and dynamic URL parameters; dynamic values are filled per ad at serve time. Tokens include `{{campaign.name}}`, `{{campaign.id}}`, `{{adset.name}}`, `{{ad.name}}`, `{{ad.id}}`, `{{site_source_name}}` (fb/ig/msg/an), `{{placement}}`. — [Madgicx: UTM parameters](https://madgicx.com/blog/utm-parameters); [Madgicx Facebook UTM builder](https://madgicx.com/free-tools/facebook-utm-builder); [Klar help](https://help.getklar.com/en/articles/7161117-url-parameters-for-meta-ads)
- `{{ad.id}}` never changes, so it reliably identifies the ad even after renames. — [Usermaven docs](https://usermaven.com/docs/articles/meta-ads-integration-08349a14)
- Enter in Ads Manager ad level → Tracking → URL parameters. Vendor claim: editing URL parameters does not reset learning. Max URL length 2,048 characters (vendor). — [Cometly help](https://help.cometly.com/en/articles/6296207-facebook-catalogue-ads-dynamic-website-url-url-parameters); [Terminus (2026 guide)](https://www.terminusapp.com/blog/meta-facebook-ads-utm-tracking-2026/)
- Hidden landing-page form fields can be auto-populated from UTM values in the URL. — [Instapage](https://instapage.com/amp/hidden-form-fields)
- Instant Forms: Form settings → "Add Parameter" adds static tracking parameters. — [Livestorm help](https://support.livestorm.co/article/register-meta-instant-forms-facebook-ads)
- Forum claim: Meta's dynamic macros (ad set name, ad name) do **not** resolve in Instant Form tracking parameters; workaround is a connector. (**Unverified**) — [HubSpot Community](https://community.hubspot.com/t/meta-ad-set-creative-level-data-in-custom-reports/154717)
- `fbclid` can be captured from the landing URL into the form/CRM (used to build `fbc`). — [Heyflow](https://heyflow.com/blog/capture-meta-click-id-with-funnel/)

### Inferences
- Suggested string (inference, built from the token list above): `utm_source=meta&utm_medium=paid_social&utm_campaign={{campaign.name}}&utm_content={{ad.name}}&utm_term={{adset.name}}&ad_id={{ad.id}}&placement={{placement}}&site={{site_source_name}}`. Store IDs, not just names, because names get edited.
- For Instant Forms, the lead record from the Graph API/webhook is the attribution source (ad/campaign IDs on the lead are expected but **unverified** in this session); write them to the Sheet row together with the Lead ID.

### Gaps
- Meta's official "URL dynamic parameters" spec page could not be read; token list relies on vendor docs.
- Confirmation of which ad/adset/campaign fields come on the Instant Form lead object — not verified here.

## 4. Lead → contacted → qualified → booked → attended → sold → revenue pipeline

### Takeaway
Record every lead with its Meta Lead ID (or, for website leads, event_id + hashed contact data + fbc/fbp), a timestamp per stage, and value at sale. Send each stage as its own CAPI event (Meta says send all stages including the initial lead; ≥3 stages if possible), and optimise toward the stage that best predicts revenue *and* happens within 28 days (likely "booked" or "qualified", not "sold" for long-cycle jobs).

### Cited Findings
- Meta: send every CRM stage as it updates, starting with the raw lead; example funnel raw lead → MQL → sales opportunity → customer; earlier stages should be sent before the final one; a variable can pass stages or one API call per stage; HubSpot's Lifecycle Stage suggested as the stage field. — [Meta: Zapier Step 1](https://developers.facebook.com/documentation/ads-commerce/conversions-api/conversion-leads-integration/zapier/step-1-implement-integration)
- Send all lead stages, including the initial lead stage. — [Meta: Implementing the CRM integration](https://developers.facebook.com/documentation/ads-commerce/conversions-api/conversion-leads-integration/crm-integration/3-implementing-the-crm-integration)
- Meta FAQ recommends at least three stages for sales-funnel events if possible. — [Meta FAQ](https://developers.facebook.com/documentation/ads-commerce/conversions-api/conversion-leads-integration/faq.md)
- Zapier: pick the CRM stage that is predictive of revenue and happens within 28 days of the lead. — [Zapier: Meta guide to better lead quality](https://www.zapier.com/blog/meta-guide-to-better-lead-quality/)
- `event_time` must be after lead creation time; `lead_id` unhashed; other customer info SHA-256 hashed. — [Meta: Payload Specification](https://developers.facebook.com/documentation/ads-commerce/conversions-api/conversion-leads-integration/payload-specification); [Meta: Payload Helper](https://developers.facebook.com/documentation/ads-commerce/conversions-api/payload-helper)
- By using CAPI you agree `action_source` is accurate to the best of your knowledge. — [Meta: Parameters](https://developers.facebook.com/docs/marketing-api/conversions-api/parameters)
- Leads Center default stages: Intake, Qualified, Converted, Lost, Not qualified. — [Lilach Bullock](https://www.lilachbullock.com/meta-leads-center/)
- Third-party claim that leads older than 90 days are gone from Meta (**unverified**). — [LeadsBridge: Leads Center](https://leadsbridge.com/blog/facebook-leads-center/)

### Inferences
- Minimum Sheet schema per lead (inference): `meta_lead_id`, `created_at`, `source` (instant_form/website), `campaign_id`, `adset_id`, `ad_id`, UTM fields, `fbclid`, then per stage a timestamp column (`contacted_at`, `qualified_at`, `booked_at`, `attended_at`, `sold_at`), `lost_reason`, `job_value`, `revenue`, and `capi_sent_<stage>` flags (idempotency: send each stage once).
- Suggested event names (custom, inference): `Lead` (or "Raw lead"), `Contacted`, `Qualified`, `Booked`, `Attended`, `Sold` with `value`/`currency` on Sold. Keep names stable; Meta reads them as stage names.
- Revenue may land beyond 28 days for big jobs; send it anyway for reporting, but optimise on an earlier stage.
- Privacy: hash email/phone (SHA-256 after normalisation) before sending; never send raw PII; for client accounts ensure the client's privacy notice covers sharing data with Meta (inference; legal check needed). For OROVA, this is the "future clients' inbound Meta-lead" lane only.

### Gaps
- Whether Meta caps the number of stages or requires stage events in strict order — not found.
- Revenue/value handling for Conversion Leads events (whether `value` is used in optimisation) — not found.

## 5. Attribution settings 2026 and pitfalls (deduplication, event_id)

### Takeaway
From **12 Jan 2026**, Meta's Ads Insights API no longer returns 7-day-view and 28-day-view attribution data; remaining windows are 1-day click, 7-day click, 28-day click, 1-day engaged view, 1-day view. Deduplicate Pixel + CAPI with matching `event_name` + `event_id` (Pixel `eventID`) within 48 hours. A reported March 2026 "engage-through" reclassification of clicks is **unverified**.

### Cited Findings
- Data for 7d_view and 28d_view windows will no longer be available and returns no data; announced Oct 2025 (blog 2025-10-16 / changes dated 2025-10-13), effective for all API versions **January 12, 2026**. — [Meta Developers blog, 2025-10-16](https://developers.facebook.com/blog/post/2025/10/16/ads-insights-api-metric-availability-updates/); [Meta 2025 out-of-cycle changes](https://developers.facebook.com/docs/marketing-api/out-of-cycle-changes/occ-2025); [Supermetrics](https://docs.supermetrics.com/docs/facebook-ads-new-historical-limitations-attribution-window-and-metric-removals-january-12-2026)
- Surviving windows: 1-day click, 7-day click, 28-day click, 1-day engaged view (video), 1-day view. — [Dataslayer](https://www.dataslayer.ai/blog/meta-ads-attribution-window-removed-january-2026); [PPC Land](https://ppc.land/meta-restricts-attribution-windows-and-data-retention-in-ads-insights-api/)
- Anecdotal: reported conversions fell 10–25% on the day of the change (vendor, **unverified**). — [Conversios](https://www.conversios.io/blog/meta-attribution-window-changes-2026-fix-your-tracking/)
- **Unverified**: a March 2026 redefinition moving likes/saves out of "click" into a fixed 1-day "engage-through" category, and only outbound link clicks qualifying for 7-day click. No official Meta announcement found. — [Conversios](https://www.conversios.io/blog/meta-attribution-window-changes-2026-fix-your-tracking/); [Dataslayer](https://www.dataslayer.ai/blog/meta-attribution-window-update-2025-what-marketers-need-to-know)
- Default recommendation conflict: "7-day click + 1-day view" vs "7-day click + 1-day engage-through + 1-day view". — same sources as above.
- Deduplication: Pixel `eventID` must equal CAPI `event_id`, and event names must match; dedup only within **48 hours** of the first event with that ID; fallback dedup via event_name + fbp/external_id; event_id recommended as primary. — [Meta: Handling duplicate Pixel and CAPI events](https://developers.facebook.com/docs/marketing-api/conversions-api/deduplicate-pixel-and-server-events)

### Inferences
- For local service lead gen, 7-day click (with or without 1-day view) is the sensible default; CRM stage events can arrive days or weeks later, which is why Conversion Leads keys off `lead_id` rather than click windows.
- Common pitfalls (inference from the above): website form firing a Pixel `Lead` and a server `Lead` with different/missing IDs (double counting); a thank-you page reload re-firing `Lead`; sending a CRM stage twice from a Sheet edit (need per-stage "sent" flag); `event_time` set before lead creation (discarded); hashing `lead_id` (rejected); hashing twice (no match).

### Gaps
- Meta's own statement of the current default attribution setting in Ads Manager for Leads campaigns in late 2026 — not found.
- Whether Conversion Leads reporting uses the same attribution windows — not found.
- Full-page verification of everything here was impossible (fetch blocked); developers.facebook.com, stape.io, ppc.land and make.com would need to be allowed in the session network to confirm.
