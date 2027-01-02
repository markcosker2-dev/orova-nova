---
name: orova-client-onboarding-checklist
description: Checklist from signed client to live ads; use with 09-first-client-delivery
type: doc
created: 2027-01-02
status: active
---

# Client onboarding checklist

Detail: [[09-first-client-delivery]] and [[META_ADS_PLAYBOOK]]. One copy per client, kept **outside git** (client data).

**Do not start a live client until** the delivery fixes are deployed and a real test lead, its Drive copy and a delete have passed ([[12-client-rehearsal]]).

## Agreement and money
- [ ] Agreement signed (lawyer-checked), first month paid
- [ ] Client told: month one starts when ads go live, or 14 days after payment if they are slow
- [ ] Ad spend is on the client's own card ($2,000 a month minimum); a single day can reach about $114

## Access (client owns everything)
- [ ] OROVA added as partner, with the ad account **and** Page assigned
- [ ] Leads access granted; lead ads terms accepted by the client
- [ ] Client's Page sends them their own lead notices

## Kick-off call (30 minutes)
- [ ] Counties or towns served; jobs wanted and not wanted; lowest budget worth a visit
- [ ] Who calls leads, on what number, in what hours
- [ ] Average job profit and share of visits that become jobs (break-even)
- [ ] Real job photos and video; license number; claims confirmed in writing
- [ ] Agreed how the client reports replied, booked, showed up, sold and STOP, and by which day each week

## Form and ads
- [ ] Housing category decision written down
- [ ] Higher-intent form with phone verification; no ZIP or address question
- [ ] Notice names the client and OROVA; optional, unticked consent box naming the client
- [ ] Privacy policy link is the client's own and names OROVA
- [ ] Three ads approved by the client

## Nova
- [ ] Client added; Page id, time zone, areas, jobs, budget floor, consent box key and wording version set
- [ ] Job types written as the form words its answers; hot window set if the work is planned further out
- [ ] One test answer per question checked for the right rating; map any question Nova does not read
- [ ] Screenshot of the live form saved with the consent wording version

## If someone asks to be deleted
- [ ] `/lead delete <client> <lead>`, then `yes`
- [ ] Remove their Telegram alert; ask the client to remove them from Meta Leads Center and their own records
- [ ] Open the backup check (`/api/client-engine/backup-check`): it must be clean

## When an agreement ends (within 30 days)
- [ ] Delete all of the client's leads (after the lawyer has set the consent-record rule)
- [ ] Backup check is clean; alerts and downloaded files cleared

## Go live
- [ ] Test lead went from the form to the client's phone, and into Nova or the manual log
- [ ] Test lead shows `[TEST]` or is deleted, so it stays out of the report
- [ ] Opt-out and `/lead delete` tried once on a test lead; its file is gone from `OROVA_CLIENT_LEADS`
- [ ] Mark said yes to this launch and this budget
