const row = (a, b) => `<div class="row"><span>${a}</span><b>${b}</b></div>`;
const step = (t, x) => `<div class="step"><div class="tag">${t}</div><div>${x}</div></div>`;
const blank = '<span class="blank"></span>';

module.exports = {
  pool_february_plan: {
    title: 'The February plan<br>for pool builders',
    sub: 'How to have next summer\'s pools signed before spring.',
    body: `
<section><h2>Count back from swim day (example)</h2>
${row('Family swims: Memorial Day', 'May 31, 2027')}
${row('Build starts (8 weeks)', 'April 5')}
${row('Permits go in (4 weeks)', 'March 8')}
${row('Design starts, they sign (2 weeks)', 'February 22')}
<p class="note" style="margin-top:16px">With a 12-week build, they have to sign by January 25. Angi puts a typical in-ground build at 8 to 12 weeks, and permits can take a week or months. Use your own times.</p></section>
<section><h2>Your plan</h2>
${step('Jan 4–10', 'Count the pools you can finish by May 31. Check your city\'s real permit time and redo the dates. Pick 3 photos of your own pools.')}
${step('Jan 11–17', 'Start one ad in the towns you serve. Ask 3 things: Do you own the home? When do you want to swim? Rough budget?')}
${step('Jan 18 on', 'Reply the same day. Offer two times for a design visit.')}
${step('Feb 8–22', 'Follow up every open quote with your real sign-by date.')}
${step('After that', 'Change the ad to a swim date you can still hit.')}</section>
<div class="card"><h2>Ad first line</h2><p>"Want to swim by Memorial Day? In [Town], the planning starts now."</p></div>`,
    foot: 'Example timeline, not a promise.'
  },

  home_math: {
    title: 'Do the ads pay back<br>on a custom home?',
    sub: 'The math for home builders, with room for your numbers.',
    body: `
<section><h2>Example</h2>
${row('Home price', '$800,000')}
${row('Your margin', '10%')}
${row('Profit on one home', '$80,000')}
${row('Ads: $2,000 a month for 6 months', '$12,000')}
${row('One extra home covers the ads', '6.7 times')}</section>
<div class="dark" style="margin-bottom:34px">Even a full year of ads ($24,000) is covered 3.3 times by one extra home.</div>
<section><h2>Your numbers</h2>
${step('Profit', 'Home price ' + blank + ' × margin ' + blank + ' = ' + blank)}
${step('Ad cost', 'Monthly spend ' + blank + ' × months ' + blank + ' = ' + blank)}
${step('Fees', 'Add what you pay whoever runs the ads: ' + blank)}
${step('Payback', 'Profit ÷ (ad cost + fees) = ' + blank + ' times')}</section>
<div class="card"><h2>Before you count it</h2><p>Only count a home you would not have signed without the ads. Ask every new client where they first heard of you.</p><p>Homes take months to sign, so judge the ads over that whole time.</p></div>`,
    foot: 'Example numbers, not a result.'
  },

  swap_ad: {
    title: 'The replacement-only<br>ad',
    sub: 'For HVAC shops. Copy it, then put your town and your photo in.',
    body: `
<section><h2>Photo</h2><p>Your own crew setting a new unit at a real job. No stock picture.</p></section>
<section class="card"><h2>Ad text</h2><p>Is your AC or heat pump more than 10 years old?</p><p>ENERGY STAR says that's the age to think about replacing it. We replace systems in [Town] and nearby.</p><p>Tell us how old yours is and we'll set a time to look.</p></section>
<section>${row('Headline', 'Old system in [Town]?')}${row('Button', 'Get quote')}</section>
<section><h2>Form questions</h2>
${step('1', 'How old is your system? Under 5 · 5 to 10 · Over 10 · Not sure')}
${step('2', 'Do you own the home?')}
${step('3', 'When do you want it done?')}</section>
<div class="dark">Call "over 10, owns the home, soon" first and talk replacement.</div>
<p class="note" style="margin-top:22px">Meta: if you're not sure the ad counts as Housing, declare the Housing special ad category. It limits age, ZIP and lookalike targeting.</p>`,
    foot: 'Sample ad. Check every line is true for your shop.'
  },

  numbers_sheet: {
    title: 'The five-number<br>sheet',
    sub: 'Judge your ads by jobs, not by cost per inquiry.',
    body: `
<section><h2>The five numbers (example)</h2>
${row('1. Ad spend a month', '$1,500')}
${row('2. Cost per inquiry', '$50')}
${row('3. Inquiries that book a visit', '1 in 5')}
${row('4. Estimates that sign', '1 in 3')}
${row('5. Revenue per job', '$20,000')}</section>
<div class="dark" style="margin-bottom:34px">$1,500 ÷ $50 = 30 inquiries → 6 estimates → 2 jobs → $40,000 in revenue.</div>
<section><h2>Yours</h2>
${step('1', 'Ad spend a month: ' + blank)}
${step('2', 'Cost per inquiry: ' + blank)}
${step('3', 'Visit rate: 1 in ' + blank)}
${step('4', 'Sign rate: 1 in ' + blank)}
${step('5', 'Revenue per job: ' + blank)}</section>
<section class="card"><h2>Work it out</h2><p>Spend ÷ cost per inquiry = inquiries ${blank}</p><p>Inquiries ÷ visit number = estimates ${blank}</p><p>Estimates ÷ sign number = jobs ${blank}</p><p>Jobs × revenue per job = ${blank}</p></section>
<p class="note">This is revenue, not profit. Use your own job value, and count jobs that sign months later.</p>`,
    foot: 'Every number here is an example, not a result.'
  },

  kitchen_math: {
    title: 'Is $90 an inquiry<br>too much?',
    sub: 'The math for kitchen remodelers.',
    body: `
<section><h2>Example</h2>
${row('Kitchen job', '$45,000')}
${row('Your margin', '30%')}
${row('Margin on one job', '$13,500')}
${row('Inquiries that sign', '1 in 15')}
${row('Ad cost to win one job (15 × $90)', '$1,350')}
${row('Left after the ads', '$12,150')}</section>
<div class="dark" style="margin-bottom:34px">At $90 an inquiry, the ads eat the whole margin only if fewer than 1 in 150 sign.</div>
<section><h2>Your numbers</h2>
${step('Margin', 'Job ' + blank + ' × margin ' + blank + ' = ' + blank)}
${step('To win one', 'Cost per inquiry ' + blank + ' × inquiries per signed job ' + blank + ' = ' + blank)}
${step('Left', 'Margin − cost to win = ' + blank)}</section>
<div class="card"><h2>What moves it most</h2><p>Call back fast. Aim for 5 minutes.</p><p>Write down when each inquiry came in and when you called.</p></div>
<p class="note" style="margin-top:22px">Fees for whoever runs the ads and your overhead are not in the example.</p>`,
    foot: 'Example numbers, not a result.'
  },

  form_questions: {
    title: '3 questions for your<br>Facebook form',
    sub: 'For remodelers. Fewer taps-and-forgets, better calls.',
    body: `
<section><h2>Add these three</h2>
${step('1. Project', 'What do you want done?<br>Kitchen · Bathroom · Addition · Something else')}
${step('2. Budget', 'What budget do you have in mind?<br>Under $25k · $25–50k · $50–100k · Over $100k')}
${step('3. Start', 'When do you want to start?<br>Within 3 months · 3–6 months · Later')}</section>
<p class="note" style="margin-bottom:34px">The budget ranges are examples. Set them around your own job sizes.</p>
<section><h2>In Ads Manager</h2>
${step('Step 1', 'Make a new instant form (a live one may not let you edit it).')}
${step('Step 2', 'Under form type, pick "Higher intent". It adds a review step before they send.')}
${step('Step 3', 'Add the three questions as multiple choice.')}
${step('Step 4', 'Swap the new form into your ad and send yourself a test.')}</section>
<div class="dark">Call first: answered all 3, budget fits, starts within 3 months.</div>`,
    foot: 'Menu names can change in Ads Manager.'
  },

  slow_month_plan: {
    title: 'The slow-month<br>plan',
    sub: 'For HVAC shops. July fills itself. April doesn\'t.',
    body: `
<section><h2>Pick the month</h2><p>Open last year's job list and find your emptiest month. The example below is April, so change the dates to fit yours.</p></section>
<section><h2>The plan</h2>
${step('Early March', 'Start one ad to homeowners in the towns you serve. One offer, one photo of your own work.')}
${step('In the form', 'Ask: How old is your system? When do you want it done?')}
${step('Mid March', 'Message past customers who agreed to hear from you and have a system over 10 years old.')}
${step('Every day', 'Call "old system, wants it soon" first. Offer two times.')}
${step('Everyone else', 'Note the month they gave and contact them then, if they said yes to that.')}
${step('End of April', 'Count inquiries, visits, jobs and spend. Keep what booked jobs.')}</section>
<section class="card"><h2>Ad first line</h2><p>"Is your AC older than 10 years? [Town], book a check before the heat."</p></section>
<p class="note">Declare Meta's Housing special ad category if you're not sure whether it applies.</p>`,
    foot: 'A plan to try, not a promised result.'
  }
};
