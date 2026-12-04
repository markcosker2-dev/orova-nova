# Missed-leads cost calculator (lead magnet, draft v1)

Status: **draft, 4 Dec 2026. Not published, not scheduled.** Mark approves hosting, the Reel and every post.

## What's here

| File | What it is |
| --- | --- |
| `index.html` | The interactive calculator. One self-contained page, no scripts from outside, no tracking, nothing saved or sent. Works on a phone. |
| `worksheet.html` | Printable version of the same math (five lines, fill in by hand). |
| `../OROVA_missed_leads_cost_worksheet.pdf` | The worksheet as a one-page PDF. Can be DMed today with no hosting, like the CHECKLIST and TEXTS PDFs. |

## The math (all in `index.html`)

- leads a month × % missed or too late = leads gone cold
- leads gone cold × close rate when you answer fast = jobs lost a month
- jobs lost × average job value = revenue lost a month; × 12 = a year
- "half-case" line: the yearly figure ÷ 2, because not every cold lead would have booked

It says on the page that this is revenue, not profit. The starting values (30 leads, 25%, 30%, $1,500) are **placeholders, not industry data**, and the page says so. No outside statistics are quoted anywhere.

## Comment keyword

**LEAK** → Mark DMs the calculator link (or the PDF until the link is live).

DM reply Mark can paste (by hand, to people who commented LEAK):

> Hey [first name], here's the missed-leads calculator: [link]. Put your own numbers in, it takes about a minute. Happy to look at what you get if you want a second opinion. Mark, OROVA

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
