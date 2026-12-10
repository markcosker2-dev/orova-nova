# Missed-calls cost calculator (lead magnet, v3)

Status: **v3, 10 Dec 2026.** Rebuilt around missed calls a week so the example matches the roofing reel ($9,000 x 25% = $2,250 a call; 2 a week x 50 weeks = $225,000 revenue). Hosted as Mark's private Claude artifact (https://claude.ai/artifact/4EssURishjqv7oV5FQDRqW); Mark shares it from the page's Share menu. OROVA branding only, no green, no personal name. Mark approves every post.

## What's here

| File | What it is |
| --- | --- |
| `index.html` | The interactive calculator. One self-contained page, no scripts from outside, no tracking, nothing saved or sent. Works on a phone. |
| `worksheet.html` | Printable version of the same math (five lines, fill in by hand). |
| `../OROVA_missed_leads_cost_worksheet.pdf` | The worksheet as a one-page PDF. Can be DMed today with no hosting, like the CHECKLIST and TEXTS PDFs. |

## The math (all in `index.html`)

- average job × close rate = what one missed call is worth
- missed calls a week × weeks a year these calls come in = missed calls a year
- the two multiplied = revenue lost a year; × margin = profit in that work
- "half-case" line: the yearly figure ÷ 2, because not every missed caller would have booked

It says on the page that this is revenue, not profit. The starting values (2 calls a week, 25%, $9,000, 50 weeks, 30% margin) are the roofing reel's example, and the page says so. $9,000 is the low end of a 2026 Seattle-area price range; the rest are assumptions. No outside statistics are quoted anywhere.

## Comment keyword

**LEAK** → Mark DMs the calculator link (or the PDF until the link is live).

DM reply Mark can paste (by hand, to people who commented LEAK):

> See /mnt/project-files/directive-test/lead-magnets/dm-replies.md (10 Dec) for the current DM text for LEAK, CHECKLIST and TEXTS.

## Reel script (draft, needs the orova-reels pipeline before render)

Human score 62.5 (`ig-human/detect.py`), 32.7s against a 35s target, last line loops on "cold". Beats 4, 6 and 9 run past 4s, so split them or change the shot at render.

1. Hook: 30 leads a month. How many went cold?
2. Lock-in: Most shops never count.
3. Body 1: Say 1 in 4 hears back the next day.
4. Aha 1: That's 7 or 8 people who wanted a quote. By 9am they'd called someone else.
5. Rehook: Here's the part nobody adds up.
6. Body 2: Close 3 in 10 of those and it's over 2 jobs a month.
7. Aha 2: At $1,500 a job, that's $40,500 a year.
8. Honesty line: Those are my example numbers. Yours could be higher or lower.
9. CTA: So run yours. Comment LEAK and I'll DM you the free calculator.
10. Loop: Find out what cold is costing you.

Other hooks considered: "What did last month's slow replies cost you?", "Do this math before you buy more leads."

## Caption (draft, human score 86.5)

```
Most shops know their close rate. Very few know how many leads heard back too late.

Run it once with your own numbers. 30 leads a month, 1 in 4 answered the next day, 3 in 10 closed, $1,500 a job: that example comes to $40,500 a year. Yours could be more or less.

It's revenue, not profit, and not every cold lead would have booked. That's why the calculator shows the half-case too.

Comment LEAK and I'll DM you the free calculator.

#HVAC #Contractors #Roofing #SmallBusiness
```

## Hosting (Mark decides)

Needs a free public link. Options, all $0: a published Claude artifact page, GitHub Pages on this public repo, or a `/calculator` route on Nova (that one needs a deploy). Until then, DM the PDF.
