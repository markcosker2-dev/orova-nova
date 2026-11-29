// Style packs (fluid, code, devkit, objects, world, social, workshop, showcase, flow, flood): the scenes of the reels
// these styles came from, spliced into beats.js before place() by beatreel.py, so they share its helpers (tl, B, esc, vis,
// on, $). Each scene keeps its original internal name; STYLE_SCENES below gives it the plain name scripts use.
// "swap" (top level of the script) rewrites fixed text: place() swaps the built text, SWAP() the text typed in later.
const SWAP = (x) => { if (!R.swap || typeof x !== 'string') return x; for (const [a, b] of Object.entries(R.swap)) x = x.split(a).join(b); return x; };
// ---------- scenes v11: the reference look (20 explainer reels, Nov 2026) in kit colours.
// What they do: one card at a time that swoops in tilted and settles; headlines in condensed caps whose words
// slam in big and shrink into place on the spoken word; red number squares, red pill tags, red rings and
// underlines that draw on the word; checklists that tick; cursors that drag and click; stamps; a chip row that
// tracks progress; halftone shadows. Spliced into beats.js before place() by beatreel.py.
const V11 = {
  slam: (el, t, big) => { tl.fromTo(el, { scale: big || 1.6, opacity: 0, filter: 'blur(10px)' }, { scale: 1, opacity: 1, filter: 'blur(0px)', duration: .5, ease: 'expo.out', immediateRender: true }, t); },
  head: (words, red) => `<div class="rfh">${(red != null ? `<i class="rfn">${esc(red)}</i>` : '')}${words.map(w => `<b class="rfw${w.red ? ' r' : ''}">${esc(w.w)}</b>`).join('')}</div>`,
  headAnim: (e, words) => e.querySelectorAll('.rfw').forEach((s, k) => V11.slam(s, words[k].at)),
  ring: (el, t) => { const p = el.querySelector('ellipse, path'); tl.fromTo(p, { strokeDashoffset: 1 }, { strokeDashoffset: 0, duration: .55, ease: 'power2.inOut', immediateRender: true }, t); },
  // a hand-drawn loop sized in real pixels (a stretched viewBox made the dash and the stroke uneven)
  ringSvg: (cls, st, w, h) => { w = w || 100; h = h || 60; const cx = w / 2, cy = h / 2, rx = w / 2 - 7, ry = h / 2 - 7, pts = [];
    for (let i = 0; i <= 64; i++) { const a = -Math.PI * .62 + i / 64 * Math.PI * 2.18, k = 1 + .035 * Math.sin(a * 3) + (i > 52 ? .05 * (i - 52) / 12 : 0);
      pts.push(`${(cx + Math.cos(a) * rx * k).toFixed(1)} ${(cy + Math.sin(a) * ry * k).toFixed(1)}`); }
    return `<svg class="rfring ${cls || ''}" ${st ? `style="${st}"` : ''} viewBox="0 0 ${w} ${h}"><path pathLength="1" d="M${pts.join(' L')}"/></svg>`; },
  pop: (el, t, from) => tl.fromTo(el, Object.assign({ scale: .55, opacity: 0, filter: 'blur(6px)' }, from || {}), { scale: 1, opacity: 1, x: 0, y: 0, rotation: 0, filter: 'blur(0px)', duration: .5, ease: 'back.out(1.4)', immediateRender: true }, t),
  cursor: '<svg viewBox="0 0 24 24"><path d="M4 2l15 11-6.5 1.2L16 21l-3 1.4-3.4-6.8L4 20z" fill="#f2f1ee" stroke="#0b0b0b" stroke-width="1.4" stroke-linejoin="round"/></svg>',
  bug: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round"><path d="M8 9h8v7a4 4 0 0 1-8 0zM9 9a3 3 0 0 1 6 0M12 12v8M3 13h5M16 13h5M4 8l4 2M20 8l-4 2M4 19l4-2M20 19l-4-2"/></svg>',
  ck: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="3.6" stroke-linecap="round" stroke-linejoin="round"><path d="M5 12.5l4.5 4.5L19 7.5"/></svg>',
};
Object.assign(B, {
  // a phone running "your app": bugs pop onto it, then a lens sweeps over and rings each one
  rfphone: (o, e, t) => { e.className += ' rfph';
    const bugs = o.bugs || [];
    e.innerHTML = `<div class="rfps hs"><div class="rfpi"><i class="isl"></i><div class="rfpt"><b>${esc(o.app || 'shop')}</b><span></span></div>
      <div class="rfhero"></div><div class="rfrow"><i></i><u></u><u class="s"></u></div><div class="rfrow"><i></i><u></u><u class="s"></u></div><div class="rfrow"><i></i><u></u><u class="s"></u></div>
      <div class="rfbtn">Checkout</div></div>${bugs.map(b => `<div class="rfbug" style="left:${b.x}px;top:${b.y}px">${V11.bug}${V11.ringSvg('', '', 164, 164)}</div>`).join('')}</div>
      <div class="rflens"><i></i></div><div class="rftag">${esc(o.tag || 'your app')}</div>`;
    e.querySelectorAll('.rfbug').forEach((b, k) => { V11.pop(b, bugs[k].at, { rotation: -40 }); tl.to(b, { rotation: 6, duration: .3, yoyo: true, repeat: 1, ease: 'sine.inOut' }, bugs[k].at + .45); });
    V11.pop(e.querySelector('.rftag'), o.tagAt ?? t + .6, { rotation: -10 });
    const lens = e.querySelector('.rflens'), f = (o.findAt ?? t + 1.4) - .1; vis(lens, f - .45);
    tl.fromTo(lens, { x: 520, y: 760, scale: .7, opacity: 0 }, { x: bugs[0].x - 60, y: bugs[0].y - 40, scale: 1, opacity: 1, duration: .45, ease: 'power3.out', immediateRender: true }, f - .45);
    bugs.forEach((b, k) => { const a = f + k * .2; if (k) tl.to(lens, { x: b.x - 60, y: b.y - 40, duration: .2, ease: 'sine.inOut' }, a - .2);
      V11.ring(e.querySelectorAll('.rfbug')[k], a); }); },

  // a headline card: number square + slam words, then a list of bugs that get struck and ticked
  rffix: (o, e, t) => { e.className += ' rfcard hs'; e.style.width = (o.w || 900) + 'px';
    e.innerHTML = V11.head(o.hw, o.num) + `<div class="rfdiv"></div>` + o.rows.map(r => `<div class="rflr"><span class="ic">${V11.bug}</span><span class="ok">${V11.ck}</span><b>${esc(r.t)}</b><s></s><em>fixed</em></div>`).join('');
    V11.headAnim(e, o.hw);
    e.querySelectorAll('.rflr').forEach((r, k) => { const a = o.rows[k].at; tl.fromTo(r, { y: 30, opacity: 0 }, { y: 0, opacity: 1, duration: .5, ease: 'expo.out', immediateRender: true }, t + .1 + k * .08);
      const f = o.rows[k].fix; tl.fromTo(r.querySelector('s'), { scaleX: 0 }, { scaleX: 1, duration: .35, ease: 'power2.inOut', transformOrigin: '0 50%', immediateRender: true }, f);
      vis(r.querySelector('.ic'), 0, f + .1); vis(r.querySelector('.ok'), f + .1); V11.pop(r.querySelector('.ok'), f + .1); V11.pop(r.querySelector('em'), f + .16, { x: 30 }); on(r, f + .1); }); },

  // a real clip in a framed card; rings, stickers and a date chip land on their words
  rshot: (o, e, t) => { e.className += ' rfshot'; e.style.width = (o.w || 920) + 'px';
    e.innerHTML = `<div class="rfsb hs"><div class="rfbar"><i></i><i></i><i></i><span>${esc(o.label || '')}</span></div><div class="rfvb" style="height:${o.h || 520}px"></div>
      ${(o.rings || []).map(r => V11.ringSvg('', `left:${r.x}px;top:${r.y}px;width:${r.w}px;height:${r.h}px`, r.w, r.h)).join('')}</div>
      ${(o.tags || []).map(g => `<div class="rfst${g.red ? ' r' : ''}" style="${g.pos}">${esc(g.text)}</div>`).join('')}
      ${o.date ? `<div class="rfdate" style="${o.date.pos}"><small>${esc(o.date.m)}</small><b>${esc(o.date.d)}</b></div>` : ''}`;
    let v = document.getElementById(o.vid); if (v) { v.style.cssText = 'width:100%;height:100%;display:block;object-fit:cover'; e.querySelector('.rfvb').appendChild(v); }
    if (!v && o.img) { e.querySelector('.rfvb').innerHTML = `<img src="${o.img}" style="width:100%;height:100%;display:block;object-fit:cover;object-position:${o.imgPos || '50% 0'}">`; v = e.querySelector('.rfvb img'); }   // a real screenshot instead of a clip
    if (o.logos) { const r = document.createElement('div'); r.className = 'rflg'; r.innerHTML = o.logos.map(l => `<i>${l.svg || `<img src="${l.img}">`}</i>`).join(''); e.appendChild(r);
      r.querySelectorAll('i').forEach((x, k) => V11.pop(x, o.logos[k].at, { y: 30 })); }
    e.querySelectorAll('.rfring').forEach((r, k) => V11.ring(r, o.rings[k].at));
    e.querySelectorAll('.rfst').forEach((s, k) => { const g = o.tags[k]; tl.fromTo(s, { scale: 1.35, opacity: 0, rotation: (g.rot || -6) - 6, filter: 'blur(8px)' }, { scale: 1, opacity: 1, rotation: g.rot || -6, filter: 'blur(0px)', duration: .55, ease: 'expo.out', immediateRender: true }, g.at); });
    const d = e.querySelector('.rfdate'); if (d) { tl.fromTo(d, { y: -140, rotation: 20, opacity: 0 }, { y: 0, rotation: o.date.rot ?? 8, opacity: 1, duration: .65, ease: 'back.out(1.3)', immediateRender: true }, o.date.at); }
    if (o.push !== false && v) tl.fromTo(v, { scale: 1 }, { scale: 1.06, duration: Math.max(.6, (o.until ?? t + 2) - t), ease: 'none', immediateRender: false }, t); },

  // always-on monitor: LIVE dot, a heartbeat line that keeps running, metric chips landing on words
  rfmon: (o, e, t) => { e.className += ' rfmon hs';
    const P = 'M0 150 H120 L140 150 L160 90 L180 210 L200 40 L220 150 H360 L380 150 L400 100 L420 200 L440 60 L460 150 H600 L620 150 L640 90 L660 210 L680 40 L700 150 H840 L860 150 L880 100 L900 200 L920 60 L940 150 H1080 L1100 150 L1120 90 L1140 210 L1160 40 L1180 150 H1320 L1340 150 L1360 100 L1380 200 L1400 60 L1420 150 H1600';
    e.innerHTML = `<div class="rfmt"><i class="dot"></i><b>LIVE</b><span>${esc(o.url || 'yourapp.com')}</span><em>${esc(o.badge || 'watching')}</em></div>
      ${V11.head(o.hw)}<div class="rfecg"><svg viewBox="0 0 800 260" preserveAspectRatio="none"><g class="sc"><path class="egl" d="${P}"/><path class="ln" d="${P}"/></g></svg><i class="fade"></i></div>
      <div class="rfchips">${o.chips.map(c => `<div class="rfchip${c.red ? ' r' : ''}"><small>${esc(c.k)}</small><b>${esc(c.v)}</b></div>`).join('')}</div>`;
    V11.headAnim(e, o.hw);
    const u = o.until ?? t + 2; tl.fromTo(e.querySelector('.sc'), { x: 0 }, { x: -560, duration: u - t, ease: 'none', immediateRender: true }, t);
    tl.fromTo(e.querySelector('.ln'), { strokeDashoffset: 2600 }, { strokeDashoffset: 0, duration: .9, ease: 'power1.out', immediateRender: true }, t + .1);
    const dot = e.querySelector('.dot'); for (let a = t; a < u; a += .6) tl.fromTo(dot, { opacity: 1 }, { opacity: .25, duration: .3, yoyo: true, repeat: 1, immediateRender: false }, a);
    e.querySelectorAll('.rfchip').forEach((c, k) => V11.pop(c, o.chips[k].at, { y: 40 }));
    V11.pop(e.querySelector('.rfmt em'), o.badgeAt ?? t + .3, { x: 40 }); },

  // drag the repo into Stitch Loop: a cursor grabs the GitHub card and drops it in the dashed zone
  rfdrag: (o, e, t) => { e.className += ' rfdrag';
    e.innerHTML = `<div class="rfzone"><div class="zi">${o.zoneSvg || ''}</div><b>${esc(o.zone || 'Stitch Loop')}</b><span>drop a repo here</span><div class="ok">${V11.ck} Connected</div></div>
      <div class="rfrepo"><div class="rrh">${o.svg || ''}<b>${esc(o.repo || 'acme / shop')}</b></div><div class="rm"><span>● TypeScript</span><span>★ ${esc(o.stars || '128')}</span><span>main</span></div></div>
      <div class="rfcur">${V11.cursor}</div>`;
    const card = e.querySelector('.rfrepo'), cur = e.querySelector('.rfcur'), g = o.grabAt ?? t + .3, d = o.dropAt ?? t + .9;
    tl.fromTo(card, { y: -60, rotation: -6, opacity: 0, scale: .94 }, { y: 0, rotation: -3, opacity: 1, scale: 1, duration: .5, ease: 'expo.out', immediateRender: true }, t);
    tl.fromTo(cur, { x: 420, y: 260, opacity: 0 }, { x: 120, y: 60, opacity: 1, duration: g - t, ease: 'power3.out', immediateRender: true }, t);
    tl.to(card, { scale: 1.04, rotation: 1, duration: .18, ease: 'power2.out' }, g);
    tl.to(card, { y: 470, duration: d - g - .05, ease: 'power3.inOut' }, g + .08); tl.to(cur, { y: 530, duration: d - g - .05, ease: 'power3.inOut' }, g + .08);
    tl.to(card, { scale: .6, opacity: 0, duration: .3, ease: 'power2.in' }, d);
    tl.to(cur, { opacity: 0, duration: .15 }, d + .1);
    on(e.querySelector('.rfzone'), d + .05);
    tl.fromTo(e.querySelector('.rfzone'), { scale: 1 }, { scale: 1.03, duration: .22, yoyo: true, repeat: 1, ease: 'sine.inOut', immediateRender: false }, d + .05);
    V11.pop(e.querySelector('.rfzone .ok'), d + .15, { y: 30 }); },

  // numbered findings: three panels swap in place on their words, a chip row below tracks 1 2 3
  rfsteps: (o, e, t) => { e.className += ' rfsteps';
    const P = o.panels;
    e.innerHTML = `<div class="rfpan hs">${P.map((p, k) => `<div class="rfcard rp k${k}">${V11.head(p.hw, k + 1)}<div class="rfdiv"></div><div class="rfbody b-${p.kind}"></div></div>`).join('')}</div>
      <div class="rfnums">${P.map((p, k) => `<div class="rfnc"><i>${k + 1}</i><span>${esc(p.chip)}</span><u>${V11.ck}</u></div>`).join('')}</div>`;
    const pans = e.querySelectorAll('.rp'), chips = e.querySelectorAll('.rfnc');
    P.forEach((p, k) => { const a = p.at, z = k + 1 < P.length ? P[k + 1].at : (o.until ?? a + 1.5), pn = pans[k], body = pn.querySelector('.rfbody');
      vis(pn, a, k + 1 < P.length ? z + .2 : null);
      tl.fromTo(pn, { x: k ? 150 : 0, y: k ? 0 : 90, scale: .95, opacity: 0, filter: 'blur(10px)' }, { x: 0, y: 0, scale: 1, opacity: 1, filter: 'blur(0px)', duration: .6, ease: 'expo.out', immediateRender: true }, a);
      if (k + 1 < P.length) tl.to(pn, { x: -150, scale: .95, opacity: 0, filter: 'blur(10px)', duration: .35, ease: 'power2.in' }, z - .12);
      V11.headAnim(pn, p.hw);
      tl.set(chips[k], { attr: { 'data-on': 0 } }, 0); tl.set(chips[k], { attr: { 'data-on': 1 } }, a); V11.pop(chips[k], a, { y: 30 }); if (k + 1 < P.length) tl.set(chips[k], { attr: { 'data-on': 2 } }, z);
      if (p.kind === 'bugs') { body.innerHTML = `<div class="rfcode">${[70, 52, 84, 40, 66, 58, 76].map((w, j) => `<div class="rcl"><small>${j + 12}</small><u style="width:${w}%"></u></div>`).join('')}${p.pins.map(q => `<div class="rfpin" style="top:${q.y}px;left:${q.x}%">${V11.bug}</div>`).join('')}</div><div class="rfbig"><b>0</b><span>${esc(p.unit || 'found')}</span></div>`;
        body.querySelectorAll('.rfpin').forEach((q, j) => V11.pop(q, p.pins[j].at, { rotation: -30 }));
        const b = body.querySelector('.rfbig b'), v = { x: 0 }; tl.to(v, { x: p.value, duration: .7, ease: 'power2.out', onUpdate: () => { b.textContent = Math.round(v.x); } }, p.countAt); }
      if (p.kind === 'gauge') { body.innerHTML = `<div class="rfg"><svg viewBox="0 0 400 230"><path class="rtr" d="M40 210 A160 160 0 0 1 360 210"/><path class="gz" d="M40 210 A160 160 0 0 1 152 58"/><path class="oz" d="M152 58 A160 160 0 0 1 280 70"/><path class="rz" d="M280 70 A160 160 0 0 1 360 210"/></svg><i class="rnd"></i><em></em></div><div class="rfbig"><b>0</b><span>${esc(p.unit)}</span><small>${esc(p.sub || '')}</small></div>`;
        tl.fromTo(body.querySelector('.rnd'), { rotation: -80 }, { rotation: 62, duration: .9, ease: 'power3.out', immediateRender: true }, p.countAt);
        const b = body.querySelector('.rfbig b'), v = { x: 0 }; tl.to(v, { x: p.value, duration: .7, ease: 'power2.out', onUpdate: () => { b.textContent = Math.round(v.x); } }, p.countAt);
        on(body.querySelector('.rfbig'), p.countAt + .55); }
      if (p.kind === 'ideas') { body.innerHTML = `<div class="rfideas">${p.ideas.map(q => `<div class="rfi"><span>${q.svg || ''}</span><b>${esc(q.t)}</b><em>+</em></div>`).join('')}</div><div class="rfbig"><b>+${p.value}</b><span>${esc(p.unit)}</span></div>`;
        body.querySelectorAll('.rfi').forEach((q, j) => tl.fromTo(q, { x: 80, opacity: 0 }, { x: 0, opacity: 1, duration: .5, ease: 'expo.out', immediateRender: true }, p.ideas[j].at));
        V11.pop(body.querySelector('.rfbig'), p.countAt); }
    }); },

  // giant stacked words for a turn in the story (on the red page)
  rfslam: (o, e, t) => { e.className += ' rfslam';
    e.innerHTML = o.lines.map(l => `<div class="rsl ${l.cls || ''}">${esc(l.t)}</div>`).join('') + `<svg class="rfbr" viewBox="-100 -100 200 200">${Array.from({ length: 14 }, (_, i) => { const a = i / 14 * Math.PI * 2; return `<line x1="${(Math.cos(a) * 62).toFixed(1)}" y1="${(Math.sin(a) * 62).toFixed(1)}" x2="${(Math.cos(a) * 92).toFixed(1)}" y2="${(Math.sin(a) * 92).toFixed(1)}"/>`; }).join('')}</svg>`;
    e.querySelectorAll('.rsl').forEach((s, k) => V11.slam(s, o.lines[k].at, 1.5));
    const br = e.querySelector('.rfbr'), b = o.burstAt ?? o.lines[o.lines.length - 1].at; vis(br, b, b + .5);
    tl.fromTo(br, { scale: .7, opacity: 1 }, { scale: 1.25, opacity: 0, duration: .6, ease: 'power2.out', immediateRender: false }, b); },

  // a code editor writing the fix: removed line struck red, new lines typed in green, a pill and an underline
  rfcode: (o, e, t) => { e.className += ' rfed hs';
    e.innerHTML = `<div class="rfeb"><i></i><i></i><i></i><b>${esc(o.file)}</b><em><i class="dot"></i>${esc(o.tag || 'Loop is writing')}</em></div><div class="rfel">${o.lines.map((l, k) => `<div class="rel ${l.k || ''}"><small>${k + 40}</small><span class="rmk">${l.k === 'add' ? '+' : l.k === 'del' ? '−' : ''}</span><code data-t="${esc(l.t)}"></code></div>`).join('')}
      <svg class="rful" viewBox="0 0 600 20" preserveAspectRatio="none"><path pathLength="1" d="M2 12 C150 4 300 18 598 8"/></svg><div class="rfpill">${esc(o.pill || 'written by Loop')}</div></div>`;
    const els = e.querySelectorAll('.rel'); let at = o.typeAt;
    o.lines.forEach((l, k) => { const c = els[k].querySelector('code');
      if (!l.k || l.k === 'del') { c.textContent = l.t; if (l.k === 'del') on(els[k], o.delAt); return; }
      const v = { n: 0 }, d = Math.max(.12, l.t.length * (o.cps || .018)); vis(els[k], at);
      tl.to(v, { n: l.t.length, duration: d, ease: 'none', onUpdate: () => { c.textContent = l.t.slice(0, Math.round(v.n)); } }, at); at += d + .03; });
    const ul = e.querySelector('.rful path'); tl.fromTo(ul, { strokeDashoffset: 1 }, { strokeDashoffset: 0, duration: .5, ease: 'power2.inOut', immediateRender: true }, o.pillAt - .1);
    V11.pop(e.querySelector('.rfpill'), o.pillAt, { rotation: -12 });
    const dot = e.querySelector('.rfeb .dot'); for (let a = t; a < (o.until ?? t + 2); a += .5) tl.fromTo(dot, { opacity: 1 }, { opacity: .2, duration: .25, yoyo: true, repeat: 1, immediateRender: false }, a); },

  // a GitHub pull request card: title slams in, checks tick, a "for you" pill points at the author
  rfpr: (o, e, t) => { e.className += ' rfcard rfpr hs'; e.style.width = '920px';
    e.innerHTML = `<div class="rph">${o.svg || ''}<span>${esc(o.repo)}</span><em>#${esc(o.n)}</em></div>${V11.head(o.hw)}
      <div class="rpm"><span class="op">${o.prSvg || ''} Open</span><span class="rpa">+${o.add}</span><span class="rpd">−${o.del}</span><span class="by"><i>${o.loopSvg || ''}</i>${esc(o.by || 'stitch-loop')}</span></div>
      <div class="rfdiv"></div>${o.checks.map(c => `<div class="rpc"><i>${V11.ck}</i><b>${esc(c.t)}</b><small>${esc(c.s || '')}</small></div>`).join('')}
      <div class="rfpill rpp">${esc(o.pill || 'for you')}</div>${V11.ringSvg('rpr', '', 300, 90)}`;
    V11.headAnim(e, o.hw);
    V11.pop(e.querySelector('.op'), o.openAt ?? t + .2, { x: -30 });
    e.querySelectorAll('.rpc').forEach((c, k) => { const a = o.checks[k].at; tl.fromTo(c, { opacity: 0, y: 24 }, { opacity: 1, y: 0, duration: .45, ease: 'expo.out', immediateRender: true }, a - .25); on(c, a); V11.pop(c.querySelector('i'), a); });
    V11.pop(e.querySelector('.rpp'), o.pillAt, { rotation: 20 }); V11.ring(e.querySelector('.rpr'), o.pillAt - .08); },

  // your part: a checklist that ticks on "review" and "approve", then the merge button gets clicked
  rfreview: (o, e, t) => { e.className += ' rfcard rfrev hs'; e.style.width = '880px';
    e.innerHTML = V11.head(o.hw) + `<div class="rfdiv"></div>${o.items.map(c => `<div class="rvi"><i>${V11.ck}</i><b>${esc(c.t)}</b><small>${esc(c.s || '')}</small></div>`).join('')}
      <div class="rvb"><span class="a">${o.mergeSvg || ''} Merge pull request</span><span class="m">${o.mergedSvg || ''} Merged</span></div><div class="rfcur">${V11.cursor}</div><div class="rfburst"></div>`;
    V11.headAnim(e, o.hw);
    e.querySelectorAll('.rvi').forEach((c, k) => { const a = o.items[k].at; on(c, a); V11.pop(c.querySelector('i'), a, { rotation: -30 }); });
    const cur = e.querySelector('.rfcur'), btn = e.querySelector('.rvb'), c = o.clickAt;
    tl.fromTo(cur, { x: 300, y: 220, opacity: 0 }, { x: 0, y: 0, opacity: 1, duration: .6, ease: 'power3.inOut', immediateRender: true }, c - .62);
    tl.fromTo(btn, { scale: 1 }, { scale: .96, duration: .1, yoyo: true, repeat: 1, ease: 'sine.inOut', immediateRender: false }, c);
    on(btn, c + .08);
    const bu = e.querySelector('.rfburst'); vis(bu, c + .08, c + .6); tl.fromTo(bu, { scale: .3, opacity: 1 }, { scale: 1.4, opacity: 0, duration: .5, ease: 'power2.out', immediateRender: false }, c + .08);
    tl.to(cur, { opacity: 0, duration: .3 }, c + .5); },

  // a job post: the AI developer role lands on its word, then HIRED
  rfjob: (o, e, t) => { e.className += ' rfcard rfjob hs'; e.style.width = '880px';
    e.innerHTML = `<div class="rjt"><b>JOB POST</b><span>${esc(o.org)}</span><em><i></i>OPEN</em></div>
      <div class="rjr"><small>ROLE</small><div class="rjv">${o.role.map(w => `<b class="rfw${w.red ? ' r' : ''}">${esc(w.w)}</b>`).join('')}</div></div>
      ${o.rows.map(r => `<div class="rjk"><small>${esc(r.k)}</small><b>${esc(r.v)}</b></div>`).join('')}
      <div class="rjs">${o.skills.map(s => `<span>${esc(s)}</span>`).join('')}</div><div class="rjst">HIRED</div>`;
    e.querySelectorAll('.rjv .rfw').forEach((s, k) => V11.slam(s, o.role[k].at));
    e.querySelectorAll('.rjk').forEach((r, k) => tl.fromTo(r, { opacity: 0, y: 24 }, { opacity: 1, y: 0, duration: .45, ease: 'expo.out', immediateRender: true }, o.rows[k].at));
    e.querySelectorAll('.rjs span').forEach((s, k) => V11.pop(s, o.skillsAt + k * .08, { y: 20 }));
    const s = e.querySelector('.rjst'); vis(s, o.hireAt); tl.fromTo(s, { scale: 1.6, opacity: 0, rotation: -18, filter: 'blur(8px)' }, { scale: 1, opacity: 1, rotation: -10, filter: 'blur(0px)', duration: .45, ease: 'back.out(1.5)', immediateRender: false }, o.hireAt); },

  // still improving after launch: the line climbs to the LAUNCH flag, the flag plants, the line keeps going
  rfgrow: (o, e, t) => { e.className += ' rfcard rfgrow hs'; e.style.width = '900px';
    const A = 'M30 330 C90 320 140 300 190 285 S290 250 340 240', Bp = 'M340 240 C400 225 430 190 480 170 S560 120 600 105 S690 60 760 30';
    e.innerHTML = V11.head(o.hw) + `<div class="rfdiv"></div><div class="rgc"><svg viewBox="0 0 790 360"><path class="rgd" d="M30 90 H770 M30 180 H770 M30 270 H770"/><path class="rga" pathLength="1" d="${A}"/><path class="rgb2" pathLength="1" d="${Bp}"/></svg>
      <div class="rgf"><i></i><b>${esc(o.flag || 'LAUNCH')}</b></div><div class="rgy">${esc(o.y || 'app quality')}</div>
      ${(o.notes || []).map((n, k) => `<div class="rgn" style="left:${[430, 560, 680][k]}px;top:${[170, 95, 25][k]}px">${esc(n.t)}</div>`).join('')}</div><div class="rfpill rgp">${esc(o.pill || 'still improving')}</div>`;
    V11.headAnim(e, o.hw);
    tl.fromTo(e.querySelector('.rga'), { strokeDashoffset: 1 }, { strokeDashoffset: 0, duration: o.flagAt - t - .05, ease: 'power1.inOut', immediateRender: true }, t + .05);
    const f = e.querySelector('.rgf'); tl.fromTo(f, { y: -120, opacity: 0 }, { y: 0, opacity: 1, duration: .55, ease: 'back.out(1.6)', immediateRender: true }, o.flagAt - .25);
    tl.fromTo(e.querySelector('.rgb2'), { strokeDashoffset: 1 }, { strokeDashoffset: 0, duration: .9, ease: 'power2.out', immediateRender: true }, o.flagAt + .1);
    e.querySelectorAll('.rgn').forEach((n, k) => V11.pop(n, o.notes[k].at, { y: 20 }));
    V11.pop(e.querySelector('.rgp'), o.pillAt, { rotation: -14 }); },

  // share: a reel in a share sheet, the dev friend gets picked, Send (the presenter stands bottom-right)
  rfshare: (o, e, t) => { e.className += ' rfshare';
    e.innerHTML = `<div class="rfss"><div class="rsh"><img src="${o.thumb}"><div><b>${esc(o.title || 'This reel')}</b><span>${esc(o.handle || '@yourname')}</span></div></div>
      <div class="rsp">${o.people.map(p => `<div class="rsq${p.pick ? ' pk' : ''}"><i><img src="${p.av}"></i><span>${esc(p.n)}</span><u>${V11.ck}</u></div>`).join('')}</div>
      <div class="rsb"><span class="a">Send</span><span class="m">Sent ${V11.ck}</span></div></div>`;
    tl.fromTo(e.querySelector('.rfss'), { y: 140, scale: .95, opacity: 0, filter: 'blur(10px)' }, { y: 0, scale: 1, opacity: 1, filter: 'blur(0px)', duration: .7, ease: 'expo.out', immediateRender: true }, t);
    e.querySelectorAll('.rsq').forEach((p, k) => V11.pop(p, t + .2 + k * .07, { y: 30 }));
    const pk = e.querySelector('.rsq.pk'); on(pk, o.pickAt); V11.pop(pk.querySelector('u'), o.pickAt);
    tl.fromTo(pk, { scale: 1 }, { scale: 1.1, duration: .2, yoyo: true, repeat: 1, ease: 'sine.inOut', immediateRender: false }, o.pickAt);
    const b = e.querySelector('.rsb'); on(b, o.sendAt);
    tl.fromTo(b, { scale: 1 }, { scale: .96, duration: .1, yoyo: true, repeat: 1, ease: 'sine.inOut', immediateRender: false }, o.sendAt); },

  // a character image that rises in from the bottom edge
  rfhost: (o, e, t) => { e.className += ' rfhost'; e.style.width = (o.w || 760) + 'px'; e.innerHTML = `<img src="${o.img}">`;
    tl.fromTo(e.querySelector('img'), { y: 260, opacity: 0 }, { y: 0, opacity: 1, duration: .7, ease: 'expo.out', immediateRender: true }, t); },

  // follow: letter tiles pop into a red pill one by one (the comment-keyword look), the profile card below flips to Following
  rffollow: (o, e, t) => { e.className += ' rffol';
    const L = (o.word || 'FOLLOW').split('');
    e.innerHTML = `<div class="rfkw"><i class="kpl">+</i>${L.map(c => `<b>${esc(c)}</b>`).join('')}<i class="ck">${V11.ck}</i></div>
      <div class="rfpro"><img src="${o.img}"><div class="rpt"><b>${esc(o.name)}</b><span>${esc(o.sub)}</span></div><div class="pb"><span class="a">Follow</span><span class="m">Following ${V11.ck}</span></div><div class="rfcur">${V11.cursor}</div></div>`;
    tl.fromTo(e.querySelector('.rfkw'), { scale: .8, opacity: 0, rotation: -6, filter: 'blur(10px)' }, { scale: 1, opacity: 1, rotation: -2, filter: 'blur(0px)', duration: .6, ease: 'back.out(1.3)', immediateRender: true }, t);
    e.querySelectorAll('.rfkw b').forEach((b, k) => V11.slam(b, o.letterAt + k * .07, 1.5));
    V11.pop(e.querySelector('.rfkw .ck'), o.letterAt + L.length * .07 + .05);
    tl.fromTo(e.querySelector('.rfpro'), { y: 120, opacity: 0, filter: 'blur(10px)' }, { y: 0, opacity: 1, filter: 'blur(0px)', duration: .65, ease: 'expo.out', immediateRender: true }, t + .15);
    const cur = e.querySelector('.rfpro .rfcur'), btn = e.querySelector('.pb'), c = o.clickAt;
    tl.fromTo(cur, { x: 260, y: 200, opacity: 0 }, { x: 0, y: 0, opacity: 1, duration: .55, ease: 'power3.inOut', immediateRender: true }, c - .57);
    tl.fromTo(btn, { scale: 1 }, { scale: .96, duration: .1, yoyo: true, repeat: 1, ease: 'sine.inOut', immediateRender: false }, c);
    on(btn, c + .08); tl.to(cur, { opacity: 0, duration: .2 }, c + .5); },
  // a persistent tracker dock at the bottom (the references keep a small progress card on screen): steps light up
  // as the story reaches them, the status line changes; hidden while a tall scene needs the room
  rfdock: (o, e, t) => { e.className += ' rfdock';
    e.innerHTML = `<div class="dki">${o.svg || ''}</div><div class="dkt"><b>${esc(o.name || 'STITCH LOOP')}</b><div class="dks">${o.status.map(s => `<span>${esc(s.t)}</span>`).join('')}</div></div>
      <div class="dkp">${o.steps.map(s => `<div class="dkx"><i>${V11.ck}</i><span>${esc(s.t)}</span></div>`).join('')}</div>`;
    const ss = e.querySelectorAll('.dks span'); o.status.forEach((s, k) => { vis(ss[k], s.at, k + 1 < o.status.length ? o.status[k + 1].at : null); tl.fromTo(ss[k], { y: 20, opacity: 0 }, { y: 0, opacity: 1, duration: .4, ease: 'expo.out', immediateRender: false }, s.at); });
    const xs = e.querySelectorAll('.dkx'); o.steps.forEach((s, k) => { tl.set(xs[k], { attr: { 'data-on': 0 } }, 0); tl.set(xs[k], { attr: { 'data-on': 1 } }, s.at);
      if (k + 1 < o.steps.length) tl.set(xs[k], { attr: { 'data-on': 2 } }, o.steps[k + 1].at); else if (o.doneAt) tl.set(xs[k], { attr: { 'data-on': 2 } }, o.doneAt);
      tl.fromTo(xs[k], { scale: 1.25 }, { scale: 1, duration: .5, ease: 'back.out(1.8)', immediateRender: false }, s.at); });
    (o.hide || []).forEach(([a, b]) => { tl.to(e, { y: 120, opacity: 0, duration: .35, ease: 'power2.in' }, a - .35); tl.fromTo(e, { y: 120, opacity: 0 }, { y: 0, opacity: 1, duration: .6, ease: 'expo.out', immediateRender: false }, b); });
    tl.fromTo(e, { y: 120, opacity: 0 }, { y: 0, opacity: 1, duration: .6, ease: 'expo.out', immediateRender: true }, t); },
});

// ---------- v12 (Mister Download Manager reel): new cards in the same reference look, fluid motion
const V12 = {
  burst: (host, t, color) => { const b = document.createElement('div'); b.className = 'rfrings'; b.innerHTML = '<i></i><i></i><i></i>'; if (color) b.style.setProperty('--c', color); host.appendChild(b);
    b.querySelectorAll('i').forEach((r, k) => { vis(r, t + k * .08, t + k * .08 + .9); tl.fromTo(r, { scale: .4, opacity: .9 }, { scale: 1.6 + k * .3, opacity: 0, duration: .9, ease: 'power2.out', immediateRender: false }, t + k * .08); }); },
  count: (el, from, to, t, d, fmt) => { const v = { x: from }; el.textContent = fmt ? fmt(from) : from; tl.to(v, { x: to, duration: d, ease: 'power2.out', onUpdate: () => { el.textContent = fmt ? fmt(v.x) : Math.round(v.x); } }, t); },
  warn: '<svg viewBox="0 0 24 24"><path d="M12 2.5L23 21.5H1z" fill="#ffc83d" stroke="#141216" stroke-width="1.4" stroke-linejoin="round"/><path d="M12 9v6" stroke="#141216" stroke-width="2.4" stroke-linecap="round"/><circle cx="12" cy="18" r="1.4" fill="#141216"/></svg>',
  pause: '<svg viewBox="0 0 24 24"><rect x="6" y="5" width="4" height="14" rx="1.2" fill="currentColor"/><rect x="14" y="5" width="4" height="14" rx="1.2" fill="currentColor"/></svg>',
  play: '<svg viewBox="0 0 24 24"><path d="M7 4.5v15l13-7.5z" fill="currentColor"/></svg>',
  no: '<svg viewBox="0 0 100 100"><circle pathLength="1" cx="50" cy="50" r="42"/><path pathLength="1" d="M20 20 L80 80"/></svg>',
  file: { video: '#e5372d', pdf: '#ff5a4f', zip: '#ffb547', audio: '#8957e5', app: '#4f7cff', data: '#2fbf6a' },
};
Object.assign(B, {
  // the paywall: a trial-expired dialog, the days run out, the Buy button pulses and the cursor goes for it
  rftrial: (o, e, t) => { e.className += ' rfcard rftr';
    e.innerHTML = `${V11.head(o.hw)}<div class="trw"><div class="trb"><i></i><span>${esc(o.app || 'Internet Download Manager')}</span><u></u></div>
      <div class="trc"><div class="trwarn">${V12.warn}</div><div><b>${esc(o.title || 'Your 30-day trial has ended')}</b><span>${esc(o.sub || 'Buy a license to keep downloading.')}</span></div></div>
      <div class="trbar"><i></i><small>Trial: <em>30</em> days left</small></div><div class="trbt"><span class="buy">${esc(o.buy || 'Buy license')}</span><span class="exb">Exit</span></div></div>
      <div class="rfcur">${V11.cursor}</div>`;
    V11.headAnim(e, o.hw);
    const bar = e.querySelector('.trbar i'), d = e.querySelector('.trbar em'), a = o.drainAt ?? t + .25;
    tl.fromTo(bar, { scaleX: 1 }, { scaleX: 0, duration: .9, ease: 'power2.inOut', transformOrigin: '0 50%', immediateRender: true }, a);
    V12.count(d, 30, 0, a, .9);
    tl.fromTo(e.querySelector('.trwarn'), { rotation: 0 }, { rotation: 10, duration: .1, yoyo: true, repeat: 5, ease: 'sine.inOut', immediateRender: false }, a + .9);
    const buy = e.querySelector('.buy'); for (let k = a + .9; k < (o.until ?? t + 2); k += .5) tl.fromTo(buy, { scale: 1 }, { scale: 1.06, duration: .25, yoyo: true, repeat: 1, ease: 'sine.inOut', immediateRender: false }, k);
    const cur = e.querySelector('.rfcur'); tl.fromTo(cur, { x: 300, y: 260, opacity: 0 }, { x: 0, y: 0, opacity: 1, duration: .7, ease: 'power3.inOut', immediateRender: true }, o.cursorAt ?? a + .6); },

  // the paywall opens: a padlock unlocks and turns green, three "no …" chips land
  rfunlock: (o, e, t) => { e.className += ' rfcard rful2';
    e.innerHTML = `${V11.head(o.hw)}<div class="ulk"><svg viewBox="0 0 200 220"><path class="sh" d="M55 105 V70 a45 45 0 0 1 90 0 V105" fill="none" stroke="#141216" stroke-width="22" stroke-linecap="round"/>
      <rect class="bd r" x="30" y="100" width="140" height="110" rx="26"/><rect class="bd g" x="30" y="100" width="140" height="110" rx="26"/><circle cx="100" cy="148" r="14" fill="#141216"/><rect x="94" y="152" width="12" height="30" rx="5" fill="#141216"/></svg></div>
      <div class="ulc">${o.chips.map(c => `<span><i>${V11.ck}</i>${esc(c.t)}</span>`).join('')}</div>`;
    V11.headAnim(e, o.hw);
    const sh = e.querySelector('.sh'), g = e.querySelector('.bd.g'), lk = e.querySelector('.ulk'), u = o.openAt;
    tl.fromTo(lk, { rotation: 0 }, { rotation: 6, duration: .08, yoyo: true, repeat: 3, ease: 'sine.inOut', immediateRender: false }, u - .35);
    tl.fromTo(sh, { y: 0, rotation: 0 }, { y: -34, rotation: -18, svgOrigin: '145 105', duration: .55, ease: 'back.out(2)', immediateRender: true }, u);
    tl.fromTo(g, { opacity: 0 }, { opacity: 1, duration: .35, ease: 'power2.out', immediateRender: true }, u + .1);
    V12.burst(lk, u + .1, '#2fbf6a');
    e.querySelectorAll('.ulc span').forEach((c, k) => V11.pop(c, o.chips[k].at, { y: 30 })); },

  // meet the app: its logo lands with rings, the name stacks in word by word
  rflogo: (o, e, t) => { e.className += ' rflogo';
    e.innerHTML = `<div class="lgw"><i class="glow"></i><img src="${o.img}"></div><div class="lgn">${o.hw.map(w => `<b class="rfw${w.red ? ' r' : ''}">${esc(w.w)}</b>`).join('')}</div>${o.tag ? `<div class="rfpill lgt">${esc(o.tag)}</div>` : ''}`;
    const im = e.querySelector('.lgw img'); tl.fromTo(im, { scale: .3, rotation: -40, opacity: 0, filter: 'blur(12px)' }, { scale: 1, rotation: 0, opacity: 1, filter: 'blur(0px)', duration: .8, ease: 'back.out(1.6)', immediateRender: true }, t + .05);
    tl.to(im, { y: -10, duration: 1.2, yoyo: true, repeat: 3, ease: 'sine.inOut' }, t + .85);
    V12.burst(e.querySelector('.lgw'), t + .2, o.burst || '#41c3ff');
    e.querySelectorAll('.lgn .rfw').forEach((s, k) => V11.slam(s, o.hw[k].at, 1.5));
    if (o.tag) V11.pop(e.querySelector('.lgt'), o.tagAt, { rotation: -10 }); },

  // the old one vs the new one: rows tick and cross, a VS badge slams, the winner glows
  rfvs: (o, e, t) => { e.className += ' rfvs2';
    const side = (s, k) => `<div class="vsc ${k ? 'win' : 'lose'}"><div class="vsh">${s.img ? `<img src="${s.img}">` : `<b class="tx">${esc(s.mark)}</b>`}<span>${esc(s.name)}</span></div>${s.rows.map(r => `<div class="vsr"><i class="${k ? 'y' : 'n'}">${k ? V11.ck : '<svg viewBox="0 0 24 24"><path d="M6 6l12 12M18 6L6 18" stroke="currentColor" stroke-width="3.6" stroke-linecap="round"/></svg>'}</i><b>${esc(r.t)}</b></div>`).join('')}</div>`;
    e.innerHTML = side(o.a, 0) + `<div class="vsb">VS</div>` + side(o.b, 1);
    const cs = e.querySelectorAll('.vsc');
    tl.fromTo(cs[0], { x: -120, opacity: 0, rotation: -4 }, { x: 0, opacity: 1, rotation: -2, duration: .6, ease: 'expo.out', immediateRender: true }, t);
    tl.fromTo(cs[1], { x: 120, opacity: 0, rotation: 4 }, { x: 0, opacity: 1, rotation: 2, duration: .6, ease: 'expo.out', immediateRender: true }, t + .1);
    [o.a, o.b].forEach((s, k) => cs[k].querySelectorAll('.vsr').forEach((r, j) => { tl.fromTo(r, { opacity: 0, y: 20 }, { opacity: 1, y: 0, duration: .4, ease: 'expo.out', immediateRender: true }, s.rows[j].at); V11.pop(r.querySelector('i'), s.rows[j].at + .05); }));
    const vb = e.querySelector('.vsb'); tl.fromTo(vb, { scale: 2.4, opacity: 0, rotation: -30 }, { scale: 1, opacity: 1, rotation: -8, duration: .5, ease: 'back.out(1.8)', immediateRender: true }, o.vsAt);
    on(cs[0], o.winAt); on(cs[1], o.winAt);
    tl.to(cs[0], { scale: .94, duration: .5, ease: 'power2.out' }, o.winAt); tl.to(cs[1], { scale: 1.04, duration: .5, ease: 'back.out(2)' }, o.winAt); },

  // speed: one file split into parallel connections that fill at their own pace; pause freezes them, resume carries on
  rfconn: (o, e, t) => { e.className += ' rfconn';
    const N = o.n || 8, u = o.until ?? t + 2;
    e.innerHTML = `<div class="cnh"><img src="${o.logo}"><div><b>${esc(o.file)}</b><span>${esc(o.size)}</span></div><em class="st"><i class="a">Receiving data…</i><i class="p">Paused</i><i class="r">Resumed · no restart</i></em></div>
      <div class="cnbar">${Array.from({ length: N }, () => '<div class="sg"><i></i></div>').join('')}</div>
      <div class="cnl"><span><b class="pct">0</b>%</span><span><b class="spd">0.0</b> MB/s</span><span>${N} connections</span></div>
      <div class="cnb"><div class="pb"><span class="pp">${V12.pause}</span><span class="pli">${V12.play}</span></div><div class="rfpill cnp">${esc(o.pill || '5× faster')}</div><div class="rfpill cnr">${esc(o.pill2 || 'crash-safe resume')}</div></div>`;
    const R = (k) => ((Math.sin(k * 12.9898) * 43758.5453) % 1 + 1) % 1, p = o.pauseAt, r = o.resumeAt, f0 = t + .1;
    e.querySelectorAll('.sg i').forEach((f, k) => { const a1 = .35 + R(k + 1) * .45, a2 = .78 + R(k + 7) * .22;
      tl.fromTo(f, { scaleX: 0 }, { scaleX: a1, duration: p - f0, ease: 'none', transformOrigin: '0 50%', immediateRender: true }, f0);
      tl.to(f, { scaleX: a2, duration: Math.max(.3, u - r), ease: 'none' }, r); });
    const pc = e.querySelector('.pct'), sp = e.querySelector('.spd'), fx = (x) => x.toFixed(1);
    V12.count(pc, 0, 58, f0, p - f0); tl.to({ x: 58 }, { x: 93, duration: Math.max(.3, u - r), ease: 'none', onUpdate: function () { pc.textContent = Math.round(this.targets()[0].x); } }, r);
    V12.count(sp, 0, 27.4, f0, .6, fx); tl.to({ x: 27.4 }, { x: 0, duration: .25, ease: 'power2.out', onUpdate: function () { sp.textContent = fx(this.targets()[0].x); } }, p); tl.to({ x: 0 }, { x: 27.4, duration: .5, ease: 'power2.out', onUpdate: function () { sp.textContent = fx(this.targets()[0].x); } }, r);
    const st = e.querySelectorAll('.st i'); vis(st[0], t, p); vis(st[1], p, r); vis(st[2], r);
    const pp = e.querySelector('.pp'), pl = e.querySelector('.pli'), pb = e.querySelector('.pb'); vis(pp, t, p); vis(pl, p, r); vis(pp, r);
    [p, r].forEach((x) => tl.fromTo(pb, { scale: 1 }, { scale: .88, duration: .1, yoyo: true, repeat: 1, ease: 'sine.inOut', immediateRender: false }, x - .05));
    on(e, p); tl.set(e, { attr: { 'data-on': 0 } }, r);
    V11.pop(e.querySelector('.cnp'), o.pillAt, { rotation: -10 }); V11.pop(e.querySelector('.cnr'), r + .15, { rotation: 10 }); },

  // browser integration + batch: a browser page gets the download button, browser logos land, files drop into a list and fill
  rfbrowser: (o, e, t) => { e.className += ' rfbrw';
    e.innerHTML = `<div class="bwl">${o.browsers.map(b => `<i><img src="${b.img}"></i>`).join('')}</div>
      <div class="bww"><div class="bwt"><i></i><i></i><i></i><span>${esc(o.tab)}</span></div><div class="bwu"><span>${esc(o.url)}</span></div>
        <div class="bwp"><div class="vid"><i class="pli">${V12.play}</i><u></u></div><div class="dlb"><img src="${o.logo}">${esc(o.btn || 'Download this video')}</div></div></div>
      <div class="bwq">${o.files.map(f => `<div class="bf"><i style="background:${V12.file[f.k] || '#555'}">${esc(f.ext)}</i><b>${esc(f.n)}</b><u><s></s></u></div>`).join('')}</div>`;
    e.querySelectorAll('.bwl i').forEach((x, k) => V11.pop(x, o.logosAt + k * .07, { y: -30 }));
    const btn = e.querySelector('.dlb'); V11.pop(btn, o.btnAt, { y: -20 }); V12.burst(btn, o.btnAt + .1, '#41c3ff');
    e.querySelectorAll('.bf').forEach((f, k) => { const a = o.batchAt + k * .1; tl.fromTo(f, { y: -60, opacity: 0, scale: .9 }, { y: 0, opacity: 1, scale: 1, duration: .45, ease: 'expo.out', immediateRender: true }, a);
      tl.fromTo(f.querySelector('s'), { scaleX: 0 }, { scaleX: 1, duration: .7 + k * .12, ease: 'power1.inOut', transformOrigin: '0 50%', immediateRender: true }, a + .2); }); },

  // no subscriptions, no ads: two offending cards get a red "no" sign drawn over them and fade
  rfno: (o, e, t) => { e.className += ' rfno2';
    e.innerHTML = o.cards.map(c => `<div class="noc k-${c.k}"><div class="nob">${c.k === 'ad' ? `<small>SPONSORED</small><b>${esc(c.t)}</b><span>${esc(c.s)}</span><em>Install now</em>` : `<small>RENEWS MONTHLY</small><b>${esc(c.t)}</b><span>${esc(c.s)}</span><em>Cancel anytime*</em>`}</div><div class="nos">${V12.no}</div><div class="rfpill nol">${esc(c.tag)}</div></div>`).join('');
    const cs = e.querySelectorAll('.noc');
    cs.forEach((c, k) => { tl.fromTo(c, { y: 60, opacity: 0, rotation: k ? 3 : -3 }, { y: 0, opacity: 1, rotation: k ? 2 : -2, duration: .55, ease: 'expo.out', immediateRender: true }, t + k * .12);
      const a = o.cards[k].at, ps = c.querySelectorAll('.nos circle, .nos path');
      tl.fromTo(ps[0], { strokeDashoffset: 1 }, { strokeDashoffset: 0, duration: .35, ease: 'power2.out', immediateRender: true }, a);
      tl.fromTo(ps[1], { strokeDashoffset: 1 }, { strokeDashoffset: 0, duration: .2, ease: 'power2.out', immediateRender: true }, a + .3);
      tl.to(c.querySelector('.nob'), { opacity: .35, filter: 'grayscale(1)', duration: .4 }, a + .3);
      V11.pop(c.querySelector('.nol'), a + .4, { rotation: -10 }); }); },

  // completely free: a $0 price tag swings in on its string, confetti, three proof chips
  rfprice: (o, e, t) => { e.className += ' rfprc';
    const cf = Array.from({ length: 26 }, (_, i) => `<i style="left:${(i * 37) % 100}%;background:${['#e5372d', '#ffd23f', '#2fbf6a', '#41c3ff', '#f2f1ee'][i % 5]};--r:${(i * 47) % 360}deg"></i>`).join('');
    e.innerHTML = `<div class="old">${esc(o.old || '$$$ / year')}<u></u></div><div class="tag"><div class="str"></div><div class="tg"><i class="hole"></i><b>${esc(o.price || '$0')}</b><span>${esc(o.sub || 'forever')}</span></div></div>
      <div class="pchips">${o.chips.map(c => `<span>${esc(c.t)}</span>`).join('')}</div><div class="cf">${cf}</div>`;
    const tg = e.querySelector('.tag'); tl.fromTo(tg, { y: -700, rotation: -28 }, { y: 0, rotation: 0, duration: 1.4, ease: 'elastic.out(1, .45)', transformOrigin: '50% 0', immediateRender: true }, t + .05);
    const old = e.querySelector('.old'); tl.fromTo(old, { opacity: 0, y: 20 }, { opacity: 1, y: 0, duration: .4, ease: 'expo.out', immediateRender: true }, t);
    tl.fromTo(old.querySelector('u'), { scaleX: 0 }, { scaleX: 1, duration: .35, ease: 'power2.inOut', transformOrigin: '0 50%', immediateRender: true }, o.strikeAt ?? t + .5);
    e.querySelectorAll('.pchips span').forEach((c, k) => V11.pop(c, o.chips[k].at, { y: 30 }));
    const f = o.freeAt; e.querySelectorAll('.cf i').forEach((c, k) => { vis(c, f, f + 1.6); tl.fromTo(c, { y: 0, x: 0, opacity: 1, rotation: 0 }, { y: 520 + (k * 53) % 260, x: ((k * 71) % 160) - 80, rotation: 360 + (k * 40) % 300, opacity: 0, duration: 1.5, ease: 'power1.in', immediateRender: false }, f + (k % 6) * .03); });
    tl.fromTo(e.querySelector('.tg b'), { scale: 1 }, { scale: 1.18, duration: .2, yoyo: true, repeat: 1, ease: 'sine.inOut', immediateRender: false }, f); },
});

// ---------- v13 (rust-anything reel): code that morphs language, an agent at work, a spotlight, languages flowing in
const V13 = {
  glyphs: '!<>-_\\/[]{}—=+*^?#01',
  scramble: (el, from, to, t, d) => { const st = { p: 0 }, n = Math.max(from.length, to.length);
    el.textContent = from; tl.to(st, { p: 1, duration: d, ease: 'none', onUpdate: () => { const k = st.p * (n + 4); let s = ''; for (let i = 0; i < n; i++) { const c = to[i] ?? ''; s += i < k - 4 ? c : i < k ? (c === ' ' ? ' ' : V13.glyphs[(i * 7 + Math.floor(st.p * 40)) % V13.glyphs.length]) : (from[i] ?? ''); } el.textContent = s.replace(/\s+$/, ''); } }, t);
    tl.set(st, { p: 0 }, 0); },
  type: (el, s, t, cps) => { s = SWAP(s); const st = { n: 0 }; el.textContent = ''; tl.to(st, { n: s.length, duration: Math.max(.15, s.length * (cps || .02)), ease: 'none', onUpdate: () => { el.textContent = s.slice(0, Math.round(st.n)); } }, t); },
};
Object.assign(B, {
  // code that rewrites itself: a TypeScript file scrambles line by line into Rust, the tab and its logo switch
  rfmorph: (o, e, t) => { e.className += ' rfmor';
    e.innerHTML = `${o.hw ? V11.head(o.hw).replace('class="rfh"', 'class="rfh lt"') : ''}<div class="mrc"><div class="mrb"><i></i><i></i><i></i><span class="ta"><b>${o.fromSvg || ''}</b>${esc(o.fromFile)}</span><span class="tb"><b>${o.toSvg || ''}</b>${esc(o.toFile)}</span></div>
      <div class="mrl">${o.from.map((l, k) => `<div class="ml"><small>${k + 1}</small><code></code></div>`).join('')}</div><div class="mrs"></div></div>`;
    if (o.hw) V11.headAnim(e, o.hw);
    const ls = e.querySelectorAll('.ml code'), a = o.morphAt;
    o.from.forEach((l, k) => { ls[k].textContent = l; V13.scramble(ls[k], l, o.to[k] || '', a + k * .05, .4); });
    const ta = e.querySelector('.ta'), tb = e.querySelector('.tb'); vis(ta, t, a + .3); vis(tb, a + .3);
    tl.fromTo(tb, { y: -16, opacity: 0 }, { y: 0, opacity: 1, duration: .4, ease: 'back.out(2)', immediateRender: false }, a + .3);
    const sw = e.querySelector('.mrs'); vis(sw, a, a + .9); tl.fromTo(sw, { yPercent: -100 }, { yPercent: 100, duration: .9, ease: 'power1.inOut', immediateRender: false }, a);
    on(e, a + .2); },

  // your AI agent at work: a prompt, a reply, Rust being written, a green "bridge ready"
  rfagent: (o, e, t) => { e.className += ' rfagt';
    e.innerHTML = `<div class="agh"><span class="lg">${(o.logos || []).map((l) => `<i>${l}</i>`).join('')}</span><b>${esc(o.title || 'your AI agent')}</b><em><i></i>working</em></div>
      <div class="agb"><div class="agp"><span>›</span><code></code></div><div class="agr"><b>✳</b><span></span></div>
      <div class="agc">${o.code.map(() => '<div><code></code></div>').join('')}</div><div class="agd">${V11.ck}<span>${esc(o.done || 'done')}</span></div></div>`;
    V13.type(e.querySelector('.agp code'), o.prompt, o.promptAt, .03);
    const r = e.querySelector('.agr'); tl.fromTo(r, { opacity: 0, y: 14 }, { opacity: 1, y: 0, duration: .4, ease: 'expo.out', immediateRender: true }, o.replyAt);
    V13.type(r.querySelector('span'), o.reply, o.replyAt, .02);
    let at = o.codeAt; e.querySelectorAll('.agc code').forEach((c, k) => { V13.type(c, o.code[k], at, o.cps || .012); at += Math.max(.15, o.code[k].length * (o.cps || .012)) + .02; });
    V11.pop(e.querySelector('.agd'), o.doneAt, { y: 20 });
    const dot = e.querySelector('.agh em i'); for (let a = t; a < (o.until ?? t + 3); a += .5) tl.fromTo(dot, { opacity: 1 }, { opacity: .25, duration: .25, yoyo: true, repeat: 1, immediateRender: false }, a); },

  // a turn in the story: a spotlight swings on and lands on the words
  rfspot: (o, e, t) => { e.className += ' rfspt';
    e.innerHTML = `<div class="bm"></div><div class="fl"></div>${o.lines.map((l) => `<div class="sw ${l.cls || ''}">${esc(l.t)}</div>`).join('')}`;
    const bm = e.querySelector('.bm'), fl = e.querySelector('.fl');
    tl.fromTo(bm, { opacity: 0, rotation: -28 }, { opacity: 1, rotation: 0, duration: .7, ease: 'power3.out', transformOrigin: '50% 0', immediateRender: true }, t);
    tl.fromTo(fl, { opacity: 0, scale: .4 }, { opacity: 1, scale: 1, duration: .6, ease: 'expo.out', immediateRender: true }, t + .25);
    e.querySelectorAll('.sw').forEach((s, k) => V11.slam(s, o.lines[k].at, 1.4)); },

  // a wall of tiles: the ones already named cascade in, the rest land on their words, then every tile gets a tick and the target pops
  rfwall: (o, e, t) => { e.className += ' rfwal';
    e.innerHTML = `${o.hw ? V11.head(o.hw).replace('class="rfh"', 'class="rfh lt"') : ''}<div class="wg">${o.tiles.map((l) => `<div class="wt"><i>${l.svg}</i><b>${esc(l.n)}</b><em>${V11.ck}</em></div>`).join('')}</div>
      <div class="wr"><span>${esc(o.arrow || 'all into')}</span><img src="${o.img}"><b>${esc(o.to || 'RUST')}</b></div>`;
    if (o.hw) V11.headAnim(e, o.hw);
    const ts = e.querySelectorAll('.wt'); let k0 = 0;
    o.tiles.forEach((l, k) => { const a = l.at ?? t + .1 + (k0++) * .07; tl.fromTo(ts[k], { y: 60, scale: .6, opacity: 0, filter: 'blur(8px)' }, { y: 0, scale: 1, opacity: 1, filter: 'blur(0px)', duration: .5, ease: 'back.out(1.7)', immediateRender: true }, a); });
    e.querySelectorAll('.wt em').forEach((m, k) => V11.pop(m, o.tickAt + k * .04, { y: 0 }));
    V11.pop(e.querySelector('.wr'), o.toAt, { y: 40 }); },

  // languages arrive one by one and flow into Rust
  rflangs: (o, e, t) => { e.className += ' rflng';
    e.innerHTML = `<div class="lgr">${o.langs.map((l) => `<div class="lt"><i>${l.svg}</i><b>${esc(l.n)}</b><u></u></div>`).join('')}</div>
      <div class="lgo"><svg viewBox="0 0 780 330">${o.langs.map((_, k) => { const x = 390 + (k - (o.langs.length - 1) / 2) * 310; return `<path pathLength="1" d="M${x} 0 C${x} 170 390 140 390 330"/>`; }).join('')}</svg>${o.langs.map(() => '<s></s>').join('')}</div>
      <div class="lgt"><img src="${o.img}"><b>${esc(o.to || 'RUST')}</b></div>`;
    const ts = e.querySelectorAll('.lt'), ps = e.querySelectorAll('.lgo path'), dots = e.querySelectorAll('.lgo s');
    V11.pop(e.querySelector('.lgt'), t + .1, { y: 40 });
    o.langs.forEach((l, k) => { tl.fromTo(ts[k], { y: -160, opacity: 0, rotation: k % 2 ? 8 : -8 }, { y: 0, opacity: 1, rotation: 0, duration: .55, ease: 'back.out(1.6)', immediateRender: true }, l.at);
      tl.fromTo(ps[k], { strokeDashoffset: 1 }, { strokeDashoffset: 0, duration: .45, ease: 'power2.inOut', immediateRender: true }, l.at + .25);
      const x0 = (390 + (k - (o.langs.length - 1) / 2) * 310) / 7.8; vis(dots[k], l.at + .3, l.at + .9);
      tl.fromTo(dots[k], { left: x0 + '%', top: '0%' }, { left: '50%', top: '100%', duration: .55, ease: 'power1.in', immediateRender: false }, l.at + .3);
      tl.fromTo(e.querySelector('.lgt'), { scale: 1 }, { scale: 1.07, duration: .14, yoyo: true, repeat: 1, ease: 'sine.inOut', immediateRender: false }, l.at + .85); }); },
});

// ---------- v14 (claude-code-templates reel): power-up, badges, agent deck, slash menu, hooks, install, setup toggles, dashboard, heatmap, merge
const V14 = {
  tick: (el, t) => { tl.set(el, { attr: { 'data-on': 1 } }, t); },
  card: (title, logo, right) => `<div class="z-bar"><i></i><i></i><i></i>${logo ? `<span class="z-lg">${logo}</span>` : ''}<b>${esc(title || '')}</b>${right ? `<em>${right}</em>` : ''}</div>`,
};
Object.assign(B, {
  // a battery that charges up to full on "powerful"
  rfpower: (o, e, t) => { e.className += ' z-pow';
    e.innerHTML = `<div class="z-pt">${o.logo ? `<span class="z-plg">${o.logo}</span>` : ''}<b>${esc(o.title || 'Claude Code')}</b></div>
      <div class="z-bat"><div class="z-fill"></div><div class="z-pct">0%</div><svg class="z-bolt" viewBox="0 0 24 24"><path d="M13 2 4 14h7l-1 8 9-12h-7z"/></svg></div><div class="z-cap"><span>${esc(o.from || 'default')}</span><span>${esc(o.to || 'supercharged')}</span></div>`;
    V11.pop(e.querySelector('.z-pt'), t + .05, { y: -30 });
    const f = e.querySelector('.z-fill'), pc = e.querySelector('.z-pct'), b = e.querySelector('.z-bat');
    tl.fromTo(b, { scaleX: .6, opacity: 0 }, { scaleX: 1, opacity: 1, duration: .5, ease: 'expo.out', immediateRender: true }, t + .1);
    tl.fromTo(f, { width: '0%' }, { width: '22%', duration: .4, ease: 'power2.out', immediateRender: true }, t + .3);
    tl.to(f, { width: '100%', duration: o.fullAt - o.chargeAt, ease: 'power2.in' }, o.chargeAt);
    V12.count(pc, 0, 22, t + .3, .4, (v) => Math.round(v) + '%'); V12.count(pc, 22, 100, o.chargeAt, o.fullAt - o.chargeAt, (v) => Math.round(v) + '%');
    on(e, o.fullAt); V11.slam(e.querySelector('.z-bolt'), o.fullAt, 2.2); V12.burst(b, o.fullAt, '#ff8a3d');
    tl.fromTo(b, { scale: 1 }, { scale: 1.06, duration: .15, yoyo: true, repeat: 1, ease: 'sine.inOut', immediateRender: false }, o.fullAt);
    e.querySelectorAll('.z-cap span').forEach((s, k) => V11.pop(s, k ? o.fullAt + .1 : t + .4, { y: 16 })); },

  // repo badges slam in, values roll
  rfbadges: (o, e, t) => { e.className += ' z-bdg';
    e.innerHTML = `${o.stamp ? `<div class="z-stp">${esc(o.stamp)}</div>` : ''}<div class="z-bl">${o.badges.map((b) => `<div class="z-b"><span>${esc(b.k)}</span><b>${esc(b.v)}</b></div>`).join('')}</div>`;
    e.querySelectorAll('.z-b').forEach((el, k) => { const b = o.badges[k];
      tl.fromTo(el, { x: k % 2 ? 420 : -420, opacity: 0, rotation: k % 2 ? 6 : -6 }, { x: 0, opacity: 1, rotation: k % 2 ? 1.5 : -1.5, duration: .55, ease: 'expo.out', immediateRender: true }, b.at);
      if (b.n) V12.count(el.querySelector('b'), 0, b.n, b.at + .05, .6, (v) => Math.round(v) + (b.suf || '')); });
    if (o.stamp) tl.fromTo(e.querySelector('.z-stp'), { scale: 2.4, opacity: 0, rotation: -14 }, { scale: 1, opacity: 1, rotation: -6, duration: .45, ease: 'back.out(2)', immediateRender: true }, o.stampAt); },

  // a deck of ready-made agent cards deals out, the count rolls
  rfagents: (o, e, t) => { e.className += ' z-agt';
    e.innerHTML = `<div class="z-ah"><b class="z-an">0</b><span>${esc(o.label || 'ready-made agents')}</span></div><div class="z-ag">${o.cards.map((c) => `<div class="z-ac"><i>${o.aicon || ''}</i><b>${esc(c.n)}</b><small>${esc(c.tag)}</small><u>↓ ${esc(c.dl)}</u></div>`).join('')}</div>`;
    V11.pop(e.querySelector('.z-ah'), t + .05, { y: -24 }); V12.count(e.querySelector('.z-an'), 0, o.count, o.countAt, .8, (v) => Math.round(v));
    e.querySelectorAll('.z-ac').forEach((c, k) => tl.fromTo(c, { x: (k % 2 ? -1 : 1) * 210, y: 520, rotation: (k % 2 ? -1 : 1) * 24, opacity: 0 }, { x: 0, y: 0, rotation: 0, opacity: 1, duration: .6, ease: 'expo.out', immediateRender: true }, o.dealAt + k * .11));
    const hl = e.querySelectorAll('.z-ac')[o.hl ?? 0]; if (hl) on(hl, o.hlAt ?? o.dealAt + .7); },

  // typing "/" opens the command menu; a tab switch shows skills
  rfslash: (o, e, t) => { e.className += ' z-sls';
    e.innerHTML = `${V14.card(o.title || 'claude', o.logo)}<div class="z-in"><span>›</span><code></code><i></i></div>
      <div class="z-menu"><div class="z-tabs">${o.tabs.map((x) => `<b>${esc(x.n)} <small>${x.count}</small></b>`).join('')}<u></u></div>
      ${o.tabs.map((x) => `<div class="z-rows">${x.rows.map((r) => `<div class="z-r"><b>${esc(r[0])}</b><span>${esc(r[1])}</span></div>`).join('')}</div>`).join('')}</div>`;
    V13.type(e.querySelector('.z-in code'), o.typed || '/', o.typeAt, .05);
    const m = e.querySelector('.z-menu'); tl.fromTo(m, { y: -20, opacity: 0, scaleY: .7 }, { y: 0, opacity: 1, scaleY: 1, duration: .4, ease: 'expo.out', transformOrigin: '50% 0', immediateRender: true }, o.typeAt + .12);
    const rows = e.querySelectorAll('.z-rows'), tabs = e.querySelectorAll('.z-tabs b'), u = e.querySelector('.z-tabs u');
    o.tabs.forEach((x, k) => { const a = k ? x.at : o.typeAt + .15, end = o.tabs[k + 1] ? o.tabs[k + 1].at : null;
      vis(rows[k], a, end); on(tabs[k], a); if (end) tl.set(tabs[k], { attr: { 'data-on': 0 } }, end);
      rows[k].querySelectorAll('.z-r').forEach((r, j) => tl.fromTo(r, { x: -30, opacity: 0 }, { x: 0, opacity: 1, duration: .3, ease: 'power3.out', immediateRender: true }, a + .05 + j * .05));
      tl.to(u, { x: k * 300, duration: k ? .35 : .01, ease: 'power3.inOut' }, a); }); },

  // events fire hooks: a lightning bolt runs the script, a tick lands
  rfhook: (o, e, t) => { e.className += ' z-hk';
    e.innerHTML = `<div class="z-hh"><b class="z-hn">0</b><span>${esc(o.label || 'hooks')}</span></div>${o.rows.map((r) => `<div class="z-hr"><div class="z-ev">${esc(r.ev)}</div><div class="z-ln"><i></i><svg viewBox="0 0 24 24"><path d="M13 2 4 14h7l-1 8 9-12h-7z"/></svg></div><div class="z-run"><code>${esc(r.run)}</code><em>${V11.ck}</em></div></div>`).join('')}`;
    V11.pop(e.querySelector('.z-hh'), t + .05, { y: -24 }); V12.count(e.querySelector('.z-hn'), 0, o.count, t + .15, .7, (v) => Math.round(v));
    e.querySelectorAll('.z-hr').forEach((h, k) => { const a = o.rows[k].at;
      tl.fromTo(h.querySelector('.z-ev'), { x: -60, opacity: 0 }, { x: 0, opacity: 1, duration: .4, ease: 'expo.out', immediateRender: true }, a);
      tl.fromTo(h.querySelector('.z-ln i'), { scaleX: 0 }, { scaleX: 1, duration: .3, ease: 'power2.inOut', transformOrigin: '0 50%', immediateRender: true }, a + .15);
      V11.slam(h.querySelector('.z-ln svg'), a + .3, 2);
      tl.fromTo(h.querySelector('.z-run'), { x: 60, opacity: 0 }, { x: 0, opacity: 1, duration: .4, ease: 'expo.out', immediateRender: true }, a + .35);
      V11.pop(h.querySelector('.z-run em'), a + .6, { y: 0 }); on(h, a + .6); }); },

  // a terminal install: command types, progress fills, files land
  rfinstall: (o, e, t) => { e.className += ' z-ins';
    e.innerHTML = `${V14.card(o.title || 'terminal')}<div class="z-tb"><div class="z-cmd"><span>$</span><code></code><i></i></div><div class="z-pg"><i></i><b>0%</b></div>${o.outl.map((l) => `<div class="z-o">${V11.ck}<span>${esc(l.t)}</span></div>`).join('')}</div>`;
    V13.type(e.querySelector('.z-cmd code'), o.cmd, o.typeAt, o.cps || .022);
    const pg = e.querySelector('.z-pg'); vis(pg, o.barAt); tl.fromTo(pg.querySelector('i'), { width: '0%' }, { width: '100%', duration: o.barDur || .6, ease: 'power1.inOut', immediateRender: true }, o.barAt);
    V12.count(pg.querySelector('b'), 0, 100, o.barAt, o.barDur || .6, (v) => Math.round(v) + '%');
    e.querySelectorAll('.z-o').forEach((l, k) => tl.fromTo(l, { y: 16, opacity: 0 }, { y: 0, opacity: 1, duration: .35, ease: 'expo.out', immediateRender: true }, o.outl[k].at)); },

  // your setup panel: switches flip on one by one
  rftoggle: (o, e, t) => { e.className += ' z-tgl';
    e.innerHTML = `<div class="z-th">${o.logo ? `<span>${o.logo}</span>` : ''}<b>${esc(o.title || 'your setup')}</b></div>${o.rows.map((r) => `<div class="z-tr"><i>${r.svg || ''}</i><div><b>${esc(r.n)}</b><small>${esc(r.k)}</small></div><u><s></s></u></div>`).join('')}${o.done ? `<div class="z-td">${esc(o.done)}</div>` : ''}`;
    V11.pop(e.querySelector('.z-th'), t + .05, { y: -20 });
    e.querySelectorAll('.z-tr').forEach((r, k) => { tl.fromTo(r, { x: 80, opacity: 0 }, { x: 0, opacity: 1, duration: .45, ease: 'expo.out', immediateRender: true }, t + .1 + k * .07);
      on(r, o.rows[k].at); tl.fromTo(r.querySelector('s'), { x: 0 }, { x: 44, duration: .3, ease: 'back.out(2)', immediateRender: false }, o.rows[k].at); });
    if (o.done) tl.fromTo(e.querySelector('.z-td'), { scale: 2, opacity: 0, rotation: -12 }, { scale: 1, opacity: 1, rotation: -4, duration: .45, ease: 'back.out(2)', immediateRender: true }, o.doneAt); },

  // a usage dashboard: KPIs roll, a line chart draws, bars rise
  rfdash: (o, e, t) => { e.className += ' z-dsh';
    const pts = o.line.map((v, k) => `${(k / (o.line.length - 1) * 800).toFixed(1)},${(200 - v * 2).toFixed(1)}`).join(' ');
    e.innerHTML = `${V14.card(o.title || 'analytics', o.logo, '<i></i>live')}<div class="z-db"><div class="z-k">${o.kpis.map((k) => `<div><small>${esc(k.n)}</small><b>0</b></div>`).join('')}</div>
      <div class="z-ch"><svg viewBox="0 0 800 210" preserveAspectRatio="none"><polygon class="z-ar" points="0,210 ${pts} 800,210"/><polyline pathLength="1" points="${pts}"/></svg></div>
      <div class="z-bs">${o.bars.map((b) => `<div><i style="height:${b.v}%"></i><small>${esc(b.n)}</small></div>`).join('')}</div></div>`;
    e.querySelectorAll('.z-k div').forEach((d, k) => { const K = o.kpis[k]; V11.pop(d, t + .1 + k * .08, { y: 20 }); V12.count(d.querySelector('b'), 0, K.v, t + .2 + k * .08, .9, (v) => (K.fmt === 'k' ? (v / 1000).toFixed(v >= 1e6 ? 0 : 1) + 'k' : K.fmt === 'M' ? (v / 1e6).toFixed(2) + 'M' : Math.round(v)) + (K.suf || '')); });
    tl.fromTo(e.querySelector('.z-ch polyline'), { strokeDashoffset: 1 }, { strokeDashoffset: 0, duration: .9, ease: 'power2.inOut', immediateRender: true }, o.chartAt);
    tl.fromTo(e.querySelector('.z-ar'), { opacity: 0 }, { opacity: 1, duration: .6, immediateRender: true }, o.chartAt + .4);
    e.querySelectorAll('.z-bs i').forEach((b, k) => tl.fromTo(b, { scaleY: 0 }, { scaleY: 1, duration: .45, ease: 'back.out(1.4)', transformOrigin: '50% 100%', immediateRender: true }, o.barsAt + k * .05)); },

  // coding activity: a heatmap fills on a diagonal, a tooltip lands on the hottest day
  rfheat: (o, e, t) => { e.className += ' z-ht';
    const C = o.cols || 18, R = 7, lv = (c, r) => { const x = Math.sin(c * 1.7 + r * 2.3) * .5 + .5, y = c / C; return Math.min(4, Math.floor((x * .6 + y * .7) * 4.2)); };
    let cells = ''; for (let c = 0; c < C; c++) for (let r = 0; r < R; r++) cells += `<i class="l${lv(c, r)}" style="left:${c * 44}px;top:${r * 44}px" data-d="${c + r}"></i>`;
    e.innerHTML = `<div class="z-hhd"><b>${esc(o.title || 'coding activity')}</b><span>${esc(o.sub || '')}</span></div><div class="z-hg" style="width:${C * 44 - 6}px">${cells}<div class="z-tip"><b>${esc(o.tip || '')}</b></div></div>
      <div class="z-hs">${o.stats.map((s) => `<div><b>0</b><small>${esc(s.n)}</small></div>`).join('')}</div>`;
    V11.pop(e.querySelector('.z-hhd'), t + .05, { y: -20 });
    e.querySelectorAll('.z-hg i').forEach((c) => { const d = +c.dataset.d; tl.fromTo(c, { scale: 0, opacity: 0 }, { scale: 1, opacity: 1, duration: .3, ease: 'back.out(2)', immediateRender: true }, t + .15 + d * .028); });
    const tip = e.querySelector('.z-tip'); tip.style.left = ((o.tipCol ?? C - 3) * 44 - 110) + 'px'; tip.style.top = ((o.tipRow ?? 2) * 44 - 96) + 'px';
    V11.pop(tip, o.tipAt, { y: 20 });
    e.querySelectorAll('.z-hs div').forEach((d, k) => { const S = o.stats[k]; V11.pop(d, o.statsAt + k * .08, { y: 24 }); V12.count(d.querySelector('b'), 0, S.v, o.statsAt + k * .08, .8, (v) => Math.round(v) + (S.suf || '')); }); },

  // everything orbits in and merges into one tile
  rfmerge: (o, e, t) => { e.className += ' z-mrg';
    const n = o.chips.length;
    e.innerHTML = `<div class="z-mc"><img src="${o.img}"><b>${esc(o.name || '')}</b></div>${o.chips.map((c, k) => { const a = -90 + k * 360 / n, x = Math.cos(a * Math.PI / 180) * 330, y = Math.sin(a * Math.PI / 180) * 330; return `<div class="z-ch2" style="--x:${x.toFixed(0)}px;--y:${y.toFixed(0)}px"><i>${c.svg}</i><b>${esc(c.n)}</b></div>`; }).join('')}<div class="z-one">${esc(o.word || 'ONE PLACE')}</div>`;
    const mc = e.querySelector('.z-mc'); V11.pop(mc, t + .05, { y: 30 });
    e.querySelectorAll('.z-ch2').forEach((c, k) => { const x = parseFloat(c.style.getPropertyValue('--x')), y = parseFloat(c.style.getPropertyValue('--y'));
      tl.fromTo(c, { x: x * 1.8, y: y * 1.8, opacity: 0, scale: .6 }, { x, y, opacity: 1, scale: 1, duration: .55, ease: 'expo.out', immediateRender: true }, t + .15 + k * .07);
      tl.to(c, { x: 0, y: 0, scale: .2, opacity: 0, duration: .45, ease: 'power3.in' }, o.mergeAt + k * .05); });
    const last = o.mergeAt + n * .05 + .4; V12.burst(mc, last, '#ff8a3d');
    tl.fromTo(mc, { scale: 1 }, { scale: 1.18, duration: .18, yoyo: true, repeat: 1, ease: 'sine.inOut', immediateRender: false }, last);
    V11.slam(e.querySelector('.z-one'), o.wordAt ?? last + .05, 1.8); },
});

// ---------- v14b: a 3D extruded logo powering up inside a performance gauge
Object.assign(B, {
  rfboost: (o, e, t) => { e.className += ' z-bst';
    const N = o.depth || 18, R = 330, ticks = 36, A0 = 135, SW = 270;
    const arc = (a0, a1, r) => { const p = (a) => [450 + r * Math.cos(a * Math.PI / 180), 450 + r * Math.sin(a * Math.PI / 180)]; const [x0, y0] = p(a0), [x1, y1] = p(a1); return `M${x0.toFixed(1)} ${y0.toFixed(1)} A${r} ${r} 0 ${a1 - a0 > 180 ? 1 : 0} 1 ${x1.toFixed(1)} ${y1.toFixed(1)}`; };
    let tk = ''; for (let k = 0; k <= ticks; k++) { const a = (A0 + k / ticks * SW) * Math.PI / 180, r0 = R + 34, r1 = R + (k % 6 ? 52 : 66); tk += `<line data-k="${k}" x1="${(450 + r0 * Math.cos(a)).toFixed(1)}" y1="${(450 + r0 * Math.sin(a)).toFixed(1)}" x2="${(450 + r1 * Math.cos(a)).toFixed(1)}" y2="${(450 + r1 * Math.sin(a)).toFixed(1)}"/>`; }
    let streaks = ''; for (let k = 0; k < 28; k++) streaks += `<i style="--a:${(k * 360 / 28 + (k % 3) * 4).toFixed(1)}deg;--d:${(k % 4) * .07}s"></i>`;
    e.innerHTML = `<div class="z-sk">${streaks}</div><svg class="z-gg" viewBox="0 0 900 900"><defs><linearGradient id="zgr" x1="0" x2="1"><stop offset="0" stop-color="#e5372d"/><stop offset="1" stop-color="#ffb347"/></linearGradient></defs>
      <path class="z-tr" d="${arc(A0, A0 + SW, R)}"/><path class="z-fl" style="stroke-dasharray:${(R * SW * Math.PI / 180).toFixed(1)}" d="${arc(A0, A0 + SW, R)}"/><g class="z-tk">${tk}</g></svg>
      <div class="z-glow"></div><div class="z-3d"><div class="z-rot">${Array.from({ length: N }, (_, k) => `<div class="z-ly" style="transform:translateZ(${-k * 2.2}px)">${k ? (o.back || o.front) : o.front}</div>`).join('')}</div></div>
      <div class="z-lbl"><b>${esc(o.title || 'Claude Code')}</b></div><div class="z-mx"><span>${esc(o.max || 'MAX')}</span></div><div class="z-pc">0%</div>`;
    const rot = e.querySelector('.z-rot'), fl = e.querySelector('.z-fl'), pc = e.querySelector('.z-pc'), g = e.querySelector('.z-glow');
    tl.fromTo(rot, { z: -900, rotationY: -70, rotationX: 18, opacity: 0 }, { z: 0, rotationY: -32, rotationX: 10, opacity: 1, duration: .8, ease: 'expo.out', immediateRender: true }, t);
    tl.to(rot, { rotationY: 30, duration: o.fullAt - t - .8, ease: 'sine.inOut' }, t + .8);
    tl.to(rot, { rotationY: 360, rotationX: 0, duration: .5, ease: 'expo.out' }, o.fullAt);
    tl.fromTo(e.querySelector('.z-gg'), { scale: .7, opacity: 0, rotation: -40 }, { scale: 1, opacity: 1, rotation: 0, duration: .7, ease: 'expo.out', immediateRender: true }, t + .1);
    const LEN = R * SW * Math.PI / 180; tl.fromTo(fl, { strokeDashoffset: LEN }, { strokeDashoffset: LEN * .72, duration: .5, ease: 'power2.out', immediateRender: true }, t + .3);
    tl.to(fl, { strokeDashoffset: 0, duration: o.fullAt - o.chargeAt, ease: 'power3.in' }, o.chargeAt);
    V12.count(pc, 0, 28, t + .3, .5, (v) => Math.round(v) + '%'); V12.count(pc, 28, 100, o.chargeAt, o.fullAt - o.chargeAt, (v) => Math.round(v) + '%');
    tl.fromTo(pc, { opacity: 0, y: 20 }, { opacity: 1, y: 0, duration: .4, ease: 'expo.out', immediateRender: true }, t + .3);
    e.querySelectorAll('.z-tk line').forEach((l) => { const k = +l.dataset.k / ticks, a = k < .28 ? t + .3 + k / .28 * .5 : o.chargeAt + Math.pow((k - .28) / .72, .45) * (o.fullAt - o.chargeAt); tl.set(l, { attr: { 'data-on': 1 } }, a); });
    tl.fromTo(g, { opacity: .15, scale: .6 }, { opacity: .55, scale: .9, duration: o.fullAt - t, ease: 'power2.in', immediateRender: true }, t);
    tl.to(g, { opacity: 1, scale: 1.5, duration: .2, ease: 'power2.out' }, o.fullAt); tl.to(g, { opacity: .6, scale: 1.1, duration: .5 }, o.fullAt + .2);
    const sk = e.querySelector('.z-sk'); tl.fromTo(sk, { scale: .8, rotation: 0 }, { scale: 1.05, rotation: 25, duration: o.fullAt - o.chargeAt + .5, ease: 'power2.in', immediateRender: true }, o.chargeAt); tl.fromTo(sk, { opacity: 0 }, { opacity: .5, duration: .4, immediateRender: true }, o.chargeAt); tl.to(sk, { opacity: 1, duration: .2 }, o.fullAt - .2); on(e, o.fullAt);
    V12.burst(e.querySelector('.z-3d'), o.fullAt, '#ff8a3d'); V11.slam(e.querySelector('.z-mx'), o.fullAt + .05, 2);
    tl.to(pc, { opacity: 0, duration: .2 }, o.fullAt);
    V11.pop(e.querySelector('.z-lbl'), o.titleAt ?? t + .4, { y: 30 });
    tl.fromTo(e, { x: 0 }, { x: 8, duration: .04, yoyo: true, repeat: 5, ease: 'none', immediateRender: false }, o.fullAt); },
});

// ---------- v15 (anthropic IPO reel): flap board, record table, cash counter, slot reels, share wall, quote, crowd, certificate,
// division, employee badge, founders, receipt, question, broker app, ownership pie, race track, wall street sign
const V15 = {
  money: (v, d) => '$' + (d ? v.toFixed(d) : Math.round(v).toLocaleString('en-US')),
  flip: (cell, ch, at, n) => { const s = '#$%&*0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZ'; const st = { p: 0 };
    tl.to(st, { p: 1, duration: .028 * n + .05, ease: 'none', onUpdate: () => { const k = Math.floor(st.p * n); cell.textContent = st.p >= 1 ? ch : s[(k * 7 + ch.charCodeAt(0)) % s.length]; } }, at);
    tl.set(st, { p: 0 }, 0); tl.set(cell, { textContent: ' ' }, 0); },
};
Object.assign(B, {
  // a split-flap departures board flips to the ticker
  rfflap: (o, e, t) => { e.className += ' y-flp';
    e.innerHTML = `${o.logo ? `<div class="y-flg">${o.logo}</div>` : ''}<div class="y-bd">${o.rows.map((r) => `<div class="y-row">${r.t.split('').map(() => '<i> </i>').join('')}</div>`).join('')}</div>${o.stamp ? `<div class="y-st">${o.stamp}</div>` : ''}`;
    if (o.logo) V11.slam(e.querySelector('.y-flg'), t + .05, 1.6);
    const bd = e.querySelector('.y-bd'); tl.fromTo(bd, { scale: 1.25, rotationX: 30, opacity: 0, transformPerspective: 1600 }, { scale: 1, rotationX: 0, opacity: 1, duration: .8, ease: 'expo.out', immediateRender: true }, t);
    e.querySelectorAll('.y-row').forEach((r, k) => { const R = o.rows[k]; r.querySelectorAll('i').forEach((c, j) => V15.flip(c, R.t[j], R.at + j * .03, 6 + (j % 3) * 2)); if (R.cls) r.classList.add(R.cls); });
    if (o.stamp) tl.fromTo(e.querySelector('.y-st'), { scale: 2.6, opacity: 0, rotation: -18 }, { scale: 1, opacity: 1, rotation: -7, duration: .45, ease: 'back.out(2)', immediateRender: true }, o.stampAt);
    tl.to(bd, { scale: 1.04, duration: (o.until ?? t + 2.4) - t - .8, ease: 'none' }, t + .8); },

  // a record table: the newcomer drops in at the top, the rest are pushed down, crown on #1
  rfrecord: (o, e, t) => { e.className += ' y-rec';
    const rows = [o.top, ...o.rows];
    e.innerHTML = `<div class="y-rh">${esc(o.title || 'biggest IPOs ever')}</div><div class="y-rl">${rows.map((r, k) => `<div class="y-rr ${k ? '' : 'top'}"><b class="y-n">${k + 1}</b>${r.logo ? `<i>${r.logo}</i>` : ''}<span>${esc(r.n)}<small>${esc(r.y || '')}</small></span><em>${esc(r.v)}</em></div>`).join('')}</div><div class="y-cr">👑</div>`;
    V11.pop(e.querySelector('.y-rh'), t + .02, { y: -20 });
    const rr = e.querySelectorAll('.y-rr'), H = 150;
    rr.forEach((r, k) => { if (k) { tl.fromTo(r, { y: -H, opacity: 0 }, { y: -H, opacity: 1, duration: .35, ease: 'power2.out', immediateRender: true }, t + .1 + k * .1); tl.to(r, { y: 0, duration: .45, ease: 'back.out(1.5)' }, o.dropAt); } });
    tl.fromTo(rr[0], { y: -420, opacity: 0, scale: 1.15 }, { y: 0, opacity: 1, scale: 1, duration: .55, ease: 'back.out(1.4)', immediateRender: true }, o.dropAt);
    tl.fromTo(e.querySelector('.y-cr'), { y: -200, opacity: 0, rotation: -30 }, { y: 0, opacity: 1, rotation: -12, duration: .5, ease: 'back.out(2)', immediateRender: true }, o.crownAt); },

  // money counts up while bill stacks rise and bills rain
  rfcash: (o, e, t) => { e.className += ' y-csh';
    let rain = ''; for (let k = 0; k < 16; k++) rain += `<s style="left:${(k * 61 + 13) % 880}px;--r:${(k * 37) % 60 - 30}deg"></s>`;
    e.innerHTML = `<div class="y-rain">${rain}</div><div class="y-num">$0</div><div class="y-sub">${esc(o.sub || '')}</div><div class="y-stk">${o.stacks.map((h) => `<div style="--h:${h}"><i></i></div>`).join('')}</div>`;
    const n = e.querySelector('.y-num'); V12.count(n, 0, o.to, o.countAt, o.countDur || 1, (v) => '$' + v.toFixed(1) + 'B');
    tl.fromTo(n, { scale: .6, opacity: 0 }, { scale: 1, opacity: 1, duration: .4, ease: 'expo.out', immediateRender: true }, t + .05);
    V11.slam(e.querySelector('.y-sub'), o.subAt, 1.5);
    e.querySelectorAll('.y-stk i').forEach((s, k) => tl.fromTo(s, { scaleY: 0 }, { scaleY: 1, duration: .9, ease: 'power3.out', transformOrigin: '50% 100%', immediateRender: true }, o.countAt + k * .07));
    e.querySelectorAll('.y-rain s').forEach((s, k) => tl.fromTo(s, { y: -300 - (k % 4) * 120, rotation: 0, opacity: 1 }, { y: 1100, rotation: 220, duration: 1.6, ease: 'none', immediateRender: true }, t + (k % 5) * .12));
    tl.fromTo(n, { scale: 1 }, { scale: 1.12, duration: .15, yoyo: true, repeat: 1, immediateRender: false }, o.countAt + (o.countDur || 1)); },

  // slot-machine reels spin and land, one by one
  rfslot: (o, e, t) => { e.className += ' y-slt';
    const strip = (fin) => { let s = ''; for (let k = 0; k < 14; k++) s += `<b>${'$0123456789MBT'[(k * 5) % 14]}</b>`; return s + `<b class="f">${esc(fin)}</b>`; };
    e.innerHTML = `<div class="y-sh">${esc(o.title || '')}</div><div class="y-mc">${o.reels.map((r) => `<div class="y-rl"><div class="y-sp">${strip(r.v)}</div><small>${esc(r.cap)}</small></div>`).join('')}</div><div class="y-lv"><i></i></div>`;
    V11.pop(e.querySelector('.y-sh'), t + .02, { y: -20 });
    tl.fromTo(e.querySelector('.y-mc'), { scale: .8, opacity: 0 }, { scale: 1, opacity: 1, duration: .5, ease: 'expo.out', immediateRender: true }, t);
    tl.fromTo(e.querySelector('.y-lv i'), { rotation: 0 }, { rotation: 50, duration: .25, yoyo: true, repeat: 1, ease: 'power2.inOut', transformOrigin: '50% 100%', immediateRender: false }, t + .2);
    e.querySelectorAll('.y-sp').forEach((s, k) => tl.fromTo(s, { y: 0 }, { y: -14 * 170, duration: o.reels[k].at - t - .3, ease: 'power3.out', immediateRender: true }, t + .3));
    e.querySelectorAll('.y-rl').forEach((r, k) => tl.fromTo(r, { boxShadow: '0 0 0 0 rgba(255,209,102,0)' }, { boxShadow: '0 0 0 8px rgba(255,209,102,.9)', duration: .2, yoyo: true, repeat: 1, immediateRender: false }, o.reels[k].at)); },

  // a wall of share tiles floods in while the count runs to 980 million
  rfsharewall: (o, e, t) => { e.className += ' y-shw';
    const C = 20, R = 14; let g = ''; for (let r = 0; r < R; r++) for (let c = 0; c < C; c++) g += `<i style="left:${c * 44}px;top:${r * 44}px" data-d="${Math.hypot(c - C / 2, r - R / 2).toFixed(1)}"></i>`;
    e.innerHTML = `<div class="y-wg">${g}</div><div class="y-wc"><b>0</b><span>${esc(o.label || 'shares')}</span></div>`;
    e.querySelectorAll('.y-wg i').forEach((c) => tl.fromTo(c, { scale: 0 }, { scale: 1, duration: .25, ease: 'back.out(2)', immediateRender: true }, t + .1 + (+c.dataset.d) * .07));
    V12.count(e.querySelector('.y-wc b'), 0, o.n, o.countAt, o.countDur || .9, (v) => Math.round(v).toLocaleString('en-US'));
    tl.fromTo(e.querySelector('.y-wc'), { scale: .5, opacity: 0 }, { scale: 1, opacity: 1, duration: .45, ease: 'back.out(1.8)', immediateRender: true }, o.countAt - .1); },

  // a stock quote: the price marker overshoots the expected range
  rfquote: (o, e, t) => { e.className += ' y-qt';
    const p = (v) => ((v - o.min) / (o.max - o.min) * 100).toFixed(1) + '%';
    e.innerHTML = `<div class="y-qh">${o.img ? `<img src="${o.img}">` : ''}<b>${esc(o.sym)}</b><span>${esc(o.name)}</span></div><div class="y-qp">$0.00</div>
      <div class="y-rg"><div class="y-band" style="left:${p(o.lo)};width:calc(${p(o.hi)} - ${p(o.lo)})"><small>expected $${o.lo}–$${o.hi}</small></div><div class="y-mk"><i></i><b>$${o.price}</b></div></div><div class="y-ab">${esc(o.tag || 'above range')}</div>`;
    V11.pop(e.querySelector('.y-qh'), t + .05, { y: -20 });
    V12.count(e.querySelector('.y-qp'), 0, o.price, o.priceAt, .7, (v) => '$' + v.toFixed(2));
    const mk = e.querySelector('.y-mk'); tl.fromTo(mk, { left: p(o.min) }, { left: p(o.price), duration: .9, ease: 'back.out(1.6)', immediateRender: true }, o.priceAt);
    tl.fromTo(e.querySelector('.y-band'), { scaleX: 0 }, { scaleX: 1, duration: .5, ease: 'expo.out', transformOrigin: '0 50%', immediateRender: true }, t + .2);
    tl.fromTo(e.querySelector('.y-ab'), { scale: 2.2, opacity: 0, rotation: -14 }, { scale: 1, opacity: 1, rotation: -5, duration: .4, ease: 'back.out(2)', immediateRender: true }, o.tagAt); },

  // a crowd of people icons fills in; the count runs
  rfcrowd: (o, e, t) => { e.className += ' y-crw';
    const C = 15, R = 9; let g = ''; for (let r = 0; r < R; r++) for (let c = 0; c < C; c++) g += `<i style="left:${c * 58}px;top:${r * 64}px" class="${(c * 7 + r * 3) % 9 ? '' : 'h'}" data-d="${(c + r * 1.3).toFixed(2)}"><svg viewBox="0 0 24 24"><circle cx="12" cy="7" r="4.4"/><path d="M3.5 22c.8-5 4.3-8 8.5-8s7.7 3 8.5 8z"/></svg></i>`;
    e.innerHTML = `<div class="y-cc"><b>0</b><span>${esc(o.label || 'employees')}</span></div><div class="y-cg">${g}</div>`;
    e.querySelectorAll('.y-cg i').forEach((c) => tl.fromTo(c, { y: 30, opacity: 0 }, { y: 0, opacity: 1, duration: .3, ease: 'expo.out', immediateRender: true }, t + .1 + (+c.dataset.d) * .055));
    V12.count(e.querySelector('.y-cc b'), 0, o.n, o.countAt, .9, (v) => Math.round(v).toLocaleString('en-US'));
    V11.pop(e.querySelector('.y-cc'), o.countAt - .15, { y: -20 }); },

  // a stock certificate drops, an option grant slides over it
  rfcert: (o, e, t) => { e.className += ' y-crt';
    e.innerHTML = `<div class="y-c1"><div class="y-in"><small>${esc(o.co || '')}</small><b>${esc(o.c1 || 'STOCK CERTIFICATE')}</b><span>${esc(o.c1s || '')}</span><div class="y-seal">${o.logo || ''}</div></div></div>
      <div class="y-c2"><small>${esc(o.c2k || 'grant')}</small><b>${esc(o.c2 || 'STOCK OPTIONS')}</b><div class="y-vs">${(o.vest || []).map((v) => `<i><u></u><s>${esc(v)}</s></i>`).join('')}</div></div>`;
    tl.fromTo(e.querySelector('.y-c1'), { y: -700, rotation: -12, opacity: 0 }, { y: 0, rotation: -4, opacity: 1, duration: .7, ease: 'back.out(1.2)', immediateRender: true }, o.c1At);
    tl.fromTo(e.querySelector('.y-c2'), { x: 700, rotation: 12, opacity: 0 }, { x: 0, rotation: 5, opacity: 1, duration: .6, ease: 'expo.out', immediateRender: true }, o.c2At);
    e.querySelectorAll('.y-vs u').forEach((u, k) => tl.fromTo(u, { scaleX: 0 }, { scaleX: 1, duration: .3, ease: 'power2.out', transformOrigin: '0 50%', immediateRender: true }, o.c2At + .4 + k * .12));
    V11.pop(e.querySelector('.y-seal'), o.c1At + .5, { y: 0 }); },

  // a long division writes itself and the answer slams
  rfdivide: (o, e, t) => { e.className += ' y-div';
    e.innerHTML = `<div class="y-eq"><b class="a">${esc(o.a)}</b><i>÷</i><b class="b">${esc(o.b)}</b></div><div class="y-ln"></div><div class="y-ans">${esc(o.ans)}</div><div class="y-ps">${esc(o.per || '')}</div>`;
    const [a, d, b] = e.querySelectorAll('.y-eq > *'); [a, d, b].forEach((x, k) => tl.fromTo(x, { y: 50, opacity: 0 }, { y: 0, opacity: 1, duration: .45, ease: 'expo.out', immediateRender: true }, [o.aAt, o.bAt - .15, o.bAt][k]));
    tl.fromTo(e.querySelector('.y-ln'), { scaleX: 0 }, { scaleX: 1, duration: .4, ease: 'power3.inOut', immediateRender: true }, o.ansAt - .3);
    V11.slam(e.querySelector('.y-ans'), o.ansAt, 1.8); V11.pop(e.querySelector('.y-ps'), o.perAt, { y: 24 }); },

  // an employee badge swings in on a lanyard, a money tag pops
  rfbadge: (o, e, t) => { e.className += ' y-bdg';
    e.innerHTML = `<div class="y-ly"></div><div class="y-bc"><div class="y-bh">${o.logo || ''}<b>${esc(o.co || '')}</b></div><img src="${o.av}"><b class="y-bn">${esc(o.role || 'EMPLOYEE')}</b><small>${esc(o.sub || '')}</small></div><div class="y-tag">${esc(o.tag)}</div>`;
    const bc = e.querySelector('.y-bc'); tl.fromTo([bc, e.querySelector('.y-ly')], { y: -900 }, { y: 0, duration: .7, ease: 'back.out(1.1)', immediateRender: true }, t);
    tl.fromTo(bc, { rotation: 10 }, { rotation: 0, duration: 1.4, ease: 'elastic.out(1, .35)', transformOrigin: '50% -200px', immediateRender: true }, t + .3);
    tl.fromTo(e.querySelector('.y-tag'), { scale: 2.4, opacity: 0, rotation: 16 }, { scale: 1, opacity: 1, rotation: 6, duration: .45, ease: 'back.out(2)', immediateRender: true }, o.tagAt);
    V12.burst(e.querySelector('.y-tag'), o.tagAt + .1, '#2fbf6a'); },

  // seven founders light up one by one
  rffounders: (o, e, t) => { e.className += ' y-fnd';
    e.innerHTML = `<div class="y-fh"><b>${o.people.length}</b><span>${esc(o.label || 'co-founders')}</span></div><div class="y-fg">${o.people.map((p) => `<div class="y-fp"><img src="${p.av}"><b>${esc(p.n)}</b></div>`).join('')}</div>`;
    V11.slam(e.querySelector('.y-fh'), o.numAt, 1.4);
    e.querySelectorAll('.y-fp').forEach((p, k) => tl.fromTo(p, { y: 80, scale: .5, opacity: 0 }, { y: 0, scale: 1, opacity: 1, duration: .5, ease: 'back.out(1.8)', immediateRender: true }, o.peopleAt + k * .09)); },

  // a receipt prints line by line
  rfreceipt: (o, e, t) => { e.className += ' y-rcp';
    e.innerHTML = `<div class="y-slot"></div><div class="y-pp"><div class="y-pi"><b class="y-ph">${esc(o.title || 'RECEIPT')}</b>${o.lines.map((l) => `<div class="y-pl ${l.cls || ''}"><span>${esc(l.k)}</span><b>${esc(l.v)}</b></div>`).join('')}<div class="y-zz"></div></div></div>`;
    const pi = e.querySelector('.y-pi'), Hh = 120 + o.lines.length * 86;
    tl.fromTo(pi, { y: -Hh }, { y: -Hh + 120, duration: .3, ease: 'power2.out', immediateRender: true }, t + .1);
    o.lines.forEach((l, k) => tl.to(pi, { y: -Hh + 120 + (k + 1) * 86, duration: .28, ease: 'steps(6)' }, l.at));
    tl.to(pi, { y: 0, duration: .3, ease: 'power2.out' }, o.lines[o.lines.length - 1].at + .3);
    const last = e.querySelectorAll('.y-pl')[o.lines.length - 1]; if (o.stampAt) on(last, o.stampAt); },

  // a question builds: a lock flips to a globe
  rfquest: (o, e, t) => { e.className += ' y-qs';
    e.innerHTML = `<div class="y-qq">?</div><div class="y-qr"><div class="y-qa"><svg viewBox="0 0 24 24"><rect x="5" y="11" width="14" height="10" rx="2"/><path d="M8 11V7a4 4 0 0 1 8 0v4"/></svg><b>${esc(o.a || 'private')}</b></div><i>→</i><div class="y-qb"><svg viewBox="0 0 24 24"><circle cx="12" cy="12" r="9"/><path d="M3 12h18M12 3c3 3 3 15 0 18M12 3c-3 3-3 15 0 18"/></svg><b>${esc(o.b || 'public')}</b></div></div>`;
    tl.fromTo(e.querySelector('.y-qq'), { scale: 0, rotation: -40 }, { scale: 1, rotation: 0, duration: .6, ease: 'back.out(1.8)', immediateRender: true }, t + .05);
    tl.to(e.querySelector('.y-qq'), { rotation: 8, duration: .25, yoyo: true, repeat: 3, ease: 'sine.inOut' }, t + .7);
    V11.pop(e.querySelector('.y-qa'), o.aAt, { y: 30 }); V11.pop(e.querySelector('.y-qr i'), o.bAt - .15, { y: 0 }); V11.pop(e.querySelector('.y-qb'), o.bAt, { y: 30 }); },

  // a brokerage app: search, quote, BUY tapped, order filled
  rfbroker: (o, e, t) => { e.className += ' y-brk';
    const pts = o.line.map((v, k) => `${(k / (o.line.length - 1) * 560).toFixed(0)},${(160 - v * 1.5).toFixed(0)}`).join(' ');
    e.innerHTML = `<div class="y-ph2"><div class="y-sr"><svg viewBox="0 0 24 24"><circle cx="11" cy="11" r="7"/><path d="M20 20l-4-4"/></svg><code></code></div>
      <div class="y-qc"><div class="y-qt2"><b>${esc(o.sym)}</b><span>${esc(o.name)}</span></div><div class="y-qv"><b>${esc(o.price)}</b><em>${esc(o.chg)}</em></div><svg class="y-sp2" viewBox="0 0 560 170"><polyline pathLength="1" points="${pts}"/></svg></div>
      <div class="y-buy">${esc(o.btn || 'BUY')}</div><div class="y-fill">${V11.ck}<span>${esc(o.filled || 'order filled')}</span></div><div class="y-tap"></div></div>`;
    tl.fromTo(e.querySelector('.y-ph2'), { y: 300, opacity: 0, rotation: 6 }, { y: 0, opacity: 1, rotation: 0, duration: .6, ease: 'expo.out', immediateRender: true }, t);
    V13.type(e.querySelector('.y-sr code'), o.sym, t + .35, .08);
    tl.fromTo(e.querySelector('.y-qc'), { y: 30, opacity: 0 }, { y: 0, opacity: 1, duration: .4, ease: 'expo.out', immediateRender: true }, o.quoteAt);
    tl.fromTo(e.querySelector('.y-sp2 polyline'), { strokeDashoffset: 1 }, { strokeDashoffset: 0, duration: .7, ease: 'power2.inOut', immediateRender: true }, o.quoteAt + .1);
    V11.pop(e.querySelector('.y-buy'), o.quoteAt + .25, { y: 20 });
    const tap = e.querySelector('.y-tap'); tl.fromTo(tap, { scale: 0, opacity: 0 }, { scale: 1, opacity: .9, duration: .15, immediateRender: true }, o.buyAt); tl.to(tap, { scale: 2.2, opacity: 0, duration: .4 }, o.buyAt + .15);
    tl.fromTo(e.querySelector('.y-buy'), { scale: 1 }, { scale: .92, duration: .1, yoyo: true, repeat: 1, immediateRender: false }, o.buyAt);
    V11.pop(e.querySelector('.y-fill'), o.buyAt + .3, { y: 20 }); },

  // an ownership pie: one tiny slice slides out as yours, the logo sits in the middle
  rfpie: (o, e, t) => { e.className += ' y-pie';
    const R = 300, cx = 330, a1 = o.slice || 14, arc = (a0, a, r) => { const p = (x) => [cx + r * Math.cos((x - 90) * Math.PI / 180), cx + r * Math.sin((x - 90) * Math.PI / 180)]; const [x0, y0] = p(a0), [x1, y1] = p(a0 + a); return `M${cx} ${cx} L${x0.toFixed(1)} ${y0.toFixed(1)} A${r} ${r} 0 ${a > 180 ? 1 : 0} 1 ${x1.toFixed(1)} ${y1.toFixed(1)}Z`; };
    e.innerHTML = `<svg viewBox="0 0 660 660"><path class="y-big" d="${arc(a1, 360 - a1 - .01, R)}"/><path class="y-you" d="${arc(0, a1, R)}"/><circle cx="${cx}" cy="${cx}" r="120" class="y-hole"/></svg><div class="y-lg2">${o.logo || ''}</div><div class="y-yl">${esc(o.you || 'you')}</div><div class="y-pc2">${esc(o.cap || '')}</div>`;
    const sv = e.querySelector('svg'); tl.fromTo(sv, { rotation: -120, scale: .4, opacity: 0 }, { rotation: 0, scale: 1, opacity: 1, duration: .8, ease: 'expo.out', immediateRender: true }, t);
    const you = e.querySelector('.y-you'), m = (a1 / 2 - 90) * Math.PI / 180;
    tl.fromTo(you, { x: 0, y: 0 }, { x: Math.cos(m) * 70, y: Math.sin(m) * 70, duration: .5, ease: 'back.out(2)', immediateRender: true }, o.youAt);
    V11.pop(e.querySelector('.y-yl'), o.youAt + .15, { y: 20 }); V11.slam(e.querySelector('.y-lg2'), o.logoAt, 1.6); V11.pop(e.querySelector('.y-pc2'), o.capAt ?? o.logoAt, { y: 20 }); },

  // a two-lane race: the lane sign switches from models to Wall Street
  rftrack: (o, e, t) => { e.className += ' y-trk';
    e.innerHTML = `<div class="y-sign"><span class="s1">${esc(o.s1)}</span><span class="s2">${esc(o.s2)}</span></div><div class="y-road">${o.cars.map((c) => `<div class="y-lane"><div class="y-car" style="--c:${c.c}"><i>${c.logo}</i><b>${esc(c.n)}</b></div></div>`).join('')}<div class="y-dash"></div></div>`;
    V11.pop(e.querySelector('.y-sign'), t + .05, { y: -30 });
    const s1 = e.querySelector('.s1'), s2 = e.querySelector('.s2'); vis(s2, o.switchAt); tl.fromTo(s2, { rotationX: 90 }, { rotationX: 0, duration: .4, ease: 'back.out(2)', immediateRender: false }, o.switchAt); tl.to(s1, { rotationX: -90, opacity: 0, duration: .25 }, o.switchAt - .1);
    tl.fromTo(e.querySelector('.y-dash'), { backgroundPositionX: 0 }, { backgroundPositionX: -1600, duration: (o.until ?? t + 2.5) - t, ease: 'none', immediateRender: true }, t);
    e.querySelectorAll('.y-car').forEach((c, k) => { tl.fromTo(c, { x: -700 }, { x: o.cars[k].x0, duration: .7, ease: 'expo.out', immediateRender: true }, t + .1 + k * .1);
      tl.to(c, { x: o.cars[k].x1, duration: (o.until ?? t + 2.5) - t - .9, ease: 'sine.inOut' }, t + .8);
      tl.to(c, { y: -6, duration: .1, yoyo: true, repeat: 15, ease: 'sine.inOut' }, t + .8); }); },

  // a ticker tape scrolls under a Wall Street sign that drops in
  rfstreet: (o, e, t) => { e.className += ' y-wst';
    const tape = o.tape.map((x) => `<span class="${x.up ? 'u' : x.dn ? 'd' : ''}">${esc(x.t)}</span>`).join('');
    e.innerHTML = `<div class="y-pole"></div><div class="y-ss"><b>${esc(o.sign || 'WALL ST')}</b></div><div class="y-tp"><div class="y-tr">${tape}${tape}</div></div><div class="y-tp b"><div class="y-tr">${tape}${tape}</div></div>`;
    tl.fromTo(e.querySelector('.y-pole'), { scaleY: 0 }, { scaleY: 1, duration: .5, ease: 'expo.out', transformOrigin: '50% 100%', immediateRender: true }, t + .05);
    tl.fromTo(e.querySelector('.y-ss'), { y: -600, rotation: -10 }, { y: 0, rotation: -3, duration: .7, ease: 'back.out(1.6)', immediateRender: true }, o.signAt);
    e.querySelectorAll('.y-tr').forEach((r, k) => tl.fromTo(r, { x: k ? -1400 : 0 }, { x: k ? 0 : -1400, duration: 6, ease: 'none', immediateRender: true }, t)); },
});

// ---------- v16 (PhoneBox reel): drawer hook with a torch, wasted phone, dual screen slot, boot, turn to landscape,
// dashboard tiles, widget wall, live monitors, screenshot in a landscape phone, media + on-air, control deck,
// layout editor, widget picker, OS tiles, dusty revive, new purpose on a stand
const V16 = {
  phone: (inner, cls) => `<div class="x-ph ${cls || ''}"><div class="x-scr">${inner || ''}</div><i class="x-cam"></i></div>`,
  crack: '<svg class="x-crk" viewBox="0 0 300 600"><path d="M210 110 L172 190 L198 236 L140 320 L162 372 L112 470 L126 560 M172 190 L120 168 L66 214 M198 236 L262 268 M140 320 L78 334 M162 372 L232 420"/></svg>',
  dust: (n, w, h) => { let s = ''; for (let k = 0; k < n; k++) s += `<s style="left:${(k * 97 + 31) % w}px;top:${(k * 53 + 17) % h}px;transform:scale(${(.5 + (k % 5) * .25).toFixed(2)})"></s>`; return s; },
  floatDust: (e, t, d) => e.querySelectorAll('.x-dust s').forEach((s, k) => tl.fromTo(s, { y: 0, x: 0, opacity: 0 }, { y: -120 - (k % 4) * 40, x: (k % 3 - 1) * 30, opacity: .9, duration: d, ease: 'sine.out', immediateRender: true }, t + (k % 6) * .08)),
  tap: (e, el, t) => { const r = document.createElement('i'); r.className = 'x-tap'; el.appendChild(r);
    tl.fromTo(r, { scale: .2, opacity: .9 }, { scale: 1.6, opacity: 0, duration: .45, ease: 'power2.out', immediateRender: true }, t);
    tl.fromTo(el, { scale: 1 }, { scale: .9, duration: .09, yoyo: true, repeat: 1, ease: 'sine.inOut', immediateRender: false }, t); },
  spark: (pts) => 'M' + pts.map((v, k) => `${(k * 100 / (pts.length - 1)).toFixed(1)} ${(100 - v).toFixed(1)}`).join(' L'),
  draw: (path, t, d) => tl.fromTo(path, { strokeDashoffset: 1 }, { strokeDashoffset: 0, duration: d || .8, ease: 'power2.out', immediateRender: true }, t),
};
Object.assign(B, {
  // a drawer slides open in the dark, a torch finds the old phone, dust floats, the phone lifts
  pbdrawer: (o, e, t) => { e.className += ' x-drw';
    e.innerHTML = `<div class="x-dw"><div class="x-mv"><div class="x-in"><i class="x-cb"></i><i class="x-ep"></i><i class="x-bt"></i>
      <div class="x-hold">${V16.phone(V16.crack, 'old')}</div><div class="x-dust">${V16.dust(28, 760, 640)}</div></div><div class="x-face"><u></u></div></div></div>
      <div class="x-dark"></div><div class="x-tg">${esc(o.tag || 'old Android')}</div><div class="x-q">?</div>`;
    tl.fromTo(e.querySelector('.x-mv'), { y: -700, filter: 'blur(8px)' }, { y: 0, filter: 'blur(0px)', duration: .75, ease: 'back.out(1.1)', immediateRender: true }, t + .02);
    const dk = e.querySelector('.x-dark');
    tl.fromTo(dk, { '--lx': '8%', '--ly': '18%', '--lr': '90px' }, { '--lx': '50%', '--ly': '50%', '--lr': '250px', duration: .8, ease: 'power3.inOut', immediateRender: true }, t + .35);
    tl.to(dk, { opacity: .35, duration: .5 }, o.liftAt - .1);
    V11.pop(e.querySelector('.x-tg'), o.tagAt, { rotation: -12 });
    const h = e.querySelector('.x-hold'); tl.fromTo(h, { rotation: -14, scale: 1, y: 0 }, { rotation: -4, scale: 1.1, y: -40, duration: .6, ease: 'back.out(1.6)', immediateRender: true }, o.liftAt);
    V16.floatDust(e, t + .6, 1.8);
    V11.slam(e.querySelector('.x-q'), o.qAt, 2.2); },

  // a phone that sleeps: zzz, the days-unused counter runs, WASTED slams
  pbwaste: (o, e, t) => { e.className += ' x-wsd';
    e.innerHTML = `<div class="x-hold">${V16.phone('<div class="x-zz"><b>z</b><b>z</b><b>z</b></div><div class="x-refl"></div>', 'dead')}</div><div class="x-dust">${V16.dust(18, 700, 900)}</div>
      <div class="x-cnt"><small>${esc(o.lbl || 'unused for')}</small><b>0</b><span>days</span></div><div class="x-stp">${esc(o.stamp || 'wasted')}</div>`;
    tl.fromTo(e.querySelector('.x-hold'), { y: 500, rotation: 14, opacity: 0 }, { y: 0, rotation: 4, opacity: 1, duration: .6, ease: 'expo.out', immediateRender: true }, t);
    e.querySelectorAll('.x-zz b').forEach((z, k) => tl.fromTo(z, { y: 40, opacity: 0, scale: .6 }, { y: -60, opacity: 1, scale: 1.2, duration: .9, ease: 'sine.out', immediateRender: true }, t + .2 + k * .2));
    V11.pop(e.querySelector('.x-cnt'), t + .25, { x: -80 }); V12.count(e.querySelector('.x-cnt b'), 0, o.days || 1284, t + .3, 1, (v) => Math.round(v).toLocaleString('en-US'));
    V16.floatDust(e, t + .2, 1.4);
    tl.fromTo(e.querySelector('.x-stp'), { scale: 2.8, opacity: 0, rotation: -24 }, { scale: 1, opacity: 1, rotation: -9, duration: .4, ease: 'back.out(2)', immediateRender: true }, o.stampAt); },

  // a monitor and an empty dashed slot; the phone slides into it: second screen
  pbdual: (o, e, t) => { e.className += ' x-dul';
    e.innerHTML = `<div class="x-mon"><div class="x-ms"><i class="w1"></i><i class="w2"></i><i class="w3"></i><u></u></div><i class="x-neck"></i><i class="x-foot"></i></div>
      <div class="x-slot"></div><div class="x-hold">${V16.phone('', 'mini')}</div><div class="x-lb">${esc(o.label || '2nd screen')}</div><svg class="x-arr" viewBox="0 0 200 120"><path pathLength="1" d="M10 100 C 60 20, 130 10, 186 50"/><path pathLength="1" d="M160 30 L188 52 L156 66"/></svg>`;
    tl.fromTo(e.querySelector('.x-mon'), { x: -500, opacity: 0 }, { x: 0, opacity: 1, duration: .6, ease: 'expo.out', immediateRender: true }, t);
    e.querySelectorAll('.x-ms i').forEach((w, k) => V11.pop(w, t + .3 + k * .08, { y: 20 }));
    const sl = e.querySelector('.x-slot'); vis(sl, o.goodAt - .1); tl.fromTo(sl, { scale: .7, opacity: 0 }, { scale: 1, opacity: 1, duration: .4, ease: 'back.out(2)', immediateRender: true }, o.goodAt - .1);
    tl.to(sl, { boxShadow: '0 0 0 14px rgba(255,209,102,.35)', duration: .25, yoyo: true, repeat: 3 }, o.goodAt + .2);
    tl.fromTo(e.querySelector('.x-hold'), { x: 520, rotation: 20 }, { x: 0, rotation: 0, duration: .55, ease: 'back.out(1.4)', immediateRender: true }, o.secondAt);
    tl.to(e.querySelector('.x-ph .x-scr'), { backgroundColor: '#1d2a3a', duration: .3 }, o.secondAt + .4);
    V11.slam(e.querySelector('.x-lb'), o.screenAt, 1.6); e.querySelectorAll('.x-arr path').forEach((p, k) => V16.draw(p, o.screenAt + .05 + k * .25, .35)); },

  // the phone powers on: scanline flash, the logo pops with rings, the name types out
  pbboot: (o, e, t) => { e.className += ' x-bot';
    e.innerHTML = `<div class="x-rays"></div><div class="x-hold">${V16.phone(`<i class="x-scan"></i><div class="x-rg"><i></i><i></i></div><img src="${o.img}">`, 'boot')}</div><div class="x-nm">${esc(o.name || 'PhoneBox').split('').map((c) => `<i>${c}</i>`).join('')}</div>`;
    tl.fromTo(e.querySelector('.x-hold'), { scale: .6, rotation: -10, opacity: 0 }, { scale: 1, rotation: 0, opacity: 1, duration: .5, ease: 'back.out(1.5)', immediateRender: true }, t);
    const sc = e.querySelector('.x-scan'), on_ = o.onAt ?? t + .25;
    tl.fromTo(sc, { scaleY: .01, scaleX: 0, opacity: 1 }, { scaleX: 1, duration: .12, ease: 'power2.out', immediateRender: true }, on_);
    tl.to(sc, { scaleY: 1, duration: .14, ease: 'power2.in' }, on_ + .12); tl.to(sc, { opacity: 0, duration: .25 }, on_ + .28);
    tl.to(e.querySelector('.x-ph .x-scr'), { backgroundColor: '#14161c', duration: .05 }, on_ + .2);
    V11.pop(e.querySelector('.x-scr img'), on_ + .3, { rotation: -30 });
    e.querySelectorAll('.x-rg i').forEach((r, k) => tl.fromTo(r, { scale: .3, opacity: .9 }, { scale: 2.2, opacity: 0, duration: .9, ease: 'power2.out', immediateRender: true }, on_ + .4 + k * .25));
    tl.fromTo(e.querySelector('.x-rays'), { rotation: 0, opacity: 0, scale: .6 }, { rotation: 40, opacity: 1, scale: 1, duration: 2, ease: 'power1.out', immediateRender: true }, on_ + .2);
    e.querySelectorAll('.x-nm i').forEach((c, k) => tl.fromTo(c, { y: 60, opacity: 0 }, { y: 0, opacity: 1, duration: .3, ease: 'back.out(2)', immediateRender: true }, o.nameAt + k * .04)); },

  // the phone turns to landscape and the 12 x 6 grid draws on its screen
  pbturn: (o, e, t) => { e.className += ' x-trn';
    let g = ''; for (let c = 1; c < 12; c++) g += `<i class="v" style="left:${c / 12 * 100}%"></i>`; for (let r = 1; r < 6; r++) g += `<i class="h" style="top:${r / 6 * 100}%"></i>`;
    e.innerHTML = `<svg class="x-cur" viewBox="0 0 300 300"><path pathLength="1" d="M60 230 A 120 120 0 0 1 230 70"/><path pathLength="1" d="M200 50 L234 70 L214 104"/></svg><div class="x-hold">${V16.phone(`<div class="x-gd">${g}</div>`, 'land')}</div><div class="x-chip">${esc(o.chip || '12 × 6 grid')}</div>`;
    const h = e.querySelector('.x-hold'); tl.fromTo(h, { rotation: 90, scale: .78, opacity: 0 }, { rotation: 90, scale: .78, opacity: 1, duration: .3, immediateRender: true }, t);
    tl.to(h, { rotation: 0, scale: 1, duration: .7, ease: 'back.out(1.3)' }, o.turnAt);
    e.querySelectorAll('.x-cur path').forEach((p, k) => V16.draw(p, o.turnAt - .1 + k * .3, .4));
    tl.to(e.querySelector('.x-cur'), { opacity: 0, duration: .3 }, o.turnAt + .8);
    e.querySelectorAll('.x-gd i').forEach((l, k) => tl.fromTo(l, { scale: 0 }, { scale: 1, duration: .35, ease: 'power3.out', immediateRender: true }, o.turnAt + .6 + k * .02));
    V11.pop(e.querySelector('.x-chip'), o.chipT ?? o.turnAt + .8, { y: 30 }); },

  // widget tiles fly into the landscape phone and build the dashboard; a PC link chip lands
  pbgrid: (o, e, t) => { e.className += ' x-grd';
    const tile = (w) => `<div class="x-w ${w.c || ''}" style="left:${w.x / 12 * 100}%;top:${w.y / 6 * 100}%;width:calc(${w.w / 12 * 100}% - 8px);height:calc(${w.h / 6 * 100}% - 8px)"><small>${esc(w.k)}</small>${w.big ? `<b>${esc(w.big)}</b>` : ''}${w.sp ? `<svg viewBox="0 0 100 100" preserveAspectRatio="none"><path pathLength="1" d="${V16.spark(w.sp)}"/></svg>` : ''}${w.ic || ''}</div>`;
    e.innerHTML = `<div class="x-hold">${V16.phone(o.tiles.map(tile).join(''), 'land')}</div><div class="x-lbl">${esc(o.label || 'dashboard')}</div><div class="x-pc">${o.pc || ''}<b>${esc(o.pcl || 'your PC')}</b><i></i></div>`;
    tl.fromTo(e.querySelector('.x-hold'), { y: 0 }, { y: -10, duration: 2, ease: 'sine.inOut', immediateRender: true }, t);
    e.querySelectorAll('.x-w').forEach((w, k) => { const a = t + .05 + k * ((o.dashAt - t - .05) / o.tiles.length); const dx = (k % 2 ? 1 : -1) * 600, dy = (k % 3 - 1) * 400;
      tl.fromTo(w, { x: dx, y: dy, rotation: dx / 30, opacity: 0 }, { x: 0, y: 0, rotation: 0, opacity: 1, duration: .5, ease: 'expo.out', immediateRender: true }, a);
      const p = w.querySelector('path'); if (p) V16.draw(p, a + .3, .8); });
    V11.slam(e.querySelector('.x-lbl'), o.dashAt, 1.6);
    const pc = e.querySelector('.x-pc'); V11.pop(pc, o.pcAt, { x: 80 }); tl.fromTo(pc.querySelector('i'), { scaleX: 0 }, { scaleX: 1, duration: .3, ease: 'power2.out', transformOrigin: '100% 50%', immediateRender: true }, o.pcAt + .2); },

  // a wall of widget icons floods in from the centre; the count runs to 120+
  pbwall: (o, e, t) => { e.className += ' x-wal';
    const C = 11, R = 13, ic = o.icons; let g = '';
    for (let r = 0; r < R; r++) for (let c = 0; c < C; c++) { const k = r * C + c; g += `<i style="left:${c * 80}px;top:${r * 80}px;--h:${(k * 47) % 360}" data-d="${Math.hypot(c - C / 2 + .5, r - R / 2 + .5).toFixed(2)}">${ic[k % ic.length]}</i>`; }
    e.innerHTML = `<div class="x-wg">${g}</div><div class="x-wc"><b>0</b><span>${esc(o.label || 'widgets')}</span></div>`;
    e.querySelectorAll('.x-wg i').forEach((c) => tl.fromTo(c, { scale: 0, rotation: -40 }, { scale: 1, rotation: 0, duration: .3, ease: 'back.out(2)', immediateRender: true }, t + .05 + (+c.dataset.d) * .08));
    tl.fromTo(e.querySelector('.x-wg'), { scale: 1.15 }, { scale: 1, duration: 2, ease: 'power2.out', immediateRender: true }, t);
    V12.count(e.querySelector('.x-wc b'), 0, o.n || 120, o.countAt, .7, (v) => Math.round(v) + '+');
    tl.fromTo(e.querySelector('.x-wc'), { scale: .4, opacity: 0 }, { scale: 1, opacity: 1, duration: .45, ease: 'back.out(1.8)', immediateRender: true }, o.countAt - .15);
    tl.fromTo(e.querySelector('.x-wc'), { scale: 1 }, { scale: 1.1, duration: .14, yoyo: true, repeat: 1, immediateRender: false }, o.countAt + .7); },

  // three live monitor cards: CPU, GPU, RAM pop on their words, charts draw, numbers count
  pbmon: (o, e, t) => { e.className += ' x-mnr';
    e.innerHTML = `<div class="x-live"><i></i>LIVE</div>` + o.cards.map((c) => `<div class="x-mc" style="--c:${c.c}"><div class="x-mh"><small>${esc(c.k)}</small><span>${esc(c.sub || '')}</span></div><b>0</b>${c.bar ? `<div class="x-bar"><i style="width:${c.bar}%"></i></div>` : `<svg viewBox="0 0 100 100" preserveAspectRatio="none"><path class="f" d="${V16.spark(c.sp)} L100 100 L0 100Z"/><path pathLength="1" d="${V16.spark(c.sp)}"/></svg>`}</div>`).join('');
    V11.pop(e.querySelector('.x-live'), t + .05, { y: -20 }); tl.to(e.querySelector('.x-live i'), { opacity: .2, duration: .3, yoyo: true, repeat: 7 }, t + .3);
    e.querySelectorAll('.x-mc').forEach((m, k) => { const c = o.cards[k];
      tl.fromTo(m, { x: k % 2 ? 700 : -700, rotation: k % 2 ? 6 : -6, opacity: 0 }, { x: 0, rotation: 0, opacity: 1, duration: .5, ease: 'expo.out', immediateRender: true }, c.at - .15);
      V12.count(m.querySelector('b'), 0, c.v, c.at, .6, (v) => (c.d ? v.toFixed(c.d) : Math.round(v)) + (c.u || '%'));
      const p = m.querySelector('path[pathLength]'); if (p) V16.draw(p, c.at, .9);
      const f = m.querySelector('path.f'); if (f) tl.fromTo(f, { opacity: 0 }, { opacity: 1, duration: .6, immediateRender: true }, c.at + .3);
      const b = m.querySelector('.x-bar i'); if (b) tl.fromTo(b, { scaleX: 0 }, { scaleX: 1, duration: .7, ease: 'power3.out', transformOrigin: '0 50%', immediateRender: true }, c.at); }); },

  // a real screenshot in a landscape phone: slow push, highlight boxes draw and logo chips pop on their words
  pbshot: (o, e, t) => { e.className += ' x-sht';
    e.innerHTML = `<div class="x-hold">${V16.phone(`<img src="${o.img}">` + (o.hl || []).map((h) => `<svg class="x-hl" style="left:${h.x}px;top:${h.y}px;width:${h.w}px;height:${h.h}px" viewBox="0 0 ${h.w} ${h.h}"><rect pathLength="1" x="4" y="4" width="${h.w - 8}" height="${h.h - 8}" rx="18"/></svg>`).join(''), 'land big')}</div>
      ${(o.chips || []).map((c) => `<div class="x-cp" style="${c.pos}">${c.logo || ''}<b>${esc(c.t)}</b></div>`).join('')}${o.title ? `<div class="x-st2">${esc(o.title)}</div>` : ''}`;
    const h = e.querySelector('.x-hold'); tl.fromTo(h, { y: 300, rotationX: 40, opacity: 0, transformPerspective: 1600 }, { y: 0, rotationX: 0, opacity: 1, duration: .6, ease: 'expo.out', immediateRender: true }, t);
    tl.fromTo(h.querySelector('img'), { scale: 1 }, { scale: 1.08, duration: Math.max(1, (o.until ?? t + 2) - t), ease: 'none', immediateRender: true }, t);
    e.querySelectorAll('.x-hl rect').forEach((r, k) => V16.draw(r, o.hl[k].at, .45));
    e.querySelectorAll('.x-cp').forEach((c, k) => V11.pop(c, o.chips[k].at, { y: 40, rotation: (k % 2 ? 8 : -8) }));
    if (o.title) V11.slam(e.querySelector('.x-st2'), o.titleAt ?? t + .1, 1.5); },

  // music player on a phone (play tap, progress runs), then an OBS card slams in and goes ON AIR
  pbmedia: (o, e, t) => { e.className += ' x-mda';
    e.innerHTML = `<div class="x-hold">${V16.phone(`<div class="x-art"><img src="${o.art}"></div><small class="x-src">${o.spot || ''}SPOTIFY</small><b class="x-tt">${esc(o.track || 'Midnight Circuit')}</b><span class="x-ar">${esc(o.artist || 'Neon Harbor')}</span><div class="x-pg"><i></i></div><div class="x-ct"><i>⏮</i><u class="x-pl"><s class="p1"></s><s class="p2"></s></u><i>⏭</i></div>`, 'music')}</div>
      <div class="x-obs"><div class="x-oh">${o.obs || ''}<b>OBS Studio</b></div><div class="x-air">ON AIR</div><div class="x-ob"><span>Camera</span><span class="on">Screen</span><span>BRB</span></div><div class="x-rec"><i></i><b>00:00</b></div></div>`;
    const hold = e.querySelector('.x-hold'); tl.fromTo(hold, { x: -300, rotation: -10, opacity: 0 }, { x: 0, rotation: -4, opacity: 1, duration: .55, ease: 'expo.out', immediateRender: true }, t);
    V11.pop(e.querySelector('.x-art'), t + .15, { rotation: -20 });
    const pl = e.querySelector('.x-pl'); V16.tap(e, pl, o.playAt); vis(pl.querySelector('.p1'), 0, o.playAt + .05); vis(pl.querySelector('.p2'), o.playAt + .05);
    tl.fromTo(e.querySelector('.x-pg i'), { scaleX: .1 }, { scaleX: .1, duration: .01, immediateRender: true }, t); tl.to(e.querySelector('.x-pg i'), { scaleX: .7, duration: 2, ease: 'none' }, o.playAt + .1);
    tl.to(e.querySelector('.x-art img'), { rotation: 360, duration: 3, ease: 'none' }, o.playAt);
    const ob = e.querySelector('.x-obs'); tl.fromTo(ob, { x: 600, rotation: 12, opacity: 0 }, { x: 0, rotation: 3, opacity: 1, duration: .45, ease: 'back.out(1.3)', immediateRender: true }, o.obsAt - .1);
    tl.to(hold, { x: 10, scale: .92, duration: .4, ease: 'power2.out' }, o.obsAt - .1);
    const air = e.querySelector('.x-air'); on(air, o.obsAt + .3); tl.fromTo(air, { scale: 1 }, { scale: 1.08, duration: .12, yoyo: true, repeat: 1, immediateRender: false }, o.obsAt + .3);
    V12.count(e.querySelector('.x-rec b'), 0, 3, o.obsAt + .35, 1.5, (v) => '00:0' + Math.floor(v)); },

  // a control deck: keys light and press in a wave, tap ripples; mute, lock and screen-off land last
  pbdeck: (o, e, t) => { e.className += ' x-dck';
    e.innerHTML = `<div class="x-dh"><b>${esc(o.title || 'control deck')}</b></div><div class="x-kg">${o.keys.map((k) => `<div class="x-k" style="--c:${k.c}"><i>${k.ic}</i><b>${esc(k.n)}</b></div>`).join('')}</div>`;
    V11.pop(e.querySelector('.x-dh'), t + .02, { y: -20 });
    const ks = e.querySelectorAll('.x-k'); ks.forEach((k, j) => tl.fromTo(k, { y: 80, opacity: 0, rotationX: 60, transformPerspective: 900 }, { y: 0, opacity: 1, rotationX: 0, duration: .45, ease: 'expo.out', immediateRender: true }, t + .05 + j * .045));
    ks.forEach((k, j) => { const a = o.keys[j].at; if (a == null) return; on(k, a); V16.tap(e, k, a); }); },

  // the layout editor: a cursor drags a widget into a slot, then stretches another by its corner
  pbedit: (o, e, t) => { e.className += ' x-edt';
    e.innerHTML = `<div class="x-eb"><i></i><i></i><i></i><span>PhoneBox · layout editor</span></div><div class="x-ep2"><div class="x-eg"></div>
      <div class="x-et a"><small>clock</small><b>20:31</b></div><div class="x-et b"><small>CPU</small><b>28%</b></div><div class="x-et c"><small>music</small><b>▶ Midnight</b><u></u></div>
      <div class="x-et d"><small>${o.dragIc || ''} Claude</small><b>34%</b></div><div class="x-ghost"></div></div><div class="x-cur">${V11.cursor}</div>`;
    const P = e.querySelector('.x-ep2'), cur = e.querySelector('.x-cur'), d = e.querySelector('.x-et.d'), g = e.querySelector('.x-ghost'), c = e.querySelector('.x-et.c');
    tl.fromTo([e.querySelector('.x-eb'), P], { y: 200, opacity: 0 }, { y: 0, opacity: 1, duration: .55, ease: 'expo.out', stagger: .05, immediateRender: true }, t);
    e.querySelectorAll('.x-et').forEach((x, k) => V11.pop(x, t + .2 + k * .06));
    const a1 = o.dragAt, a2 = o.sizeAt;
    tl.fromTo(cur, { x: 760, y: 700, opacity: 0 }, { x: 640, y: 560, opacity: 1, duration: .3, ease: 'power2.out', immediateRender: true }, a1 - .35);
    vis(g, a1); tl.fromTo(g, { opacity: 0 }, { opacity: 1, duration: .2, immediateRender: false }, a1);
    tl.to([cur], { x: 140, y: 560, duration: .55, ease: 'power2.inOut' }, a1); tl.fromTo(d, { x: 0, y: 0, rotation: 0 }, { x: -500, y: 0, rotation: -4, duration: .55, ease: 'power2.inOut', immediateRender: false }, a1);
    tl.to(d, { rotation: 0, scale: 1, duration: .2, ease: 'back.out(3)' }, a1 + .55); tl.to(g, { opacity: 0, duration: .15 }, a1 + .55);
    tl.to(cur, { x: 760, y: 390, duration: .35, ease: 'power2.inOut' }, a2 - .35);
    tl.to(cur, { x: 860, y: 520, duration: .45, ease: 'power2.inOut' }, a2); tl.fromTo(c, { width: 340, height: 220 }, { width: 440, height: 350, duration: .45, ease: 'power2.inOut', immediateRender: false }, a2); },

  // a widget picker: toggles flip on for the ones you need, off for the rest; a check stamp lands
  pbpick: (o, e, t) => { e.className += ' x-pck';
    e.innerHTML = `<div class="x-ph2"><b>${esc(o.title || 'add widgets')}</b></div>` + o.rows.map((r) => `<div class="x-pr"><i>${r.ic}</i><b>${esc(r.n)}</b><u><s></s></u></div>`).join('') + `<div class="x-ok">${esc(o.stamp || 'only what you need')}</div>`;
    V11.pop(e.querySelector('.x-ph2'), t + .02, { y: -20 });
    e.querySelectorAll('.x-pr').forEach((r, k) => { const R = o.rows[k]; tl.fromTo(r, { x: k % 2 ? 300 : -300, opacity: 0 }, { x: 0, opacity: 1, duration: .45, ease: 'expo.out', immediateRender: true }, t + .05 + k * .06);
      if (R.on) { on(r, R.at); tl.fromTo(r.querySelector('s'), { x: 0 }, { x: 52, duration: .2, ease: 'back.out(2)', immediateRender: false }, R.at); }
      else tl.to(r, { opacity: .38, duration: .25 }, R.at); });
    tl.fromTo(e.querySelector('.x-ok'), { scale: 2.6, opacity: 0, rotation: -18 }, { scale: 1, opacity: 1, rotation: -6, duration: .4, ease: 'back.out(2)', immediateRender: true }, o.stampAt); },

  // three OS tiles flip in on their words, each with a check
  pbos: (o, e, t) => { e.className += ' x-os';
    e.innerHTML = `<div class="x-oh2">${esc(o.title || 'works on')}</div><div class="x-ot">${o.os.map((s) => `<div class="x-o"><div class="x-oc">${s.logo}</div><b>${esc(s.n)}</b><u>${V11.ck}</u></div>`).join('')}</div>`;
    V11.pop(e.querySelector('.x-oh2'), t + .02, { y: -20 });
    e.querySelectorAll('.x-o').forEach((x, k) => { const a = o.os[k].at; tl.fromTo(x, { rotationY: -100, opacity: 0, transformPerspective: 1000 }, { rotationY: 0, opacity: 1, duration: .55, ease: 'back.out(1.4)', immediateRender: true }, a - .12);
      V11.pop(x.querySelector('u'), a + .25); on(x, a + .25); }); },

  // the old phone, dust and a cobweb; days unused; UNUSED stamp
  pbrevive: (o, e, t) => { e.className += ' x-rev';
    e.innerHTML = `<svg class="x-web" viewBox="0 0 300 300"><path pathLength="1" d="M0 0 L300 300 M0 0 L300 120 M0 0 L120 300 M0 0 L300 0 M0 0 L0 300 M60 0 Q70 50 0 60 M130 0 Q140 120 0 130 M210 0 Q220 200 0 210"/></svg>
      <div class="x-hold">${V16.phone(V16.crack + '<div class="x-bat"><i></i></div>', 'old big')}</div><div class="x-dust">${V16.dust(30, 860, 1000)}</div><div class="x-stp">${esc(o.stamp || 'unused')}</div>`;
    tl.fromTo(e.querySelector('.x-hold'), { y: 120, scale: .9, opacity: 0, filter: 'grayscale(1) brightness(.7)' }, { y: 0, scale: 1, opacity: 1, duration: .6, ease: 'expo.out', immediateRender: true }, t);
    tl.fromTo(e.querySelector('.x-hold'), { rotation: -3 }, { rotation: 3, duration: .9, yoyo: true, repeat: 1, ease: 'sine.inOut', immediateRender: false }, t + .3);
    e.querySelectorAll('.x-web path').forEach((p) => V16.draw(p, t + .15, .9));
    V16.floatDust(e, t + .1, 1.6);
    tl.fromTo(e.querySelector('.x-bat i'), { opacity: 1 }, { opacity: .1, duration: .2, yoyo: true, repeat: 5, immediateRender: false }, t + .4);
    tl.fromTo(e.querySelector('.x-stp'), { scale: 2.8, opacity: 0, rotation: 18 }, { scale: 1, opacity: 1, rotation: 8, duration: .4, ease: 'back.out(2)', immediateRender: true }, o.stampAt); },

  // the phone stands on a desk stand, its screen lights with the real dashboard, sparkles, NEW PURPOSE
  pbpurpose: (o, e, t) => { e.className += ' x-pur';
    let sp = ''; for (let k = 0; k < 12; k++) sp += `<s style="--a:${k * 30}deg"></s>`;
    e.innerHTML = `<div class="x-glow"></div><div class="x-spk">${sp}</div><div class="x-hold">${V16.phone(`<img src="${o.img}">`, 'land big')}<i class="x-stand"></i></div><div class="x-np">${esc(o.stamp || 'new purpose')}</div>`;
    const h = e.querySelector('.x-hold'); tl.fromTo(h, { y: 400, rotationX: 60, opacity: 0, transformPerspective: 1600 }, { y: 0, rotationX: 0, opacity: 1, duration: .6, ease: 'expo.out', immediateRender: true }, t);
    const img = h.querySelector('img'); tl.fromTo(img, { opacity: 0, filter: 'brightness(3)' }, { opacity: 1, filter: 'brightness(1)', duration: .5, ease: 'power2.out', immediateRender: true }, o.lightAt);
    tl.fromTo(e.querySelector('.x-glow'), { opacity: 0, scale: .5 }, { opacity: 1, scale: 1, duration: .6, ease: 'expo.out', immediateRender: true }, o.lightAt);
    e.querySelectorAll('.x-spk s').forEach((s, k) => tl.fromTo(s, { scaleX: 0, opacity: 1 }, { scaleX: 1, opacity: 0, duration: .7, ease: 'power2.out', immediateRender: true }, o.lightAt + .05 + (k % 3) * .05));
    V11.slam(e.querySelector('.x-np'), o.stampAt, 1.8); },
});

// ---------- v17 (ReelMimic sample): one persistent "studio" world with a camera that travels between stations,
// a film-frame mascot that acts each line, and literal props for every key word (reference-style explaining, our kit look)
const V17 = {
  mascot: (cls) => `<svg class="w-mas ${cls || ''}" data-e="n" viewBox="-40 0 280 300">
    <g class="lg"><path d="M78 218 L72 272" /><path d="M122 218 L128 272" /><ellipse cx="66" cy="276" rx="18" ry="9"/><ellipse cx="134" cy="276" rx="18" ry="9"/></g>
    <g class="al"><path d="M22 140 Q-6 150 -18 182"/></g><g class="ar"><path d="M178 140 Q206 150 218 182"/></g>
    <rect class="bd" x="20" y="20" width="160" height="200" rx="28"/>
    ${[0, 1, 2, 3].map((i) => `<rect class="sp" x="30" y="${42 + i * 44}" width="14" height="22" rx="4"/><rect class="sp" x="156" y="${42 + i * 44}" width="14" height="22" rx="4"/>`).join('')}
    <g class="e e-n"><ellipse cx="80" cy="96" rx="11" ry="15"/><ellipse cx="120" cy="96" rx="11" ry="15"/><circle class="gl" cx="84" cy="90" r="4"/><circle class="gl" cx="124" cy="90" r="4"/></g>
    <g class="e e-h"><path class="ht" d="M80 108 C60 92 66 76 80 86 C94 76 100 92 80 108Z"/><path class="ht" d="M120 108 C100 92 106 76 120 86 C134 76 140 92 120 108Z"/></g>
    <g class="e e-s"><path class="st" d="M80 80 L85 92 L98 93 L88 101 L91 114 L80 107 L69 114 L72 101 L62 93 L75 92Z"/><path class="st" d="M120 80 L125 92 L138 93 L128 101 L131 114 L120 107 L109 114 L112 101 L102 93 L115 92Z"/></g>
    <g class="e e-j"><path class="jy" d="M68 100 Q80 84 92 100"/><path class="jy" d="M108 100 Q120 84 132 100"/></g>
    <ellipse class="ck" cx="62" cy="128" rx="10" ry="6"/><ellipse class="ck" cx="138" cy="128" rx="10" ry="6"/>
    <path class="mo" d="M86 134 Q100 148 114 134"/><ellipse class="mo2" cx="100" cy="140" rx="11" ry="13"/></svg>`,
  logo: (s) => `<svg viewBox="0 0 32 32" width="${s}" height="${s}"><defs><linearGradient id="rmg" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#7A6BFF"/><stop offset=".55" stop-color="#E86BD2"/><stop offset="1" stop-color="#FF9D5C"/></linearGradient></defs><rect x="1.5" y="1.5" width="29" height="29" rx="9" fill="url(#rmg)"/><rect x="7" y="9" width="12" height="14" rx="3.2" fill="none" stroke="#fff" stroke-width="2" opacity=".55"/><rect x="12" y="9" width="12" height="14" rx="3.2" fill="#fff"/><path d="M16.4 13v6l4.6-3z" fill="#B65CE0"/></svg>`,
  emo: (m, e, t) => tl.set(m, { attr: { 'data-e': e } }, t),
  walk: (m, x0, x1, t, d) => { tl.fromTo(m, { x: x0 }, { x: x1, duration: d, ease: 'power1.inOut', immediateRender: false }, t);
    tl.fromTo(m, { y: 0 }, { y: -14, duration: d / 6, yoyo: true, repeat: 5, ease: 'sine.inOut', immediateRender: false }, t); },
};
Object.assign(B, {
  rmworld: (o, e, t) => { e.className += ' w-st';
    const icons = o.icons || {};
    let frames = ''; for (let k = 0; k < 6; k++) frames += `<div class="w-fr" style="left:${k * 118}px"><i style="left:${20 + k * 8}px;top:${18 + [0, 30, 54, 30, 0, 20][k]}px"></i></div>`;
    const items = [
      ['edits', `<svg viewBox="0 0 140 120"><rect x="2" y="30" width="36" height="60" rx="6" class="wq-fo"/><rect x="48" y="30" width="54" height="60" rx="6" class="wq-fy"/><rect x="112" y="30" width="26" height="60" rx="6" class="wq-ft"/><path d="M43 10 L43 110 M107 10 L107 110" class="wq-cut"/></svg>`],
      ['transitions', `<svg viewBox="0 0 140 120"><rect x="10" y="22" width="80" height="62" rx="8" class="wq-ft"/><rect x="50" y="38" width="80" height="62" rx="8" class="wq-fo"/><path d="M40 108 L108 14" class="wq-wipe" pathLength="1"/></svg>`],
      ['timing', `<svg viewBox="0 0 140 120"><path d="M40 108 L70 10 L100 108Z" class="wq-fy"/><g class="arm"><path d="M70 96 L70 24" class="wq-mt"/><circle cx="70" cy="44" r="8" class="wq-mtb"/></g></svg>`],
      ['colors', `<svg viewBox="0 0 140 120"><path d="M70 10 C26 10 8 46 18 76 C26 100 58 92 60 104 C64 116 120 110 128 70 C136 30 106 10 70 10Z" class="wq-pal"/><circle cx="44" cy="44" r="11" style="fill:#e5372d"/><circle cx="72" cy="32" r="11" style="fill:#ffd166"/><circle cx="100" cy="46" r="11" style="fill:#4fd1c5"/><circle cx="98" cy="76" r="11" style="fill:#ff8a3d"/></svg>`],
      ['camera', `<svg viewBox="0 0 140 120"><path d="M8 104 H132" class="wq-trk"/><g class="cam"><rect x="34" y="40" width="64" height="44" rx="8" class="wq-fc"/><path d="M98 52 L120 42 L120 82 L98 72Z" class="wq-fc"/><circle cx="58" cy="30" r="12" class="wq-fc"/><circle cx="84" cy="30" r="12" class="wq-fc"/><circle cx="50" cy="96" r="7" class="wq-fc"/><circle cx="84" cy="96" r="7" class="wq-fc"/></g><path d="M20 20 L4 20 M4 20 L12 12 M4 20 L12 28 M120 20 L136 20 M136 20 L128 12 M136 20 L128 28" class="wq-arw"/></svg>`]];
    e.innerHTML = `<div class="w-world">
      <div class="w-wall"></div><div class="w-floor"></div>
      <!-- station A -->
      <div class="w-stand"></div>
      <div class="w-ph"><div class="w-scr"><i class="w-ln"></i><i class="w-sh"></i><i class="w-ball"></i><i class="w-gh g1"></i><i class="w-gh g2"></i><div class="w-pb"><i></i></div><b class="w-play">▶</b></div></div>
      <div class="w-hearts"><i>❤</i><i>❤</i><i>❤</i></div>
      <div class="w-th"><i class="c1"></i><i class="c2"></i><div class="w-cv"><svg viewBox="0 0 200 140"><path class="pen" pathLength="1" d="M30 110 C 60 20, 100 20, 120 70 S 170 120, 180 40"/><circle class="dot" cx="150" cy="60" r="22"/></svg><b class="w-ai">AI ✦</b></div></div>
      <!-- station B: the machine -->
      <div class="w-mc">
        <svg class="w-box" viewBox="0 0 620 560"><path class="top" d="M0 90 L90 0 L620 0 L530 90Z"/><path class="side" d="M530 90 L620 0 L620 470 L530 560Z"/><rect class="front" x="0" y="90" width="530" height="470"/>
          <path class="slot" d="M230 52 L262 26 L460 26 L428 52Z"/><circle class="gear" cx="575" cy="200" r="28"/><path class="chute" d="M540 400 L610 340 L610 440 L540 500Z"/></svg>
        <div class="w-lens"><div class="w-iris"></div><i class="w-glint"></i><i class="w-beam"></i></div>
        <div class="w-np"><span class="w-lg">${V17.logo(64)}</span><b>ReelMimic</b><div class="w-strip">${'<i></i>'.repeat(8)}</div></div>
        <div class="w-leds"><i></i><i></i><i></i></div>
        <div class="w-gh2">${icons.github || ''}<b>open source</b></div>
      </div>
      <div class="w-yt">${icons.youtube || ''}<span>youtube.com/watch…</span></div>
      <div class="w-pr"><span class="w-q"></span><i class="w-car"></i></div>
      <!-- station C: style DNA shelf -->
      <div class="w-film">${frames}<div class="w-scn"></div></div>
      <div class="w-sign">STYLE DNA</div><div class="w-shelf"></div>
      ${items.map(([k, svg], i) => `<div class="w-it it${i}" style="left:${2100 + i * 162}px">${svg}<b>${k}</b></div>`).join('')}
      ${V17.mascot('m1')}
    </div>`;
    const wd = e.querySelector('.w-world'), M = e.querySelector('.w-mas'), cam = (cx, cy, s, at, d) => tl.to(wd, { x: 540 - cx * s, y: 550 - cy * s, scale: s, duration: d, ease: 'power3.inOut' }, at);
    tl.set(wd, { x: 540 - 730 * 1.75, y: 550 - 540 * 1.75, scale: 1.75, transformOrigin: '0 0' }, t);
    cam(470, 530, 1.3, t + .75, .9);
    // A: an animated video plays; the mascot falls for it and wishes
    tl.fromTo(e.querySelector('.w-ph'), { y: 700, rotation: 8 }, { y: 0, rotation: 0, duration: .6, ease: 'expo.out', immediateRender: true }, t);
    const ball = e.querySelector('.w-ball'), sh = e.querySelector('.w-sh');
    tl.fromTo(ball, { y: 0 }, { y: 190, duration: .32, ease: 'power2.in', yoyo: true, repeat: 15, immediateRender: true }, t + .3);
    tl.fromTo(sh, { scale: .4, opacity: .3 }, { scale: 1, opacity: .8, duration: .32, ease: 'power2.in', yoyo: true, repeat: 15, immediateRender: true }, t + .3);
    tl.fromTo(e.querySelector('.w-pb i'), { scaleX: 0 }, { scaleX: 1, duration: 5, ease: 'none', transformOrigin: '0 50%', immediateRender: true }, t + .3);
    tl.fromTo(M, { x: 120, y: 0, opacity: 0 }, { x: 120, opacity: 1, duration: .01, immediateRender: true }, t);
    tl.fromTo(M, { y: 260 }, { y: 0, duration: .55, ease: 'back.out(1.6)', immediateRender: true }, t + .15);
    V17.emo(M, 'n', t); V17.emo(M, 'h', o.loveAt);
    e.querySelectorAll('.w-hearts i').forEach((h, k) => tl.fromTo(h, { y: 0, opacity: 0, scale: .4 }, { y: -170, opacity: 1, scale: 1.2, duration: 1.1, ease: 'sine.out', immediateRender: true }, o.loveAt + k * .18));
    const th = e.querySelector('.w-th'); tl.fromTo(th, { scale: 0, opacity: 0, transformOrigin: '20% 100%' }, { scale: 1, opacity: 1, duration: .45, ease: 'back.out(1.8)', immediateRender: true }, o.wishAt);
    V17.emo(M, 'n', o.wishAt); tl.to(M.querySelector('.ar'), { rotation: -50, transformOrigin: '0% 0%', duration: .3 }, o.wishAt);
    V16.draw(e.querySelector('.pen'), o.wishAt + .3, .9);
    V11.pop(e.querySelector('.w-cv .dot'), o.simAt, { scale: 0 });
    V11.slam(e.querySelector('.w-ai'), o.aiAt, 1.6); V17.emo(M, 's', o.aiAt);
    // B: meet the machine
    cam(1580, 560, 1.2, o.meetAt - .35, .75);
    tl.fromTo(e.querySelector('.w-mc'), { y: 120, opacity: 0 }, { y: 0, opacity: 1, duration: .6, ease: 'back.out(1.3)', immediateRender: true }, o.meetAt - .2);
    const np = e.querySelector('.w-np'); tl.fromTo(np.querySelector('.w-lg'), { scale: 0, rotation: -90 }, { scale: 1, rotation: 0, duration: .5, ease: 'back.out(2)', immediateRender: true }, o.nameAt);
    tl.fromTo(np.querySelector('b'), { opacity: 0, x: -20 }, { opacity: 1, x: 0, duration: .35, immediateRender: true }, o.nameAt + .12);
    V11.pop(e.querySelector('.w-gh2'), o.osAt, { rotation: -10 });
    on(e.querySelector('.w-mc'), o.powerAt);
    tl.fromTo(e.querySelector('.w-iris'), { scale: .2, opacity: .3 }, { scale: 1, opacity: 1, duration: .5, ease: 'back.out(1.6)', immediateRender: true }, o.powerAt);
    tl.to(e.querySelector('.gear'), { rotation: 360, transformOrigin: '50% 50%', duration: 3, ease: 'none', repeat: 3 }, o.powerAt);
    e.querySelectorAll('.w-leds i').forEach((l, k) => tl.fromTo(l, { opacity: .25 }, { opacity: 1, duration: .15, yoyo: true, repeat: 13, immediateRender: false }, o.powerAt + k * .12));
    // B: the mascot brings the video; a YouTube link; the prompt
    tl.set(M, { x: 740, y: 0 }, o.meetAt + .5); V17.emo(M, 'j', o.meetAt + .5); tl.set(M.querySelector('.ar'), { rotation: 0 }, o.meetAt + .5);
    const ph = e.querySelector('.w-ph');
    tl.set(ph, { left: 860, top: 150, scale: .45, transformOrigin: '50% 50%' }, o.upAt - .55);
    V17.walk(M, 740, 1120, o.upAt - .55, .55); tl.fromTo(ph, { x: -160 }, { x: 300, duration: .55, ease: 'power1.inOut', immediateRender: false }, o.upAt - .55);
    tl.to(M.querySelectorAll('.al,.ar'), { rotation: (k) => (k ? -120 : 120), transformOrigin: (k) => (k ? '0% 0%' : '100% 0%'), duration: .3 }, o.upAt - .55);
    tl.to(ph, { x: 690, y: -150, rotation: 16, duration: .45, ease: 'power2.out' }, o.refAt);
    tl.to(ph, { y: -90, scale: .06, opacity: 0, duration: .3, ease: 'power2.in' }, o.refAt + .42);
    tl.to(M.querySelectorAll('.al,.ar'), { rotation: 0, duration: .3 }, o.refAt + .2);
    const yt = e.querySelector('.w-yt'); tl.fromTo(yt, { x: 700, rotation: 14, opacity: 0 }, { x: 0, rotation: -4, opacity: 1, duration: .45, ease: 'back.out(1.4)', immediateRender: true }, o.ytAt - .15);
    tl.to(yt, { x: -120, y: 160, scale: .1, opacity: 0, duration: .35, ease: 'power2.in' }, o.ytAt + .55);
    const pr = e.querySelector('.w-pr'); tl.fromTo(pr, { scale: 0, opacity: 0, transformOrigin: '10% 100%' }, { scale: 1, opacity: 1, duration: .4, ease: 'back.out(1.8)', immediateRender: true }, o.tellAt);
    const q = o.prompt || 'a fox chef cooking ramen', qo = { n: 0 };
    tl.fromTo(qo, { n: 0 }, { n: q.length, duration: .85, ease: 'none', immediateRender: false, onUpdate: () => (e.querySelector('.w-q').textContent = q.slice(0, Math.round(qo.n))) }, o.tellAt + .2);
    V17.emo(M, 'n', o.tellAt);
    tl.to(pr, { x: 380, y: 60, scale: .1, opacity: 0, duration: .4, ease: 'power2.in' }, o.createAt + .1);
    // B -> analyse: lens scans, then the camera travels to the shelf
    tl.fromTo(e.querySelector('.w-beam'), { opacity: 0, rotation: -30 }, { opacity: 1, rotation: 30, duration: .6, ease: 'sine.inOut', yoyo: true, repeat: 1, transformOrigin: '0% 50%', immediateRender: true }, o.anAt - .1);
    e.querySelectorAll('.w-strip i').forEach((s, k) => tl.fromTo(s, { opacity: .15 }, { opacity: 1, duration: .1, immediateRender: true }, o.anAt + k * .06));
    cam(2495, 520, 1.1, o.anAt + .45, .8);
    tl.fromTo(e.querySelector('.w-film'), { x: -500, opacity: 0 }, { x: 0, opacity: 1, duration: .6, ease: 'expo.out', immediateRender: true }, o.anAt + .55);
    tl.fromTo(e.querySelector('.w-scn'), { left: -20 }, { left: 720, duration: .7, ease: 'none', immediateRender: true }, o.anAt + .9);
    tl.fromTo([e.querySelector('.w-sign'), e.querySelector('.w-shelf')], { opacity: 0, y: 30 }, { opacity: 1, y: 0, duration: .4, stagger: .08, immediateRender: true }, o.anAt + .7);
    // editing style: the strip gets cut into shots of different lengths
    e.querySelectorAll('.w-fr').forEach((f, k) => tl.to(f, { x: [0, 14, 40, 54, 80, 94][k], duration: .3, ease: 'back.out(2)' }, o.editAt));
    e.querySelectorAll('.w-it').forEach((it, k) => { const a = o.its[k];
      tl.fromTo(it, { x: 1820 - (2100 + k * 162), y: -60, scale: .3, opacity: 0, rotation: -30 }, { x: 0, y: 0, scale: 1, opacity: 1, rotation: 0, duration: .5, ease: 'back.out(1.5)', immediateRender: true }, a - .1); });
    tl.fromTo(e.querySelector('.it2 .arm'), { rotation: -22 }, { rotation: 22, duration: .3, yoyo: true, repeat: 7, ease: 'sine.inOut', transformOrigin: '50% 90%', immediateRender: true }, o.its[2]);
    tl.fromTo(e.querySelector('.it4 .cam'), { x: -14 }, { x: 14, duration: .5, yoyo: true, repeat: 3, ease: 'sine.inOut', immediateRender: true }, o.its[4]);
    tl.fromTo(e.querySelector('.it1 .wq-wipe'), { strokeDashoffset: 1 }, { strokeDashoffset: 0, duration: .4, immediateRender: true }, o.its[1] + .2);
  },
});

// ---------- v17b: the full ReelMimic world (7 stations, every prop kept inside the frame margins at rest)
Object.assign(B, {
  rmworld2: (o, e, t) => { e.className += ' w-st w-st2';
    const I = o.imgs || {}, ic = o.icons || {}, img = (k, cls) => `<img class="${cls || ''}" src="${I[k]}">`;
    const mini = (k, c) => `<div class="w-ag" style="left:${3080 + k * 140}px;--mb:${c}">${V17.mascot('mini')}<div class="w-agc">${img('nb' + (k % 4))}</div></div>`;
    const items = [
      ['edits', `<svg viewBox="0 0 140 120"><rect x="2" y="30" width="36" height="60" rx="6" class="wq-fo"/><rect x="48" y="30" width="54" height="60" rx="6" class="wq-fy"/><rect x="112" y="30" width="26" height="60" rx="6" class="wq-ft"/><path d="M43 10 L43 110 M107 10 L107 110" class="wq-cut"/></svg>`],
      ['transitions', `<svg viewBox="0 0 140 120"><rect x="10" y="22" width="80" height="62" rx="8" class="wq-ft"/><rect x="50" y="38" width="80" height="62" rx="8" class="wq-fo"/><path d="M40 108 L108 14" class="wq-wipe" pathLength="1"/></svg>`],
      ['timing', `<svg viewBox="0 0 140 120"><path d="M40 108 L70 10 L100 108Z" class="wq-fy"/><g class="arm"><path d="M70 96 L70 24" class="wq-mt"/><circle cx="70" cy="44" r="8" class="wq-mtb"/></g></svg>`],
      ['colors', `<svg viewBox="0 0 140 120"><path d="M70 10 C26 10 8 46 18 76 C26 100 58 92 60 104 C64 116 120 110 128 70 C136 30 106 10 70 10Z" class="wq-pal"/><circle cx="44" cy="44" r="11" style="fill:#e5372d"/><circle cx="72" cy="32" r="11" style="fill:#ffd166"/><circle cx="100" cy="46" r="11" style="fill:#4fd1c5"/><circle cx="98" cy="76" r="11" style="fill:#ff8a3d"/></svg>`],
      ['camera', `<svg viewBox="0 0 140 120"><path d="M8 104 H132" class="wq-trk"/><g class="cam"><rect x="34" y="40" width="64" height="44" rx="8" class="wq-fc"/><path d="M98 52 L120 42 L120 82 L98 72Z" class="wq-fc"/><circle cx="58" cy="30" r="12" class="wq-fc"/><circle cx="84" cy="30" r="12" class="wq-fc"/><circle cx="50" cy="96" r="7" class="wq-fc"/><circle cx="84" cy="96" r="7" class="wq-fc"/></g><path d="M20 20 L4 20 M4 20 L12 12 M4 20 L12 28 M120 20 L136 20 M136 20 L128 12 M136 20 L128 28" class="wq-arw"/></svg>`]];
    const styles = [['watercolor', 'st-water'], ['anime', 'st-anime'], ['pixel art', 'st-pixel'], ['motion graphics', 'st-motion']];
    e.innerHTML = `<div class="w-world">
      <div class="w-wall"></div><div class="w-floor"></div>
      <div class="w-tbl"></div><div class="w-tv"><div class="w-tvs" data-c="0"></div><i class="ant a1"></i><i class="ant a2"></i><i class="knob"></i></div>
      <div class="w-hearts"><i>❤</i><i>❤</i><i>❤</i></div>
      <div class="w-th"><i class="c1"></i><i class="c2"></i><div class="w-cv"><svg viewBox="0 0 200 140"><path class="pen" pathLength="1" d="M30 110 C 60 20, 100 20, 120 70 S 170 120, 180 40"/><circle class="dot" cx="150" cy="60" r="22"/></svg></div><b class="w-ai">AI ✦</b></div>
      <div class="w-mcw"><div class="w-mc w-mc2">
        <svg class="w-box" viewBox="0 0 620 560"><path class="top" d="M0 90 L90 0 L620 0 L530 90Z"/><path class="side" d="M530 90 L620 0 L620 470 L530 560Z"/><rect class="front" x="0" y="90" width="530" height="470"/>
          <path class="slot" d="M230 52 L262 26 L460 26 L428 52Z"/><circle class="gear" cx="575" cy="200" r="28"/></svg>
        <div class="w-lens"><div class="w-iris"></div><i class="w-glint"></i><i class="w-beam"></i></div>
        <div class="w-np"><span class="w-lg">${V17.logo(64)}</span><b>ReelMimic</b><div class="w-strip">${'<i></i>'.repeat(8)}</div></div>
        <div class="w-leds"><i></i><i></i><i></i></div>
        <div class="w-gh2">${ic.github || ''}<b>open source</b></div>
      </div></div>
      <div class="w-card"><div class="w-tvs" data-c="1"></div></div>
      <div class="w-yt">${ic.youtube || ''}<span>youtube.com/watch…</span></div>
      <div class="w-pr"><span class="w-q"></span><i class="w-car"></i></div>
      <div class="w-film">${[0, 1, 2, 3, 4, 5].map((k) => `<div class="w-fr" style="left:${k * 118}px">${img('sf' + k)}</div>`).join('')}<div class="w-scn"></div></div>
      <div class="w-sign">STYLE DNA</div><div class="w-shelf"></div>
      ${items.map(([k, svg], i) => `<div class="w-it it${i}" style="left:${2180 + i * 158}px">${svg}<b>${k}</b></div>`).join('')}
      <div class="w-plate p1">${ic.claude || ''}<b>Claude Code</b></div><b class="w-or">or</b><div class="w-plate p2">${ic.openai || ''}<b>Codex</b></div>
      <div class="w-big"><div class="w-bgrid">${[0, 1, 2, 3, 4, 5].map((k) => `<i>${img('nb' + (k % 4))}</i>`).join('')}</div><div class="w-tvs" data-c="2"></div><b class="w-new">NEW · 2D</b></div>
      <div class="w-match">✓ same style DNA</div>
      ${['#4fd1c5', '#ffd166', '#ff8a3d', '#b28cff', '#ff6fb5', '#9be15d'].map((c, k) => mini(k, c)).join('')}
      ${styles.map(([n, k], i) => `<div class="w-sty s${i}" style="left:${4105 + (i % 2) * 410}px;top:${130 + Math.floor(i / 2) * 244}px">${img(k)}<b>${n}</b></div>`).join('')}
      <div class="w-more">${[['crayon', 'st-crayon'], ['whiteboard', 'st-white'], ['paper cut-out', 'st-paper']].map(([n, k]) => `<span>${img(k)}${n}</span>`).join('')}<span class="pl">+ more</span></div>
      <div class="w-best">★ the best part</div>
      <div class="w-rv">${img('nb1', 'v1')}${img('nb3', 'v2')}<b class="w-vt">shot 03 · v1</b><div class="w-x">✗ timing off</div><div class="w-ok">✓ approved</div></div>
      <div class="w-mag"><i></i></div>
      <div class="w-belt">${[0, 1, 2, 3].map((k) => `<i>${img('nb' + k)}</i>`).join('')}</div>
      <div class="w-rtag">reviewer agent</div>
      <div class="w-rev" style="--mb:#4fd1c5">${V17.mascot('rvm')}</div>
      <div class="w-tag"><i class="hole"></i><b>FREE</b><span>$0 · MIT</span></div>
      <div class="w-gh3">${ic.github || ''}<b>open source</b></div>
      <div class="w-acc"><div class="hd">Your account</div><div class="r">${ic.claude || ''}<b>Claude Code</b><u><s></s></u></div><div class="r">${ic.openai || ''}<b>Codex</b><u><s></s></u></div><div class="nt">uses your plan's usage</div></div>
      ${V17.mascot('m1')}
    </div>`;
    // clips into their screens
    (o.clips || []).forEach((c, k) => { const v = document.getElementById(c.vid), box = e.querySelectorAll('.w-tvs')[k]; if (v && box) { v.style.cssText = 'width:100%;height:100%;object-fit:cover;display:block'; box.appendChild(v); } });
    const wd = e.querySelector('.w-world'), M = e.querySelector('.w-mas.m1'), cam = (cx, cy, s, at, d) => tl.to(wd, { x: 540 - cx * s, y: 490 - cy * s, scale: s, duration: d, ease: 'power3.inOut' }, at);
    tl.set(wd, { x: 540 - 740 * 1.8, y: 490 - 435 * 1.8, scale: 1.8, transformOrigin: '0 0' }, t);
    const S = o.st;
    cam(580, 470, 1.15, t + .8, .9);
    // A
    tl.fromTo(e.querySelector('.w-tv'), { scale: .85, opacity: 0 }, { scale: 1, opacity: 1, duration: .5, ease: 'back.out(1.4)', immediateRender: true }, t);
    tl.fromTo(M, { x: 180, y: 300 }, { x: 180, y: 0, duration: .55, ease: 'back.out(1.6)', immediateRender: true }, t + .5);
    V17.emo(M, 'n', t); V17.emo(M, 'h', o.loveAt);
    e.querySelectorAll('.w-hearts i').forEach((h, k) => tl.fromTo(h, { y: 0, opacity: 0, scale: .4 }, { y: -150, opacity: 1, scale: 1.2, duration: 1.1, ease: 'sine.out', immediateRender: true }, o.loveAt + k * .18));
    tl.fromTo(e.querySelector('.w-th'), { scale: 0, opacity: 0, transformOrigin: '35% 100%' }, { scale: 1, opacity: 1, duration: .45, ease: 'back.out(1.8)', immediateRender: true }, o.wishAt);
    V17.emo(M, 'n', o.wishAt); tl.to(M.querySelector('.ar'), { rotation: -50, transformOrigin: '0% 0%', duration: .3 }, o.wishAt);
    V16.draw(e.querySelector('.w-th .pen'), o.wishAt + .3, .9); V11.pop(e.querySelector('.w-th .dot'), o.simAt, { scale: 0 });
    V11.slam(e.querySelector('.w-ai'), o.aiAt, 1.6); V17.emo(M, 's', o.aiAt);
    // B
    cam(1600, 470, 1.15, o.meetAt - .35, .75);
    tl.fromTo(e.querySelector('.w-mc2'), { y: 120, opacity: 0 }, { y: 0, opacity: 1, duration: .6, ease: 'back.out(1.3)', immediateRender: true }, o.meetAt - .2);
    const np = e.querySelector('.w-np'); tl.fromTo(np.querySelector('.w-lg'), { scale: 0, rotation: -90 }, { scale: 1, rotation: 0, duration: .5, ease: 'back.out(2)', immediateRender: true }, o.nameAt);
    tl.fromTo(np.querySelector('b'), { opacity: 0, x: -20 }, { opacity: 1, x: 0, duration: .35, immediateRender: true }, o.nameAt + .12);
    V11.pop(e.querySelector('.w-gh2'), o.osAt, { rotation: -6 });
    on(e.querySelector('.w-mc2'), o.powerAt);
    tl.fromTo(e.querySelector('.w-mc2 .w-iris'), { scale: .2, opacity: .3 }, { scale: 1, opacity: 1, duration: .5, ease: 'back.out(1.6)', immediateRender: true }, o.powerAt);
    tl.to(e.querySelector('.w-mc2 .gear'), { rotation: 360, transformOrigin: '50% 50%', duration: 3, ease: 'none', repeat: 3 }, o.powerAt);
    e.querySelectorAll('.w-mc2 .w-leds i').forEach((l, k) => tl.fromTo(l, { opacity: .25 }, { opacity: 1, duration: .15, yoyo: true, repeat: 13, immediateRender: false }, o.powerAt + k * .12));
    tl.set(M, { x: 800, y: 0 }, o.meetAt + .5); V17.emo(M, 'j', o.meetAt + .5); tl.set(M.querySelector('.ar'), { rotation: 0 }, o.meetAt + .5);
    const cd = e.querySelector('.w-card');
    V17.walk(M, 800, 1190, o.upAt - .6, .6); tl.set(cd, { opacity: 1 }, o.upAt - .6); tl.fromTo(cd, { x: -290 }, { x: 0, duration: .6, ease: 'power1.inOut', immediateRender: true }, o.upAt - .6);
    tl.to(M.querySelectorAll('.al,.ar'), { rotation: (k) => (k ? -120 : 120), transformOrigin: (k) => (k ? '0% 0%' : '100% 0%'), duration: .3 }, o.upAt - .6);
    tl.to(cd, { x: 420, y: -140, rotation: 12, duration: .4, ease: 'power2.out' }, o.refAt);
    tl.to(cd, { y: -40, scale: .05, opacity: 0, duration: .3, ease: 'power2.in' }, o.refAt + .38);
    tl.to(M.querySelectorAll('.al,.ar'), { rotation: 0, duration: .3 }, o.refAt + .2);
    const yt = e.querySelector('.w-yt'); tl.fromTo(yt, { x: 500, rotation: 14, opacity: 0 }, { x: 0, rotation: -3, opacity: 1, duration: .45, ease: 'back.out(1.4)', immediateRender: true }, o.ytAt - .15);
    tl.to(yt, { x: -60, y: 170, scale: .05, opacity: 0, duration: .35, ease: 'power2.in' }, o.ytAt + .55);
    const pr = e.querySelector('.w-pr'); tl.fromTo(pr, { scale: 0, opacity: 0, transformOrigin: '10% 100%' }, { scale: 1, opacity: 1, duration: .4, ease: 'back.out(1.8)', immediateRender: true }, o.tellAt);
    const q = o.prompt || 'a fox chef cooking ramen', qo = { n: 0 };
    tl.fromTo(qo, { n: 0 }, { n: q.length, duration: .8, ease: 'none', immediateRender: false, onUpdate: () => (e.querySelector('.w-q').textContent = q.slice(0, Math.round(qo.n))) }, o.tellAt + .2);
    V17.emo(M, 'n', o.tellAt);
    tl.to(pr, { x: 330, y: 80, scale: .05, opacity: 0, duration: .4, ease: 'power2.in' }, o.createAt + .1);
    tl.fromTo(e.querySelector('.w-mc2 .w-beam'), { opacity: 0, rotation: -25 }, { opacity: 1, rotation: 25, duration: .55, ease: 'sine.inOut', yoyo: true, repeat: 1, transformOrigin: '0% 50%', immediateRender: true }, o.anAt - .1);
    e.querySelectorAll('.w-mc2 .w-strip i').forEach((s, k) => tl.fromTo(s, { opacity: .15 }, { opacity: 1, duration: .1, immediateRender: true }, o.anAt + k * .06));
    // C
    cam(2560, 480, 1.1, o.anAt + .45, .8);
    tl.fromTo(e.querySelector('.w-film'), { x: -400, opacity: 0 }, { x: 0, opacity: 1, duration: .6, ease: 'expo.out', immediateRender: true }, o.anAt + .55);
    tl.fromTo(e.querySelector('.w-scn'), { left: -20 }, { left: 700, duration: .7, ease: 'none', immediateRender: true }, o.anAt + .9);
    tl.fromTo([e.querySelector('.w-sign'), e.querySelector('.w-shelf')], { opacity: 0, y: 30 }, { opacity: 1, y: 0, duration: .4, stagger: .08, immediateRender: true }, o.anAt + .7);
    e.querySelectorAll('.w-fr').forEach((f, k) => tl.to(f, { x: [-30, -14, 2, 18, 34, 50][k], duration: .3, ease: 'back.out(2)' }, o.editAt));
    e.querySelectorAll('.w-it').forEach((it, k) => tl.fromTo(it, { x: -420 - k * 158, y: -60, scale: .3, opacity: 0, rotation: -30 }, { x: 0, y: 0, scale: 1, opacity: 1, rotation: 0, duration: .5, ease: 'back.out(1.5)', immediateRender: true }, o.its[k] - .1));
    tl.fromTo(e.querySelector('.w-st2 .it2 .arm'), { rotation: -22 }, { rotation: 22, duration: .3, yoyo: true, repeat: 7, ease: 'sine.inOut', transformOrigin: '50% 90%', immediateRender: true }, o.its[2]);
    tl.fromTo(e.querySelector('.w-st2 .it4 .cam'), { x: -14 }, { x: 14, duration: .5, yoyo: true, repeat: 3, ease: 'sine.inOut', immediateRender: true }, o.its[4]);
    tl.fromTo(e.querySelector('.w-st2 .it1 .wq-wipe'), { strokeDashoffset: 1 }, { strokeDashoffset: 0, duration: .4, immediateRender: true }, o.its[1] + .2);
    // D: Claude Code or Codex, many agents, a new video
    cam(3500, 480, 1.1, S.d, .8);
    V11.pop(e.querySelector('.w-plate.p1'), o.claudeAt, { y: -30 }); V11.pop(e.querySelector('.w-or'), o.codexAt - .15); V11.pop(e.querySelector('.w-plate.p2'), o.codexAt, { y: -30 });
    tl.fromTo(e.querySelector('.w-big'), { opacity: 0, scale: .9 }, { opacity: 1, scale: 1, duration: .5, ease: 'back.out(1.4)', immediateRender: true }, S.d + .5);
    e.querySelectorAll('.w-ag').forEach((a, k) => { tl.fromTo(a, { y: 260 }, { y: 0, duration: .45, ease: 'back.out(1.6)', immediateRender: true }, o.agentsAt + k * .09);
      const c = a.querySelector('.w-agc'); tl.fromTo(c, { y: 0, opacity: 0 }, { opacity: 1, duration: .2, immediateRender: true }, o.agentsAt + .3 + k * .09);
      tl.to(c, { x: 3500 - (3080 + k * 140 + 70) + ((k % 3) - 1) * 150, y: -400 + Math.floor(k / 3) * 110, scale: .9, duration: .5, ease: 'power2.inOut' }, o.buildAt + k * .1);
      tl.to(c, { opacity: 0, duration: .15 }, o.buildAt + .5 + k * .1);
      const g = e.querySelectorAll('.w-bgrid i')[k]; tl.fromTo(g, { opacity: 0, scale: .6 }, { opacity: 1, scale: 1, duration: .2, immediateRender: true }, o.buildAt + .45 + k * .1); });
    e.querySelectorAll('.w-ag .w-mas').forEach((m) => { V17.emo(m, 'n', S.d); V17.emo(m, 'j', o.buildAt + .7); });
    tl.fromTo(e.querySelector('.w-big .w-tvs'), { opacity: 0 }, { opacity: 1, duration: .3, immediateRender: true }, o.newAt - .1);
    V11.pop(e.querySelector('.w-new'), o.newAt + .2, { rotation: -10 });
    V11.pop(e.querySelector('.w-match'), o.styleAt, { y: 20 });
    // E: styles
    cam(4500, 480, 1.1, S.e, .8);
    e.querySelectorAll('.w-sty').forEach((c, k) => { tl.fromTo(c, { rotationY: -90, opacity: 0, transformPerspective: 1200 }, { rotationY: 0, opacity: 1, duration: .5, ease: 'back.out(1.3)', immediateRender: true }, o.sty[k] - .15); on(c, o.sty[k]); if (k) tl.set(e.querySelectorAll('.w-sty')[k - 1], { attr: { 'data-on': 0 } }, o.sty[k]); });
    e.querySelectorAll('.w-more span').forEach((s, k) => tl.fromTo(s, { y: 40, opacity: 0 }, { y: 0, opacity: 1, duration: .35, ease: 'back.out(1.8)', immediateRender: true }, o.moreAt - .25 + k * .08));
    tl.set(e.querySelectorAll('.w-sty')[3], { attr: { 'data-on': 0 } }, o.moreAt);
    // F: review
    cam(5500, 480, 1.1, S.f, .8);
    V11.slam(e.querySelector('.w-best'), o.bestAt, 1.6);
    const rv = e.querySelector('.w-rev'), RM = rv.querySelector('.w-mas');
    tl.fromTo(rv, { x: -260, opacity: 0 }, { x: 0, opacity: 1, duration: .5, ease: 'back.out(1.4)', immediateRender: true }, S.f + .4); V17.emo(RM, 'n', S.f);
    tl.fromTo(e.querySelector('.w-rv'), { opacity: 0, y: 40 }, { opacity: 1, y: 0, duration: .45, ease: 'expo.out', immediateRender: true }, o.shotAt - .3);
    e.querySelectorAll('.w-belt i').forEach((b, k) => tl.fromTo(b, { x: 300, opacity: 0 }, { x: 0, opacity: 1, duration: .5, ease: 'expo.out', immediateRender: true }, o.everyAt + k * .1));
    const mg = e.querySelector('.w-mag'); tl.fromTo(mg, { x: -200, y: 200, opacity: 0 }, { x: 0, y: 0, opacity: 1, duration: .45, ease: 'power2.out', immediateRender: true }, o.revAt - .3);
    tl.to(mg, { x: 120, y: 30, duration: .5, ease: 'sine.inOut', yoyo: true, repeat: 1 }, o.revAt + .15);
    V11.pop(e.querySelector('.w-x'), o.revAt + .25, { rotation: -8 }); V17.emo(RM, 's', o.revAt);
    const v2 = e.querySelector('.w-rv .v2'); tl.fromTo(v2, { clipPath: 'inset(0 100% 0 0)' }, { clipPath: 'inset(0 0% 0 0)', duration: .5, ease: 'power2.inOut', immediateRender: true }, o.impAt);
    tl.to(e.querySelector('.w-x'), { opacity: 0, duration: .2 }, o.impAt); tl.call(() => {}, null, o.impAt);
    tl.set(e.querySelector('.w-vt'), { textContent: 'shot 03 · v2' }, o.impAt + .3);
    tl.fromTo(e.querySelector('.w-ok'), { scale: 2.4, opacity: 0, rotation: -18 }, { scale: 1, opacity: 1, rotation: -6, duration: .4, ease: 'back.out(2)', immediateRender: true }, o.impAt + .45);
    tl.to(mg, { opacity: 0, duration: .25 }, o.impAt + .2);
    V11.pop(e.querySelector('.w-rtag'), o.anotherAt, { y: 20 }); V17.emo(RM, 'j', o.anotherAt);
    // G: free
    cam(6400, 480, 1.1, S.g, .8);
    tl.fromTo(e.querySelector('.w-tag'), { rotation: -40, y: -300, opacity: 0, transformOrigin: '50% 0%' }, { rotation: 6, y: 0, opacity: 1, duration: .6, ease: 'back.out(1.6)', immediateRender: true }, o.freeAt - .15);
    tl.to(e.querySelector('.w-tag'), { rotation: -3, duration: .6, ease: 'sine.inOut', yoyo: true, repeat: 3 }, o.freeAt + .45);
    V11.pop(e.querySelector('.w-gh3'), o.openAt, { y: 20 });
    tl.fromTo(e.querySelector('.w-acc'), { x: 200, opacity: 0 }, { x: 0, opacity: 1, duration: .5, ease: 'expo.out', immediateRender: true }, o.usesAt - .2);
    e.querySelectorAll('.w-acc .r').forEach((r, k) => { const a = k ? o.accCodexAt : o.accClaudeAt; tl.fromTo(r, { opacity: .3 }, { opacity: 1, duration: .2, immediateRender: true }, a); tl.fromTo(r.querySelector('s'), { scaleX: 0 }, { scaleX: k ? .42 : .6, duration: .7, ease: 'power2.out', transformOrigin: '0 50%', immediateRender: true }, a); });
    if (o.capOffAt) tl.to('#cap', { opacity: 0, duration: .2 }, o.capOffAt);
  },
});

// ---------- v18 (Instagram Agent Skill reel): Instagram icon flips to Claude, account growth, repo card, 13 skill chips,
// real skill outputs (swipe file, hook ranking, 26 formulas, caption lint), carousel swipe, week calendar, profile audit,
// assistant chat, free + open source
const V18 = {
  rise: (el, t, o) => tl.fromTo(el, Object.assign({ y: 60, opacity: 0 }, o || {}), { x: 0, y: 0, rotation: 0, scale: 1, opacity: 1, duration: .5, ease: 'expo.out', immediateRender: true }, t),
  type: (el, txt, t, d) => { txt = SWAP(txt); const v = { n: 0 }; el.textContent = ''; tl.to(v, { n: txt.length, duration: d, ease: 'none', onUpdate: () => { el.textContent = txt.slice(0, Math.round(v.n)); } }, t); },
  tick: '<svg viewBox="0 0 24 24"><path d="M5 12.5 L10 17 L19 7"/></svg>',
};
Object.assign(B, {
  // hook: headline + a big Instagram icon that flips over to Claude; open-source chip; sparks
  g8hook: (o, e, t) => { e.className += ' g8 g8-hk';
    e.innerHTML = `<div class="g8-hd"><b class="c">CLAUDE</b> <b>RUNS YOUR</b><br><b>INSTAGRAM</b></div>
      <div class="g8-flip"><div class="g8-f fr">${o.ig}</div><div class="g8-f bk">${o.claude}</div></div>
      <div class="g8-oc">${o.gh}<b>OPEN SOURCE</b></div><div class="g8-sp">${'<i></i>'.repeat(8)}</div>`;
    tl.fromTo(e.querySelector('.g8-hd'), { scale: 1.06 }, { scale: 1, duration: .6, ease: 'expo.out', immediateRender: true }, t);
    const f = e.querySelector('.g8-flip');
    tl.fromTo(f, { scale: .82, rotation: -6 }, { scale: 1, rotation: 0, duration: .6, ease: 'back.out(1.6)', immediateRender: true }, t);
    tl.to(f, { y: -14, duration: .8, yoyo: true, repeat: 1, ease: 'sine.inOut' }, t + .6);
    V11.pop(e.querySelector('.g8-oc'), o.osAt, { y: 40, rotation: -8 });
    tl.to(f, { rotationY: 180, duration: .55, ease: 'back.out(1.3)' }, o.flipAt);
    e.querySelectorAll('.g8-sp i').forEach((s, k) => { const a = k / 8 * Math.PI * 2; tl.fromTo(s, { x: 0, y: 0, scale: 0, opacity: 1 }, { x: Math.cos(a) * 260, y: Math.sin(a) * 260, scale: 1, opacity: 0, duration: .7, ease: 'power3.out', immediateRender: true }, o.flipAt + .25); });
    V12.burst(f, o.flipAt + .3, '#D97757'); },

  // your account grows: profile header, follower count runs, the growth line draws with an arrow
  g8grow: (o, e, t) => { e.className += ' g8 g8-gr';
    e.innerHTML = `<div class="g8-pc"><div class="g8-ph"><div class="g8-av">${o.ig}</div><div class="g8-st"><div><b class="n">0</b><span>followers</span></div><div><b>${o.posts || 148}</b><span>posts</span></div></div></div>
      <svg class="g8-ch" viewBox="0 0 800 340" preserveAspectRatio="none"><path class="gr" d="M0 80 H800 M0 170 H800 M0 260 H800"/><path class="ar" d="M0 330 L800 330 L800 300 C 560 260, 480 210, 360 230 C 240 250, 150 300, 0 318Z"/><path class="ln" pathLength="1" d="M0 318 C 150 300, 240 250, 360 230 C 480 210, 560 140, 790 20"/></svg>
      <div class="g8-cl">${o.claude}<b>Claude</b></div></div><div class="g8-up">GROW</div>`;
    V18.rise(e.querySelector('.g8-pc'), t, { y: 120 });
    V12.count(e.querySelector('.g8-st .n'), o.from ?? 1204, o.to || 48600, o.growAt - .2, 1.2, (v) => v >= 10000 ? (v / 1000).toFixed(1) + 'K' : Math.round(v).toLocaleString('en-US'));
    V16.draw(e.querySelector('.g8-ch .ln'), t + .3, 1.6);
    tl.fromTo(e.querySelector('.g8-ch .ar'), { opacity: 0 }, { opacity: 1, duration: .8, immediateRender: true }, t + .7);
    V11.pop(e.querySelector('.g8-cl'), t + .2, { x: 60 });
    V11.slam(e.querySelector('.g8-up'), o.growAt, 1.8); },

  // the name lands word by word over a GitHub repo card; stars count up
  g8repo: (o, e, t) => { e.className += ' g8 g8-rp';
    e.innerHTML = `<div class="g8-nm">${o.nmw.map((w) => `<b>${esc(w)}</b>`).join('')}</div>
      <div class="g8-rc"><div class="g8-rt">${o.gh}<span>${esc(o.owner)} / <b>${esc(o.repo)}</b></span></div><p>${esc(o.desc)}</p>
      <div class="g8-bd"><span class="s">★ <b>0</b></span><span>MIT</span><span>${esc(o.lang || 'Python')}</span><span class="r">13 skills</span></div></div>`;
    V18.rise(e.querySelector('.g8-rc'), t, { y: 140, rotation: 3 });
    e.querySelectorAll('.g8-nm b').forEach((w, k) => V11.slam(w, o.at3[k], 1.7));
    V12.count(e.querySelector('.g8-bd .s b'), 0, (o.stars ?? 8100) / 1000, t + .4, 1.2, (v) => v.toFixed(1) + 'k');
    e.querySelectorAll('.g8-bd span').forEach((s, k) => V11.pop(s, t + .35 + k * .12, { y: 20 })); },

  // Claude in the middle, 13 skill chips fly out of it into a grid, the count runs to 13
  g8skills: (o, e, t) => { e.className += ' g8 g8-sk';
    e.innerHTML = `<div class="g8-top"><div class="g8-ct">${o.claude}</div><div class="g8-13"><b>0</b><span>INSTAGRAM<br>SKILLS</span></div></div>
      <div class="g8-gd">${o.skills.map((s) => `<i>/${esc(s)}</i>`).join('')}</div>`;
    V11.pop(e.querySelector('.g8-ct'), t, { rotation: -40 });
    tl.to(e.querySelector('.g8-ct svg'), { rotation: 360, duration: 3, ease: 'none' }, t);
    V11.pop(e.querySelector('.g8-13'), o.nAt - .15, { x: 60 });
    V12.count(e.querySelector('.g8-13 b'), 0, o.n ?? 13, o.nAt, .9);
    const cs = e.querySelectorAll('.g8-gd i'), span = o.endAt - o.startAt;
    cs.forEach((c, k) => { const col = k % 3, row = Math.floor(k / 3);
      tl.fromTo(c, { x: (1 - col) * 310 - 0, y: -150 - row * 92, scale: .2, opacity: 0 }, { x: 0, y: 0, scale: 1, opacity: 1, duration: .5, ease: 'back.out(1.4)', immediateRender: true }, o.startAt + k * span / cs.length); }); },

  // real swipe-file output: a search bar types the niche, ranked rows slide in, multiples count, the top row gets VIRAL
  g8viral: (o, e, t) => { e.className += ' g8 g8-vr';
    e.innerHTML = `<div class="g8-sb">${o.search}<span class="q"></span><i class="cur"></i></div><div class="g8-lb">SWIPE FILE · RANKED BY OUTLIER</div>
      ${o.rows.map((r, k) => `<div class="g8-rw${k ? '' : ' top'}"><b class="m">0x</b><div class="tx"><p>“${esc(r.hook)}”</p><small>${esc(r.acc)} · ${esc(r.views)} views${r.f ? ' · ' + esc(r.f) : ''}</small></div></div>`).join('')}<div class="g8-vt">VIRAL</div>`;
    V18.rise(e.querySelector('.g8-sb'), t, { y: -40 });
    V18.type(e.querySelector('.g8-sb .q'), o.query, t + .2, .7);
    tl.to(e.querySelector('.g8-sb .cur'), { opacity: 0, duration: .25, yoyo: true, repeat: 7, ease: 'steps(1)' }, t);
    V11.pop(e.querySelector('.g8-lb'), o.rowsAt - .1, { y: 10 });
    e.querySelectorAll('.g8-rw').forEach((r, k) => { V18.rise(r, o.rowsAt + k * .1, { x: 400, y: 0 }); V12.count(r.querySelector('.m'), 0, o.rows[k].m, o.rowsAt + k * .1 + .15, .7, (v) => v.toFixed(1) + 'x'); });
    tl.to(e.querySelector('.g8-rw.top'), { scale: 1.04, duration: .3, ease: 'back.out(2)' }, o.vAt);
    tl.fromTo(e.querySelector('.g8-vt'), { scale: 2.6, opacity: 0, rotation: -24 }, { scale: 1, opacity: 1, rotation: -8, duration: .4, ease: 'back.out(2)', immediateRender: true }, o.vAt); },

  // real hook ranking: three hooks, score bars fill, the top one is STRONG and gets SHOOT THIS
  g8ideas: (o, e, t) => { e.className += ' g8 g8-id';
    e.innerHTML = `<div class="g8-lb">REEL IDEAS · HOOK RANKING</div>` + o.hooks.map((h, k) => `<div class="g8-hr${k ? '' : ' top'}"><div class="hd"><b class="sc">0</b><span class="v">${esc(h.v)}</span></div><p>${esc(h.t)}</p><div class="br"><i style="width:${h.s}%"></i></div></div>`).join('') + `<div class="g8-sh">SHOOT THIS</div>`;
    V11.pop(e.querySelector('.g8-lb'), t, { y: -10 });
    e.querySelectorAll('.g8-hr').forEach((h, k) => { const a = t + .1 + k * .14; V18.rise(h, a, { y: 80 });
      tl.fromTo(h.querySelector('.br i'), { scaleX: 0 }, { scaleX: 1, duration: .7, ease: 'power3.out', transformOrigin: '0 50%', immediateRender: true }, a + .2);
      V12.count(h.querySelector('.sc'), 0, o.hooks[k].s, a + .2, .7, (v) => v.toFixed(1)); });
    tl.fromTo(e.querySelector('.g8-sh'), { scale: 2.4, opacity: 0, rotation: 20 }, { scale: 1, opacity: 1, rotation: 6, duration: .4, ease: 'back.out(2)', immediateRender: true }, o.shootAt); },

  // 26 hook formulas: the count runs, the formula names rain into a cloud, one lights up and a script line types
  g8formulas: (o, e, t) => { e.className += ' g8 g8-fm';
    e.innerHTML = `<div class="g8-26"><b>0</b><span>HOOK<br>FORMULAS</span></div><div class="g8-cld">${o.names.map((n, k) => `<i${k === o.hi ? ' class="hi"' : ''}>${esc(n)}</i>`).join('')}</div>
      <div class="g8-scr"><small>SCRIPT · HOOK</small><span class="q"></span><i class="cur"></i></div>`;
    V11.pop(e.querySelector('.g8-26'), t, { y: -30 }); V12.count(e.querySelector('.g8-26 b'), 0, o.n ?? 26, o.nAt, .8);
    e.querySelectorAll('.g8-cld i').forEach((c, k) => tl.fromTo(c, { y: -260 - (k % 5) * 40, opacity: 0, rotation: (k % 2 ? 1 : -1) * 18 }, { y: 0, opacity: 1, rotation: 0, duration: .45, ease: 'back.out(1.3)', immediateRender: true }, t + .1 + k * .035));
    const hi = e.querySelector('.g8-cld .hi'); tl.to(hi, { scale: 1.15, backgroundColor: '#e5372d', color: '#fff', duration: .3, ease: 'back.out(2)' }, o.litAt);
    V18.rise(e.querySelector('.g8-scr'), o.litAt + .1, { y: 60 }); V18.type(e.querySelector('.g8-scr .q'), o.line, o.litAt + .25, .6);
    tl.to(e.querySelector('.g8-scr .cur'), { opacity: 0, duration: .2, yoyo: true, repeat: 5, ease: 'steps(1)' }, o.litAt + .3); },

  // real caption lint: what the feed shows before "... more", the 125 cut line, PASS rows tick in
  g8caption: (o, e, t) => { e.className += ' g8 g8-cp';
    e.innerHTML = `<div class="g8-lb">CAPTION · WHAT THE FEED SHOWS</div><div class="g8-fd"><div class="u"><i>${o.ig}</i><b>@you</b></div><p><span class="vis">${esc(o.vis)}</span><span class="cut">${esc(o.cut)}</span><em>... more</em></p><div class="ln125"><s></s><b>125</b></div></div>
      <div class="g8-ck">${o.checks.map((c) => `<div class="${c.w ? 'w' : ''}"><u>${c.w ? '!' : V18.tick}</u><span>${esc(c.t)}</span><b>${c.w ? 'WARN' : 'PASS'}</b></div>`).join('')}</div>`;
    V11.pop(e.querySelector('.g8-lb'), t, { y: -10 }); V18.rise(e.querySelector('.g8-fd'), t, { y: 100 });
    tl.fromTo(e.querySelector('.g8-fd .cut'), { opacity: 1 }, { opacity: .18, duration: .3, immediateRender: true }, t + .35);
    tl.fromTo(e.querySelector('.ln125 s'), { scaleX: 0 }, { scaleX: 1, duration: .35, ease: 'power3.out', transformOrigin: '0 50%', immediateRender: true }, t + .3);
    V11.pop(e.querySelector('.ln125 b'), t + .5, { x: 30 });
    e.querySelectorAll('.g8-ck > div').forEach((r, k) => { V18.rise(r, t + .35 + k * .1, { x: -200, y: 0 }); V11.pop(r.querySelector('u'), t + .5 + k * .1, { rotation: -40 }); }); },

  // a carousel: 5 slides in a strip, it swipes slide to slide, dots follow
  g8carousel: (o, e, t) => { e.className += ' g8 g8-cs';
    e.innerHTML = `<div class="g8-lb">CAROUSEL · 1080 × 1350</div><div class="g8-vw"><div class="g8-tr">${o.slides.map((s, k) => `<div class="g8-sl s${k}"><small>${k + 1} / ${o.slides.length}</small><b>${esc(s.t)}</b>${s.s ? `<p>${esc(s.s)}</p>` : ''}${k === 0 ? '<em>swipe →</em>' : ''}</div>`).join('')}</div></div>
      <div class="g8-dt">${o.slides.map(() => '<i></i>').join('')}</div>`;
    V11.pop(e.querySelector('.g8-lb'), t, { y: -10 });
    const tr = e.querySelector('.g8-tr'), dots = e.querySelectorAll('.g8-dt i'), n = o.slides.length, step = 560;
    tl.fromTo(tr, { x: 900, rotation: 4 }, { x: 0, rotation: 0, duration: .6, ease: 'expo.out', immediateRender: true }, t);
    tl.set(dots[0], { backgroundColor: '#e5372d', scale: 1.3 }, t);
    for (let k = 1; k < n; k++) { const a = o.swipeAt + (k - 1) * o.gap;
      tl.to(tr, { x: -step * k, duration: .45, ease: 'power3.inOut' }, a);
      tl.to(dots[k - 1], { backgroundColor: '#55555c', scale: 1, duration: .2 }, a + .2); tl.to(dots[k], { backgroundColor: '#e5372d', scale: 1.3, duration: .2 }, a + .2); } },

  // a week planner: day columns, post chips drop into days
  g8cal: (o, e, t) => { e.className += ' g8 g8-cl2';
    const days = ['MON', 'TUE', 'WED', 'THU', 'FRI', 'SAT', 'SUN'];
    e.innerHTML = `<div class="g8-ch2">${o.cal}<b>THIS WEEK</b></div><div class="g8-wk">${days.map((d, k) => `<div class="g8-dc"><small>${d}</small>${(o.plan[k] || []).map((p) => `<i class="${p.k}">${esc(p.t)}<s>${esc(p.h)}</s></i>`).join('')}</div>`).join('')}</div>`;
    V11.pop(e.querySelector('.g8-ch2'), t, { y: -20 });
    e.querySelectorAll('.g8-wk .g8-dc').forEach((d, k) => V18.rise(d, t + k * .04, { y: 80 }));
    const ps = e.querySelectorAll('.g8-wk i'), span = o.endAt - o.startAt;
    ps.forEach((p, k) => tl.fromTo(p, { y: -300, opacity: 0, rotation: (k % 2 ? 1 : -1) * 14 }, { y: 0, opacity: 1, rotation: 0, duration: .45, ease: 'back.out(1.5)', immediateRender: true }, o.startAt + k * span / ps.length)); },

  // profile audit: score ring counts to the total, rubric rows mark pass / fix
  g8audit: (o, e, t) => { e.className += ' g8 g8-au';
    const R = 150, C = 2 * Math.PI * R;
    e.innerHTML = `<div class="g8-ring"><svg viewBox="0 0 360 360"><circle class="bg" cx="180" cy="180" r="${R}"/><circle class="fg" cx="180" cy="180" r="${R}" style="stroke-dasharray:${C};stroke-dashoffset:${C}"/></svg><div class="v"><b>0</b><span>/ 100</span></div><small>PROFILE SCORE</small></div>
      <div class="g8-ru">${o.rows.map((r) => `<div class="${r.ok ? 'ok' : 'fx'}"><span>${esc(r.t)}</span><b>${r.p}</b><u>${r.ok ? V18.tick : 'FIX'}</u></div>`).join('')}</div>`;
    V18.rise(e.querySelector('.g8-ring'), t, { scale: .6, y: 0 });
    tl.to(e.querySelector('.g8-ring .fg'), { strokeDashoffset: C * (1 - o.score / 100), duration: 1.1, ease: 'power2.out' }, o.auditAt);
    V12.count(e.querySelector('.g8-ring .v b'), 0, o.score, o.auditAt, 1.1);
    e.querySelectorAll('.g8-ru > div').forEach((r, k) => { V18.rise(r, o.auditAt + .1 + k * .1, { x: 300, y: 0 }); V11.pop(r.querySelector('u'), o.auditAt + .35 + k * .1, { scale: 0 }); }); },

  // assistant chat: you ask, Claude types, then answers with three ready cards
  g8chat: (o, e, t) => { e.className += ' g8 g8-ct2';
    e.innerHTML = `<div class="g8-me">${esc(o.ask)}</div><div class="g8-ai"><i class="av">${o.claude}</i><div class="bub"><div class="dots"><s></s><s></s><s></s></div><div class="ans"><p>${esc(o.reply)}</p>${o.cards.map((c) => `<div class="cd"><b>${esc(c.k)}</b><span>${esc(c.t)}</span></div>`).join('')}</div></div></div><div class="g8-tag">AI ASSISTANT</div>`;
    V18.rise(e.querySelector('.g8-me'), t, { x: 200, y: 0 });
    V18.rise(e.querySelector('.g8-ai'), t + .35, { x: -200, y: 0 });
    e.querySelectorAll('.dots s').forEach((s, k) => tl.fromTo(s, { y: 0 }, { y: -12, duration: .2, yoyo: true, repeat: 3, ease: 'sine.inOut', immediateRender: true }, t + .4 + k * .1));
    tl.to(e.querySelector('.dots'), { height: 0, opacity: 0, duration: .15 }, o.ansAt - .1);
    tl.fromTo(e.querySelector('.ans'), { height: 0, opacity: 0 }, { height: 'auto', opacity: 1, duration: .45, ease: 'expo.out', immediateRender: true }, o.ansAt);
    e.querySelectorAll('.ans .cd').forEach((c, k) => V18.rise(c, o.ansAt + .2 + k * .1, { x: -80, y: 0 }));
    V11.slam(e.querySelector('.g8-tag'), o.tagAt, 1.6); },

  // free + open source: FREE stamp, $0 counter, GitHub / MIT / Claude chips
  g8free: (o, e, t) => { e.className += ' g8 g8-fr';
    e.innerHTML = `<div class="g8-ps"><b>$0</b><small>to use</small></div><div class="g8-fs">FREE</div>
      <div class="g8-chs"><span>${o.gh}<b>OPEN SOURCE</b></span><span><b>MIT LICENSE</b></span><span>${o.claude}<b>FOR CLAUDE</b></span></div>`;
    V18.rise(e.querySelector('.g8-ps'), t, { scale: .5, y: 0 });
    tl.fromTo(e.querySelector('.g8-fs'), { scale: 3, opacity: 0, rotation: -30 }, { scale: 1, opacity: 1, rotation: -10, duration: .45, ease: 'back.out(2)', immediateRender: true }, o.freeAt);
    V12.burst(e.querySelector('.g8-ps'), o.freeAt + .1); if (o.capOffAt) tl.to('#cap', { opacity: 0, duration: .2 }, o.capOffAt);
    e.querySelectorAll('.g8-chs span').forEach((s, k) => V11.pop(s, o.openAt + k * .1, { y: 50, rotation: k % 2 ? 6 : -6 })); },
});

// ---------- v19 (Instagram Agent Skill, cinematic object style like the PhoneBox drawer hook): every scene is a lit
// physical set in a dark panel: desk lamp + phone + Claude plug, split-flap counter, toolbox with brass plate,
// pegboard of skill tags, detective corkboard + magnifier, hanging bulb + sticky notes, typewriter + card index,
// receipt printer + scissors, clothesline carousel, wall calendar, clipboard audit, desk robot + neon sign, conveyor belt, price tag + padlock
const V19 = {
  panel: (cls, inner, o) => { o = o || {}; const dk = o.dark ? '<div class="h9-dark"></div>' : '';
    return `<div class="h9-pn ${cls}"><div class="h9-wl"></div>${o.bg || ''}${o.desk === false ? '' : '<div class="h9-dk"></div>'}${o.full ? inner + dk : `<div class="h9-ct">${inner}${dk}</div>`}<div class="x-dust h9-du">${V16.dust((o.dust || 22) * 2, 1080, 1920)}</div><div class="h9-cg"></div></div>`; },
  light: (e, a, b, t, d) => { const k = e.querySelector('.h9-dark'); tl.fromTo(k, { '--lx': a[0], '--ly': a[1], '--lr': a[2] }, { '--lx': b[0], '--ly': b[1], '--lr': b[2], duration: d || .8, ease: 'power3.inOut', immediateRender: true }, t); return k; },
  swing: (el, t, amp) => { tl.fromTo(el, { rotation: amp || 24 }, { rotation: 0, duration: 1.4, ease: 'elastic.out(1.1, .35)', immediateRender: true }, t); },
  slap: (el, t, r) => tl.fromTo(el, { scale: 1.8, opacity: 0, rotation: (r || 0) - 12, y: -40 }, { scale: 1, opacity: 1, rotation: r || 0, y: 0, duration: .35, ease: 'back.out(2.2)', immediateRender: true }, t),
  stamp: (el, t, r) => tl.fromTo(el, { scale: 3, opacity: 0, rotation: (r ?? -8) - 20 }, { scale: 1, opacity: 1, rotation: r ?? -8, duration: .38, ease: 'back.out(2)', immediateRender: true }, t),
  draw: (p, t, d) => tl.fromTo(p, { strokeDashoffset: 1 }, { strokeDashoffset: 0, duration: d || .6, ease: 'power2.inOut', immediateRender: true }, t),
  type: (el, txt, t, d) => { txt = SWAP(txt); const v = { n: 0 }; el.textContent = ''; tl.to(v, { n: txt.length, duration: d, ease: 'none', onUpdate: () => { el.textContent = txt.slice(0, Math.round(v.n)); } }, t); },
  hearts: (host, t, n) => { let s = ''; for (let k = 0; k < n; k++) s += `<i class="h9-ht" style="left:${(k * 37) % 100}%">${V19.heart}</i>`; host.insertAdjacentHTML('beforeend', `<div class="h9-hts">${s}</div>`);
    host.querySelectorAll('.h9-ht').forEach((h, k) => tl.fromTo(h, { y: 0, opacity: 0, scale: .4 }, { y: -320 - (k % 4) * 60, x: (k % 3 - 1) * 60, opacity: 1, scale: 1, duration: 1.3, ease: 'power2.out', immediateRender: true }, t + k * .09)); },
  flap: (cells, seq, t, d) => { const st = d / (seq.length - 1);
    seq.forEach((v, j) => { if (!j) { cells.forEach((c, i) => c.querySelector('b').textContent = v[i]); return; }
      cells.forEach((c, i) => { if (v[i] === seq[j - 1][i]) return; const b = c.querySelector('b'), a = t + (j - 1) * st;
        tl.to(b, { rotationX: -90, duration: st * .45, ease: 'power2.in', transformPerspective: 600 }, a);
        tl.set(b, { textContent: v[i] }, a + st * .45); tl.to(b, { rotationX: 0, duration: st * .45, ease: 'power2.out' }, a + st * .45); }); }); },
};
Object.assign(B, {
  // hook: lamp clicks on over a dark desk, a phone on Instagram lies there; a Claude plug slides in and plugs in, likes fly
  h9lamp: (o, e, t) => { e.className += ' h9 h9-lp';
    e.innerHTML = V19.panel('', `<div class="h9-hd"><b class="c">CLAUDE</b> RUNS YOUR<br>INSTAGRAM</div>
      <svg class="h9-lmp" viewBox="0 0 300 420"><path class="arm" d="M60 400 L110 220 L230 140"/><rect class="bs" x="10" y="392" width="120" height="22" rx="10"/><path class="sh" d="M190 100 L290 150 L250 210 L160 160Z"/><circle class="jt" cx="110" cy="220" r="12"/></svg>
      <div class="h9-cone"></div>
      <div class="h9-phw"><div class="h9-ph"><div class="h9-scr"><div class="tb">${o.ig}<span></span></div><div class="pr"><i></i><u></u></div><div class="gd">${'<s></s>'.repeat(9)}</div><div class="fl"></div></div></div></div>
      <div class="h9-cab"><i class="wire"></i><div class="plug">${o.claude}</div></div>
      <div class="h9-tg">${o.gh}<b>OPEN SOURCE</b></div>`, { dark: true });
    const dk = e.querySelector('.h9-dark'); tl.set(dk, { '--lx': '30%', '--ly': '62%', '--lr': '140px' }, 0);
    tl.fromTo(dk, { '--lr': '140px' }, { '--lr': '520px', duration: .5, ease: 'power3.out', immediateRender: true }, o.onAt);
    tl.fromTo(e.querySelector('.h9-cone'), { opacity: 0 }, { opacity: 1, duration: .12, immediateRender: true }, o.onAt);
    tl.fromTo(e.querySelector('.h9-hd'), { scale: 1.06 }, { scale: 1, duration: .7, ease: 'expo.out', immediateRender: true }, t);
    tl.fromTo(e.querySelector('.h9-phw'), { y: 30 }, { y: 0, duration: 1, ease: 'sine.out', immediateRender: true }, t);
    V19.slap(e.querySelector('.h9-tg'), o.osAt, -6);
    const cab = e.querySelector('.h9-cab'); tl.fromTo(cab, { x: 560 }, { x: 0, duration: .55, ease: 'power3.out', immediateRender: true }, o.plugAt - .55);
    tl.to(cab, { x: -16, duration: .08, yoyo: true, repeat: 1 }, o.plugAt);
    tl.fromTo(e.querySelector('.h9-scr .fl'), { opacity: 0 }, { opacity: .9, duration: .1, yoyo: true, repeat: 1, immediateRender: true }, o.plugAt + .02);
    e.querySelectorAll('.h9-scr .gd s').forEach((s, k) => tl.to(s, { backgroundColor: ['#e5372d', '#ffd166', '#D97757', '#f2f1ee'][k % 4], duration: .2 }, o.plugAt + .1 + k * .04));
    V19.hearts(e.querySelector('.h9-phw'), o.plugAt + .15, 9); },

  // a split-flap follower board flips up on the wall; the phone on a stand pings with follows
  h9flap: (o, e, t) => { e.className += ' h9 h9-fp';
    const seq = o.seq.map((v) => String(v).padStart(6, '0'));
    e.innerHTML = V19.panel('', `<div class="h9-brd"><small>FOLLOWERS</small><div class="cells">${seq[0].split('').map(() => '<i><b></b></i>').join('')}</div><span class="g">▲ GROWING</span></div>
      <div class="h9-std"><div class="h9-ph sm"><div class="h9-scr">${o.ig}</div></div><i class="leg"></i></div>
      <div class="h9-nts">${o.notes.map((n) => `<div class="nt"><i>${n.i}</i><span>${esc(n.t)}</span></div>`).join('')}</div>`, {});
    V18.rise(e.querySelector('.h9-brd'), t, { y: -260 });
    V19.flap([...e.querySelectorAll('.h9-brd .cells i')], seq, o.growAt - .35, 1.3);
    V18.rise(e.querySelector('.h9-std'), t + .15, { y: 300 });
    e.querySelectorAll('.h9-nts .nt').forEach((n, k) => V11.pop(n, t + .45 + k * .3, { x: 120, y: 30 }));
    V11.pop(e.querySelector('.h9-brd .g'), o.growAt + .2, { y: 20 }); },

  // a wooden toolbox under a spotlight; lid swings open, glow pours out, the brass plate names it word by word, stickers slap on
  h9box: (o, e, t) => { e.className += ' h9 h9-bx';
    e.innerHTML = V19.panel('', `<div class="h9-spot"></div><div class="h9-tb"><div class="lid"><i></i></div><div class="glow"></div><div class="body"><div class="plate">${o.nmw.map((w) => `<b>${esc(w)}</b>`).join(' ')}</div><i class="h1"></i><i class="h2"></i></div></div>
      <div class="h9-stk s1">${o.gh}</div><div class="h9-stk s2">★ <b>8.1k</b></div><div class="h9-stk s3">MIT</div>`, { dark: true });
    const dk = e.querySelector('.h9-dark'); tl.set(dk, { '--lx': '470px', '--ly': '603px', '--lr': '200px' }, 0);
    tl.fromTo(dk, { '--lr': '200px' }, { '--lr': '480px', duration: .7, ease: 'power3.out', immediateRender: true }, t + .1);
    V18.rise(e.querySelector('.h9-tb'), t, { y: 200 });
    tl.fromTo(e.querySelector('.h9-tb .lid'), { rotationX: 0 }, { rotationX: 108, duration: .6, ease: 'back.out(1.3)', transformPerspective: 1400, transformOrigin: '50% 0%', immediateRender: true }, o.openAt);
    tl.fromTo(e.querySelector('.h9-tb .glow'), { opacity: 0, scaleY: .3 }, { opacity: 1, scaleY: 1, duration: .5, ease: 'power2.out', transformOrigin: '50% 100%', immediateRender: true }, o.openAt + .15);
    e.querySelectorAll('.plate b').forEach((w, k) => V19.stamp(w, o.at3[k], 0));
    e.querySelectorAll('.h9-stk').forEach((s, k) => V19.slap(s, o.stkAt + k * .14, [-10, 8, -4][k])); },

  // pegboard: 13 skill tags drop onto pegs and swing; the stencilled 13 and a Claude plate light up
  h9peg: (o, e, t) => { e.className += ' h9 h9-pg';
    e.innerHTML = V19.panel('', `<div class="h9-pl">${o.claude}</div><div class="h9-n13"><b>0</b><span>INSTAGRAM<br>SKILLS</span></div>
      <div class="h9-tags">${o.skills.map((s) => `<div class="tg"><i class="pin"></i><i class="str"></i><b>/${esc(s)}</b></div>`).join('')}</div>`, { desk: false, dust: 12, bg: '<div class="h9-board"></div>' });
    V11.pop(e.querySelector('.h9-pl'), t + .05, { rotation: -30 });
    tl.to(e.querySelector('.h9-pl svg'), { rotation: 180, duration: 2.6, ease: 'none' }, t);
    V11.pop(e.querySelector('.h9-n13'), o.nAt - .15, { x: 80 }); V12.count(e.querySelector('.h9-n13 b'), 0, o.n ?? 13, o.nAt, .9);
    const tg = e.querySelectorAll('.h9-tags .tg'), span = o.endAt - o.startAt;
    tg.forEach((g, k) => { const a = o.startAt + k * span / tg.length; tl.fromTo(g, { y: -700, opacity: 0 }, { y: 0, opacity: 1, duration: .35, ease: 'power3.in', immediateRender: true }, a); V19.swing(g, a + .33, k % 2 ? -22 : 22); }); },

  // detective corkboard: reel polaroids pinned, red string runs, a magnifier slides to the outlier, marker circles 53x
  h9cork: (o, e, t) => { e.className += ' h9 h9-ck';
    const P = [[60, 120, -6], [340, 90, 4], [620, 130, -3], [80, 520, 5], [360, 500, -4], [640, 540, 6]];
    e.innerHTML = V19.panel('', `<svg class="h9-str" viewBox="0 0 940 1040"><path pathLength="1" d="M190 250 L470 220 L750 260 L490 630 L210 650 L750 670"/></svg>
      ${o.cards.map((c, k) => `<div class="h9-pol${k === o.hot ? ' hot' : ''}" style="left:${P[k][0]}px;top:${P[k][1]}px;--r:${P[k][2]}deg"><i class="pin"></i><div class="ph" style="--h:${c.h}"><u>▶</u><s>${esc(c.v)}</s></div><p>${esc(c.t)}</p></div>`).join('')}
      <svg class="h9-mk" viewBox="0 0 300 300"><path pathLength="1" d="M150 20 C 260 20, 290 120, 270 180 C 240 270, 90 290, 40 220 C 0 160, 30 60, 160 30"/></svg><div class="h9-x">${esc(o.mult)}</div>
      <div class="h9-mag"><div class="ring"></div><i class="hd"></i></div><div class="h9-lbl">VIRAL IN YOUR NICHE</div>`, { dark: true, desk: false, bg: '<div class="h9-crk"></div>' });
    const dk = e.querySelector('.h9-dark'); tl.set(dk, { '--lx': '188px', '--ly': '208px', '--lr': '160px' }, 0);
    tl.fromTo(dk, { '--lx': '188px', '--ly': '208px', '--lr': '160px' }, { '--lx': '470px', '--ly': '468px', '--lr': '660px', duration: 1, ease: 'power2.inOut', immediateRender: true }, t + .1);
    e.querySelectorAll('.h9-pol').forEach((p, k) => tl.fromTo(p, { y: -80, opacity: 0, rotation: 0 }, { y: 0, opacity: 1, rotation: P[k][2], duration: .4, ease: 'back.out(1.8)', immediateRender: true }, t + .05 + k * .08));
    V19.draw(e.querySelector('.h9-str path'), t + .5, .9);
    const hp = P[o.hot]; const mg = e.querySelector('.h9-mag');
    tl.fromTo(mg, { x: 900, y: 700, rotation: 30 }, { x: hp[0] + 40, y: hp[1] + 20, rotation: 0, duration: .8, ease: 'power3.inOut', immediateRender: true }, o.magAt);
    tl.to(e.querySelector('.h9-pol.hot'), { scale: 1.12, zIndex: 5, duration: .3, ease: 'back.out(2)' }, o.magAt + .7);
    const mk = e.querySelector('.h9-mk'); tl.set(mk, { left: hp[0] - 20, top: hp[1] - 20 }, 0); V19.draw(mk.querySelector('path'), o.markAt, .45);
    const x = e.querySelector('.h9-x'); tl.set(x, { left: Math.min(hp[0] + 150, 700), top: hp[1] - 70 }, 0); V19.stamp(x, o.markAt + .2, -10);
    V11.slam(e.querySelector('.h9-lbl'), o.lblAt, 1.5); },

  // a bulb drops on its cord, flickers on; sticky-note hooks slap onto the wall with scores; SHOOT THIS
  h9bulb: (o, e, t) => { e.className += ' h9 h9-bl';
    e.innerHTML = V19.panel('', `<div class="h9-bwrap"><i class="cord"></i><div class="bulb"><i class="fil"></i></div><div class="halo"></div></div>
      <div class="h9-sns">${o.hooks.map((h, k) => `<div class="sn n${k}"><b>${h.s}</b><p>${esc(h.t)}</p></div>`).join('')}</div><div class="h9-shoot">SHOOT THIS</div>`, { dark: true, desk: false, dust: 14 });
    const dk = e.querySelector('.h9-dark'); tl.set(dk, { '--lx': '470px', '--ly': '229px', '--lr': '60px' }, 0);
    const bw = e.querySelector('.h9-bwrap'); tl.fromTo(bw, { y: -420 }, { y: 0, duration: .3, ease: 'power3.in', immediateRender: true }, t); V19.swing(bw, t + .3, 14);
    const on = t + .35; tl.to(e.querySelector('.bulb'), { backgroundColor: '#ffe7a3', boxShadow: '0 0 80px 30px rgba(255,214,120,.55)', duration: .06, yoyo: true, repeat: 3 }, on);
    tl.to(e.querySelector('.bulb'), { backgroundColor: '#ffe7a3', boxShadow: '0 0 90px 40px rgba(255,214,120,.6)', duration: .1 }, on + .3);
    tl.fromTo(e.querySelector('.halo'), { opacity: 0 }, { opacity: 1, duration: .3, immediateRender: true }, on + .3);
    tl.to(dk, { '--lr': '700px', duration: .5, ease: 'power3.out' }, on + .3);
    e.querySelectorAll('.h9-sns .sn').forEach((s, k) => V19.slap(s, on + .3 + k * .12, [-4, 3, -2][k]));
    V19.stamp(e.querySelector('.h9-shoot'), o.shootAt, -10); },

  // typewriter types the hook on paper; a card-index box flips through 26 formula tabs
  h9type: (o, e, t) => { e.className += ' h9 h9-tw';
    e.innerHTML = V19.panel('', `<div class="h9-idx"><div class="cards">${[...o.names.filter((n, k) => k !== o.hi).slice(0, 4), o.names[o.hi]].map((n, k, a) => `<i class="c${k === a.length - 1 ? ' hi' : ''}" style="--k:${k}">${esc(n)}</i>`).join('')}</div><div class="bx"><b>26</b><span>HOOK FORMULAS</span></div></div>
      <div class="h9-tpw"><div class="paper"><small>${esc(o.fname)}</small><p><span class="q"></span><i class="cur"></i></p></div><div class="mach"><i class="roll"></i><div class="keys">${'<s></s>'.repeat(30)}</div></div></div>`, { dust: 16 });
    V18.rise(e.querySelector('.h9-idx'), t, { y: -200 });
    V12.count(e.querySelector('.h9-idx .bx b'), 0, o.n ?? 26, o.nAt, .8);
    const cs = e.querySelectorAll('.h9-idx .c'); cs.forEach((c, k) => tl.fromTo(c, { rotationX: 0 }, { rotationX: -55, duration: .12, yoyo: true, repeat: 1, ease: 'power2.inOut', transformOrigin: '50% 100%', transformPerspective: 800, immediateRender: true }, o.nAt + k * .028));
    const hi = e.querySelector('.h9-idx .hi'); tl.to(hi, { y: -44, zIndex: 40, backgroundColor: '#e5372d', color: '#fff', duration: .35, ease: 'back.out(1.8)' }, o.litAt - .2);
    V18.rise(e.querySelector('.h9-tpw'), t + .1, { y: 300 });
    tl.fromTo(e.querySelector('.h9-tpw .paper'), { y: 80 }, { y: 0, duration: 1, ease: 'none', immediateRender: true }, o.litAt);
    V19.type(e.querySelector('.h9-tpw .q'), o.line, o.litAt, .9);
    const ks = e.querySelectorAll('.keys s'); for (let k = 0; k < 9; k++) tl.fromTo(ks[(k * 7) % 30], { y: 0 }, { y: 6, duration: .05, yoyo: true, repeat: 1, immediateRender: false }, o.litAt + k * .1); },

  // receipt printer prints the caption; dashed cut line at 125; scissors snip; PASS stamps
  h9rcpt: (o, e, t) => { e.className += ' h9 h9-rc';
    e.innerHTML = V19.panel('', `<div class="h9-rcp"><div class="slip"><div class="u">${o.ig}<b>@you</b></div><p>${esc(o.vis)}</p><div class="cut"><s></s><b>✂ 125 · ... more</b></div><p class="rest">${esc(o.cut)}</p></div><div class="prn"><i class="slot"></i><i class="led"></i><b>CAPTION</b></div></div>
      <svg class="h9-sc" viewBox="0 0 200 120"><g class="a"><ellipse cx="34" cy="30" rx="26" ry="18"/><path d="M56 36 L190 70"/></g><g class="b"><ellipse cx="34" cy="90" rx="26" ry="18"/><path d="M56 84 L190 50"/></g><circle cx="92" cy="60" r="6"/></svg>
      <div class="h9-pss">${o.checks.map((c) => `<div class="${c.w ? 'w' : ''}">${c.w ? 'WARN' : 'PASS'}<span>${esc(c.t)}</span></div>`).join('')}</div>`, { dust: 12 });
    V18.rise(e.querySelector('.h9-rcp .prn'), t, { y: 200 });
    const sl = e.querySelector('.h9-rcp .slip'); tl.fromTo(sl, { clipPath: 'inset(100% 0 0 0)', y: 120 }, { clipPath: 'inset(0% 0 0 0)', y: 0, duration: .55, ease: 'none', immediateRender: true }, t + .1);
    tl.to(e.querySelector('.led'), { backgroundColor: '#2fbf6a', duration: .1, yoyo: true, repeat: 5 }, t + .1);
    const sc = e.querySelector('.h9-sc'); tl.fromTo(sc, { x: 700, opacity: 0 }, { x: 0, opacity: 1, duration: .35, ease: 'power3.out', immediateRender: true }, o.snipAt - .35);
    tl.to(sc.querySelector('.a'), { rotation: 12, svgOrigin: '92 60', duration: .08, yoyo: true, repeat: 3 }, o.snipAt); tl.to(sc.querySelector('.b'), { rotation: -12, svgOrigin: '92 60', duration: .08, yoyo: true, repeat: 3 }, o.snipAt);
    tl.to(sc, { x: -720, duration: .45, ease: 'power2.in' }, o.snipAt + .3);
    tl.to(e.querySelector('.slip .rest'), { y: 160, rotation: 8, opacity: 0, duration: .5, ease: 'power2.in' }, o.snipAt + .3);
    e.querySelectorAll('.h9-pss > div').forEach((d, k) => V19.stamp(d, o.snipAt + .25 + k * .09, [-6, 4, -3, 5][k % 4])); },

  // clothesline carousel: slides pegged on a line, the line slides slide to slide under a moving spot
  h9line: (o, e, t) => { e.className += ' h9 h9-cl';
    e.innerHTML = V19.panel('', `<div class="h9-lbl2">CAROUSEL POST</div><div class="h9-rope"></div><div class="h9-trk">${o.slides.map((s, k) => `<div class="sl s${k}"><i class="peg"></i><small>${k + 1}/${o.slides.length}</small><b>${esc(s.t)}</b>${s.s ? `<p>${esc(s.s)}</p>` : ''}</div>`).join('')}</div>
      <div class="h9-dots">${o.slides.map(() => '<i></i>').join('')}</div>`, { desk: false, dust: 14 });
    V11.pop(e.querySelector('.h9-lbl2'), t, { y: -20 });
    const tr = e.querySelector('.h9-trk'), sls = e.querySelectorAll('.h9-trk .sl'), dots = e.querySelectorAll('.h9-dots i'), step = 600;
    tl.fromTo(tr, { x: 900 }, { x: 0, duration: .6, ease: 'expo.out', immediateRender: true }, t);
    sls.forEach((s, k) => V19.swing(s, t + .3 + k * .05, k % 2 ? 10 : -10));
    tl.set(dots[0], { backgroundColor: '#e5372d', scale: 1.4 }, t);
    for (let k = 1; k < sls.length; k++) { const a = o.swipeAt + (k - 1) * o.gap;
      tl.to(tr, { x: -step * k, duration: .45, ease: 'power3.inOut' }, a); V19.swing(sls[k], a + .3, 8);
      tl.to(dots[k - 1], { backgroundColor: '#55555c', scale: 1, duration: .2 }, a + .2); tl.to(dots[k], { backgroundColor: '#e5372d', scale: 1.4, duration: .2 }, a + .2); } },

  // a paper wall calendar unrolls; sticky notes slap onto the days
  h9cal: (o, e, t) => { e.className += ' h9 h9-cd';
    const days = ['MON', 'TUE', 'WED', 'THU', 'FRI', 'SAT', 'SUN'];
    e.innerHTML = V19.panel('', `<div class="h9-pap"><div class="rings">${'<i></i>'.repeat(9)}</div><div class="hd">${o.cal}<b>THIS WEEK</b></div><div class="wk">${days.map((d, k) => `<div class="dy"><small>${d}</small>${(o.plan[k] || []).map((p) => `<i class="${p.k}">${esc(p.t)}</i>`).join('')}</div>`).join('')}</div></div>`, { desk: false, dust: 12 });
    tl.fromTo(e.querySelector('.h9-pap'), { clipPath: 'inset(0 0 100% 0)', y: -40 }, { clipPath: 'inset(0 0 0% 0)', y: 0, duration: .5, ease: 'power3.out', immediateRender: true }, t);
    const ps = e.querySelectorAll('.h9-pap .dy i'), span = o.endAt - o.startAt; ps.forEach((p, k) => V19.slap(p, o.startAt + k * span / ps.length, [-6, 4, -3, 5, -5, 3, -2, 6][k % 8])); },

  // clipboard audit: checklist ticks in red pen, the score is circled like a graded test
  h9clip: (o, e, t) => { e.className += ' h9 h9-cb';
    e.innerHTML = V19.panel('', `<div class="h9-brdc"><i class="clip"></i><div class="sh"><h4>PROFILE AUDIT</h4>${o.rows.map((r) => `<div class="rw"><span>${esc(r.t)}</span><b>${r.p}</b><svg viewBox="0 0 60 60"><path pathLength="1" d="${r.ok ? 'M10 32 L25 46 L52 12' : 'M14 14 L46 46 M46 14 L14 46'}"/></svg></div>`).join('')}
      <div class="sc"><b>0</b><span>/100</span><svg viewBox="0 0 300 160"><path pathLength="1" d="M150 10 C 270 10, 295 80, 270 120 C 230 160, 60 160, 25 115 C 0 70, 40 15, 170 14"/></svg></div></div></div>
      <svg class="h9-pen" viewBox="0 0 60 400"><rect x="12" y="0" width="36" height="320" rx="10"/><path d="M12 320 L30 390 L48 320Z"/><rect class="cp" x="12" y="30" width="36" height="60"/></svg>`, { dust: 14 });
    V18.rise(e.querySelector('.h9-brdc'), t, { y: 300, rotation: -4 });
    const pen = e.querySelector('.h9-pen'), rs = e.querySelectorAll('.rw');
    tl.fromTo(pen, { x: 900, y: 0 }, { x: 0, duration: .35, ease: 'power3.out', immediateRender: true }, o.auditAt - .2);
    rs.forEach((r, k) => { const a = o.auditAt + .15 + k * .22; tl.to(pen, { y: k * 96, duration: .18, ease: 'power2.inOut' }, a - .15); V19.draw(r.querySelector('path'), a, .2); });
    const fa = o.auditAt + .15 + rs.length * .22; tl.to(pen, { y: rs.length * 96 + 90, x: -300, duration: .25, ease: 'power2.inOut' }, fa - .1);
    V12.count(e.querySelector('.sc b'), 0, o.score, o.auditAt, .9); V19.draw(e.querySelector('.sc path'), fa, .45);
    tl.to(pen, { x: 900, duration: .4, ease: 'power2.in' }, fa + .5); },

  // a little Claude robot pops up from behind the desk, a neon AI ASSISTANT sign flickers on, it holds up idea cards
  h9bot: (o, e, t) => { e.className += ' h9 h9-bt';
    e.innerHTML = V19.panel('', `<div class="h9-neon">AI ASSISTANT</div><div class="h9-ask">${esc(o.ask)}</div>
      <div class="h9-rb"><div class="hd"><div class="fc">${o.claude}</div><i class="ant"></i></div><div class="bd"><i class="al"></i><i class="ar"></i></div></div>
      <div class="h9-ics">${o.cards.map((c) => `<div class="ic"><b>${esc(c.k)}</b><span>${esc(c.t)}</span></div>`).join('')}</div>`, { dust: 14 });
    V18.rise(e.querySelector('.h9-ask'), t, { x: 200, y: 0 });
    const rb = e.querySelector('.h9-rb'); tl.fromTo(rb, { y: 520 }, { y: 0, duration: .55, ease: 'back.out(1.4)', immediateRender: true }, t + .25);
    tl.to(rb.querySelector('.hd'), { rotation: -8, duration: .3, yoyo: true, repeat: 3, ease: 'sine.inOut' }, t + .8);
    tl.to(rb.querySelector('.ar'), { rotation: -120, duration: .35, ease: 'back.out(2)' }, o.ansAt - .1);
    e.querySelectorAll('.h9-ics .ic').forEach((c, k) => tl.fromTo(c, { x: 260 - k * 40, y: 300, scale: .3, opacity: 0, rotation: 20 }, { x: 0, y: 0, scale: 1, opacity: 1, rotation: [-5, 2, 6][k], duration: .45, ease: 'back.out(1.6)', immediateRender: true }, o.ansAt + k * .15));
    const ne = e.querySelector('.h9-neon'); tl.fromTo(ne, { opacity: .08 }, { opacity: 1, duration: .05, yoyo: true, repeat: 5, immediateRender: true }, o.tagAt - .15); tl.set(ne, { opacity: 1 }, o.tagAt + .2); },

  // conveyor belt: a content box rides through stations; each station stamps it with a check
  h9belt: (o, e, t) => { e.className += ' h9 h9-cv';
    e.innerHTML = V19.panel('', `<div class="h9-big">EVERY STEP</div><div class="h9-sts">${o.steps.map((s) => `<div class="st"><div class="arch">${s.svg}<b>${esc(s.t)}</b></div><i class="lamp"></i></div>`).join('')}</div>
      <div class="h9-blt"><div class="tread"></div><i class="w"></i><i class="w r"></i></div><div class="h9-pkg"><div class="bx">${o.claude}</div></div><div class="h9-cks">${o.steps.map((s) => `<i><u>✓</u>${esc(s.t)}</i>`).join('')}</div>`, { desk: false, dust: 10 });
    V11.slam(e.querySelector('.h9-big'), o.everyAt, 1.5);
    e.querySelectorAll('.h9-sts .st').forEach((s, k) => V18.rise(s, t + .05 + k * .06, { y: -200 }));
    tl.fromTo(e.querySelector('.tread'), { backgroundPositionX: 0 }, { backgroundPositionX: -900, duration: o.end - t, ease: 'none', immediateRender: true }, t);
    const pk = e.querySelector('.h9-pkg'), n = o.steps.length, x0 = 40, dx = 880 / n, span = o.end - o.startAt - .2;
    tl.fromTo(pk, { x: -200 }, { x: x0, duration: .4, ease: 'power2.out', immediateRender: true }, o.startAt - .35);
    e.querySelectorAll('.h9-sts .st').forEach((s, k) => { const a = o.startAt + k * span / n;
      tl.to(pk, { x: x0 + k * dx, duration: .3, ease: 'power2.inOut' }, a - .3);
      tl.to(s.querySelector('.lamp'), { backgroundColor: '#e5372d', boxShadow: '0 0 30px 10px rgba(229,55,45,.6)', duration: .1 }, a);
      tl.to(s.querySelector('.arch'), { y: 14, duration: .08, yoyo: true, repeat: 1 }, a);
      V11.pop(e.querySelectorAll('.h9-cks i')[k], a + .05, { scale: 2 }); }); },

  // a $0 price tag swings in on its string, FREE stamps it; an open padlock pops its shackle (open source)
  h9free: (o, e, t) => { e.className += ' h9 h9-fe';
    e.innerHTML = V19.panel('', `<div class="h9-ptg"><i class="str"></i><div class="tag"><i class="hole"></i><b>$0</b><small>to use, forever</small></div></div><div class="h9-fst">FREE</div>
      <div class="h9-lock"><svg viewBox="0 0 200 260"><path class="sk" d="M50 120 V70 A50 50 0 0 1 150 70 V120"/><rect x="20" y="115" width="160" height="130" rx="26"/><circle cx="100" cy="170" r="16"/><path class="kh" d="M100 180 V210"/></svg><b>OPEN SOURCE</b></div>
      <div class="h9-stk2">${o.gh}<b>GitHub</b></div><div class="h9-stk2 b">MIT</div>`, { dust: 16 });
    const pt = e.querySelector('.h9-ptg'); tl.fromTo(pt, { y: -700 }, { y: 0, duration: .45, ease: 'power3.in', immediateRender: true }, t); V19.swing(pt, t + .45, 26);
    V19.stamp(e.querySelector('.h9-fst'), o.freeAt, -12);
    const lk = e.querySelector('.h9-lock'); V18.rise(lk, t + .3, { y: 260 });
    tl.to(lk.querySelector('.sk'), { y: -40, duration: .3, ease: 'back.out(3)' }, o.openAt); tl.to(lk.querySelector('.sk'), { rotation: -30, svgOrigin: '150 80', duration: .35, ease: 'back.out(2)' }, o.openAt + .25);
    e.querySelectorAll('.h9-stk2').forEach((s, k) => V19.slap(s, o.openAt + .15 + k * .12, [8, -6][k]));
    if (o.capOffAt) tl.to('#cap', { opacity: 0, duration: .2 }, o.capOffAt); },
});

// ---------- v19b: a realistic iPhone + a real-layout Instagram profile screen (light mode, 390 pt wide)
Object.assign(V19, {
  heart: '<svg viewBox="0 0 24 24"><path d="M12 21s-7.5-4.6-9.6-9.2C.9 8.4 3 4.5 6.7 4.5c2.1 0 3.6 1.2 4.4 2.5.8-1.3 2.3-2.5 4.4-2.5 3.7 0 5.8 3.9 4.3 7.3C19.5 16.4 12 21 12 21z"/></svg>',
  iphone: (screen, cls) => `<div class="h9-ip ${cls || ''}"><i class="b b1"></i><i class="b b2"></i><i class="b b3"></i><i class="b b4"></i><div class="bz"><div class="sc">${screen}</div><i class="isl"></i><i class="gls"></i></div></div>`,
  igp: (o, fol) => { const I = o.icn;
    return `<div class="ig"><div class="qsb"><b>9:41</b><span><i class="qsig"><s></s><s></s><s></s><s></s></i><i class="qwf">${I.wifi}</i><i class="qbat"><s></s></i></span></div>
      <div class="qhd"><b>${esc(o.handle)}</b>${I.chev}<span>${I.at}${I.plus}${I.menu}</span></div>
      <div class="qpr"><div class="qav"><img src="${o.pfp}"></div><div class="qrt"><b class="qnm">${esc(o.name)}</b><div class="qst"><div><b>${o.posts}</b><small>posts</small></div><div><b class="qfol">${fol}</b><small>followers</small></div><div><b>${o.following}</b><small>following</small></div></div></div></div>
      <div class="qbio"><small>Digital creator</small><p>${esc(o.bio)}</p><a>${I.link}${esc(o.link)}</a></div>
      <div class="qbt"><span>Edit profile</span><span>Share profile</span><i>${I.userp}</i></div>
      <div class="qhl">${o.hls.map((h, k) => `<div><i><img src="${o.thumbs[(k * 3 + 1) % o.thumbs.length]}"></i><small>${esc(h)}</small></div>`).join('')}</div>
      <div class="qtb"><i class="qon">${I.grid}</i><i>${I.reels}</i><i>${I.tag}</i></div>
      <div class="qgd">${o.thumbs.slice(0, 9).map((s) => `<i><img src="${s}"><u>${I.clap}</u></i>`).join('')}</div>
      <div class="qnv">${I.home}${I.search}${I.plus}${I.clap}<i class="qme"><img src="${o.pfp}"></i></div><i class="qhbar"></i></div>`; },
  banner: (n) => `<div class="h9-bn"><i class="ap">${n.app}</i><div><b>Instagram <small>now</small></b><p><img src="${n.av}">${esc(n.t)}</p></div></div>`,
});
Object.assign(B, {
  // hook v2: lamp clicks on over a real iPhone lying on the desk, Instagram profile greyed out; the Claude plug clicks in, the grid comes alive, likes fly
  h9lamp: (o, e, t) => { e.className += ' h9 h9-lp';
    e.innerHTML = V19.panel('', `<div class="h9-hd"><b class="c">CLAUDE</b> RUNS YOUR<br>INSTAGRAM</div>
      <svg class="h9-lmp" viewBox="0 0 320 440"><path class="arm" d="M70 420 L120 250 L222 166"/><rect class="bs" x="15" y="410" width="120" height="22" rx="10"/><circle class="jt" cx="120" cy="250" r="13"/>
        <path class="sh" d="M206 120 L262 150 L310 262 C 270 276, 200 264, 160 232 Z"/><ellipse class="op" cx="236" cy="250" rx="76" ry="18" transform="rotate(14 236 250)"/></svg>
      <div class="h9-cone"></div>
      <div class="h9-phw">${V19.iphone(V19.igp(o, o.fol0), 'flat')}<div class="h9-cab"><i class="wire"></i><div class="plug"><i class="tip"></i>${o.claude}</div></div></div>
      <div class="h9-tg">${o.gh}<b>OPEN SOURCE</b></div>`, { dark: true });
    const dk = e.querySelector('.h9-dark'); tl.set(dk, { '--lx': '42%', '--ly': '68%', '--lr': '150px' }, 0);
    tl.fromTo(dk, { '--lr': '150px' }, { '--lr': '560px', duration: .5, ease: 'power3.out', immediateRender: true }, o.onAt);
    tl.fromTo(e.querySelector('.h9-cone'), { opacity: 0 }, { opacity: 1, duration: .12, immediateRender: true }, o.onAt);
    tl.fromTo(e.querySelector('.h9-lmp .op'), { fill: '#3a3a42' }, { fill: '#fff1c4', duration: .1, immediateRender: true }, o.onAt);
    tl.fromTo(e.querySelector('.h9-hd'), { scale: 1.06 }, { scale: 1, duration: .7, ease: 'expo.out', immediateRender: true }, t);
    V19.slap(e.querySelector('.h9-tg'), o.osAt, -6);
    const cab = e.querySelector('.h9-cab'); tl.fromTo(cab, { y: 700 }, { y: 0, duration: .5, ease: 'power3.out', immediateRender: true }, o.plugAt - .5);
    tl.to(cab, { y: -14, duration: .07, yoyo: true, repeat: 1 }, o.plugAt);
    const gs = e.querySelectorAll('.ig .qgd i');
    tl.fromTo(gs, { filter: 'grayscale(1) brightness(.75)' }, { filter: 'grayscale(1) brightness(.75)', duration: .01, immediateRender: true }, t);
    gs.forEach((g, k) => tl.to(g, { filter: 'grayscale(0) brightness(1)', duration: .25 }, o.plugAt + .08 + k * .05));
    V12.count(e.querySelector('.ig .qfol'), o.from ?? 1204, o.to ?? 1388, o.plugAt + .1, .8, (v) => Math.round(v).toLocaleString('en-US'));
    V19.hearts(e.querySelector('.h9-phw'), o.plugAt + .12, 9); },

  // grow v2: flip-board follower counter on the wall; the real iPhone on a stand counts the same number; notification banners drop in
  h9flap: (o, e, t) => { e.className += ' h9 h9-fp';
    const seq = o.seq.map((v) => String(v).padStart(6, '0'));
    e.innerHTML = V19.panel('', `<div class="h9-brd"><small>FOLLOWERS</small><div class="cells">${seq[0].split('').map(() => '<i><b></b></i>').join('')}</div><span class="g">▲ GROWING</span></div>
      <div class="h9-std"><i class="leg"></i>${V19.iphone(V19.igp(o, o.seq[0].toLocaleString('en-US')), 'up')}<div class="h9-bns">${o.notes.map(V19.banner).join('')}</div></div>`, {});
    V18.rise(e.querySelector('.h9-brd'), t, { y: -260 });
    V19.flap([...e.querySelectorAll('.h9-brd .cells i')], seq, o.growAt - .35, 1.3);
    V12.count(e.querySelector('.ig .qfol'), o.seq[0], o.seq[o.seq.length - 1], o.growAt - .35, 1.3, (v) => v >= 10000 ? (v / 1000).toFixed(1) + 'K' : Math.round(v).toLocaleString('en-US'));
    V18.rise(e.querySelector('.h9-std'), t + .1, { y: 400 });
    e.querySelectorAll('.h9-bns .h9-bn').forEach((n, k) => { const a = t + .45 + k * .38; tl.fromTo(n, { y: -140, opacity: 0 }, { y: 0, opacity: 1, duration: .4, ease: 'back.out(1.4)', immediateRender: true }, a); });
    V11.pop(e.querySelector('.h9-brd .g'), o.growAt + .2, { y: 20 }); },

  // robot v2: eyes on its face screen (blink, look), Claude badge on the chest, neon sign, idea cards
  h9bot: (o, e, t) => { e.className += ' h9 h9-bt';
    e.innerHTML = V19.panel('', `<div class="h9-neon">AI ASSISTANT</div><div class="h9-ask">${esc(o.ask)}</div>
      <div class="h9-rb"><i class="ant"></i><div class="hd"><div class="fc"><i class="ey l"></i><i class="ey r"></i><i class="mo"></i></div><i class="ear l"></i><i class="ear r"></i></div><i class="nk"></i>
        <div class="bd"><div class="bdg">${o.claude}</div><i class="al"></i><i class="ar"></i></div></div>
      <div class="h9-ics">${o.cards.map((c) => `<div class="ic"><b>${esc(c.k)}</b><span>${esc(c.t)}</span></div>`).join('')}</div>`, { dust: 14 });
    V18.rise(e.querySelector('.h9-ask'), t, { x: 200, y: 0 });
    const rb = e.querySelector('.h9-rb'); tl.fromTo(rb, { y: 560 }, { y: 0, duration: .55, ease: 'back.out(1.3)', immediateRender: true }, t + .2);
    const eyes = rb.querySelectorAll('.ey');
    tl.to(eyes, { scaleY: .1, duration: .07, yoyo: true, repeat: 1, ease: 'power1.inOut' }, t + .85);
    tl.to(eyes, { x: 14, duration: .25, ease: 'power2.out' }, t + 1.05);
    tl.to(rb.querySelector('.hd'), { rotation: 6, duration: .3, ease: 'sine.inOut' }, t + 1.0);
    tl.to(rb.querySelector('.mo'), { scaleX: 1.5, duration: .2 }, o.ansAt - .1);
    tl.to(rb.querySelector('.ar'), { rotation: -130, duration: .35, ease: 'back.out(2)' }, o.ansAt - .1);
    e.querySelectorAll('.h9-ics .ic').forEach((c, k) => tl.fromTo(c, { x: -220, y: 120, scale: .3, opacity: 0, rotation: 20 }, { x: 0, y: 0, scale: 1, opacity: 1, rotation: [-4, 2, 5][k], duration: .45, ease: 'back.out(1.6)', immediateRender: true }, o.ansAt + k * .15));
    const ne = e.querySelector('.h9-neon'); tl.fromTo(ne, { opacity: .08 }, { opacity: 1, duration: .05, yoyo: true, repeat: 5, immediateRender: true }, o.tagAt - .15); tl.set(ne, { opacity: 1 }, o.tagAt + .2); },
});

Object.assign(B, {
  // hook + grow in one continuous set (full frame): a big iPhone on your greyed Instagram profile; OPEN SOURCE sticker;
  // on "Claude" the Dynamic Island expands into a Claude live activity and the grid comes alive; then the headline flies off,
  // a split-flap follower board drops in, notification banners stack on the phone
  h9open: (o, e, t) => { e.className += ' h9 h9-op';
    const seq = o.seq.map((v) => String(v).padStart(6, '0'));
    const la = `<div class="h9-la"><i class="lacl">${o.claude}</i><span><b>Claude</b><small>running your Instagram</small></span><i class="lasp"></i></div>`;
    e.innerHTML = V19.panel('', `<div class="h9-glow"></div><div class="h9-hd2"><b class="c">CLAUDE</b> RUNS YOUR<br>INSTAGRAM</div>
      <div class="h9-brd"><small>FOLLOWERS</small><div class="cells">${seq[0].split('').map(() => '<i><b></b></i>').join('')}</div><span class="g">▲ GROWING</span></div>
      <div class="h9-phw2">${V19.iphone(V19.igp(o, o.fol0) + la + `<div class="h9-bns">${o.notes.map(V19.banner).join('')}</div>`, 'up')}</div>
      <div class="h9-tg2">${o.gh}<b>OPEN SOURCE</b></div>`, { full: true });
    const ph = e.querySelector('.h9-phw2');
    tl.fromTo(ph, { y: 70, rotation: -2 }, { y: 0, rotation: 0, duration: .8, ease: 'expo.out', immediateRender: true }, t);
    const hd = e.querySelector('.h9-hd2'); tl.fromTo(hd, { scale: 1.06 }, { scale: 1, duration: .7, ease: 'expo.out', immediateRender: true }, t);
    V19.slap(e.querySelector('.h9-tg2'), o.osAt, -7);
    const gs = e.querySelectorAll('.ig .qgd i');
    tl.fromTo(gs, { filter: 'grayscale(1) brightness(.8)' }, { filter: 'grayscale(1) brightness(.8)', duration: .01, immediateRender: true }, t);
    const isl = e.querySelector('.h9-ip .isl'), lae = e.querySelector('.h9-la');
    tl.to(isl, { width: 352, height: 74, marginLeft: -176, borderRadius: 37, duration: .45, ease: 'back.out(1.6)' }, o.plugAt);
    tl.fromTo(lae, { opacity: 0, scale: .6 }, { opacity: 1, scale: 1, duration: .3, ease: 'back.out(1.6)', immediateRender: true }, o.plugAt + .2);
    tl.fromTo(lae.querySelector(".lasp"), { rotation: 0 }, { rotation: 720, duration: 2.4, ease: 'none', immediateRender: true }, o.plugAt + .2);
    tl.fromTo(e.querySelector('.h9-glow'), { opacity: .25, scale: .8 }, { opacity: 1, scale: 1.1, duration: .6, ease: 'power2.out', immediateRender: true }, o.plugAt);
    gs.forEach((g, k) => tl.to(g, { filter: 'grayscale(0) brightness(1)', duration: .25 }, o.plugAt + .25 + k * .05));
    V12.count(e.querySelector('.ig .qfol'), o.from ?? 1204, o.seq[o.seq.length - 1], o.plugAt + .3, o.growAt - o.plugAt + .6, (v) => v >= 10000 ? (v / 1000).toFixed(1) + 'K' : Math.round(v).toLocaleString('en-US'));
    V19.hearts(ph, o.plugAt + .3, 10);
    // grow part
    tl.to(hd, { y: -420, opacity: 0, duration: .4, ease: 'power3.in' }, o.growStart - .1);
    tl.to(e.querySelector('.h9-tg2'), { x: 400, opacity: 0, duration: .35, ease: 'power3.in' }, o.growStart - .1);
    const brd = e.querySelector('.h9-brd'); tl.fromTo(brd, { y: -520 }, { y: 0, duration: .55, ease: 'back.out(1.2)', immediateRender: true }, o.growStart + .1);
    V19.flap([...brd.querySelectorAll('.cells i')], seq, o.growAt - .35, 1.3);
    V11.pop(brd.querySelector('.g'), o.growAt + .2, { y: 20 });
    e.querySelectorAll('.h9-bns .h9-bn').forEach((n, k) => tl.fromTo(n, { y: -140, opacity: 0 }, { y: 0, opacity: 1, duration: .4, ease: 'back.out(1.4)', immediateRender: true }, o.growStart + .35 + k * .38)); },
});

// ---------- v20 (Instagram Agent Skill, YouTube 16:9, cinematic object style). Full-frame 1920 x 1080 sets; reused
// v19 scenes get the class "wd" (wide stage) when o.wd is set.
['h9box', 'h9peg', 'h9cork', 'h9type', 'h9rcpt', 'h9line', 'h9clip'].forEach((n) => { const f = B[n]; B[n] = (o, e, t) => { f(o, e, t); if (!o.wd) return; e.classList.add('wd');
  const s = o.ws || .78, wy = o.wy || 0, ct = e.querySelector('.h9-ct'), dk = e.querySelector('.h9-dk');
  ct.style.left = ((1920 - 940 * s) / 2) + 'px'; ct.style.top = (26 + wy) + 'px'; ct.style.transform = `scale(${s})`;
  if (dk) dk.style.top = (26 + wy + 690 * s) + 'px'; }; });
const V20 = {
  robot: (cls) => `<div class="w9-rb ${cls || ''}"><i class="ant"></i><div class="hd"><div class="fc"><i class="ey l"></i><i class="ey r"></i><i class="mo"></i></div><i class="ear l"></i><i class="ear r"></i></div><i class="nk"></i><div class="bd"><div class="bdg">${V20.cl}</div><i class="al"></i><i class="ar"></i></div></div>`,
  cl: '',
  blink: (rb, t) => tl.to(rb.querySelectorAll('.ey'), { scaleY: .1, duration: .07, yoyo: true, repeat: 1, ease: 'power1.inOut' }, t),
  slate: (title, sub) => `<div class="w9-sl"><div class="top"><i></i><i></i><i></i><i></i><i></i><i></i></div><div class="bdy"><small>${esc(sub || '')}</small><b>${esc(title)}</b><div class="rw"><span>SCENE</span><span>TAKE</span><span>ROLL</span></div></div></div>`,
  snap: (e, t) => { const top = e.querySelector('.w9-sl .top'); tl.fromTo(top, { rotation: -28 }, { rotation: 0, duration: .22, ease: 'power4.in', transformOrigin: '0% 100%', immediateRender: true }, t); },
  browser: (url, inner) => `<div class="w9-br"><div class="tbar"><i></i><i></i><i></i><div class="tab">${V20.ghs}<span>instagram-agent-skill</span></div></div><div class="ubar"><span class="lk">🔒</span><span class="url">${esc(url)}</span><i class="cp">⧉</i></div><div class="pg">${inner}</div></div>`,
  ghs: '',
  ghPage: (o) => `<div class="gh"><div class="g-ghh">${o.ghl}<span class="g-cr">${esc(o.owner)} / <b>${esc(o.repo)}</b></span><em>Public</em><span class="g-btns"><u>☆ Star <s>8.1k</s></u><u>Fork</u></span></div>
    <div class="g-ght"><span class="g-on">Code</span><span>Issues</span><span>Pull requests</span><span>Actions</span></div>
    <div class="g-ghb"><div class="g-fl"><div class="g-fh"><b>main</b><span>13 Claude skills · MIT</span></div>${o.files.map((f) => `<div class="g-fr"><i class="${f.d ? 'g-d' : 'g-f'}"></i><b>${esc(f.n)}</b><span>${esc(f.m)}</span></div>`).join('')}</div>
    <div class="g-ab"><h5>About</h5><p>${esc(o.desc)}</p><div class="g-tg">${o.topics.map((x) => `<s>${esc(x)}</s>`).join('')}</div><div class="g-mt"><span>📖 Readme</span><span>⚖ MIT license</span><span class="g-st">☆ <b>8.1k</b> stars</span></div></div></div></div>`,
  term: (inner) => `<div class="w9-tm"><div class="tbar"><i></i><i></i><i></i><span>claude — ~/projects</span></div><div class="tb">${inner}</div></div>`,
  welcome: '<div class="wl"><b>✻</b> Welcome to <strong>Claude Code</strong>!<small>/help for help, /status for your current setup</small><small>cwd: ~/projects</small></div>',
};
Object.assign(B, {
  // hook: dark office; desk lamp; a brass nameplate INSTAGRAM MANAGER slides on; the Claude robot rises into the chair; NEW HIRE stamp;
  // then the iPhone slides in beside it and its Dynamic Island opens into Claude's live activity
  w9hire: (o, e, t) => { e.className += ' h9 w9 w9-hi'; V20.cl = o.claude;
    e.innerHTML = V19.panel('', `<div class="w9-win"><i></i><i></i></div><div class="w9-chair"></div>${V20.robot()}<div class="w9-dsk"></div>
      <div class="w9-np"><b>INSTAGRAM MANAGER</b><small>Claude</small></div><div class="w9-hire">NEW HIRE</div>
      <div class="w9-phw">${V19.iphone(V19.igp(o, o.fol0) + `<div class="h9-la"><i class="lacl">${o.claude2}</i><span><b>Claude</b><small>managing your Instagram</small></span><i class="lasp"></i></div>`, 'up')}</div>`, { full: true, desk: false, dust: 14, dark: true });
    const dk = e.querySelector('.h9-dark'); tl.set(dk, { '--lx': '760px', '--ly': '420px', '--lr': '420px' }, 0);
    tl.fromTo(dk, { '--lr': '420px' }, { '--lr': '1000px', duration: .6, ease: 'power3.out', immediateRender: true }, t + .05);
    const rb = e.querySelector('.w9-rb'); tl.fromTo(rb, { y: 160 }, { y: 0, duration: .6, ease: 'back.out(1.3)', immediateRender: true }, o.claudeAt);
    V20.blink(rb, o.claudeAt + .7);
    tl.fromTo(e.querySelector('.w9-np'), { x: -900 }, { x: 0, duration: .55, ease: 'power3.out', immediateRender: true }, o.npAt);
    tl.to(e.querySelector('.w9-np'), { x: 8, duration: .06, yoyo: true, repeat: 1 }, o.npAt + .55);
    V19.stamp(e.querySelector('.w9-hire'), o.hireAt, -10);
    const ph = e.querySelector('.w9-phw'); vis(ph, o.phAt); tl.fromTo(ph, { x: 700, rotation: 10 }, { x: 0, rotation: -4, duration: .6, ease: 'expo.out', immediateRender: true }, o.phAt);
    const isl = ph.querySelector('.isl'); tl.to(isl, { width: 352, height: 74, marginLeft: -176, borderRadius: 37, duration: .45, ease: 'back.out(1.6)' }, o.phAt + .5);
    tl.fromTo(ph.querySelector('.h9-la'), { opacity: 0, scale: .6 }, { opacity: 1, scale: 1, duration: .3, ease: 'back.out(1.6)', immediateRender: true }, o.phAt + .7);
    tl.fromTo(ph.querySelector('.lasp'), { rotation: 0 }, { rotation: 720, duration: 2.4, ease: 'none', immediateRender: true }, o.phAt + .7);
    tl.to(rb.querySelector('.ar'), { rotation: -120, duration: .35, ease: 'back.out(2)' }, o.phAt + .3);
    tl.to(rb.querySelectorAll('.ey'), { x: 16, duration: .25 }, o.phAt + .3); },

  // to-do whiteboard: the robot points, task rows write in with their object icons and get ticked on their words; ALL HANDLED
  w9tasks: (o, e, t) => { e.className += ' h9 w9 w9-tk'; V20.cl = o.claude;
    e.innerHTML = V19.panel('', `<div class="w9-wb"><h4>${esc(o.title)}</h4>${o.rows.map((r) => `<div class="rw"><i class="ic">${r.svg}</i><span>${esc(r.t)}</span><svg class="ck" viewBox="0 0 60 60"><path pathLength="1" d="M10 32 L25 46 L52 12"/></svg></div>`).join('')}</div>${V20.robot('sm')}${o.stamp ? `<div class="w9-st">${esc(o.stamp)}</div>` : ''}`, { full: true, dust: 12 });
    V18.rise(e.querySelector('.w9-wb'), t, { y: -60, rotation: 1 });
    const rb = e.querySelector('.w9-rb'); tl.fromTo(rb, { x: -500 }, { x: 0, duration: .5, ease: 'power3.out', immediateRender: true }, t + .1); V20.blink(rb, t + .8);
    e.querySelectorAll('.w9-wb .rw').forEach((r, k) => { const a = o.rows[k].at; V18.rise(r, a - .35, { x: 120, y: 0 }); V19.draw(r.querySelector('.ck path'), a, .3);
      tl.to(rb.querySelector('.ar'), { rotation: -100 + k * 8, duration: .25, ease: 'power2.out' }, a - .3); });
    if (o.stamp) V19.stamp(e.querySelector('.w9-st'), o.stampAt, -8); },

  // monitor on a desk: a browser on the real GitHub repo page; OPEN SOURCE stamp; camera pushes into the README-ish About
  w9repo: (o, e, t) => { e.className += ' h9 w9 w9-rp'; V20.ghs = o.ghs;
    e.innerHTML = V19.panel('', `<div class="w9-cam"><div class="w9-mon">${V20.browser('github.com/Jakeschincariol/instagram-agent-skill', V20.ghPage(o))}<i class="neck"></i><i class="foot"></i></div></div><div class="w9-os">${o.ghd}<b>OPEN SOURCE</b></div>`, { full: true, dust: 14 });
    const cam = e.querySelector('.w9-cam'); tl.fromTo(cam, { scale: .86, y: 60 }, { scale: 1, y: 0, duration: .8, ease: 'expo.out', immediateRender: true }, t);
    tl.to(cam, { scale: 1.22, x: -230, y: 40, duration: 1.4, ease: 'power2.inOut' }, o.pushAt);
    e.querySelectorAll('.gh .g-fr').forEach((r, k) => V18.rise(r, t + .3 + k * .06, { x: -40, y: 0 }));
    V19.stamp(e.querySelector('.w9-os'), o.osAt, -8); tl.to(e.querySelector('.w9-os'), { opacity: 0, duration: .25 }, o.pushAt);
    V12.count(e.querySelector('.g-ab .g-st b'), 0, (o.stars ?? 8100) / 1000, o.pushAt + .4, .9, (v) => v.toFixed(1) + 'k'); },

  // the content workflow as a long assembly line; stations light in turn, the box gets a check at each; FILM is the one step with YOU
  w9flow: (o, e, t) => { e.className += ' h9 w9 w9-fl'; 
    e.innerHTML = V19.panel('', `<div class="w9-ttl">${esc(o.title)}</div><div class="w9-sts">${o.steps.map((s) => `<div class="st${s.you ? ' you' : ''}"><div class="arch">${s.svg}<b>${esc(s.t)}</b></div><i class="lamp"></i><u>${s.you ? 'YOU' : '✓'}</u></div>`).join('')}</div>
      <div class="w9-blt"><div class="tread"></div></div><div class="w9-pkg">${o.claude}</div>`, { full: true, desk: false, dust: 12 });
    V11.slam(e.querySelector('.w9-ttl'), t + .05, 1.4);
    e.querySelectorAll('.w9-sts .st').forEach((s, k) => V18.rise(s, t + .1 + k * .06, { y: -200 }));
    tl.fromTo(e.querySelector('.tread'), { backgroundPositionX: 0 }, { backgroundPositionX: -1400, duration: o.end - t, ease: 'none', immediateRender: true }, t);
    const pk = e.querySelector('.w9-pkg'), sts = e.querySelectorAll('.w9-sts .st'), n = sts.length, span = o.end - o.startAt;
    sts.forEach((s, k) => { const a = o.startAt + k * span / n, x = s.offsetLeft;
      tl.to(pk, { x: 120 + k * 280, duration: .3, ease: 'power2.inOut' }, a - .3);
      tl.to(s.querySelector('.lamp'), { backgroundColor: s.classList.contains('you') ? '#ffd166' : '#e5372d', boxShadow: '0 0 30px 10px rgba(229,55,45,.5)', duration: .1 }, a);
      V11.pop(s.querySelector('u'), a + .05, { scale: 2 }); });
    tl.fromTo(pk, { x: -200 }, { x: 120, duration: .4, ease: 'power2.out', immediateRender: true }, o.startAt - .7); },

  // chapter clapperboard snaps: a title card for the next section
  w9slate: (o, e, t) => { e.className += ' h9 w9 w9-sc';
    e.innerHTML = V19.panel('', `<div class="w9-spt"></div>${V20.slate(o.title, o.sub)}${o.cmd ? `<div class="w9-cmd"><span class="q"></span><i class="cur"></i></div>` : ''}`, { full: true, dust: 14 });
    const sl = e.querySelector('.w9-sl'); tl.fromTo(sl, { y: 700, rotation: 12 }, { y: 0, rotation: -3, duration: .5, ease: 'back.out(1.2)', immediateRender: true }, t);
    tl.fromTo(sl.querySelector('.top'), { rotation: -28 }, { rotation: -28, duration: .01, transformOrigin: '0% 100%', immediateRender: true }, t);
    V20.snap(e, o.snapAt);
    tl.to(sl, { scale: 1.04, duration: .08, yoyo: true, repeat: 1 }, o.snapAt + .2);
    if (o.cmd) { V18.rise(e.querySelector('.w9-cmd'), o.snapAt + .25, { y: 60 }); V18.type(e.querySelector('.w9-cmd .q'), o.cmd, o.snapAt + .35, .5); } },

  // give Claude an idea: an idea note flies into the Claude machine, which prints three scored hooks
  w9idea: (o, e, t) => { e.className += ' h9 w9 w9-id';
    e.innerHTML = V19.panel('', `<div class="w9-note"><small>IDEA</small><b>${esc(o.idea)}</b></div><div class="w9-mc"><div class="sc2">${o.claude}</div><i class="slot"></i><i class="led"></i><i class="led b"></i><b>REEL SKILL</b></div>
      <div class="w9-hks">${o.hooks.map((h, k) => `<div class="hk${k ? '' : ' top'}"><b>${h.s}</b><small>${esc(h.v)}</small><p>${esc(h.t)}</p></div>`).join('')}</div>`, { full: true, dust: 14 });
    V18.rise(e.querySelector('.w9-mc'), t, { y: 300 });
    const nt = e.querySelector('.w9-note'); V19.slap(nt, t + .15, -6);
    tl.to(nt, { x: 520, y: 140, scale: .3, rotation: 20, opacity: 0, duration: .5, ease: 'power2.in' }, o.feedAt);
    tl.to(e.querySelectorAll('.w9-mc .led'), { backgroundColor: '#2fbf6a', duration: .08, yoyo: true, repeat: 5 }, o.feedAt + .45);
    e.querySelectorAll('.w9-hks .hk').forEach((h, k) => tl.fromTo(h, { x: -380, scale: .3, opacity: 0, rotation: -12 }, { x: 0, scale: 1, opacity: 1, rotation: [-3, 2, -1][k], duration: .5, ease: 'back.out(1.5)', immediateRender: true }, o.hooksAt + k * .18)); },

  // a film editing timeline: the real beat sheet (HOOK / MID / CTA blocks with seconds), playhead runs, warning sticky
  w9beats: (o, e, t) => { e.className += ' h9 w9 w9-bt2';
    const tot = o.beats.reduce((a, b) => a + b.d, 0);
    e.innerHTML = V19.panel('', `<div class="w9-ttl">TIMED BREAKDOWN</div><div class="w9-tl"><div class="rul">${Array.from({ length: 13 }, (_, k) => `<span>0:${String(k).padStart(2, '0')}</span>`).join('')}</div>
      <div class="trk">${o.beats.map((b) => `<div class="blk ${b.k.toLowerCase()}" style="width:${b.d / tot * 100}%"><b>${esc(b.k)}</b><small>${b.d}s</small><p>${esc(b.t)}</p></div>`).join('')}</div><i class="ph"></i></div>
      <div class="w9-wrn">⚠ ${esc(o.warn)}</div>`, { full: true, dust: 12 });
    V11.slam(e.querySelector('.w9-ttl'), t + .05, 1.4);
    e.querySelectorAll('.w9-tl .blk').forEach((b, k) => tl.fromTo(b, { scaleX: 0, opacity: 0 }, { scaleX: 1, opacity: 1, duration: .35, ease: 'power3.out', transformOrigin: '0 50%', immediateRender: true }, t + .2 + k * .12));
    tl.fromTo(e.querySelector('.w9-tl .ph'), { left: '0%' }, { left: '100%', duration: o.end - t - .4, ease: 'none', immediateRender: true }, t + .4);
    V19.slap(e.querySelector('.w9-wrn'), o.warnAt, 3); },

  // content formats worth exploring: format drawers pull out with outlier multiples, the best one glows
  w9formats: (o, e, t) => { e.className += ' h9 w9 w9-fm2';
    const mx = Math.max(...o.formats.map((f) => f.m));
    e.innerHTML = V19.panel('', `<div class="w9-ttl">FORMATS WORTH EXPLORING</div><div class="w9-cab">${o.formats.map((f, k) => `<div class="dr${k === o.best ? ' best' : ''}"><i class="hdl"></i><b>${esc(f.n)}</b><div class="bar"><i style="width:${f.m / mx * 100}%"></i></div><span>${f.m}x</span></div>`).join('')}</div>`, { full: true, dust: 12 });
    V11.slam(e.querySelector('.w9-ttl'), t + .05, 1.4);
    e.querySelectorAll('.w9-cab .dr').forEach((d, k) => { const a = t + .2 + k * .14; tl.fromTo(d, { x: -60, opacity: 0 }, { x: 0, opacity: 1, duration: .35, ease: 'power3.out', immediateRender: true }, a);
      tl.fromTo(d.querySelector('.bar i'), { scaleX: 0 }, { scaleX: 1, duration: .6, ease: 'power3.out', transformOrigin: '0 50%', immediateRender: true }, a + .15); });
    tl.to(e.querySelector('.dr.best'), { x: 40, duration: .35, ease: 'back.out(2)' }, o.bestAt); },

  // profile fixes: the phone's bio gets rewritten, FIX notes peel off to checks, the score meter climbs
  w9improve: (o, e, t) => { e.className += ' h9 w9 w9-im';
    e.innerHTML = V19.panel('', `<div class="w9-phw2">${V19.iphone(V19.igp(o, o.fol0), 'up')}</div>
      <div class="w9-fx">${o.fixes.map((f) => `<div class="fx"><s>${esc(f.a)}</s><b>${esc(f.b)}</b></div>`).join('')}</div>
      <div class="w9-mtr"><small>PROFILE SCORE</small><div class="nm"><b>${o.s0}</b><span>/100</span></div><div class="bar"><i></i></div></div>`, { full: true, dust: 12 });
    V18.rise(e.querySelector('.w9-phw2'), t, { y: 300 });
    e.querySelectorAll('.w9-fx .fx').forEach((f, k) => { const a = o.fixAt + k * .35; V19.slap(f, a, [-3, 2, -2][k]); tl.to(f.querySelector('s'), { opacity: .35, duration: .2 }, a + .3); V11.pop(f.querySelector('b'), a + .35, { x: -30 }); });
    V18.rise(e.querySelector('.w9-mtr'), t + .2, { y: 60 });
    V12.count(e.querySelector('.w9-mtr b'), o.s0, o.s1, o.fixAt + .4, 1.1);
    tl.fromTo(e.querySelector('.w9-mtr .bar i'), { width: o.s0 + '%' }, { width: o.s1 + '%', duration: 1.1, ease: 'power2.out', immediateRender: true }, o.fixAt + .4); },

  // BUT THAT'S NOT ALL: a curtain pulls open on a lit cabinet of more skills
  w9more: (o, e, t) => { e.className += ' h9 w9 w9-mo';
    e.innerHTML = V19.panel('', `<div class="w9-glw"></div><div class="w9-big">BUT THAT'S<br><b>NOT ALL</b></div><div class="w9-ct l"></div><div class="w9-ct r"></div>`, { full: true, desk: false, dust: 12 });
    tl.fromTo(e.querySelector('.w9-ct.l'), { x: 0 }, { x: -980, duration: .55, ease: 'power3.inOut', immediateRender: true }, t + .1);
    tl.fromTo(e.querySelector('.w9-ct.r'), { x: 0 }, { x: 980, duration: .55, ease: 'power3.inOut', immediateRender: true }, t + .1);
    V11.slam(e.querySelector('.w9-big'), t + .3, 1.6); },

  // a camera tracks along six mini sets: calendar, Stories, comments, DMs, repurposing, performance; each comes alive on its word
  w9six: (o, e, t) => { e.className += ' h9 w9 w9-sx';
    const ph = (inner) => `<div class="mph"><i class="isl2"></i>${inner}</div>`;
    const sets = [
      `<div class="mcal"><h6>CONTENT CALENDAR</h6><div class="g">${['M', 'T', 'W', 'T', 'F', 'S', 'S'].map((d, k) => `<div><small>${d}</small>${k % 2 ? '' : `<i class="${['r', 'c', 's', 'r'][k / 2]}">${['REEL', 'POST', 'STORY', 'REEL'][k / 2]}</i>`}</div>`).join('')}</div></div>`,
      ph(`<div class="sty"><div class="bars"><i></i><i></i><i></i></div><div class="poll"><b>Which reel next?</b><span class="a">Claude tips <u>68%</u></span><span>AI tools <u>32%</u></span></div></div>`),
      ph(`<div class="cmt">${o.comments.map((c) => `<div class="c"><img src="${c.av}"><p><b>${esc(c.n)}</b> ${esc(c.t)}</p></div>`).join('')}<div class="c me"><img src="${o.pfp}"><p><b>${esc(o.handle || 'you')}</b> ${esc(o.reply)}</p></div></div>`),
      ph(`<div class="dm"><div class="dh"><img src="${o.dmav}"><b>Mike</b></div><p class="dmi">${esc(o.dmIn)}</p><p class="dmo">${esc(o.dmOut)}</p></div>`),
      `<div class="rep"><div class="vid">▶<small>1 long video</small></div><div class="arr"></div><div class="outs"><i>REEL</i><i>REEL</i><i>CAROUSEL</i><i>STORY</i></div></div>`,
      `<div class="perf"><h6>POST PERFORMANCE</h6><div class="bars">${o.perf.map((p) => `<div><i style="height:${p.h}%"></i><small>${esc(p.n)}</small><b>${esc(p.v)}</b></div>`).join('')}</div></div>`];
    e.innerHTML = V19.panel('', `<div class="w9-track">${sets.map((s, k) => `<div class="w9-set"><div class="lab">${esc(o.labels[k])}</div>${s}</div>`).join('')}</div>`, { full: true, dust: 12 });
    const tr = e.querySelector('.w9-track'), W = 1100;
    o.ats.forEach((a, k) => { if (k) tl.to(tr, { x: -k * W, duration: .45, ease: 'power3.inOut' }, a - .4); else tl.set(tr, { x: 0 }, t); });
    const S = e.querySelectorAll('.w9-set');
    S.forEach((s, k) => V11.pop(s.querySelector('.lab'), o.ats[k] - .1, { y: -30 }));
    S[0].querySelectorAll('.mcal i').forEach((c, k) => V19.slap(c, o.ats[0] + .1 + k * .12, -4 + k * 2));
    S[1].querySelectorAll('.sty .bars i').forEach((b, k) => tl.fromTo(b, { scaleX: 0 }, { scaleX: 1, duration: .4, ease: 'none', transformOrigin: '0 50%', immediateRender: true }, o.ats[1] + k * .15));
    tl.fromTo(S[1].querySelector('.poll'), { scale: .5, opacity: 0 }, { scale: 1, opacity: 1, duration: .4, ease: 'back.out(1.8)', immediateRender: true }, o.ats[1] + .1);
    S[2].querySelectorAll('.cmt .c').forEach((c, k) => V18.rise(c, o.ats[2] + k * .14, { y: 40 }));
    V18.rise(S[3].querySelector(".dm .dmi"), o.ats[3], { x: -60, y: 0 }); V18.rise(S[3].querySelector(".dm .dmo"), o.ats[3] + .3, { x: 60, y: 0 });
    tl.fromTo(S[4].querySelector('.vid'), { scale: .6, opacity: 0 }, { scale: 1, opacity: 1, duration: .35, ease: 'back.out(1.6)', immediateRender: true }, o.ats[4] - .1);
    S[4].querySelectorAll('.outs i').forEach((c, k) => tl.fromTo(c, { x: -200, opacity: 0, rotation: -15 }, { x: 0, opacity: 1, rotation: 0, duration: .4, ease: 'back.out(1.4)', immediateRender: true }, o.ats[4] + .2 + k * .12));
    S[5].querySelectorAll('.perf .bars i').forEach((b, k) => tl.fromTo(b, { scaleY: 0 }, { scaleY: 1, duration: .5, ease: 'power3.out', transformOrigin: '50% 100%', immediateRender: true }, o.ats[5] + k * .1)); },

  // humanizer: a printed draft; red marker strikes the AI phrases, handwritten fixes land; detector meter swings from FLAGGED to human
  w9human: (o, e, t) => { e.className += ' h9 w9 w9-hm';
    e.innerHTML = V19.panel('', `<div class="w9-doc"><small>DRAFT · CAPTION</small><p>${o.parts.map((p) => p.ai ? `<span class="ai"><s>${esc(p.t)}</s><i class="stk"></i><em>${esc(p.fix)}</em></span>` : esc(p.t)).join('')}</p></div>
      <div class="w9-gauge"><svg viewBox="0 0 400 230"><path class="arc" d="M30 210 A170 170 0 0 1 370 210"/><path class="arc r" pathLength="1" d="M30 210 A170 170 0 0 1 200 40"/><path class="arc g" pathLength="1" d="M200 40 A170 170 0 0 1 370 210"/></svg><i class="ndl"></i><div class="v"><b>${o.s0}</b><small>HUMAN SCORE</small></div><span class="tag">FLAGGED</span></div>
      <div class="w9-mkr"><i class="cap"></i><i class="bd"></i><i class="tip"></i></div>`, { full: true, dust: 12 });
    V18.rise(e.querySelector('.w9-doc'), t, { y: 200, rotation: -3 }); V18.rise(e.querySelector('.w9-gauge'), t + .2, { x: 200, y: 0 });
    const nd = e.querySelector('.w9-gauge .ndl'); tl.fromTo(nd, { rotation: -80 }, { rotation: -80 + 160 * o.s0 / 100, duration: .7, ease: 'back.out(1.6)', immediateRender: true }, t + .4);
    const mk = e.querySelector('.w9-mkr'), ais = e.querySelectorAll('.w9-doc .ai');
    tl.fromTo(mk, { x: 900, y: 300 }, { x: 0, y: 0, duration: .01, immediateRender: true }, t);
    ais.forEach((s, k) => { const a = o.strikeAt + k * .45, r = s.getBoundingClientRect ? 0 : 0;
      tl.to(mk, { left: 120 + s.offsetLeft + Math.min(60, s.offsetWidth / 3), top: 150 + s.offsetTop - 250, duration: .22, ease: 'power2.inOut' }, a - .2);
      tl.fromTo(s.querySelector('.stk'), { scaleX: 0 }, { scaleX: 1, duration: .2, ease: 'power2.out', transformOrigin: '0 50%', immediateRender: true }, a);
      tl.fromTo(s.querySelector('em'), { opacity: 0, y: 10 }, { opacity: 1, y: 0, duration: .25, immediateRender: true }, a + .15); });
    const fin = o.strikeAt + ais.length * .45; tl.to(mk, { x: 900, y: 400, duration: .4, ease: 'power2.in' }, fin);
    tl.to(nd, { rotation: -80 + 160 * o.s1 / 100, duration: .8, ease: 'back.out(1.4)' }, fin + .1);
    V12.count(e.querySelector('.w9-gauge .v b'), o.s0, o.s1, fin + .1, .8);
    const tg = e.querySelector('.w9-gauge .tag'); tl.set(tg, { textContent: o.tag1 }, fin + .6); tl.fromTo(tg, { backgroundColor: '#e5372d', color: '#fff' }, { backgroundColor: '#ffd166', color: '#141414', duration: .2, immediateRender: true }, fin + .6); },

  // install step 1: the browser on the repo; the cursor clicks the URL bar, it highlights, Copied toast
  w9copy: (o, e, t) => { e.className += ' h9 w9 w9-cp'; V20.ghs = o.ghs;
    e.innerHTML = V19.panel('', `<div class="w9-cam">${V20.browser('github.com/Jakeschincariol/instagram-agent-skill', V20.ghPage(o))}</div><svg class="w9-cur" viewBox="0 0 24 24"><path d="M4 2 L4 20 L9 15 L12.5 22 L15.5 20.6 L12 13.8 L19 13.8 Z"/></svg><div class="w9-toast">✓ Link copied</div>`, { full: true, dust: 12 });
    const cam = e.querySelector('.w9-cam'); tl.fromTo(cam, { scale: .9, y: 80 }, { scale: 1, y: 0, duration: .7, ease: 'expo.out', immediateRender: true }, t);

    const cu = e.querySelector('.w9-cur'); tl.fromTo(cu, { x: 900, y: 500 }, { x: 0, y: 0, duration: .7, ease: 'power3.inOut', immediateRender: true }, o.copyAt - .8);
    tl.to(cu, { scale: .85, duration: .07, yoyo: true, repeat: 1 }, o.copyAt - .1);
    tl.to(e.querySelector('.ubar .url'), { backgroundColor: 'rgba(80,140,255,.55)', duration: .1 }, o.copyAt - .05);
    tl.to(e.querySelector('.ubar .cp'), { color: '#2fbf6a', scale: 1.4, duration: .2, yoyo: true, repeat: 1 }, o.copyAt + .1);
    tl.fromTo(e.querySelector('.w9-toast'), { y: 80, opacity: 0 }, { y: 0, opacity: 1, duration: .35, ease: 'back.out(1.6)', immediateRender: true }, o.copyAt + .1); },

  // install step 2: Claude Code in a terminal; the link is pasted, the prompt types, Enter, the install output streams with checks
  w9term: (o, e, t) => { e.className += ' h9 w9 w9-te';
    e.innerHTML = V19.panel('', V20.term(`${V20.welcome}<div class="inp"><b>&gt;</b><span class="q"></span><i class="cur"></i></div><div class="hint">? for shortcuts</div><div class="out">${o.outl.map((l) => `<p class="${l.k || ''}">${l.t}</p>`).join('')}</div>`) + `<div class="w9-lbl3">${o.cc}<b>Claude Code</b></div>`, { full: true, dust: 10 });
    V18.rise(e.querySelector('.w9-tm'), t, { y: 120 }); V11.pop(e.querySelector('.w9-lbl3'), t + .2, { y: -30 });
    const q = e.querySelector('.inp .q'); V18.type(q, o.prompt, o.typeAt, o.typeD);
    tl.to(e.querySelector('.inp .cur'), { opacity: 0, duration: .2, yoyo: true, repeat: 9, ease: 'steps(1)' }, t);
    tl.to(e.querySelector('.inp'), { borderColor: '#D97757', duration: .1, yoyo: true, repeat: 1 }, o.enterAt);
    e.querySelectorAll('.out p').forEach((p, k) => tl.fromTo(p, { opacity: 0, x: -20 }, { opacity: 1, x: 0, duration: .2, immediateRender: true }, o.enterAt + .15 + k * o.outGap)); },

  // slash commands: typing "/ig" opens the autocomplete list; the highlight moves to each named command; the last one runs
  w9slash: (o, e, t) => { e.className += ' h9 w9 w9-sh';
    e.innerHTML = V19.panel('', V20.term(`<div class="inp"><b>&gt;</b><span class="q"></span><i class="cur"></i></div><div class="menu">${o.cmds.map((c) => `<div class="mi"><b>/${esc(c.c)}</b><span>${esc(c.d)}</span></div>`).join('')}</div><div class="run"><p class="a">⏺ <b>ig-carousel</b> skill loaded</p><p>Building 7 slides · 1080 × 1350</p><div class="sl">${'<i></i>'.repeat(7)}</div></div>`) + `<div class="w9-lbl3">${o.cc}<b>Claude Code</b></div>`, { full: true, dust: 10 });
    V18.rise(e.querySelector('.w9-tm'), t, { y: 120 }); V11.pop(e.querySelector('.w9-lbl3'), t + .2, { y: -30 });
    const q = e.querySelector('.inp .q'); V18.type(q, '/ig', t + .3, .3);
    const mn = e.querySelector('.menu'); tl.fromTo(mn, { opacity: 0, y: -10 }, { opacity: 1, y: 0, duration: .25, immediateRender: true }, t + .6);
    const mis = e.querySelectorAll('.menu .mi');
    o.picks.forEach((p, j) => { const el = mis[p.i]; tl.to(mis, { backgroundColor: 'rgba(0,0,0,0)', color: '#cfcfd4', duration: .08 }, p.at - .05); tl.to(el, { backgroundColor: '#D97757', color: '#0b0b0b', duration: .12 }, p.at); tl.set(q, { textContent: '/' + o.cmds[p.i].c }, p.at); });
    tl.to(mn, { opacity: 0, duration: .2 }, o.runAt); const run = e.querySelector('.run'); tl.fromTo(run, { opacity: 0 }, { opacity: 1, duration: .2, immediateRender: true }, o.runAt + .1);
    run.querySelectorAll('.sl i').forEach((s, k) => tl.fromTo(s, { scale: 0 }, { scale: 1, duration: .3, ease: 'back.out(2)', immediateRender: true }, o.runAt + .4 + k * .15)); },

  // the best part: four objects across the frame on their words: $0 tag, open padlock, API key with a NO sign, unplugged Instagram cable
  w9best: (o, e, t) => { e.className += ' h9 w9 w9-bs';
    e.innerHTML = V19.panel('', `<div class="w9-ttl">THE BEST PART</div>
      <div class="ob o1"><div class="tg2"><i class="hole"></i><b>$0</b></div><span>FREE</span></div>
      <div class="ob o2"><svg viewBox="0 0 200 260"><path class="sk" d="M50 120 V70 A50 50 0 0 1 150 70 V120"/><rect x="20" y="115" width="160" height="130" rx="26"/><circle cx="100" cy="170" r="16"/></svg><span>OPEN SOURCE</span></div>
      <div class="ob o3"><div class="ky">${o.key}</div><i class="no"></i><span>NO API KEY</span></div>
      <div class="ob o4"><div class="pl">${o.ig}<i class="cb"></i></div><div class="sk2"><i></i><i></i></div><i class="sp1"></i><span>NO ACCOUNT LINK</span></div>`, { full: true, dust: 14 });
    V11.slam(e.querySelector('.w9-ttl'), t + .05, 1.4);
    const ob = e.querySelectorAll('.ob');
    tl.fromTo(ob[0], { y: -600 }, { y: 0, duration: .4, ease: 'power3.in', immediateRender: true }, o.ats[0] - .35); V19.swing(ob[0].querySelector('.tg2'), o.ats[0] + .05, 20);
    V18.rise(ob[1], o.ats[1] - .3, { y: 200 }); tl.to(ob[1].querySelector('.sk'), { y: -36, duration: .3, ease: 'back.out(3)' }, o.ats[1]);
    V18.rise(ob[2], o.ats[2] - .3, { y: 200 }); tl.fromTo(ob[2].querySelector('.no'), { scale: 2.5, opacity: 0 }, { scale: 1, opacity: 1, duration: .35, ease: 'back.out(2)', immediateRender: true }, o.ats[2] + .1);
    V18.rise(ob[3], o.ats[3] - .3, { y: 200 }); tl.to(ob[3].querySelector('.pl'), { x: -70, rotation: -10, duration: .35, ease: 'back.out(2)' }, o.ats[3] + .1);
    ob.forEach((b, k) => V11.pop(b.querySelector('span'), o.ats[k] + .2, { y: 20 })); },

  // review gate: Claude slides a finished draft across the desk; your hand stamps APPROVED, then your finger presses Publish
  w9review: (o, e, t) => { e.className += ' h9 w9 w9-rv'; V20.cl = o.claude;
    e.innerHTML = V19.panel('', `${V20.robot('sm')}<div class="w9-draft"><small>DRAFT · REEL CAPTION</small><p>${esc(o.draft)}</p><div class="stp">APPROVED</div></div>
      <div class="w9-pub"><b>Publish</b><svg class="fng" viewBox="0 0 24 24"><path d="M4 2 L4 20 L9 15 L12.5 22 L15.5 20.6 L12 13.8 L19 13.8 Z"/></svg></div><div class="w9-you">YOU REVIEW · YOU PUBLISH</div>`, { full: true, dust: 12 });
    const rb = e.querySelector('.w9-rb'); tl.fromTo(rb, { x: -500 }, { x: 0, duration: .5, ease: 'power3.out', immediateRender: true }, t);
    const dr = e.querySelector('.w9-draft'); tl.fromTo(dr, { x: -700, rotation: -12, opacity: 0 }, { x: 0, rotation: -2, opacity: 1, duration: .6, ease: 'power3.out', immediateRender: true }, o.handAt);
    tl.to(rb.querySelector('.ar'), { rotation: -90, duration: .3 }, o.handAt - .1);
    V19.stamp(dr.querySelector('.stp'), o.approveAt, -12);
    V18.rise(e.querySelector('.w9-pub'), o.approveAt - .2, { y: 200 });
    const f = e.querySelector('.w9-pub .fng'); tl.fromTo(f, { x: 300, y: 300 }, { x: 0, y: 0, duration: .45, ease: 'power3.out', immediateRender: true }, o.pubAt - .5); tl.to(f, { scale: .85, duration: .07, yoyo: true, repeat: 1 }, o.pubAt - .05);
    tl.to(e.querySelector('.w9-pub'), { scale: .92, backgroundColor: '#2fbf6a', duration: .1, yoyo: false }, o.pubAt);
    tl.to(e.querySelector('.w9-pub'), { scale: 1, duration: .2 }, o.pubAt + .1);
    V11.slam(e.querySelector('.w9-you'), o.youAt, 1.5); },

  // creators: a phone on a tripod under a ring light that clicks on; REC blinks; a neon CREATORS sign
  w9creator: (o, e, t) => { e.className += ' h9 w9 w9-cr';
    e.innerHTML = V19.panel('', `<div class="w9-neon2">${esc(o.sign)}</div><div class="w9-ring"><i></i></div><div class="w9-tri"><i class="lg a"></i><i class="lg b"></i><i class="lg c"></i></div>
      <div class="w9-phw3">${V19.iphone(`<div class="cam"><img src="${o.pfp}"><div class="rec"><i></i>REC</div></div>`, 'up')}</div>`, { full: true, dust: 14, dark: true });
    const dk = e.querySelector('.h9-dark'); tl.set(dk, { '--lx': '960px', '--ly': '420px', '--lr': '120px' }, 0);
    tl.to(dk, { '--lr': '1100px', duration: .4, ease: 'power3.out' }, o.onAt);
    tl.fromTo(e.querySelector('.w9-ring i'), { opacity: .15 }, { opacity: 1, duration: .08, immediateRender: true }, o.onAt);
    V18.rise(e.querySelector('.w9-phw3'), t, { y: 300 });
    tl.to(e.querySelector('.rec i'), { opacity: .2, duration: .3, yoyo: true, repeat: 5 }, o.onAt + .2);
    const ne = e.querySelector('.w9-neon2'); tl.fromTo(ne, { opacity: .08 }, { opacity: 1, duration: .05, yoyo: true, repeat: 5, immediateRender: true }, o.signAt); tl.set(ne, { opacity: 1 }, o.signAt + .3); },
});

// ---------- v21 (xtool reel, cinematic full-frame portrait): laptop + iPhone sets, GitHub stars, puzzle snap, Xcode vs xtool,
// Swift to app, OS podiums, terminal + install, 2.0 beta crate, hot-reload editor, free, and the comment-to-DM outro
const V21 = {
  laptop: (screen, cls) => `<div class="x9-lap ${cls || ''}"><div class="xlid"><div class="xscr">${screen}</div><i class="xcam"></i></div><div class="xbase"><i class="xkb"></i><i class="xtp"></i></div></div>`,
  apps: ['#34c759', '#ff9f0a', '#3a3a3c', '#30b0c7', '#0a84ff', '#ff375f', '#5e5ce6', '#ffd60a'].map((c) => ({ c, n: '', svg: '' })),   // plain tiles when "apps" is left out
  home: (o, extra) => `<div class="x9-home"><div class="sb"><b>9:41</b><span>▮▮▮ ◔</span></div><div class="grid">${(o.apps || V21.apps).map((a) => `<div class="ap"><i style="background:${a.c}">${a.svg}</i><small>${esc(a.n)}</small></div>`).join('')}${extra || ''}</div><div class="dock">${(o.dock || V21.apps.slice(0, 4)).map((a) => `<i style="background:${a.c}">${a.svg}</i>`).join('')}</div></div>`,
};
Object.assign(B, {
  // hook: a Windows laptop and an iPhone under a desk lamp; a cable draws between them; a ghost MacBook gets NO MAC stamped on it
  x9hook: (o, e, t) => { e.className += ' h9 x9 x9-hk';
    e.innerHTML = V19.panel('', `<div class="x9-hd">BUILD IPHONE APPS<br><b>WITHOUT A MAC</b></div>
      <div class="x9-ghost">${o.apple}<i class="lid2"></i><i class="bs2"></i><div class="x9-no">NO MAC</div></div>
      ${V21.laptop(`<div class="win">${o.win}<div class="wt"><span>PS C:\\&gt;</span> <b class="q"></b></div></div>`, 'l1')}
      <svg class="x9-cab" viewBox="0 0 1080 1920"><path pathLength="1" d="M520 1160 C 620 1240, 700 1260, 760 1180"/></svg>
      <div class="x9-ph1">${V19.iphone(V21.home(o), 'up')}</div>`, { full: true, dust: 16, dark: true });
    const dk = e.querySelector('.h9-dark'); tl.set(dk, { '--lx': '540px', '--ly': '1000px', '--lr': '380px' }, 0);
    tl.fromTo(dk, { '--lr': '380px' }, { '--lr': '1100px', duration: .7, ease: 'power3.out', immediateRender: true }, t + .1);
    tl.fromTo(e.querySelector('.x9-hd'), { scale: 1.06 }, { scale: 1, duration: .7, ease: 'expo.out', immediateRender: true }, t);
    V18.rise(e.querySelector('.x9-lap'), t, { y: 120 }); V18.rise(e.querySelector('.x9-ph1'), t + .1, { y: 160, rotation: 6 });
    V18.type(e.querySelector('.win .q'), 'xtool dev', t + .5, .5);
    V19.draw(e.querySelector('.x9-cab path'), o.cableAt, .5);
    tl.fromTo(e.querySelector('.x9-ghost'), { opacity: 0, y: -40 }, { opacity: 1, y: 0, duration: .4, immediateRender: true }, o.macAt - .5);
    V19.stamp(e.querySelector('.x9-no'), o.macAt, -12); },

  // a laptop shows the GitHub repo; the Star counter runs to 15.7k and gold stars burst out of the screen
  x9stars: (o, e, t) => { e.className += ' h9 x9 x9-st';
    e.innerHTML = V19.panel('', `<div class="x9-big"><b>0</b><span>GITHUB STARS</span></div>
      ${V21.laptop(`<div class="ghx"><div class="hh">${o.gh}<span>xtool-org / <b>xtool</b></span><em>Public</em></div><p>${esc(o.desc)}</p><div class="bt"><u>☆ Star <s>0</s></u><u>Fork <s>945</s></u></div><div class="lang"><i></i>Swift · MIT</div></div>`, 'l2')}
      <div class="x9-sts">${'<i>★</i>'.repeat(14)}</div>`, { full: true, dust: 14 });
    V18.rise(e.querySelector('.x9-lap'), t, { y: 200 });
    const fmt = (v) => v >= 1000 ? (v / 1000).toFixed(1) + 'k' : Math.round(v) + '';
    V12.count(e.querySelector('.x9-big b'), 0, o.stars ?? 15700, o.countAt, 1.1, fmt); V12.count(e.querySelector('.ghx .bt s'), 0, o.stars ?? 15700, o.countAt, 1.1, fmt);
    V11.pop(e.querySelector('.x9-big'), t + .1, { y: -40 });
    e.querySelectorAll('.x9-sts i').forEach((s, k) => { const a = (k / 14) * Math.PI - Math.PI, r = 380 + (k % 3) * 90;
      tl.fromTo(s, { x: 0, y: 0, scale: 0, opacity: 0, rotation: 0 }, { x: Math.cos(a) * r, y: Math.sin(a) * r * .8, scale: 1, opacity: 1, rotation: 180, duration: .7, ease: 'power3.out', immediateRender: true }, o.countAt + .2 + k * .05);
      tl.to(s, { opacity: 0, duration: .4 }, o.countAt + 1.3 + k * .03); }); },

  // two puzzle pieces, iPhone apps and Windows / Linux, slide together and snap: SOLVED
  x9puzzle: (o, e, t) => { e.className += ' h9 x9 x9-pz';
    const P = 'M0 0 H300 V110 C 360 90, 360 210, 300 190 V300 H0 Z';
    e.innerHTML = V19.panel('', `<div class="x9-pc a"><svg viewBox="-10 -10 380 320"><path d="${P}"/></svg><div class="lg">${o.win}${o.tux}</div><small>YOUR PC</small></div>
      <div class="x9-pc b"><svg viewBox="-70 -10 380 320"><path d="M0 0 H300 V300 H0 V190 C 60 210, 60 90, 0 110 Z"/></svg><div class="lg">${o.apple}</div><small>IPHONE APPS</small></div>
      <div class="x9-spk">${'<i></i>'.repeat(10)}</div><div class="x9-sol">SOLVED</div>`, { full: true, desk: false, dust: 14 });
    const a = e.querySelector('.x9-pc.a'), b = e.querySelector('.x9-pc.b');
    tl.fromTo(a, { x: -500, rotation: -14 }, { x: -140, rotation: -6, duration: .6, ease: 'expo.out', immediateRender: true }, t);
    tl.fromTo(b, { x: 500, rotation: 14 }, { x: 140, rotation: 6, duration: .6, ease: 'expo.out', immediateRender: true }, t + .1);
    tl.to(a, { x: 0, rotation: 0, duration: .3, ease: 'power3.in' }, o.snapAt - .3); tl.to(b, { x: 0, rotation: 0, duration: .3, ease: 'power3.in' }, o.snapAt - .3);
    e.querySelectorAll('.x9-spk i').forEach((s, k) => { const g = k / 10 * Math.PI * 2; tl.fromTo(s, { x: 0, y: 0, scale: 1, opacity: 1 }, { x: Math.cos(g) * 220, y: Math.sin(g) * 220, scale: 0, opacity: 0, duration: .6, ease: 'power3.out', immediateRender: true }, o.snapAt); });
    tl.to([a, b], { scale: 1.06, duration: .08, yoyo: true, repeat: 1 }, o.snapAt);
    V19.stamp(e.querySelector('.x9-sol'), o.snapAt + .25, -8); },

  // Xcode on a pedestal with a MAC ONLY padlock tag; the xtool plate types in beside it, OPEN SOURCE sticker, swap arrow
  x9name: (o, e, t) => { e.className += ' h9 x9 x9-nm';
    e.innerHTML = V19.panel('', `<div class="x9-xc"><div class="xic">${o.xcode}</div><i class="ped"></i><div class="xlk">${o.lock}MAC ONLY</div><small>Xcode</small></div>
      <svg class="x9-arr" viewBox="0 0 300 120"><path pathLength="1" d="M10 90 C 90 10, 200 10, 280 70"/><path class="hd" d="M250 40 L285 72 L240 88"/></svg>
      <div class="x9-xt"><div class="xpl"><span>&gt;</span> <b class="q"></b><i class="cur"></i></div><small>xtool</small></div>
      <div class="x9-os2">${o.gh}<b>OPEN SOURCE</b></div><div class="x9-alt">ALTERNATIVE</div>`, { full: true, dust: 14 });
    V18.rise(e.querySelector('.x9-xc'), t, { y: 200 }); V19.slap(e.querySelector('.x9-xc .xlk'), t + .4, -8);
    V18.rise(e.querySelector('.x9-xt'), o.nameAt - .3, { y: 200 }); V18.type(e.querySelector('.x9-xt .q'), 'xtool', o.nameAt - .1, .35);
    tl.to(e.querySelector('.x9-xt .cur'), { opacity: 0, duration: .2, yoyo: true, repeat: 7, ease: 'steps(1)' }, o.nameAt);
    V19.slap(e.querySelector('.x9-os2'), o.osAt, 6);
    V19.draw(e.querySelector('.x9-arr path'), o.altAt, .4); tl.fromTo(e.querySelector('.x9-arr .hd'), { opacity: 0 }, { opacity: 1, duration: .1, immediateRender: true }, o.altAt + .35);
    V11.slam(e.querySelector('.x9-alt'), o.altAt + .1, 1.5);
    tl.to(e.querySelector('.x9-xc'), { opacity: .45, scale: .92, duration: .4 }, o.altAt + .2); },

  // the Swift bird flies along an arc into the iPhone, where a new app icon pops onto the home screen
  x9swift: (o, e, t) => { e.className += ' h9 x9 x9-sw';
    e.innerHTML = V19.panel('', `<div class="x9-ttl">BUILD &amp; DEPLOY</div><div class="x9-swt">${o.swift}<small>Swift</small></div>
      <svg class="x9-arc" viewBox="0 0 1080 1920"><path pathLength="1" d="M270 760 C 380 420, 640 420, 700 640"/></svg>
      <div class="x9-ph2">${V19.iphone(V21.home(o, `<div class="ap new"><i style="background:#F05138">${o.swiftw}</i><small>HelloApp</small></div>`), 'up')}</div>`, { full: true, dust: 14 });
    V18.rise(e.querySelector('.x9-swt'), t, { scale: .4, y: 0 }); V18.rise(e.querySelector('.x9-ph2'), t + .1, { y: 300 });
    V19.draw(e.querySelector('.x9-arc path'), o.flyAt, .6);
    V11.slam(e.querySelector('.x9-ttl'), t + .1, 1.5);
    tl.fromTo(e.querySelector('.ap.new'), { scale: 0, opacity: 0 }, { scale: 1, opacity: 1, duration: .45, ease: 'back.out(2.2)', immediateRender: true }, o.appAt); },

  // three podiums: Linux, Windows, WSL light up on their words and get checks
  x9os: (o, e, t) => { e.className += ' h9 x9 x9-os';
    e.innerHTML = V19.panel('', `<div class="x9-ttl">NO MAC NEEDED</div><div class="x9-pods">${o.pods.map((p, k) => `<div class="pd p${k}"><div class="lg">${p.svg}</div><div class="blk"><b>${esc(p.t)}</b></div><u>✓</u></div>`).join('')}</div>`, { full: true, dust: 14 });
    V11.slam(e.querySelector('.x9-ttl'), t + .05, 1.5);
    e.querySelectorAll('.x9-pods .pd').forEach((p, k) => { const a = o.ats[k]; tl.fromTo(p, { y: 500, opacity: 0 }, { y: 0, opacity: 1, duration: .45, ease: 'back.out(1.3)', immediateRender: true }, a - .35);
      tl.fromTo(p.querySelector('.lg'), { filter: 'grayscale(1) brightness(.6)' }, { filter: 'grayscale(0) brightness(1)', duration: .25, immediateRender: true }, a);
      V11.pop(p.querySelector('u'), a + .1, { scale: 2 }); }); },

  // terminal: xtool new, then xtool dev: build, sign, install lines stream on their words
  x9term: (o, e, t) => { e.className += ' h9 x9 x9-tm';
    e.innerHTML = V19.panel('', `${V21.laptop(`<div class="tml">${o.lines.map((l) => `<p class="${l.k}">${l.k === 'cmd' ? '<i>$</i> <span class="q"></span>' : l.t}</p>`).join('')}</div>`, 'l3')}`, { full: true, dust: 12 });
    V18.rise(e.querySelector('.x9-lap'), t, { y: 200 });
    e.querySelectorAll('.tml p').forEach((p, k) => { const l = o.lines[k]; tl.fromTo(p, { opacity: 0 }, { opacity: 1, duration: .1, immediateRender: true }, l.at);
      if (l.k === 'cmd') V18.type(p.querySelector('.q'), l.t, l.at + .05, .4); }); },

  // install: the home screen; HelloApp's icon fills its progress ring, then it opens full screen
  x9install: (o, e, t) => { e.className += ' h9 x9 x9-in';
    e.innerHTML = V19.panel('', `<div class="x9-ph3">${V19.iphone(V21.home(o, `<div class="ap new"><i style="background:#F05138">${o.swiftw}<svg class="ring" viewBox="0 0 40 40"><circle cx="20" cy="20" r="15" pathLength="1"/></svg></i><small>HelloApp</small></div>`) + `<div class="appo"><b>Hello, world!</b><small>Built on Linux with xtool</small></div>`, 'up')}</div>
      <div class="x9-ok">INSTALLED</div>`, { full: true, dust: 12 });
    V18.rise(e.querySelector('.x9-ph3'), t, { y: 200 });
    const rg = e.querySelector('.ring circle'); tl.fromTo(rg, { strokeDashoffset: 1 }, { strokeDashoffset: 0, duration: o.doneAt - o.instAt, ease: 'power1.inOut', immediateRender: true }, o.instAt);
    tl.to(e.querySelector('.ring'), { opacity: 0, duration: .15 }, o.doneAt);
    const ap = e.querySelector('.appo'); tl.fromTo(ap, { opacity: 0, scale: .2 }, { opacity: 1, scale: 1, duration: .4, ease: 'expo.out', immediateRender: true }, o.doneAt + .1);
    V19.stamp(e.querySelector('.x9-ok'), o.doneAt + .2, -8); },

  // a wooden crate stamped 2.0 BETA drops into a spotlight, caution tape across it
  x9crate: (o, e, t) => { e.className += ' h9 x9 x9-cr';
    e.innerHTML = V19.panel('', `<div class="x9-spt"></div><div class="x9-box"><div class="xlid"></div><div class="bdy"><b>2.0</b><span>BETA</span></div><i class="tape t1">CAUTION · NEW · CAUTION · NEW</i></div><div class="x9-int">IT GETS<br><b>INTERESTING</b></div>`, { full: true, dust: 16, dark: true });
    const dk = e.querySelector('.h9-dark'); tl.set(dk, { '--lx': '540px', '--ly': '900px', '--lr': '200px' }, 0);
    tl.to(dk, { '--lr': '700px', duration: .5, ease: 'power3.out' }, t + .3);
    tl.fromTo(e.querySelector('.x9-box'), { y: -1200 }, { y: 0, duration: .45, ease: 'power3.in', immediateRender: true }, t + .05);
    tl.to(e.querySelector('.x9-box'), { scaleY: .94, duration: .08, yoyo: true, repeat: 1, transformOrigin: '50% 100%' }, t + .5);
    V11.slam(e.querySelector('.x9-int'), o.intAt, 1.5); },

  // the crate opens; three new features rise out: Xcode projects, macOS apps, hot reloading
  x9feat: (o, e, t) => { e.className += ' h9 x9 x9-ft';
    e.innerHTML = V19.panel('', `<div class="x9-glow"></div><div class="x9-box op"><div class="xlid"></div><div class="bdy"><b>2.0</b><span>BETA</span></div></div>
      <div class="x9-its">${o.feats.map((it) => `<div class="xit"><div class="xic">${it.svg}</div><b>${esc(it.t)}</b></div>`).join('')}</div>`, { full: true, dust: 16 });
    tl.fromTo(e.querySelector('.x9-box .xlid'), { rotation: 0, y: 0, opacity: 1 }, { rotation: -10, y: -260, opacity: 0, duration: .5, ease: 'power2.out', immediateRender: true }, t + .2);
    tl.fromTo(e.querySelector('.x9-glow'), { opacity: 0 }, { opacity: 1, duration: .4, immediateRender: true }, t + .3);
    e.querySelectorAll('.x9-its .xit').forEach((it, k) => tl.fromTo(it, { y: 520, scale: .3, opacity: 0 }, { y: 0, scale: 1, opacity: 1, duration: .5, ease: 'back.out(1.5)', immediateRender: true }, o.ats[k])); },

  // hot reload: code editor and phone side by side; the line edits, the phone flashes and updates, Reloaded toast, NO REBUILD
  x9hot: (o, e, t) => { e.className += ' h9 x9 x9-ht';
    e.innerHTML = V19.panel('', `<div class="x9-ed"><div class="tb"><i></i><i></i><i></i><span>ContentView.swift</span></div><pre><span class="k">struct</span> ContentView: <span class="t">View</span> {
  <span class="k">var</span> body: <span class="k">some</span> <span class="t">View</span> {
    <span class="t">Text</span>(<span class="s q1">"Hello, world!"</span>)
      .font(.largeTitle)
      .foregroundStyle(<span class="q2">.blue</span>)
  }
}</pre></div>
      <div class="x9-ph4">${V19.iphone(`<div class="prv"><b>Hello, world!</b></div><div class="fl"></div>`, 'up')}</div>
      <div class="x9-tst">⚡ Reloaded in 0.3s</div><div class="x9-nr">NO REBUILD</div><div class="x9-lb">HOT RELOAD</div>`, { full: true, dust: 12 });
    V18.rise(e.querySelector('.x9-ed'), t, { x: -200, y: 0 }); V18.rise(e.querySelector('.x9-ph4'), t + .1, { x: 200, y: 0 });
    V11.pop(e.querySelector('.x9-lb'), t + .2, { y: -30 });
    const q1 = e.querySelector('.q1'), q2 = e.querySelector('.q2'), pv = e.querySelector('.prv b');
    tl.set(q1, { textContent: '"' }, o.editAt); V18.type(q1, '"Hello, xtool!"', o.editAt, .45);
    tl.set(q2, { textContent: '.orange' }, o.editAt + .5);
    const fl = e.querySelector('.x9-ph4 .fl'); tl.fromTo(fl, { opacity: 0 }, { opacity: .8, duration: .08, yoyo: true, repeat: 1, immediateRender: true }, o.reloadAt);
    tl.set(pv, { textContent: 'Hello, xtool!', color: '#F05138' }, o.reloadAt + .08); tl.fromTo(pv, { scale: 1.2 }, { scale: 1, duration: .35, ease: 'back.out(2)', immediateRender: false }, o.reloadAt + .08);
    tl.fromTo(e.querySelector('.x9-tst'), { y: -80, opacity: 0 }, { y: 0, opacity: 1, duration: .35, ease: 'back.out(1.6)', immediateRender: true }, o.reloadAt + .1);
    V19.stamp(e.querySelector('.x9-nr'), o.nrAt, -10); },

  // free + open source: FREE stamp lands on a $0 card, gold OPEN SOURCE seal with the GitHub mark, MIT ribbon
  x9free: (o, e, t) => { e.className += ' h9 x9 x9-fr';
    e.innerHTML = V19.panel('', `<div class="x9-zero"><b>$0</b><small>forever</small></div><div class="x9-fs">FREE</div><div class="x9-seal"><div class="sl">${o.gh}<b>OPEN SOURCE</b></div><i class="rb l"></i><i class="rb r"></i></div><div class="x9-mit">MIT LICENSE</div>`, { full: true, dust: 16 });
    V18.rise(e.querySelector('.x9-zero'), t, { scale: .5, y: 0 }); V19.stamp(e.querySelector('.x9-fs'), o.freeAt, -12);
    tl.fromTo(e.querySelector('.x9-seal'), { scale: 0, rotation: -120 }, { scale: 1, rotation: 0, duration: .5, ease: 'back.out(1.6)', immediateRender: true }, o.openAt);
    V19.slap(e.querySelector('.x9-mit'), o.openAt + .3, 4); },

  // outro: your profile card, then the comment XTOOL with your reply, then an Instagram DM notification drops with the link + repo preview
  x9dm: (o, e, t) => { e.className += ' h9 x9 x9-dm';
    e.innerHTML = V19.panel('', `<div class="x9-ttl2">straight to your <b>DMs.</b></div>
      <div class="x9-nt"><img src="${o.pfp}"><div class="tx"><b>${esc(o.handle)}</b><small>now</small><p>here's the link</p><a>${o.linkic}${esc(o.link)}</a></div>
        <div class="pv">${o.ghd}<div><b>${esc(o.repo)}</b><small>${esc(o.repoDesc)}</small></div></div></div>
      <div class="x9-pf"><div class="av"><img src="${o.pfp}"></div><div class="tx"><b>${esc(o.name)}</b><small>@${esc(o.handle)}</small><p>${esc(o.bio1)}</p><p>${esc(o.bio2)}</p></div><div class="fb">Follow</div></div>
      <div class="x9-cm"><h6>Comments</h6><div class="rw me"><i class="u">${o.user}</i><div><small>you · now</small><span class="kw"></span></div></div><div class="rw rp"><img src="${o.pfp}"><div><small>${esc(o.handle)} · now</small><p>Sent! Check your DMs</p></div></div></div>`, { full: true, dust: 10 });
    V18.rise(e.querySelector('.x9-pf'), t, { y: 120 });
    tl.to(e.querySelector('.x9-pf .fb'), { backgroundColor: '#262626', duration: .15 }, o.followAt); tl.set(e.querySelector('.x9-pf .fb'), { textContent: 'Following' }, o.followAt);
    V18.rise(e.querySelector('.x9-cm'), o.cmAt - .3, { y: 200 });
    const kw = e.querySelector('.x9-cm .kw'); tl.fromTo(e.querySelector('.x9-cm .me'), { opacity: 0, y: 30 }, { opacity: 1, y: 0, duration: .3, immediateRender: true }, o.cmAt);
    V18.type(kw, o.kw, o.cmAt + .1, .35);
    tl.fromTo(e.querySelector('.x9-cm .rp'), { opacity: 0, x: 60 }, { opacity: 1, x: 0, duration: .35, ease: 'back.out(1.6)', immediateRender: true }, o.replyAt);
    tl.fromTo(e.querySelector('.x9-nt'), { y: -760 }, { y: 0, duration: .5, ease: 'back.out(1.3)', immediateRender: true }, o.dmAt);
    V11.slam(e.querySelector('.x9-ttl2'), o.dmAt + .35, 1.4); },
});
Object.assign(B, {
  // outro v2 (own style): your profile as an ID badge swinging in on a lanyard; your comment printed by a label maker (XTOOL tape);
  // your reply on a sticky note; a paper plane flies in and unfolds into the DM card with the link + GitHub preview
  x9dm2: (o, e, t) => { e.className += ' h9 x9 x9-d2';
    e.innerHTML = V19.panel('', `<div class="x9-lny"><i class="strap"></i><i class="clip"></i><div class="x9bdg"><div class="hole"></div><div class="av"><img src="${o.pfp}"></div><b>${esc(o.name)}</b><small>@${esc(o.handle)}</small><p>${esc(o.bio1)}</p><div class="fb">FOLLOW</div></div></div>
      <div class="x9-lm"><div class="dev"><i class="scr2"><span class="q"></span></i><div class="keys">${'<s></s>'.repeat(12)}</div><b>COMMENT</b></div><div class="tape"><span>${esc(o.kw)}</span></div></div>
      <div class="x9-rn"><img src="${o.pfp}"><div><small>${esc(o.handle)} replied</small><p>Sent! Check your DMs</p></div></div>
      <svg class="x9-pln" viewBox="0 0 120 80"><path class="w1" d="M2 40 L118 2 L46 52 Z"/><path class="w2" d="M46 52 L118 2 L60 78 Z"/><path class="w3" d="M46 52 L52 70 L60 78"/></svg>
      <div class="x9-dmc"><div class="hd"><i class="igs">${o.igs}</i><b>Direct message</b><small>now</small></div><div class="ms"><img src="${o.pfp}"><div><b>${esc(o.handle)}</b><p>here's the link</p><a>${o.linkic}${esc(o.link)}</a></div></div>
        <div class="pv">${o.ghd}<div><b>${esc(o.repo)}</b><small>${esc(o.repoDesc)}</small></div></div></div>`, { full: true, dust: 10 });
    const ly = e.querySelector('.x9-lny'); tl.fromTo(ly, { y: -900 }, { y: 0, duration: .45, ease: 'power3.in', immediateRender: true }, t); V19.swing(ly, t + .45, 16);
    const fb = e.querySelector(".x9bdg .fb"); tl.to(fb, { scale: .9, duration: .08, yoyo: true, repeat: 1 }, o.followAt); tl.set(fb, { textContent: 'FOLLOWING ✓', backgroundColor: '#2fbf6a' }, o.followAt + .08);
    V18.rise(e.querySelector('.x9-lm .dev'), o.cmAt - .45, { x: -300, y: 0 });
    const q = e.querySelector('.x9-lm .q'); V18.type(q, o.kw, o.cmAt - .1, .3);
    tl.fromTo(e.querySelector('.x9-lm .tape'), { clipPath: 'inset(0 100% 0 0)' }, { clipPath: 'inset(0 0% 0 0)', duration: .5, ease: 'none', immediateRender: true }, o.cmAt + .25);
    V19.slap(e.querySelector('.x9-rn'), o.replyAt, 4);
    const pl = e.querySelector('.x9-pln'); tl.fromTo(pl, { x: -700, y: -600, rotation: 20, opacity: 1, scale: 1 }, { x: 0, y: 0, rotation: -8, duration: .6, ease: 'power2.out', immediateRender: true }, o.dmAt - .6);
    tl.to(pl, { scale: 2.4, opacity: 0, duration: .25, ease: 'power2.in' }, o.dmAt);
    tl.fromTo(e.querySelector('.x9-dmc'), { scaleY: 0, scaleX: .6, opacity: 0 }, { scaleY: 1, scaleX: 1, opacity: 1, duration: .45, ease: 'back.out(1.4)', transformOrigin: '50% 50%', immediateRender: true }, o.dmAt + .1);
    tl.fromTo(e.querySelector('.x9-dmc a'), { backgroundColor: 'rgba(79,125,255,0)' }, { backgroundColor: 'rgba(79,125,255,.25)', duration: .3, yoyo: true, repeat: 1, immediateRender: true }, o.dmAt + .6); },
});
// per-scene backdrops for v21: o.bgk adds a bg-* class that restyles the wall / floor layers
Object.keys(B).filter((n) => n.startsWith('x9')).forEach((n) => { const f = B[n]; B[n] = (o, e, t) => { f(o, e, t); if (o.bgk) e.classList.add('bg-' + o.bgk); e.querySelectorAll('.h9-du').forEach((d) => d.remove()); }; });
Object.assign(B, {
  // outro v3: real Instagram, dark mode, full screen: your profile; the comments sheet slides up, XTOOL comment + your reply;
  // an iOS notification drops from the top with only the hyperlink
  x9ig: (o, e, t) => { e.className += ' h9 x9 x9-ig';
    const I = o.icn;
    e.innerHTML = `<div class="igd"><div class="sb"><b>9:41</b><span>${I.sig}${I.wifi}<i class="bat"><s></s></i></span></div>
      <div class="top">${I.lock}<b>${esc(o.handle)}</b>${I.chev}<span>${I.at}${I.plus}${I.menu}</span></div>
      <div class="pr"><div class="av"><img src="${o.pfp}"></div><div class="rt"><b>${esc(o.name)}</b><small class="ighd">@${esc(o.handle)}</small></div></div>
      <div class="bio"><small>Digital creator</small><p>${esc(o.bio1)}</p><p>${esc(o.bio2)}</p><a>${I.link}${esc(o.site)}</a></div>
      <div class="bt"><span>Edit profile</span><span>Share profile</span><i>${I.userp}</i></div>
      </div></div>
      <div class="igdim"></div>
      <div class="igsh"><i class="grab"></i><h6>Comments</h6>
        <div class="cm me"><img src="${o.youav}"><div class="tx"><p><b>you</b> <small>now</small></p><p class="kw"><span class="q"></span><i class="cur"></i></p><small class="rl">Reply</small></div><i class="hrt">${I.heart}</i></div>
        <div class="cm rp"><img src="${o.pfp}"><div class="tx"><p><b>${esc(o.handle)}</b> <small>now</small> <em>Creator</em></p><p>Sent! Check your DMs</p><small class="rl">Reply</small></div><i class="hrt">${I.heart}</i></div>
        <div class="inp"><img src="${o.youav}"><span>Add a comment for ${esc(o.handle)}...</span></div></div>
      <div class="ion"><i class="ap"><img src="${o.pfp}"><u>${o.igapp}</u></i><div class="tx"><p><b>${esc(o.handle)}</b><small>now</small></p><p>here's the link: <a>${esc(o.link)}</a></p></div></div>`;
    tl.fromTo(e.querySelector('.igd'), { y: 60, opacity: 0 }, { y: 0, opacity: 1, duration: .45, ease: 'expo.out', immediateRender: true }, t);
    const fb = e.querySelector('.bt span'); 
    const sh = e.querySelector('.igsh'), dim = e.querySelector('.igdim');
    tl.fromTo(dim, { opacity: 0 }, { opacity: 1, duration: .35, immediateRender: true }, o.cmAt - .45);
    tl.fromTo(sh, { y: 1300 }, { y: 0, duration: .5, ease: 'power3.out', immediateRender: true }, o.cmAt - .5);
    tl.fromTo(e.querySelector('.cm.me'), { opacity: 0, y: 30 }, { opacity: 1, y: 0, duration: .3, immediateRender: true }, o.cmAt);
    V18.type(e.querySelector('.cm.me .q'), o.kw, o.cmAt + .05, .35);
    tl.to(e.querySelector('.cm.me .cur'), { opacity: 0, duration: .01 }, o.cmAt + .5);
    tl.fromTo(e.querySelector('.cm.rp'), { opacity: 0, y: 30 }, { opacity: 1, y: 0, duration: .35, ease: 'back.out(1.4)', immediateRender: true }, o.replyAt);
    tl.fromTo(e.querySelector('.ion'), { y: -420 }, { y: 0, duration: .5, ease: 'back.out(1.2)', immediateRender: true }, o.dmAt);
    tl.to(e.querySelector('.ion'), { scale: .98, duration: .1, yoyo: true, repeat: 1 }, o.dmAt + .9);
    if (o.capOffAt) tl.to('#cap', { opacity: 0, duration: .2 }, o.capOffAt); },
});
Object.assign(B, {
  // outro v4: visitor's view as cards: profile card (Follow / Message), comments card, iOS notification with your photo + username + link
  x9ig2: (o, e, t) => { e.className += ' h9 x9 x9-ig x9-ig2';
    const I = o.icn;
    e.innerHTML = `<div class="igbg"></div>
      <div class="pcard"><div class="r1"><div class="av"><img src="${o.pfp}"></div><div><b>${esc(o.handle)}</b><small>${esc(o.name)}</small></div></div>
        <div class="bio"><small>Digital creator</small><p>${esc(o.bio1)}</p><p>${esc(o.bio2)}</p><a>${I.link}${esc(o.site)}</a></div>
        <div class="bt"><span class="fbtn">Follow</span><span>Message</span><i>${I.userp}</i></div></div>
      <div class="ccard"><h6>Comments</h6>
        <div class="cm me"><img src="${o.youav}"><div class="tx"><p><b>you</b> <small>now</small></p><p class="kw"><span class="q"></span><i class="cur"></i></p><small class="rl">Reply</small></div><i class="hrt">${I.heart}</i></div>
        <div class="cm rp"><img src="${o.pfp}"><div class="tx"><p><b>${esc(o.handle)}</b> <small>now</small> <em>Creator</em></p><p>Sent! Check your DMs</p><small class="rl">Reply</small></div><i class="hrt">${I.heart}</i></div></div>
      <div class="ion"><i class="ap"><img src="${o.pfp}"><u>${o.igapp}</u></i><div class="tx"><p><b>${esc(o.handle)}</b><small>now</small></p><p>here's the link: <a>${esc(o.link)}</a></p></div></div>`;
    tl.fromTo(e.querySelector('.pcard'), { y: 120, opacity: 0, scale: .96 }, { y: 0, opacity: 1, scale: 1, duration: .5, ease: 'expo.out', immediateRender: true }, t);
    const fb = e.querySelector(".pcard .fbtn"); tl.to(fb, { scale: .94, duration: .08, yoyo: true, repeat: 1 }, o.followAt);
    tl.set(fb, { textContent: 'Following', backgroundColor: '#363636' }, o.followAt + .08);
    tl.fromTo(e.querySelector('.ccard'), { y: 300, opacity: 0 }, { y: 0, opacity: 1, duration: .5, ease: 'power3.out', immediateRender: true }, o.cmAt - .5);
    tl.fromTo(e.querySelector('.cm.me'), { opacity: 0, y: 30 }, { opacity: 1, y: 0, duration: .3, immediateRender: true }, o.cmAt);
    V18.type(e.querySelector('.cm.me .q'), o.kw, o.cmAt + .05, .35); tl.to(e.querySelector('.cm.me .cur'), { opacity: 0, duration: .01 }, o.cmAt + .5);
    tl.fromTo(e.querySelector('.cm.rp'), { opacity: 0, y: 30 }, { opacity: 1, y: 0, duration: .35, ease: 'back.out(1.4)', immediateRender: true }, o.replyAt);
    tl.fromTo(e.querySelector('.ion'), { y: -420 }, { y: 0, duration: .5, ease: 'back.out(1.2)', immediateRender: true }, o.dmAt);
    if (o.capOffAt) tl.to('#cap', { opacity: 0, duration: .2 }, o.capOffAt); },
});

// ---------- v22 (xtool rebuild, continuous motion): fewer, longer scenes that keep building; a process always running
// (typing, counters, progress, packets); "Wrenchy", a small Swift-orange guide bot, acts in every scene; a persistent repo pill.
const V22 = {
  bot: (cls) => `<div class="xb ${cls || ''}"><div class="xbj"><i class="ant"></i><div class="bd"><i class="ey l"><s></s></i><i class="ey r"><s></s></i><i class="mo"></i></div><i class="lg l"></i><i class="lg r"></i><i class="wr"></i><b class="rx">!!</b></div></div>`,
  pill: (o) => `<div class="xpill">${o.ghp || ''}<b>${esc(o.repo || 'xtool-org/xtool')}</b><span>★ ${o.stars ? (o.stars >= 1000 ? (o.stars / 1000).toFixed(1) + 'k' : o.stars) : '15.7k'}</span><em>Open source</em></div>`,
  place: (b, x, y) => tl.set(b, { x, y }, 0),
  idle: (b, t, d) => { const n = Math.max(1, Math.floor(d / .32)); tl.fromTo(b.querySelector('.bd'), { y: 0 }, { y: -10, duration: .16, yoyo: true, repeat: n, ease: 'sine.inOut', immediateRender: false }, t);
    for (let k = 0; k < d; k += 1.3) tl.to(b.querySelectorAll('.ey'), { scaleY: .1, duration: .06, yoyo: true, repeat: 1 }, t + .6 + k); },
  walk: (b, x, y, t, d) => { tl.to(b, { x, y, duration: d, ease: 'none' }, t);
    tl.fromTo(b.querySelectorAll('.lg'), { rotation: -22 }, { rotation: 22, duration: .12, yoyo: true, repeat: Math.max(1, Math.round(d / .12)), ease: 'sine.inOut', immediateRender: false }, t); },
  hop: (b, x, y, t, d) => { d = d || .42; tl.to(b, { x, y, duration: d, ease: 'power1.inOut' }, t);
    tl.to(b.querySelector('.xbj'), { keyframes: [{ y: -110, duration: d / 2, ease: 'power2.out' }, { y: 0, duration: d / 2, ease: 'power2.in' }] }, t); },
  react: (b, t) => { tl.fromTo(b.querySelector('.rx'), { scale: 0, opacity: 0 }, { scale: 1, opacity: 1, duration: .25, ease: 'back.out(3)', immediateRender: true }, t); tl.to(b.querySelector('.rx'), { opacity: 0, duration: .2 }, t + .7);
    tl.to(b.querySelector('.xbj'), { keyframes: [{ y: -60, duration: .15 }, { y: 0, duration: .2, ease: 'bounce.out' }] }, t); },
  clean: (e, o) => { e.querySelectorAll('.h9-du').forEach((d) => d.remove()); if (o.bgk) e.classList.add('bg-' + o.bgk); },
  typeLive: (el, mirror, txt, t, d) => { txt = SWAP(txt); const v = { n: 0 }; el.textContent = ''; if (mirror) mirror.textContent = '';
    tl.to(v, { n: txt.length, duration: d, ease: 'none', onUpdate: () => { const s = txt.slice(0, Math.round(v.n)); el.textContent = s; if (mirror) mirror.textContent = s; } }, t); },
  pathPt: (svg, path, t, d, el, ox, oy) => { const p = svg.querySelector(path), L = p.getTotalLength(), v = { k: 0 };
    tl.to(v, { k: 1, duration: d, ease: 'power1.inOut', onUpdate: () => { const q = p.getPointAtLength(v.k * L), m = p.getScreenCTM(), pn = el.closest('.h9-pn') || el.parentNode, r = pn.getBoundingClientRect(), s = r.width / pn.offsetWidth;
      if (!m) return; const X = (m.a * q.x + m.c * q.y + m.e - r.left) / s, Y = (m.b * q.x + m.d * q.y + m.f - r.top) / s; gsap.set(el, { x: X + (ox || 0), y: Y + (oy || 0) }); } }, t); },
  packets: (wrap, n, t, d, path) => { for (let k = 0; k < n; k++) { const dot = document.createElement('i'); dot.className = 'pk'; wrap.appendChild(dot);
    const p = wrap.querySelector(path), L = p.getTotalLength(), v = { k: 0 }, st = t + k * .22;
    tl.fromTo(dot, { opacity: 0 }, { opacity: 1, duration: .05, immediateRender: true }, st);
    tl.to(v, { k: 1, duration: .6, ease: 'none', repeat: Math.max(0, Math.floor((d - k * .22) / .6) - 1), onUpdate: () => { const q = p.getPointAtLength(v.k * L); gsap.set(dot, { x: q.x, y: q.y }); } }, st); } },
};
Object.assign(B, {
  // 1 hook: room; laptop types; Wrenchy walks in dragging the cable and plugs the iPhone in; apps pop onto the phone one by one; NO MAC stamp
  xa1: (o, e, t) => { e.className += ' h9 x9 xa xa1 x9-hk';
    e.innerHTML = V19.panel('', `<div class="x9-hd">BUILD IPHONE APPS<br><b>WITHOUT A MAC</b></div>
      <div class="x9-ghost">${o.apple}<i class="lid2"></i><i class="bs2"></i><div class="x9-no">NO MAC</div></div>
      ${V21.laptop(`<div class="win">${o.win}<div class="wt"><span>PS C:\\&gt;</span> <b class="q"></b><i class="cur"></i></div></div>`, 'l1')}
      <svg class="xcab" viewBox="0 0 1080 1920"><path pathLength="1" d="M470 1180 C 560 1250, 640 1260, 760 1200"/></svg>
      <div class="x9-ph1">${V19.iphone(V21.home(o), 'up')}</div>${V22.bot()}`, { full: true, dark: true }); V22.clean(e, o);
    const dk = e.querySelector('.h9-dark'); tl.set(dk, { '--lx': '540px', '--ly': '1000px', '--lr': '420px' }, 0); tl.fromTo(dk, { '--lr': '420px' }, { '--lr': '1100px', duration: .6, ease: 'power3.out', immediateRender: true }, t + .05);
    tl.fromTo(e.querySelector('.x9-hd'), { scale: 1.05 }, { scale: 1, duration: .7, ease: 'expo.out', immediateRender: true }, t);
    V18.type(e.querySelector('.win .q'), 'xtool dev --deploy', t + .2, 1.1); tl.to(e.querySelector('.win .cur'), { opacity: 0, duration: .15, yoyo: true, repeat: 9, ease: 'steps(1)' }, t);
    const b = e.querySelector('.xb'); V22.place(b, -160, 1090); V22.walk(b, 400, 1090, t + .1, 1.1); V19.draw(e.querySelector('.xcab path'), t + .15, 1.1);
    V22.hop(b, 700, 1080, o.plugAt - .3, .45); V22.idle(b, o.plugAt + .2, 2);
    e.querySelectorAll('.x9-home .ap').forEach((a, k) => tl.fromTo(a, { scale: 0, opacity: 0 }, { scale: 1, opacity: 1, duration: .25, ease: 'back.out(2.5)', immediateRender: true }, o.plugAt + .05 + k * .1));
    tl.fromTo(e.querySelector('.x9-ghost'), { opacity: 0, y: -40 }, { opacity: 1, y: 0, duration: .35, immediateRender: true }, o.macAt - .45);
    V19.stamp(e.querySelector('.x9-no'), o.macAt, -12); V22.react(b, o.macAt + .05); },

  // 2 stars + problem: space; the repo card's star counter rolls with a chart drawing under it while Wrenchy rides the line;
  // the card shrinks into the top pill; two puzzle pieces drift in, Wrenchy shoves them together: SOLVED
  xa2: (o, e, t) => { e.className += ' h9 x9 xa xa2';
    const P = 'M0 0 H300 V110 C 360 90, 360 210, 300 190 V300 H0 Z';
    e.innerHTML = V19.panel('', `<div class="xcard"><div class="hh">${o.ghp}<span>xtool-org / <b>xtool</b></span><u>★ Star <s>0</s></u></div><div class="big"><b>0</b><small>GitHub stars</small></div>
        <svg class="ch" viewBox="0 0 860 300"><path class="ar" d="M0 290 C 250 285, 420 260, 560 200 C 700 140, 780 60, 860 10 L860 300 L0 300Z"/><path class="ln" pathLength="1" d="M0 290 C 250 285, 420 260, 560 200 C 700 140, 780 60, 860 10"/></svg></div>
      ${V22.pill(o)}
      <div class="x9-pc a"><svg viewBox="-10 -10 380 320"><path d="${P}"/></svg><div class="lg">${o.win}${o.tux}</div><small>YOUR PC</small></div>
      <div class="x9-pc b"><svg viewBox="-70 -10 380 320"><path d="M0 0 H300 V300 H0 V190 C 60 210, 60 90, 0 110 Z"/></svg><div class="lg">${o.apple}</div><small>IPHONE APPS</small></div>
      <div class="x9-sol">SOLVED</div><div class="xsp">${'<i>★</i>'.repeat(12)}</div>${V22.bot()}`, { full: true, desk: false }); V22.clean(e, o);
    const cd = e.querySelector('.xcard'); V18.rise(cd, t, { y: 160, scale: .9 });
    const fmt = (v) => v >= 1000 ? (v / 1000).toFixed(1) + 'k' : Math.round(v) + '';
    const cD = o.countD; V12.count(cd.querySelector('.big b'), 0, o.stars ?? 15700, o.countAt, cD, fmt); V12.count(cd.querySelector('u s'), 0, o.stars ?? 15700, o.countAt, cD, fmt);
    V19.draw(cd.querySelector('.ln'), o.countAt, cD); tl.fromTo(cd.querySelector('.ar'), { opacity: 0 }, { opacity: 1, duration: 1.2, immediateRender: true }, o.countAt + .2);
    const b = e.querySelector('.xb'); V22.place(b, 120, 1130); V22.idle(b, t, o.countAt - t);
    tl.to(b, { opacity: 1, duration: .01 }, o.countAt); V22.pathPt(cd.querySelector('.ch'), '.ln', o.countAt, cD, b, -60, -150);
    e.querySelectorAll('.xsp i').forEach((s, k) => { const a = k / 12 * Math.PI * 2; tl.fromTo(s, { x: 0, y: 0, scale: 0, opacity: 1 }, { x: Math.cos(a) * 300, y: Math.sin(a) * 200, scale: 1, opacity: 0, rotation: 200, duration: .9, ease: 'power3.out', immediateRender: true }, o.countAt + cD - .2 + (k % 3) * .08); });
    tl.to(cd, { scale: .3, y: -560, opacity: 0, duration: .5, ease: 'power3.inOut' }, o.shrinkAt); tl.fromTo(e.querySelector('.xpill'), { y: -200, opacity: 0 }, { y: 0, opacity: 1, duration: .45, ease: 'back.out(1.6)', immediateRender: true }, o.shrinkAt + .3);
    const a = e.querySelector('.x9-pc.a'), bb = e.querySelector('.x9-pc.b');
    tl.fromTo(a, { x: -700, rotation: -12, opacity: 0 }, { x: -90, rotation: -5, opacity: 1, duration: .5, ease: 'power3.out', immediateRender: true }, o.shrinkAt + .2);
    tl.fromTo(bb, { x: 700, rotation: 12, opacity: 0 }, { x: 90, rotation: 5, opacity: 1, duration: .5, ease: 'power3.out', immediateRender: true }, o.shrinkAt + .3);
    tl.to(a, { x: -40, duration: o.snapAt - o.shrinkAt - .9, ease: 'none' }, o.shrinkAt + .7); tl.to(bb, { x: 40, duration: o.snapAt - o.shrinkAt - .9, ease: 'none' }, o.shrinkAt + .8);
    V22.walk(b, 900, 900, o.shrinkAt + .1, .5); tl.to(b, { x: 850, duration: .3 }, o.snapAt - .35);
    tl.to(a, { x: 0, rotation: 0, duration: .25, ease: 'power3.in' }, o.snapAt - .25); tl.to(bb, { x: 0, rotation: 0, duration: .25, ease: 'power3.in' }, o.snapAt - .25);
    tl.to([a, bb], { scale: 1.06, duration: .08, yoyo: true, repeat: 1 }, o.snapAt);
    V19.stamp(e.querySelector('.x9-sol'), o.snapAt + .2, -8); V22.react(b, o.snapAt + .1); V22.idle(b, o.snapAt + .6, 1); },

  // 3 xtool: blueprint; Wrenchy types xtool on a terminal plate; Xcode (MAC ONLY) slides away; the plate builds (progress), a package
  // flies to the iPhone and an app pops; the Swift badge lands; Linux / Windows / WSL chips light with packets streaming into the plate
  xa3: (o, e, t) => { e.className += ' h9 x9 xa xa3';
    e.innerHTML = V19.panel('', `${V22.pill(o)}<div class="xcx"><div class="ic">${o.xcode}</div><div class="xlk2">${o.lock}MAC ONLY</div></div>
      <div class="xpl"><div class="t"><span>&gt;</span> <b class="q"></b><i class="cur"></i></div><div class="pb"><i></i></div><small class="st">idle</small><div class="sw">${o.swift}</div></div>
      <div class="xos">${o.os.map((s) => `<div class="c">${s.svg}<b>${esc(s.t)}</b></div>`).join('')}</div>
      <svg class="xwire" viewBox="0 0 1080 1920"><path class="w0" d="M230 1130 C 260 900, 330 820, 420 760"/><path class="w1" d="M540 1130 C 540 980, 540 900, 540 800"/><path class="w2" d="M850 1130 C 820 900, 750 820, 660 760"/><path class="wp" d="M760 600 C 820 560, 880 560, 920 600"/></svg>
      <div class="x9-ph5">${V19.iphone(V21.home(o, `<div class="ap new"><i style="background:#F05138">${o.swiftw}</i><small>HelloApp</small></div>`), 'up')}</div>
      <div class="xpkg">${o.swiftw}</div><div class="x9-os2">${o.gh}<b>OPEN SOURCE</b></div>${V22.bot()}`, { full: true, desk: false }); V22.clean(e, o);
    tl.fromTo(e.querySelector('.xpill'), { opacity: 1 }, { opacity: 1, duration: .01, immediateRender: true }, t);
    const pl = e.querySelector('.xpl'), xc = e.querySelector('.xcx'), b = e.querySelector('.xb');
    V18.rise(xc, t, { x: -200, y: 0 }); V19.slap(xc.querySelector('.xlk2'), t + .35, -8);
    V18.rise(pl, t + .1, { y: 200 }); V22.place(b, 600, 330); V22.hop(b, 560, 330, t + .2, .4);
    V18.type(pl.querySelector('.q'), 'xtool', o.nameAt - .2, .4); tl.to(pl.querySelector('.cur'), { opacity: 0, duration: .15, yoyo: true, repeat: 21, ease: 'steps(1)' }, t);
    for (let k = 0; k < 5; k++) tl.to(b.querySelector('.xbj'), { y: -18, duration: .07, yoyo: true, repeat: 1 }, o.nameAt - .2 + k * .08);
    V19.slap(e.querySelector('.x9-os2'), o.osAt, 6); tl.to(e.querySelector('.x9-os2'), { opacity: 0, y: -40, duration: .3 }, o.altAt + .9);
    tl.to(xc, { x: -520, rotation: -12, opacity: 0, duration: .55, ease: 'power3.in' }, o.altAt);
    tl.to(pl, { x: -190, duration: .5, ease: 'power3.inOut' }, o.altAt + .3); V22.hop(b, 330, 330, o.altAt + .35, .45);
    const ph = e.querySelector('.x9-ph5'); tl.fromTo(ph, { x: 600, opacity: 0 }, { x: 0, opacity: 1, duration: .55, ease: 'expo.out', immediateRender: true }, o.phAt);
    tl.set(pl.querySelector('.st'), { textContent: 'building…' }, o.buildAt);
    tl.fromTo(pl.querySelector('.pb i'), { scaleX: 0 }, { scaleX: 1, duration: o.deployAt - o.buildAt, ease: 'none', transformOrigin: '0 50%', immediateRender: true }, o.buildAt);
    tl.set(pl.querySelector('.st'), { textContent: '✓ built' }, o.deployAt);
    const pk = e.querySelector('.xpkg'); tl.fromTo(pk, { opacity: 0, x: 360, y: 640 }, { opacity: 1, duration: .05, immediateRender: true }, o.deployAt);
    tl.to(pk, { keyframes: [{ x: 560, y: 470, duration: .25, ease: 'power1.out' }, { x: 760, y: 640, duration: .25, ease: 'power1.in' }] }, o.deployAt); tl.to(pk, { opacity: 0, scale: .4, duration: .15 }, o.deployAt + .5);
    tl.fromTo(ph.querySelector('.ap.new'), { scale: 0, opacity: 0 }, { scale: 1, opacity: 1, duration: .4, ease: 'back.out(2.4)', immediateRender: true }, o.deployAt + .5);
    tl.fromTo(pl.querySelector('.sw'), { scale: 0, rotation: -60 }, { scale: 1, rotation: 0, duration: .45, ease: 'back.out(2)', immediateRender: true }, o.swiftAt);
    V22.idle(b, o.deployAt, 1.2);
    tl.to(pl, { y: -140, scale: .9, duration: .4, ease: 'power2.inOut' }, o.osAt2 - .5); tl.to(ph, { y: -140, scale: .9, duration: .4, ease: 'power2.inOut' }, o.osAt2 - .5);
    tl.to(b, { x: 230, y: 1010, duration: .35 }, o.osAt2 - .5);
    e.querySelectorAll('.xos .c').forEach((c, k) => { const a = o.osAts[k]; tl.fromTo(c, { y: 300, opacity: 0 }, { y: 0, opacity: 1, duration: .4, ease: 'back.out(1.5)', immediateRender: true }, a - .3);
      const w = e.querySelector('.xwire .w' + k); tl.fromTo(w, { opacity: 0 }, { opacity: 1, duration: .2, immediateRender: true }, a);
      V22.packets(e.querySelector('.xwire').parentNode, 3, a + .05, o.end - a, '.xwire .w' + k);
      if (k) V22.hop(b, [230, 540, 850][k], 1010, a - .35, .4); V22.react(b, a); }); },

  // 4 how it works: code room; laptop terminal + iPhone; step chips light on their words; the compile bar counts %; a cert seal stamps
  // the package; Wrenchy carries it along the cable; the phone's ring fills and Hello, world! opens
  xa4: (o, e, t) => { e.className += ' h9 x9 xa xa4';
    e.innerHTML = V19.panel('', `${V22.pill(o)}${V21.laptop(`<div class="tml"><p class="c1"><i>$</i> <span class="q"></span></p><p class="o1"></p><p class="c2"><i>$</i> <span class="q"></span></p><p class="o2"></p><div class="bar"><i></i><b>0%</b></div><p class="o3"></p><p class="o4"></p></div>`, 'l4')}
      <svg class="xcab2" viewBox="0 0 1080 1920"><path pathLength="1" d="M500 860 C 600 960, 700 960, 780 870"/></svg>
      <div class="x9-ph6">${V19.iphone(V21.home(o, `<div class="ap new"><i style="background:#F05138">${o.swiftw}<svg class="ring" viewBox="0 0 40 40"><circle cx="20" cy="20" r="15" pathLength="1"/></svg></i><small>HelloApp</small></div>`) + `<div class="appo"><b>Hello, world!</b><small>Built on Linux with xtool</small></div>`, 'up')}</div>
      <div class="xsteps">${['CREATE', 'COMPILE', 'SIGN', 'INSTALL'].map((s) => `<div class="s"><u>✓</u><b>${s}</b></div>`).join('')}</div>
      <div class="xpk2">${o.swiftw}<i class="seal">✓</i></div>${V22.bot()}`, { full: true, desk: false }); V22.clean(e, o);
    const lp = e.querySelector('.x9-lap'), ph = e.querySelector('.x9-ph6'), b = e.querySelector('.xb');
    V18.rise(lp, t, { x: -200, y: 0 }); V18.rise(ph, t + .1, { x: 200, y: 0 }); V22.place(b, 140, 980); V22.idle(b, t, o.installAt - t);
    const S = e.querySelectorAll('.xsteps .s'); S.forEach((s, k) => tl.fromTo(s, { opacity: .25, scale: .9 }, { opacity: .25, scale: .9, duration: .01, immediateRender: true }, t));
    const lit = (k, a) => { tl.to(S[k], { opacity: 1, scale: 1, duration: .25, ease: 'back.out(2)' }, a); V11.pop(S[k].querySelector('u'), a + .1, { scale: 2 }); };
    const tm = e.querySelector('.tml');
    V18.type(tm.querySelector('.c1 .q'), 'xtool new HelloApp', o.createAt - .35, .5); tl.set(tm.querySelector('.o1'), { textContent: '✓ Created HelloApp (SwiftPM)' }, o.createAt + .3); lit(0, o.createAt);
    V18.type(tm.querySelector('.c2 .q'), 'xtool dev', o.compileAt - .4, .3); lit(1, o.compileAt);
    tl.fromTo(tm.querySelector('.bar i'), { scaleX: 0 }, { scaleX: 1, duration: o.signAt - o.compileAt, ease: 'none', transformOrigin: '0 50%', immediateRender: true }, o.compileAt);
    V12.count(tm.querySelector('.bar b'), 0, 100, o.compileAt, o.signAt - o.compileAt, (v) => Math.round(v) + '%');
    const pk = e.querySelector('.xpk2'); tl.fromTo(pk, { opacity: 0, scale: .3, x: 330, y: 780 }, { opacity: 1, scale: 1, duration: .3, ease: 'back.out(2)', immediateRender: true }, o.signAt - .2);
    tl.fromTo(pk.querySelector('.seal'), { scale: 3, opacity: 0, rotation: -40 }, { scale: 1, opacity: 1, rotation: -10, duration: .3, ease: 'back.out(2)', immediateRender: true }, o.signAt);
    tl.set(tm.querySelector('.o3'), { textContent: '✓ Signed with your Apple ID' }, o.signAt); lit(2, o.signAt);
    V22.hop(b, 330, 860, o.signAt - .1, .35); tl.set(tm.querySelector('.o4'), { textContent: '→ Installing on iPhone…' }, o.installAt); lit(3, o.installAt);
    V19.draw(e.querySelector('.xcab2 path'), o.createAt, .6);
    V22.pathPt(e.querySelector('.xcab2'), 'path', o.installAt, .7, b, -60, -150); V22.pathPt(e.querySelector('.xcab2'), 'path', o.installAt, .7, pk, -50, -170);
    tl.to(pk, { opacity: 0, scale: .4, duration: .15 }, o.installAt + .7);
    const rg = ph.querySelector('.ring circle'); tl.fromTo(rg, { strokeDashoffset: 1 }, { strokeDashoffset: 0, duration: o.doneAt - o.installAt - .7, ease: 'power1.inOut', immediateRender: true }, o.installAt + .7);
    tl.to(ph.querySelector('.ring'), { opacity: 0, duration: .1 }, o.doneAt);
    tl.fromTo(ph.querySelector('.appo'), { opacity: 0, scale: .2 }, { opacity: 1, scale: 1, duration: .4, ease: 'expo.out', immediateRender: true }, o.doneAt + .05);
    V22.react(b, o.doneAt + .1); V22.idle(b, o.doneAt + .5, .8); },

  // 5 2.0 beta: garage; the crate slams down in a dust puff; Wrenchy walks over and levers the lid off; three features fly out on their words
  xa5: (o, e, t) => { e.className += ' h9 x9 xa xa5 x9-cr x9-ft';
    e.innerHTML = V19.panel('', `${V22.pill(o)}<div class="x9-spt"></div><div class="x9-int">IT GETS<br><b>INTERESTING</b></div>
      <div class="x9-box"><div class="xlid"></div><div class="bdy"><b>2.0</b><span>BETA</span></div><i class="tape">CAUTION · NEW · CAUTION · NEW</i></div><div class="xglow"></div>
      <div class="xpuff">${'<i></i>'.repeat(8)}</div><div class="x9-its">${o.feats.map((it) => `<div class="xit"><div class="xic">${it.svg}</div><b>${esc(it.t)}</b></div>`).join('')}</div>${V22.bot('bar')}`, { full: true, dark: true }); V22.clean(e, o);
    const dk = e.querySelector('.h9-dark'); tl.set(dk, { '--lx': '540px', '--ly': '900px', '--lr': '650px' }, 0); tl.to(dk, { '--lr': '1100px', duration: .6, ease: 'power3.out' }, t + .4);
    const bx = e.querySelector('.x9-box'); tl.fromTo(bx, { y: -1200 }, { y: 0, duration: .4, ease: 'power3.in', immediateRender: true }, t + .05);
    tl.to(bx, { scaleY: .93, duration: .07, yoyo: true, repeat: 1, transformOrigin: '50% 100%' }, t + .45);
    e.querySelectorAll('.xpuff i').forEach((p, k) => tl.fromTo(p, { x: 0, y: 0, scale: .3, opacity: .9 }, { x: (k - 3.5) * 70, y: -40 - (k % 3) * 30, scale: 1.6, opacity: 0, duration: .8, ease: 'power2.out', immediateRender: true }, t + .45));
    V11.slam(e.querySelector('.x9-int'), o.intAt, 1.4); tl.to(e.querySelector('.x9-int'), { opacity: 0, y: -60, duration: .3 }, o.openAt - .3);
    const b = e.querySelector('.xb'); V22.place(b, -180, 1100); V22.walk(b, 250, 1100, t + .7, 1.2); V22.idle(b, t + 1.9, o.openAt - t - 2.3);
    tl.to(b, { rotation: -8, duration: .15, yoyo: true, repeat: 3 }, o.openAt - .45);
    tl.fromTo(bx.querySelector('.xlid'), { y: 0, rotation: 0, opacity: 1 }, { y: -320, rotation: -18, opacity: 0, duration: .55, ease: 'power2.out', immediateRender: true }, o.openAt);
    const gl = e.querySelector('.xglow'); tl.fromTo(gl, { opacity: 0, scale: .5 }, { opacity: 1, scale: 1, duration: .4, immediateRender: true }, o.openAt + .1); tl.to(gl, { opacity: .6, duration: .4, yoyo: true, repeat: 5, ease: 'sine.inOut' }, o.openAt + .5);
    V18.type(bx.querySelector('.tape'), 'CAUTION · NEW · CAUTION · NEW', t, .01);
    e.querySelectorAll('.x9-its .xit').forEach((it, k) => { tl.fromTo(it, { x: 0, y: 700, scale: .2, opacity: 0, rotation: (k - 1) * 30 }, { x: 0, y: 0, scale: 1, opacity: 1, rotation: 0, duration: .55, ease: 'back.out(1.4)', immediateRender: true }, o.ats[k]);
      tl.to(it, { y: -10, duration: .5, yoyo: true, repeat: 3, ease: 'sine.inOut' }, o.ats[k] + .6); V22.react(b, o.ats[k] + .05); }); },

  // 6 hot reload: fire; every keystroke in the editor shows up on the phone at once; a reload counter ticks; the Rebuild bar is crossed out: NO REBUILD
  xa6: (o, e, t) => { e.className += ' h9 x9 xa xa6 x9-ht';
    e.innerHTML = V19.panel('', `${V22.pill(o)}<div class="x9-lb">HOT RELOAD</div><div class="x9-ed"><div class="tb"><i></i><i></i><i></i><span>ContentView.swift</span></div><pre><span class="k">struct</span> ContentView: <span class="t">View</span> {
  <span class="k">var</span> body: <span class="k">some</span> <span class="t">View</span> {
    <span class="t">Text</span>(<span class="s">"<span class="q1"></span>"</span>)
      .font(.largeTitle)
      .foregroundStyle(<span class="q2">.blue</span>)
  }
}</pre></div>
      <div class="x9-ph4">${V19.iphone(`<div class="prv"><b class="m"></b></div><div class="fl"></div>`, 'up')}</div>
      <div class="xrl">⚡ <b>0</b> live reloads</div><div class="xrb"><span>Rebuild app</span><div class="pb"><i></i></div><i class="x"></i></div><div class="x9-nr">NO REBUILD</div>${V22.bot()}`, { full: true, desk: false }); V22.clean(e, o);
    V18.rise(e.querySelector('.x9-ed'), t, { x: -200, y: 0 }); V18.rise(e.querySelector('.x9-ph4'), t + .1, { x: 200, y: 0 }); V11.pop(e.querySelector('.x9-lb'), t + .15, { y: -30 });
    const q1 = e.querySelector('.q1'), m = e.querySelector('.prv .m'); q1.textContent = 'Hello, world!'; m.textContent = 'Hello, world!';
    V22.typeLive(q1, m, 'Hi from Linux! Built with xtool', o.editAt, o.nrAt - o.editAt - .2);
    tl.set(e.querySelector('.q2'), { textContent: '.orange' }, o.editAt + .9); tl.set(m, { color: '#F05138' }, o.editAt + .9);
    const fl = e.querySelector('.x9-ph4 .fl'); for (let k = 0; k < 6; k++) tl.fromTo(fl, { opacity: 0 }, { opacity: .35, duration: .06, yoyo: true, repeat: 1, immediateRender: false }, o.editAt + .1 + k * .35);
    V11.pop(e.querySelector('.xrl'), o.editAt, { y: -20 }); V12.count(e.querySelector('.xrl b'), 0, 31, o.editAt, o.nrAt - o.editAt);
    const rb = e.querySelector('.xrb'); V18.rise(rb, o.nrAt - .6, { y: 120 }); tl.fromTo(rb.querySelector('.pb i'), { scaleX: 0 }, { scaleX: .35, duration: .5, ease: 'none', transformOrigin: '0 50%', immediateRender: true }, o.nrAt - .5);
    tl.fromTo(rb.querySelector('.x'), { scaleX: 0 }, { scaleX: 1, duration: .2, transformOrigin: '0 50%', immediateRender: true }, o.nrAt); V19.stamp(e.querySelector('.x9-nr'), o.nrAt + .1, -10);
    const b = e.querySelector('.xb'); V22.place(b, 790, 1150); V22.idle(b, t, 4.2);
    for (let k = 0; k < 6; k++) tl.to(b, { rotation: k % 2 ? 10 : -10, duration: .17, ease: 'sine.inOut' }, o.editAt + k * .34); tl.to(b, { rotation: 0, duration: .2 }, o.editAt + 2.1); V22.react(b, o.nrAt + .1); },

  // 7 free: mint; $0 card, FREE stamp, OPEN SOURCE seal spins in, MIT tag; a confetti stream keeps falling; Wrenchy waves the GitHub flag
  xa7: (o, e, t) => { e.className += ' h9 x9 xa xa7 x9-fr';
    e.innerHTML = V19.panel('', `${V22.pill(o)}<div class="x9-zero"><b>$0</b><small>forever</small></div><div class="x9-fs">FREE</div>
      <div class="x9-seal"><div class="sl">${o.gh}<b>OPEN SOURCE</b></div><i class="rb l"></i><i class="rb r"></i></div><div class="x9-mit">MIT LICENSE</div>
      <div class="xcf">${Array.from({ length: 26 }, (_, k) => `<i style="left:${(k * 41) % 1080}px;background:${['#ffd166', '#e5372d', '#f5f1e8', '#4f5bd5'][k % 4]}"></i>`).join('')}</div>${V22.bot('flag')}`, { full: true }); V22.clean(e, o);
    V18.rise(e.querySelector('.x9-zero'), t, { scale: .5, y: 0 }); V19.stamp(e.querySelector('.x9-fs'), o.freeAt, -12);
    tl.fromTo(e.querySelector('.x9-seal'), { scale: 0, rotation: -200 }, { scale: 1, rotation: 0, duration: .55, ease: 'back.out(1.5)', immediateRender: true }, o.openAt);
    V19.slap(e.querySelector('.x9-mit'), o.openAt + .3, 4);
    e.querySelectorAll('.xcf i').forEach((c, k) => tl.fromTo(c, { y: -80, rotation: 0 }, { y: 2000, rotation: 540, duration: 1.8 + (k % 5) * .2, ease: 'none', immediateRender: true }, o.freeAt - .1 + (k % 7) * .08));
    const b = e.querySelector('.xb'); V22.place(b, 140, 1120); V22.idle(b, t, 2.4); tl.to(b.querySelector('.wr'), { rotation: 30, duration: .18, yoyo: true, repeat: 9, ease: 'sine.inOut' }, t + .2); V22.react(b, o.freeAt); },
});
Object.keys(B).filter((n) => /^xa\d$/.test(n)).forEach(() => {});

// ---------- v23 (xtool in the IPO-reel look): compact centred cards on colour floods, caption on top, iso for the how-it-works,
// and every card keeps a process running for its whole life (tiles, counters, typing, scans, swings), not only on keywords.
Object.assign(B, {
  // iPhone: home tiles keep dropping in; your app lands in the middle
  zt1: (o, e, t) => { e.className += ' zt zt1';
    let g = ''; for (let k = 0; k < 16; k++) g += `<i style="background:${o.cols[k % o.cols.length]}"></i>`;
    e.innerHTML = `<div class="ph"><div class="di"></div><div class="gr">${g}</div><div class="ap"><b>${o.appg}</b><small>My App</small></div></div>`;
    e.querySelectorAll('.gr i').forEach((c, k) => tl.fromTo(c, { scale: 0, opacity: 0, y: -40 }, { scale: 1, opacity: 1, y: 0, duration: .3, ease: 'back.out(2)', immediateRender: true }, t + .1 + k * .07));
    tl.to(e.querySelectorAll('.gr i'), { opacity: .35, duration: .3 }, o.appAt - .1);
    tl.fromTo(e.querySelector('.ap'), { scale: 0, rotation: -30 }, { scale: 1, rotation: 0, duration: .5, ease: 'back.out(2)', immediateRender: true }, o.appAt);
    tl.to(e.querySelector('.ap b'), { scale: 1.08, duration: .3, yoyo: true, repeat: 3, ease: 'sine.inOut' }, o.appAt + .5);
    tl.fromTo(e.querySelector('.ph'), { rotation: -4 }, { rotation: 3, duration: 1.8, ease: 'sine.inOut', immediateRender: true }, t); },
  // what you need: rows tick in one after another; the Mac row gets the red cross and the card shakes
  zt2: (o, e, t) => { e.className += ' zt zt2';
    e.innerHTML = `<div class="hd">to ship an iPhone app</div>${o.rows.map((r) => `<div class="rw ${r.no ? 'no' : ''}"><u>${r.no ? '✕' : '✓'}</u>${r.svg || ''}<b>${esc(r.t)}</b></div>`).join('')}`;
    V11.pop(e.querySelector('.hd'), t, { y: -20 });
    e.querySelectorAll('.rw').forEach((r, k) => { tl.fromTo(r, { x: -60, opacity: 0 }, { x: 0, opacity: 1, duration: .35, ease: 'expo.out', immediateRender: true }, o.rows[k].at);
      V19.slap(r.querySelector('u'), o.rows[k].at + .2, 0); });
    tl.fromTo(e, { x: 0 }, { x: 18, duration: .05, yoyo: true, repeat: 7, ease: 'none', immediateRender: false }, o.noAt + .15); },
  // the repo card: stars run the whole line, the chart draws under them, little stars keep flying into the count
  zt3: (o, e, t) => { e.className += ' zt zt3';
    let s = ''; for (let k = 0; k < 12; k++) s += `<i>★</i>`;
    const [rOwn, rName] = (o.repo || 'xtool-org/xtool').split('/');
    e.innerHTML = `<div class="hh">${o.gh}<b>${esc(rOwn)} / <span>${esc(rName || '')}</span></b></div><div class="bg"><b>0</b><small>GitHub stars</small></div>
      <svg class="ch" viewBox="0 0 800 220"><path class="ar" d="M0 220 C220 210 420 170 560 110 S760 20 800 10 L800 220Z"/><path class="ln" pathLength="1" d="M0 220 C220 210 420 170 560 110 S760 20 800 10"/></svg><div class="fs">${s}</div>`;
    V11.pop(e.querySelector('.hh'), t, { y: -20 });
    const fmt = (v) => (v < 1000 ? Math.round(v) : (v / 1000).toFixed(1) + 'k');
    V12.count(e.querySelector('.bg b'), 0, o.stars ?? 15700, o.countAt, o.countD, fmt);
    V19.draw(e.querySelector('.ln'), o.countAt, o.countD);
    tl.fromTo(e.querySelector('.ar'), { opacity: 0 }, { opacity: 1, duration: o.countD, ease: 'none', immediateRender: true }, o.countAt);
    e.querySelectorAll('.fs i').forEach((c, k) => tl.fromTo(c, { x: 60 + (k * 137) % 640, y: 420, opacity: 0, scale: .6 }, { x: 120, y: 120, opacity: 1, scale: 1.2, duration: .7, ease: 'power2.in', immediateRender: true,
      onComplete: () => {} }, o.countAt + k * o.countD / 12).to(c, { opacity: 0, duration: .1 }, o.countAt + k * o.countD / 12 + .7));
    tl.fromTo(e.querySelector('.bg b'), { scale: 1 }, { scale: 1.12, duration: .18, yoyo: true, repeat: 1 }, o.countAt + o.countD); },
  // the Mac-only padlock rattles on its chain; on "problem" the shackle springs and the lock turns green
  zt4: (o, e, t) => { e.className += ' zt zt4';
    e.innerHTML = `<div class="lk"><div class="sh"></div><div class="bd">${o.apple}<b>MAC ONLY</b><i class="kh"></i></div></div><div class="ok">UNLOCKED</div>`;
    const lk = e.querySelector('.lk');
    tl.fromTo(lk, { rotation: -7 }, { rotation: 7, duration: .22, yoyo: true, repeat: Math.max(1, Math.floor((o.openAt - t) / .22) - 1), ease: 'sine.inOut', transformOrigin: '50% 0', immediateRender: true }, t + .1);
    tl.to(lk, { rotation: 0, duration: .1 }, o.openAt - .05);
    tl.fromTo(e.querySelector('.kh'), { rotation: 0 }, { rotation: 90, duration: .2, immediateRender: false }, o.openAt - .15);
    tl.to(e.querySelector('.sh'), { y: -70, rotation: 24, duration: .3, ease: 'back.out(2.4)', transformOrigin: '100% 100%' }, o.openAt);
    tl.to(e.querySelector('.bd'), { backgroundColor: '#2fbf6a', duration: .2 }, o.openAt);
    tl.set(e.querySelector('.bd b'), { textContent: 'ANY PC' }, o.openAt);
    V19.stamp(e.querySelector('.ok'), o.openAt + .2, -6); },
  // the name: a terminal types it, the wordmark builds, the open-source tag slaps on
  zt5: (o, e, t) => { e.className += ' zt zt5'; const nm = SWAP(o.name || 'xtool');
    e.innerHTML = `<div class="tm"><p><s>$</s> <span></span><i class="cu"></i></p></div><div class="wm">${[...nm].map((c) => `<b>${esc(c)}</b>`).join('')}</div><div class="os">${o.gh}open source</div>`;
    V19.type(e.querySelector('.tm span'), o.cmd || nm.toLowerCase() + ' --help', t + .05, o.nameAt - t - .1);
    tl.fromTo(e.querySelector('.cu'), { opacity: 1 }, { opacity: 0, duration: .25, repeat: 7, yoyo: true, ease: 'steps(1)', immediateRender: true }, t);
    e.querySelectorAll('.wm b').forEach((b, k) => tl.fromTo(b, { y: 90, opacity: 0, rotationX: -90 }, { y: 0, opacity: 1, rotationX: 0, duration: .35, ease: 'back.out(2)', immediateRender: true }, o.nameAt + k * .06));
    V19.slap(e.querySelector('.os'), o.osAt, -5); },
  // swap: Xcode (Mac only) slides aside, xtool (any OS) takes its place
  zt6: (o, e, t) => { e.className += ' zt zt6';
    e.innerHTML = `<div class="c a">${o.xcode}<b>Xcode</b><small>${o.apple} Mac only</small></div><div class="sw">⇄</div><div class="c b"><div class="xt">xtool</div><b>xtool</b><small>${o.os}</small></div>`;
    const a = e.querySelector('.a'), b = e.querySelector('.b');
    tl.fromTo(a, { x: 160, opacity: 0 }, { x: 0, opacity: 1, duration: .45, ease: 'expo.out', immediateRender: true }, t);
    tl.fromTo(e.querySelector('.sw'), { rotation: 0 }, { rotation: 360, duration: 1.2, ease: 'none', repeat: 2, immediateRender: true }, t + .1);
    tl.fromTo(b, { x: -160, opacity: 0 }, { x: 0, opacity: 1, duration: .45, ease: 'expo.out', immediateRender: true }, o.altAt);
    tl.to(a, { opacity: .35, scale: .9, filter: 'grayscale(1)', duration: .4 }, o.xAt);
    tl.to(b, { scale: 1.08, duration: .3, ease: 'back.out(2)' }, o.xAt); },
  // one terminal, three hosts: tabs light up, the prompt changes, the same command types again each time
  zt8: (o, e, t) => { e.className += ' zt zt8';
    e.innerHTML = `<div class="tb">${o.hosts.map((h) => `<div class="tab">${h.svg}<b>${esc(h.n)}</b></div>`).join('')}</div><div class="sc">${o.hosts.map((h) => `<p><s>${esc(h.p)}</s> <span></span></p><p class="r"></p>`).join('')}</div>`;
    const tabs = e.querySelectorAll('.tab'), ps = e.querySelectorAll('.sc p:not(.r)'), rs = e.querySelectorAll('.sc .r');
    o.hosts.forEach((h, k) => { const a = h.at, n = o.hosts[k + 1] ? o.hosts[k + 1].at : o.end;
      tl.to(tabs, { backgroundColor: '#e7e4dd', color: '#141414', duration: .1 }, a); tl.to(tabs[k], { backgroundColor: '#141414', color: '#ffffff', duration: .15 }, a);
      tl.fromTo(ps[k], { opacity: 0 }, { opacity: 1, duration: .1, immediateRender: true }, a);
      V19.type(ps[k].querySelector('span'), 'xtool dev', a + .05, Math.min(.5, n - a - .35));
      tl.fromTo(rs[k], { opacity: 0 }, { opacity: 1, duration: .1, immediateRender: true }, Math.min(a + .6, n - .2)); rs[k].textContent = '✓ running on iPhone';
      if (k) tl.to([ps[k - 1], rs[k - 1]], { opacity: .3, duration: .15 }, a); }); },
  // create + compile: the command types, the file tree grows, the compile bar fills with a running percent
  zt9: (o, e, t) => { e.className += ' zt zt9';
    e.innerHTML = `<div class="tt"><i></i><i></i><i></i><b>Terminal</b></div><p><s>$</s> <span class="c1"></span></p><ul>${o.tree.map((f) => `<li style="padding-left:${f.d * 40}px">${f.d ? '└ ' : ''}${esc(f.n)}</li>`).join('')}</ul>
      <p><s>$</s> <span class="c2"></span></p><div class="pb"><i></i><b>0%</b></div><p class="ok">✓ Build complete</p>`;
    V19.type(e.querySelector('.c1'), 'xtool new HelloApp', o.createAt - .3, .6);
    e.querySelectorAll('li').forEach((l, k) => tl.fromTo(l, { x: -30, opacity: 0 }, { x: 0, opacity: 1, duration: .25, ease: 'expo.out', immediateRender: true }, o.createAt + .4 + k * .14));
    V19.type(e.querySelector('.c2'), 'xtool dev', o.compileAt - .35, .45);
    const pb = e.querySelector('.pb'); tl.fromTo(pb, { opacity: 0 }, { opacity: 1, duration: .1, immediateRender: true }, o.compileAt + .1);
    tl.fromTo(pb.querySelector('i'), { scaleX: 0 }, { scaleX: 1, duration: o.end - o.compileAt - .45, ease: 'power1.inOut', transformOrigin: '0 50%', immediateRender: true }, o.compileAt + .1);
    V12.count(pb.querySelector('b'), 0, 100, o.compileAt + .1, o.end - o.compileAt - .45, (v) => Math.round(v) + '%');
    tl.fromTo(e.querySelector('.ok'), { opacity: 0 }, { opacity: 1, duration: .15, immediateRender: true }, o.end - .3); },
  // v1.0 rolls up to 2.0, the BETA ribbon drops, sparks keep popping
  zt12: (o, e, t) => { e.className += ' zt zt12';
    e.innerHTML = `<div class="tg">latest release</div><div class="vn"><s>v</s><div class="od"><div class="st">${['1.0', '1.2', '1.4', '1.6', '1.8', '2.0'].map((v) => `<b>${v}</b>`).join('')}</div></div></div><div class="rb">BETA</div><div class="sp">${'<i></i>'.repeat(8)}</div>`;
    V11.pop(e.querySelector('.tg'), t, { y: -20 });
    tl.fromTo(e.querySelector('.st'), { y: 0 }, { y: -5 * 200, duration: o.verAt - t - .05, ease: 'power2.inOut', immediateRender: true }, t + .05);
    tl.fromTo(e.querySelector('.rb'), { y: -200, rotation: -30, opacity: 0 }, { y: 0, rotation: -8, opacity: 1, duration: .45, ease: 'bounce.out', immediateRender: true }, o.betaAt);
    e.querySelectorAll('.sp i').forEach((s, k) => { const a = k / 8 * Math.PI * 2; tl.fromTo(s, { x: 0, y: 0, opacity: 1, scale: 1 }, { x: Math.cos(a) * 300, y: Math.sin(a) * 200, opacity: 0, scale: .3, duration: .7, ease: 'expo.out', immediateRender: true }, o.verAt + (k % 2) * .15); }); },
  // what 2.0 adds: a scan line keeps sweeping, each row ticks on its word
  zt13: (o, e, t) => { e.className += ' zt zt13';
    e.innerHTML = `<div class="hd">new in 2.0</div>${o.feats.map((f) => `<div class="rw">${f.svg}<b>${esc(f.t)}</b><u>✓</u></div>`).join('')}<i class="scn"></i>`;
    V11.pop(e.querySelector('.hd'), t, { y: -20 });
    tl.fromTo(e.querySelector('.scn'), { y: 0 }, { y: 560, duration: .9, ease: 'sine.inOut', yoyo: true, repeat: Math.ceil((o.end - t) / .9), immediateRender: true }, t);
    e.querySelectorAll('.rw').forEach((r, k) => { tl.fromTo(r, { opacity: .25 }, { opacity: 1, duration: .2, immediateRender: true }, o.feats[k].at - .1);
      tl.fromTo(r.querySelector('svg'), { scale: .6 }, { scale: 1, duration: .4, ease: 'back.out(2.4)', immediateRender: true }, o.feats[k].at - .1);
      V19.slap(r.querySelector('u'), o.feats[k].at + .1, 0); }); },
  // hot reload: every keystroke shows up on the phone at once, the reload count keeps going
  zt14: (o, e, t) => { e.className += ' zt zt14';
    e.innerHTML = `<div class="ed"><div class="tt"><i></i><i></i><i></i><b>App.swift</b></div><p><s>Text(</s>"<span class="zq"></span>"<s>)</s></p><p><s>.foregroundStyle(</s><span class="zcl">.blue</span><s>)</s></p></div>
      <div class="ph"><div class="di"></div><div class="zm"></div></div><div class="zrl">⚡ <b>0</b> live reloads</div>`;
    V22.typeLive(e.querySelector('.zq'), e.querySelector('.zm'), o.txt, t + .2, o.end - t - .5);
    V12.count(e.querySelector('.zrl b'), 0, o.txt.length, t + .2, o.end - t - .5, (v) => Math.round(v));
    tl.set(e.querySelector('.zcl'), { textContent: '.orange' }, t + (o.end - t) * .55); tl.to(e.querySelector('.zm'), { color: '#ff8a3d', duration: .15 }, t + (o.end - t) * .55);
    tl.fromTo(e.querySelector('.ph'), { boxShadow: '0 0 0 0 rgba(255,209,102,0)' }, { boxShadow: '0 0 0 10px rgba(255,209,102,.8)', duration: .12, yoyo: true, repeat: 9, ease: 'none', immediateRender: false }, t + .3); },
  // rebuild vs hot reload: the rebuild bar crawls with a spinner while the hot-reload lane keeps flashing done; then the rebuild lane is crossed out
  zt15: (o, e, t) => { e.className += ' zt zt15';
    e.innerHTML = `<div class="zl a"><b>full rebuild</b><div class="zpb"><i></i></div><s class="zspn"></s><i class="zx"></i></div><div class="zl b"><b>⚡ hot reload</b><div class="zdt">${'<i></i>'.repeat(10)}</div></div><div class="znr">NO REBUILD</div>`;
    const a = e.querySelector('.a');
    tl.fromTo(a.querySelector('.zpb i'), { scaleX: 0 }, { scaleX: .3, duration: o.nrAt - t, ease: 'none', transformOrigin: '0 50%', immediateRender: true }, t);
    tl.fromTo(a.querySelector('.zspn'), { rotation: 0 }, { rotation: 360 * 4, duration: o.end - t, ease: 'none', immediateRender: true }, t);
    e.querySelectorAll('.zdt i').forEach((d, k) => tl.fromTo(d, { backgroundColor: '#3a3a40', scale: .6 }, { backgroundColor: '#2fbf6a', scale: 1, duration: .15, ease: 'back.out(3)', immediateRender: true }, t + .15 + k * (o.end - t - .4) / 10));
    tl.fromTo(a.querySelector('.zx'), { scaleX: 0 }, { scaleX: 1, duration: .2, transformOrigin: '0 50%', immediateRender: true }, o.nrAt); tl.to(a, { opacity: .45, duration: .2 }, o.nrAt + .1);
    V19.stamp(e.querySelector('.znr'), o.nrAt + .15, -8); },
  // the price tag swings on its string the whole time; $0 lands, then the open-source licence clips on
  zt16: (o, e, t) => { e.className += ' zt zt16';
    e.innerHTML = `<div class="str"></div><div class="tag"><i class="hole"></i><s>price</s><b>$0</b><small>forever</small></div><div class="lic">${o.gh}<b>open source</b></div>`;
    const tg = e.querySelector('.tag');
    tl.fromTo(tg, { rotation: -14 }, { rotation: 10, duration: .5, yoyo: true, repeat: Math.ceil((o.end - t) / .5), ease: 'sine.inOut', transformOrigin: '50% 0', immediateRender: true }, t);
    V11.pop(tg.querySelector('b'), o.freeAt, { scale: 2.4 });
    V19.slap(e.querySelector('.lic'), o.openAt, -4); },
});

// ---------- v23b: visuals mixed in from the reference reel's vocabulary (in our kit colours): a search page, a pile of error
// dialogs that gets cleared, a node graph with a live log, numbered cards that flip, and one guide (Wrenchy) + repo pill
// that stay across the cards and move between them.
Object.assign(B, {
  // search: the question types itself, results load in, every one comes back with a red "needs a Mac" tag
  zt0: (o, e, t) => { e.className += ' zt zt0';
    e.innerHTML = `<div class="bar"><i></i><i></i><i></i></div><div class="sb">${o.srch}<span></span><s class="cu"></s></div>
      <div class="rs">${o.res.map((r) => `<div class="r"><i class="fv">${r.svg || ''}</i><div class="tx"><small>${esc(r.u)}</small><b>${esc(r.t)}</b><p><em></em><em></em></p></div><u>${esc(r.tag)}</u></div>`).join('')}</div>`;
    V19.type(e.querySelector('.sb span'), o.q, t + .05, o.typeD);
    tl.fromTo(e.querySelector('.cu'), { opacity: 1 }, { opacity: 0, duration: .2, repeat: 9, yoyo: true, ease: 'steps(1)', immediateRender: true }, t);
    e.querySelectorAll('.r').forEach((r, k) => { const a = t + o.typeD + .1 + k * .17;
      tl.fromTo(r, { y: 30, opacity: 0 }, { y: 0, opacity: 1, duration: .3, ease: 'expo.out', immediateRender: true }, a);
      tl.fromTo(r.querySelectorAll('em'), { scaleX: 0 }, { scaleX: 1, duration: .4, stagger: .08, transformOrigin: '0 50%', immediateRender: true }, a + .05);
      V19.slap(r.querySelector('u'), o.tagAt + k * .1, -4); }); },
  // errors pile up one after another; on "problem" they all get thrown off and SOLVED lands
  zte: (o, e, t) => { e.className += ' zt zte';
    e.innerHTML = o.errs.map((r, k) => `<div class="al" style="left:${r.x}px;top:${r.y}px"><div class="ah"><i></i><i></i><i></i></div><div class="ab">${o.warn}<div><b>${esc(r.t)}</b><small>${esc(r.m)}</small></div></div><div class="ok">OK</div></div>`).join('') + `<div class="sv">✓ SOLVED</div>`;
    const als = e.querySelectorAll('.al'), gap = (o.openAt - t - .35) / als.length;
    als.forEach((a, k) => { const r = o.errs[k].r;
      tl.fromTo(a, { scale: .4, opacity: 0, rotation: r * 2 }, { scale: 1, opacity: 1, rotation: r, duration: .28, ease: 'back.out(2.2)', immediateRender: true }, t + .1 + k * gap);
      tl.to(a, { x: (k % 2 ? 1 : -1) * (700 + k * 40), y: -200 + k * 60, rotation: r * 6, opacity: 0, duration: .45, ease: 'power3.in' }, o.openAt + k * .03); });
    V19.stamp(e.querySelector('.sv'), o.openAt + .3, -6); },
  // node graph: the build splits to your Apple ID and the certificate, comes back signed, then streams to the iPhone; the log keeps writing
  zg: (o, e, t) => { e.className += ' zt zg';
    const N = o.nodes, pos = (id) => N.find((n) => n.id === id);
    const cv = (a, b) => { const A = pos(a), Bn = pos(b), my = (A.y + Bn.y) / 2; return `M${A.x} ${A.y} C${A.x} ${my} ${Bn.x} ${my} ${Bn.x} ${Bn.y}`; };
    e.innerHTML = `<div class="hd"><i></i><b>xtool dev</b><span>signing &amp; install</span></div><div class="gw"><svg width="860" height="440" viewBox="0 0 860 440">${o.edges.map((g, k) => `<path class="eg e${k}" pathLength="1" d="${cv(g[0], g[1])}"/><path class="ep p${k}" d="${cv(g[0], g[1])}"/>`).join('')}</svg>
      ${N.map((n) => `<div class="nd n-${n.id}" style="left:${n.x}px;top:${n.y}px"><b>${n.svg || ''}${esc(n.t)}</b></div>`).join('')}</div>
      <div class="lg">${o.log.map((l) => `<p>${esc(l.t)}</p>`).join('')}<div class="pb"><i></i></div></div>`;
    const gw = e.querySelector('.gw');
    N.forEach((n) => { const b = e.querySelector('.n-' + n.id + ' b');
      tl.fromTo(b, { scale: 0, opacity: 0 }, { scale: 1, opacity: 1, duration: .3, ease: 'back.out(2)', immediateRender: true }, n.inAt);
      tl.to(b, { backgroundColor: '#1f6f45', borderColor: '#2fbf6a', color: '#ffffff', duration: .2 }, n.okAt);
      tl.fromTo(b, { scale: 1 }, { scale: 1.12, duration: .12, yoyo: true, repeat: 1, immediateRender: false }, n.okAt); });
    o.edges.forEach((g, k) => { V19.draw(e.querySelector('.e' + k), g[2], .35); tl.to(e.querySelector('.e' + k), { stroke: '#2fbf6a', duration: .2 }, g[3]);
      V22.packets(gw, g[4] || 2, g[2] + .2, g[5] || 1, '.p' + k); });
    e.querySelectorAll('.lg p').forEach((p, k) => tl.fromTo(p, { x: -20, opacity: 0 }, { x: 0, opacity: 1, duration: .25, ease: 'expo.out', immediateRender: true }, o.log[k].at));
    tl.fromTo(e.querySelector('.lg .pb i'), { scaleX: 0 }, { scaleX: 1, duration: o.doneAt - o.installAt, ease: 'power1.inOut', transformOrigin: '0 50%', immediateRender: true }, o.installAt); },
  // three numbered cards fanned out, swaying; each flips on its word to show what 2.0 adds
  zc3: (o, e, t) => { e.className += ' zt zc3';
    e.innerHTML = `<div class="hd">${esc(o.title ?? 'new in 2.0')}</div><div class="fan">${o.feats.map((f, k) => `<div class="cd c${k}"><div class="in"><div class="fr"><b>${k + 1}</b></div><div class="bk">${f.svg}<b>${esc(f.t)}</b></div></div></div>`).join('')}</div>`;
    V11.pop(e.querySelector('.hd'), t, { y: -20 });
    const cds = e.querySelectorAll('.cd'), R = [-9, 0, 9];
    cds.forEach((c, k) => { tl.fromTo(c, { y: 500, rotation: 0, opacity: 0 }, { y: k === 1 ? -20 : 10, rotation: R[k], opacity: 1, duration: .45, ease: 'back.out(1.4)', immediateRender: true }, t + .05 + k * .1);
      tl.to(c, { rotation: R[k] + (k - 1 || 1) * 2.5, y: '-=14', duration: .6, yoyo: true, repeat: Math.ceil((o.end - t) / .6), ease: 'sine.inOut' }, t + .6 + k * .1);
      tl.to(c.querySelector('.in'), { rotationY: 180, duration: .45, ease: 'back.out(1.5)' }, o.feats[k].at - .1); }); },
  // the guide and the repo pill: one object across the whole reel; the guide is a little black kitty (cream sticker outline so it
  // reads on black too) that hops and walks from card to card, swings its tail, blinks, twitches an ear and reacts on key words
  ztguide: (o, e, t) => { e.className += ' ztg';
    const OL = '#f2f1ee', BK = '#141414';
    const ear = (s) => s === 'l' ? '40,48 37,12 64,32' : '100,48 103,12 76,32';
    const OR = '#ff6a2b', SC = '#121214';   // the guide: a small orange robot (replaces the cat of the original reel)
    const cat = `<div class="kt"><div class="ktj"><svg viewBox="0 0 150 160" width="150" height="160">
      <g class="ktt"><path d="M70 30 L70 10" stroke="${OL}" stroke-width="10" stroke-linecap="round"/><path d="M70 30 L70 10" stroke="${BK}" stroke-width="4" stroke-linecap="round"/><circle cx="70" cy="9" r="8" fill="${OR}" stroke="${OL}" stroke-width="4"/></g>
      <g class="ktb">
        <rect x="44" y="94" width="52" height="42" rx="12" fill="${OR}" stroke="${OL}" stroke-width="6"/><rect x="60" y="106" width="20" height="10" rx="3" fill="${SC}"/>
        <g class="kel"><circle cx="34" cy="62" r="9" fill="${OR}" stroke="${OL}" stroke-width="5"/></g><g class="ker"><circle cx="106" cy="62" r="9" fill="${OR}" stroke="${OL}" stroke-width="5"/></g>
        <rect x="36" y="28" width="68" height="64" rx="20" fill="${OR}" stroke="${OL}" stroke-width="7"/>
        <rect x="46" y="40" width="48" height="38" rx="12" fill="${SC}"/>
        <g class="kye"><ellipse cx="60" cy="58" rx="6.5" ry="8" fill="#7cf2ff"/><ellipse class="kyp" cx="60" cy="59" rx="2.6" ry="4.5" fill="${SC}"/></g>
        <g class="kye"><ellipse cx="80" cy="58" rx="6.5" ry="8" fill="#7cf2ff"/><ellipse class="kyp" cx="80" cy="59" rx="2.6" ry="4.5" fill="${SC}"/></g>
        <path d="M63 71 Q70 75 77 71" stroke="#7cf2ff" stroke-width="2.6" fill="none" stroke-linecap="round"/>
      </g>
      <ellipse class="kpw l" cx="56" cy="146" rx="11" ry="7" fill="${BK}" stroke="${OL}" stroke-width="3"/><ellipse class="kpw r" cx="84" cy="146" rx="11" ry="7" fill="${BK}" stroke="${OL}" stroke-width="3"/>
      </svg><b class="ktx">!</b></div></div>`;
    e.innerHTML = `<div class="zpw">${V22.pill(o)}</div>${cat}`;
    const k = e.querySelector('.kt'), j = k.querySelector('.ktj'), w0 = o.path[0], pw = e.querySelector('.zpw'), D = o.end - w0.at;
    tl.set(k, { x: w0.x, y: w0.y }, 0); tl.fromTo(j, { y: -500, opacity: 0 }, { y: 0, opacity: 1, duration: .5, ease: 'bounce.out', immediateRender: true }, w0.at);
    // always alive: breathing, tail swing, blinks, ear twitches
    tl.fromTo(k.querySelector('.ktb'), { scaleY: 1 }, { scaleY: 1.035, duration: .5, yoyo: true, repeat: Math.ceil(D / .5), ease: 'sine.inOut', transformOrigin: '50% 100%', immediateRender: false }, w0.at);
    tl.fromTo(k.querySelector('.ktt'), { rotation: -12 }, { rotation: 14, duration: .55, yoyo: true, repeat: Math.ceil(D / .55), ease: 'sine.inOut', transformOrigin: '0% 100%', immediateRender: true }, w0.at);
    for (let s = 1.1; s < D; s += 1.7) tl.to(k.querySelectorAll('.kye'), { scaleY: .1, duration: .07, yoyo: true, repeat: 1, transformOrigin: '50% 50%' }, w0.at + s);
    for (let s = 2.3; s < D; s += 3.1) tl.to(k.querySelectorAll(s % 2 > 1 ? '.kel' : '.ker'), { rotation: s % 2 > 1 ? -14 : 14, duration: .08, yoyo: true, repeat: 3, transformOrigin: '50% 100%' }, w0.at + s);
    const hop = (w) => { const d = w.d || .42, h = w.h ?? 110; tl.to(k, { x: w.x, y: w.y, duration: d, ease: 'power1.inOut' }, w.at);
      tl.to(j, { keyframes: [{ y: -h, duration: d / 2, ease: 'power2.out' }, { y: 0, duration: d / 2, ease: 'power2.in' }] }, w.at);
      tl.to(k.querySelectorAll('.kpw'), { y: -6, duration: d / 2, yoyo: true, repeat: 1 }, w.at); };
    const walk = (w) => { const d = w.d || .8; tl.to(k, { x: w.x, y: w.y, duration: d, ease: 'none' }, w.at);
      const n = Math.max(2, Math.round(d / .14)); tl.fromTo(k.querySelector('.kpw.l'), { y: 0 }, { y: -9, duration: .07, yoyo: true, repeat: n, ease: 'sine.inOut', immediateRender: false }, w.at);
      tl.fromTo(k.querySelector('.kpw.r'), { y: 0 }, { y: -9, duration: .07, yoyo: true, repeat: n, ease: 'sine.inOut', immediateRender: false }, w.at + .07);
      tl.fromTo(j, { rotation: -3 }, { rotation: 3, duration: .14, yoyo: true, repeat: n, ease: 'sine.inOut', immediateRender: false }, w.at); tl.to(j, { rotation: 0, duration: .1 }, w.at + d); };
    o.path.slice(1).forEach((w) => (w.m === 'walk' ? walk(w) : hop(w)));
    (o.reacts || []).forEach((r) => { tl.fromTo(k.querySelector('.ktx'), { scale: 0, opacity: 0 }, { scale: 1, opacity: 1, duration: .25, ease: 'back.out(3)', immediateRender: true }, r); tl.to(k.querySelector('.ktx'), { opacity: 0, duration: .2 }, r + .7);
      tl.to(k.querySelectorAll('.kye'), { scale: 1.25, duration: .12, yoyo: true, repeat: 1, transformOrigin: '50% 50%' }, r);
      tl.to(j, { keyframes: [{ y: -50, duration: .15 }, { y: 0, duration: .2, ease: 'bounce.out' }] }, r); });
    (o.looks || []).forEach((l) => tl.to(k.querySelectorAll('.kyp'), { x: l.dx, y: l.dy || 0, duration: .15 }, l.at));
    tl.to(k, { x: 1300, duration: .5, ease: 'power2.in' }, o.end - .5);
    tl.fromTo(pw, { y: -60, opacity: 0 }, { y: 0, opacity: 1, duration: .45, ease: 'back.out(2)', immediateRender: true }, o.pillAt);
    tl.to(pw, { opacity: 0, y: -40, duration: .25 }, o.end - .3);
    tl.fromTo(pw.querySelector('span'), { scale: 1 }, { scale: 1.2, duration: .15, yoyo: true, repeat: 1, immediateRender: false }, o.pillAt + .5); },
});

// ---------- v24 (xtool motion-graphics cut): full-frame flat colour scenes; kinetic type for the hook and key lines,
// flat shapes that morph and travel for how it works, the v23 UI cards only where real UI helps. Every scene keeps moving.
const MG = {
  full: (e, bg) => { e.classList.add('mg'); e.style.background = bg; },
  deco: (e, kind, t, d, c) => { const w = document.createElement('div'); w.className = 'mg-dc mgd-' + kind; e.prepend(w); c = c || 'rgba(255,255,255,.07)';
    if (kind === 'circle') { w.innerHTML = `<i style="background:${c}"></i>`; tl.fromTo(w.firstChild, { scale: .7, x: -120 }, { scale: 1.15, x: 120, duration: d, ease: 'sine.inOut', immediateRender: true }, t); }
    if (kind === 'squares') { w.innerHTML = [0, 1, 2].map((k) => `<i style="border-color:${c}"></i>`).join(''); w.querySelectorAll('i').forEach((s, k) => tl.fromTo(s, { rotation: k * 20 }, { rotation: k * 20 + (k % 2 ? -90 : 90), duration: d, ease: 'none', immediateRender: true }, t)); }
    if (kind === 'band') { w.innerHTML = `<i style="background:${c}"></i><i style="background:${c}"></i>`; w.querySelectorAll('i').forEach((s, k) => tl.fromTo(s, { x: k ? 600 : -600 }, { x: k ? -300 : 300, duration: d, ease: 'none', immediateRender: true }, t)); }
    if (kind === 'rings') { w.innerHTML = [0, 1, 2].map(() => `<i style="border-color:${c}"></i>`).join(''); w.querySelectorAll('i').forEach((s, k) => tl.fromTo(s, { rotation: 0, scale: .9 }, { rotation: k % 2 ? -120 : 120, scale: 1.05, duration: d, ease: 'none', immediateRender: true }, t)); }
    if (kind === 'blobs') { w.innerHTML = [0, 1, 2, 3].map(() => `<i style="background:${c}"></i>`).join(''); w.querySelectorAll('i').forEach((s, k) => tl.fromTo(s, { y: 0, x: 0 }, { y: (k % 2 ? -1 : 1) * 160, x: (k < 2 ? 1 : -1) * 120, duration: d, ease: 'sine.inOut', immediateRender: true }, t)); } },
  slam: (el, t, r) => tl.fromTo(el, { scale: 2.4, opacity: 0, rotation: (r || 0) - 8 }, { scale: 1, opacity: 1, rotation: r || 0, duration: .32, ease: 'back.out(2)', immediateRender: true }, t),
  rise: (el, t, d) => tl.fromTo(el, { y: 90, opacity: 0 }, { y: 0, opacity: 1, duration: d || .4, ease: 'expo.out', immediateRender: true }, t),
  chars: (s) => s.split('').map((c) => `<span>${c === ' ' ? '&nbsp;' : esc(c)}</span>`).join(''),
  wave: (els, t, d) => els.forEach((c, k) => tl.fromTo(c, { y: 0 }, { y: -22, duration: .22, yoyo: true, repeat: Math.max(1, Math.floor(d / .44) * 2 - 1), ease: 'sine.inOut', immediateRender: false }, t + k * .05)),
};
Object.assign(B, {
  // a plain full-frame backdrop for the UI cards kept from v3 (sits under them)
  mgbg: (o, e, t) => { MG.full(e, o.bg); MG.deco(e, o.deco, t, o.until - t, o.dc); },
  // hook: EVER WANTED TO / BUILD / AN iPHONE APP, a flat phone fills with app tiles and your app lands
  mk1: (o, e, t) => { MG.full(e, o.bg); MG.deco(e, 'rings', t, o.until - t);
    e.insertAdjacentHTML('beforeend', `<div class="mg-k1"><small>ever wanted to</small><b class="b1">BUILD</b><b class="b2">AN iPHONE APP</b></div><div class="mg-ph"><div class="gr">${'<i></i>'.repeat(9)}</div><div class="ap">${o.appg}</div></div>`);
    MG.rise(e.querySelector('.mg-k1 small'), t + .05); MG.slam(e.querySelector('.b1'), o.buildAt); MG.slam(e.querySelector('.b2'), o.appAt - .15);
    const ph = e.querySelector('.mg-ph'); tl.fromTo(ph, { y: 500, rotation: 8 }, { y: 0, rotation: -3, duration: .6, ease: 'back.out(1.4)', immediateRender: true }, t + .1);
    tl.to(ph, { rotation: 3, duration: .8, yoyo: true, repeat: 2, ease: 'sine.inOut' }, t + .7);
    e.querySelectorAll('.mg-ph .gr i').forEach((c, k) => tl.fromTo(c, { scale: 0 }, { scale: 1, duration: .25, ease: 'back.out(2.5)', immediateRender: true }, t + .3 + k * .09));
    tl.fromTo(e.querySelector('.mg-ph .ap'), { scale: 0, rotation: -40 }, { scale: 1, rotation: 0, duration: .45, ease: 'back.out(2)', immediateRender: true }, o.appAt); },
  // NO MAC: a big Apple shape, a prohibition ring draws over it, MAC? slams, the frame shakes
  mk2: (o, e, t) => { MG.full(e, o.bg); MG.deco(e, 'circle', t, o.until - t, 'rgba(0,0,0,.12)');
    e.insertAdjacentHTML('beforeend', `<div class="mg-k2"><small>but didn't have a</small><div class="ic">${o.apple}<svg viewBox="0 0 400 400"><circle pathLength="1" cx="200" cy="200" r="170"/><path pathLength="1" d="M80 80 L320 320"/></svg></div><b>MAC?</b></div>`);
    MG.rise(e.querySelector('.mg-k2 small'), t + .05);
    const ic = e.querySelector('.mg-k2 .ic'); tl.fromTo(ic.firstElementChild, { scale: 0 }, { scale: 1, duration: .45, ease: 'back.out(2)', immediateRender: true }, o.haveAt);
    tl.to(ic.firstElementChild, { y: -14, duration: .4, yoyo: true, repeat: 3, ease: 'sine.inOut' }, o.haveAt + .45);
    ic.querySelectorAll('svg circle, svg path').forEach((p, k) => V19.draw(p, o.macAt - .1 + k * .15, .3));
    MG.slam(e.querySelector('.mg-k2 b'), o.macAt); tl.fromTo(e.querySelector('.mg-k2'), { x: 0 }, { x: 16, duration: .05, yoyo: true, repeat: 7, ease: 'none', immediateRender: false }, o.macAt + .3); },
  // puzzle: YOUR PC and iPHONE APPS keep sliding toward each other and snap on "problem"; SOLVED slams
  mf1: (o, e, t) => { MG.full(e, o.bg); MG.deco(e, 'squares', t, o.until - t);
    e.insertAdjacentHTML('beforeend', `<div class="mg-pz"><div class="pa"><i class="tab"></i><div class="lg">${o.tux}${o.win}</div><b>YOUR PC</b></div><div class="pb"><i class="ntc" style="background:${o.bg}"></i><div class="lg">${o.apple}</div><b>iPHONE APPS</b></div></div><div class="mg-sv">SOLVED</div>`);
    const a = e.querySelector('.pa'), b = e.querySelector('.pb');
    tl.fromTo(a, { x: -520, rotation: -12 }, { x: -60, rotation: -4, duration: o.snapAt - t - .1, ease: 'power1.inOut', immediateRender: true }, t + .05);
    tl.fromTo(b, { x: 520, rotation: 12 }, { x: 60, rotation: 4, duration: o.snapAt - t - .1, ease: 'power1.inOut', immediateRender: true }, t + .05);
    tl.to([a, b], { x: 0, rotation: 0, duration: .14, ease: 'power4.in' }, o.snapAt - .05);
    tl.fromTo(e.querySelector('.mg-pz'), { scale: 1 }, { scale: 1.08, duration: .12, yoyo: true, repeat: 1, immediateRender: false }, o.snapAt + .1);
    MG.slam(e.querySelector('.mg-sv'), o.snapAt + .2, -4); },
  // the name: x t o o l drop in on coloured tiles, then an OPEN SOURCE band slides through with a running marquee
  mk3: (o, e, t) => { MG.full(e, o.bg); MG.deco(e, 'blobs', t, o.until - t, 'rgba(240,81,56,.16)');
    const cols = ['#F05138', '#f2f1ee', '#ffd166', '#f2f1ee', '#2fbf6a'];
    e.insertAdjacentHTML('beforeend', `<div class="mg-k3"><small>it's called</small><div class="wm">${[...SWAP(o.name || 'xtool')].map((c, k) => `<b style="background:${cols[k % cols.length]}">${esc(c)}</b>`).join('')}</div></div><div class="mg-band"><div class="mq">${(o.gh + ' OPEN SOURCE &nbsp;•&nbsp; ').repeat(6)}</div></div>`);
    MG.rise(e.querySelector('.mg-k3 small'), t + .05);
    e.querySelectorAll('.wm b').forEach((b, k) => { tl.fromTo(b, { y: -900, rotation: (k - 2) * 14 }, { y: 0, rotation: (k % 2 ? 4 : -4), duration: .45, ease: 'bounce.out', immediateRender: true }, o.nameAt - .15 + k * .07);
      tl.to(b, { rotation: (k % 2 ? -4 : 4), duration: .3, yoyo: true, repeat: 3, ease: 'sine.inOut' }, o.nameAt + .5 + k * .05); });
    const bd = e.querySelector('.mg-band'); tl.fromTo(bd, { x: -1400 }, { x: 0, duration: .4, ease: 'expo.out', immediateRender: true }, o.osAt);
    tl.fromTo(bd.querySelector('.mq'), { x: 0 }, { x: -900, duration: o.until - o.osAt, ease: 'none', immediateRender: true }, o.osAt); },
  // swap: the Xcode circle slides left and greys out, an arrow draws, the xtool tile grows on the right
  mf2: (o, e, t) => { MG.full(e, o.bg); MG.deco(e, 'circle', t, o.until - t);
    e.insertAdjacentHTML('beforeend', `<div class="mg-k4"><b class="al">AN ALTERNATIVE</b><div class="row"><div class="xc">${o.xcode}<small>${o.apple} Mac only</small></div><svg class="ar" viewBox="0 0 200 80"><path pathLength="1" d="M10 40 L180 40 M150 12 L185 40 L150 68"/></svg><div class="xt"><b>xtool</b><small>any OS</small></div></div><b class="to">TO XCODE</b></div>`);
    const xc = e.querySelector('.xc'), xt = e.querySelector('.xt');
    tl.fromTo(xc, { x: 260, scale: 1.3 }, { x: 0, scale: 1, duration: .5, ease: 'expo.out', immediateRender: true }, t + .05);
    MG.slam(e.querySelector('.al'), o.altAt - .1); V19.draw(e.querySelector('.ar path'), o.altAt, .35);
    tl.fromTo(xt, { scale: 0, rotation: -30 }, { scale: 1, rotation: 0, duration: .45, ease: 'back.out(2)', immediateRender: true }, o.altAt + .2);
    tl.to(xt, { y: -16, duration: .35, yoyo: true, repeat: 3, ease: 'sine.inOut' }, o.altAt + .7);
    tl.to(xc, { filter: 'grayscale(1)', opacity: .45, scale: .9, duration: .35 }, o.xAt); MG.rise(e.querySelector('.to'), o.xAt - .05); },
  // build & deploy: a flat laptop with the Swift bird, a build ring fills, then packets fly the arc to a flat phone that fills with the app
  mf3: (o, e, t) => { MG.full(e, o.bg); MG.deco(e, 'band', t, o.until - t, 'rgba(0,0,0,.1)');
    e.insertAdjacentHTML('beforeend', `<div class="mg-k5"><div class="lb"><b class="l1">BUILD</b><b class="l2">DEPLOY</b><b class="l3">IN SWIFT</b></div>
      <div class="lap"><div class="scr"><svg class="rg" viewBox="0 0 200 200"><circle pathLength="1" cx="100" cy="100" r="80"/></svg><span>${o.swift}</span></div><div class="base"></div></div>
      <svg class="arc" viewBox="0 0 1080 700"><path pathLength="1" d="M330 380 C470 80 700 60 800 260"/></svg><div class="pkw">${'<i></i>'.repeat(6)}</div>
      <div class="ph"><div class="sc"><b>${o.appg}</b></div></div></div>`);
    tl.fromTo(e.querySelector('.lap'), { x: -700 }, { x: 0, duration: .5, ease: 'expo.out', immediateRender: true }, t + .05);
    MG.slam(e.querySelector('.l1'), o.buildAt - .05); V19.draw(e.querySelector('.rg circle'), o.buildAt, o.deployAt - o.buildAt + .1);
    tl.fromTo(e.querySelector('.ph'), { x: 600 }, { x: 0, duration: .45, ease: 'expo.out', immediateRender: true }, o.deployAt - .25);
    MG.slam(e.querySelector('.l2'), o.deployAt); V19.draw(e.querySelector('.arc path'), o.deployAt, .4);
    const arc = e.querySelector('.arc path'), L = arc.getTotalLength();
    e.querySelectorAll('.pkw i').forEach((p, k) => { const v = { k: 0 }, st = o.deployAt + .2 + k * .28;
      tl.fromTo(p, { opacity: 0 }, { opacity: 1, duration: .05, immediateRender: true }, st);
      tl.to(v, { k: 1, duration: .6, ease: 'power1.in', onUpdate: () => { const q = arc.getPointAtLength(v.k * L); gsap.set(p, { x: q.x, y: q.y }); } }, st); tl.to(p, { opacity: 0, duration: .05 }, st + .6); });
    tl.fromTo(e.querySelector('.ph .sc b'), { scale: 0 }, { scale: 1, duration: .4, ease: 'back.out(2)', immediateRender: true }, o.deployAt + .9);
    MG.slam(e.querySelector('.l3'), o.swiftAt - .1); tl.fromTo(e.querySelector('.scr span'), { rotation: 0 }, { rotation: 360, duration: .6, ease: 'back.out(1.5)', immediateRender: false }, o.swiftAt - .1); },
  // EVEN FROM: three bars wipe in, one per word, with the OS logo and the name
  mk4: (o, e, t) => { MG.full(e, o.bg); MG.deco(e, 'squares', t, o.until - t);
    e.insertAdjacentHTML('beforeend', `<div class="mg-k6"><small>even from</small>${o.os.map((r) => `<div class="rw"><i class="wp"></i><div class="ct">${r.svg}<b>${esc(r.t)}</b></div></div>`).join('')}</div>`);
    MG.rise(e.querySelector('.mg-k6 small'), t + .05);
    e.querySelectorAll('.mg-k6 .rw').forEach((r, k) => { const a = o.os[k].at;
      tl.fromTo(r.querySelector('.wp'), { scaleX: 0, transformOrigin: '0 50%' }, { scaleX: 1, duration: .2, ease: 'power3.in', immediateRender: true }, a - .1);
      tl.set(r.querySelector('.wp'), { transformOrigin: '100% 50%' }, a + .1); tl.to(r.querySelector('.wp'), { scaleX: 0, duration: .25, ease: 'power3.out' }, a + .1);
      tl.fromTo(r.querySelector('.ct'), { opacity: 0, x: -60 }, { opacity: 1, x: 0, duration: .3, ease: 'expo.out', immediateRender: true }, a + .1);
      tl.fromTo(r.querySelector('svg'), { rotation: -90, scale: .3 }, { rotation: 0, scale: 1, duration: .4, ease: 'back.out(2)', immediateRender: true }, a + .1);
      if (k) tl.to(e.querySelectorAll('.mg-k6 .rw')[k - 1], { opacity: .45, scale: .94, duration: .2 }, a); }); },
  // sign + install: the app box gets a seal stamped on, then drops into a flat phone; a ring fills and a check pops
  mf4: (o, e, t) => { MG.full(e, o.bg); MG.deco(e, 'rings', t, o.until - t);
    e.insertAdjacentHTML('beforeend', `<div class="mg-k7"><div class="lb"><b class="s">SIGN</b><b class="i">INSTALL</b></div><div class="box">${o.pkg}<b>HelloApp</b><i class="seal">${o.chk}</i></div>
      <div class="ph"><svg class="rg" viewBox="0 0 300 300"><circle pathLength="1" cx="150" cy="150" r="130"/></svg><div class="bd"><div class="ok">${o.chk}</div></div></div></div>`);
    const bx = e.querySelector('.box');
    tl.fromTo(bx, { y: -600, rotation: -10 }, { y: 0, rotation: 0, duration: .5, ease: 'bounce.out', immediateRender: true }, t + .05);
    tl.to(bx, { rotation: 3, duration: .3, yoyo: true, repeat: 2, ease: 'sine.inOut' }, t + .55);
    MG.slam(e.querySelector('.lb .s'), o.signAt - .05); MG.slam(e.querySelector('.seal'), o.signAt + .1, -10);
    tl.fromTo(e.querySelector('.ph'), { y: 700, opacity: 0 }, { y: 0, opacity: 1, duration: .45, ease: 'expo.out', immediateRender: true }, o.installAt - .3);
    MG.slam(e.querySelector('.lb .i'), o.installAt);
    tl.to(bx, { y: 470, scale: .35, duration: .55, ease: 'power3.in' }, o.installAt + .1); tl.to(bx, { opacity: 0, duration: .1 }, o.installAt + .62);
    V19.draw(e.querySelector('.ph .rg circle'), o.installAt + .5, o.doneAt - o.installAt - .5);
    MG.slam(e.querySelector('.ph .ok'), o.doneAt); },
  // BUT HERE'S WHERE IT GETS / INTERESTING: the big word's letters keep bouncing in a wave
  mk5: (o, e, t) => { MG.full(e, o.bg); MG.deco(e, 'blobs', t, o.until - t, 'rgba(255,255,255,.14)');
    e.insertAdjacentHTML('beforeend', `<div class="mg-k8"><small>but here's where it</small><b class="g">GETS</b><b class="w">${MG.chars('INTERESTING')}</b></div>`);
    MG.rise(e.querySelector('.mg-k8 small'), t + .05); MG.slam(e.querySelector('.g'), o.getsAt);
    const cs = e.querySelectorAll('.mg-k8 .w span'); cs.forEach((c, k) => tl.fromTo(c, { y: 200, opacity: 0, rotation: 30 }, { y: 0, opacity: 1, rotation: 0, duration: .35, ease: 'back.out(2)', immediateRender: true }, o.wordAt + k * .03));
    MG.wave([...cs], o.wordAt + .5, o.until - o.wordAt - .5); },
  // LATEST: 1.0 rolls to 2.0 between two counter-rotating dashed rings; BETA bounces on
  mk6: (o, e, t) => { MG.full(e, o.bg); MG.deco(e, 'circle', t, o.until - t, 'rgba(229,55,45,.18)');
    e.insertAdjacentHTML('beforeend', `<div class="mg-k9"><small>the latest</small><div class="rn"><i class="r1"></i><i class="r2"></i><div class="od"><div class="st">${['1.0', '1.5', '2.0'].map((v) => `<b>${v}</b>`).join('')}</div></div></div><b class="bt">BETA</b></div>`);
    MG.rise(e.querySelector('.mg-k9 small'), t + .05);
    tl.fromTo(e.querySelector('.r1'), { rotation: 0 }, { rotation: 200, duration: o.until - t, ease: 'none', immediateRender: true }, t);
    tl.fromTo(e.querySelector('.r2'), { rotation: 0 }, { rotation: -260, duration: o.until - t, ease: 'none', immediateRender: true }, t);
    tl.fromTo(e.querySelector('.rn'), { scale: 0 }, { scale: 1, duration: .45, ease: 'back.out(1.8)', immediateRender: true }, t + .05);
    tl.fromTo(e.querySelector('.st'), { y: 0 }, { y: -2 * 300, duration: o.verAt - t - .1, ease: 'power3.inOut', immediateRender: true }, t + .1);
    tl.fromTo(e.querySelector('.bt'), { y: -700, rotation: -20 }, { y: 0, rotation: -6, duration: .5, ease: 'bounce.out', immediateRender: true }, o.betaAt); },
  // what 2.0 adds: one white disc in the middle morphs from icon to icon on each word; the label flips; three steps fill
  mf5: (o, e, t) => { MG.full(e, o.bg); MG.deco(e, 'rings', t, o.until - t);
    e.insertAdjacentHTML('beforeend', `<div class="mg-k10"><small>2.0 also supports</small><div class="dk">${o.feats.map((f) => `<div class="ic">${f.svg}</div>`).join('')}<div class="orb">${'<i></i>'.repeat(5)}</div></div>
      <div class="lbs">${o.feats.map((f) => `<b>${esc(f.t)}</b>`).join('')}</div><div class="st">${o.feats.map(() => '<i></i>').join('')}</div></div>`);
    MG.rise(e.querySelector('.mg-k10 small'), t + .05);
    const dk = e.querySelector('.dk'); tl.fromTo(dk, { scale: 0 }, { scale: 1, duration: .45, ease: 'back.out(1.8)', immediateRender: true }, t + .1);
    tl.fromTo(dk.querySelector('.orb'), { rotation: 0 }, { rotation: 360, duration: 2.4, repeat: 2, ease: 'none', immediateRender: true }, t);
    const ics = dk.querySelectorAll('.ic'), lbs = e.querySelectorAll('.lbs b'), sts = e.querySelectorAll('.st i');
    o.feats.forEach((f, k) => { tl.fromTo(ics[k], { scale: 0, rotation: -120 }, { scale: 1, rotation: 0, duration: .4, ease: 'back.out(2)', immediateRender: true }, f.at - .1);
      if (k < 2) tl.to(ics[k], { scale: 0, rotation: 120, duration: .2, ease: 'power2.in' }, o.feats[k + 1].at - .22);
      tl.fromTo(lbs[k], { y: 80, opacity: 0 }, { y: 0, opacity: 1, duration: .3, ease: 'expo.out', immediateRender: true }, f.at - .05);
      if (k < 2) tl.to(lbs[k], { y: -80, opacity: 0, duration: .2 }, o.feats[k + 1].at - .2);
      tl.to(sts[k], { backgroundColor: '#ffffff', scale: 1.3, duration: .2 }, f.at); }); },
  // REBUILD with a crawling bar and a spinner, then the word shatters and NO REBUILD slams
  mk7: (o, e, t) => { MG.full(e, o.bg); MG.deco(e, 'band', t, o.until - t, 'rgba(229,55,45,.12)');
    e.insertAdjacentHTML('beforeend', `<div class="mg-k11"><small>without constantly</small><b class="rb">${MG.chars('REBUILDING')}</b><div class="pb"><i></i></div><s class="sp"></s><div class="nr"><b>NO</b> REBUILD</div></div>`);
    MG.rise(e.querySelector('.mg-k11 small'), t + .05);
    const cs = e.querySelectorAll('.rb span'); cs.forEach((c, k) => tl.fromTo(c, { opacity: 0, y: 40 }, { opacity: 1, y: 0, duration: .25, immediateRender: true }, t + .15 + k * .03));
    tl.fromTo(e.querySelector('.pb i'), { scaleX: 0 }, { scaleX: .35, duration: o.nrAt - t, ease: 'none', transformOrigin: '0 50%', immediateRender: true }, t);
    tl.fromTo(e.querySelector('.sp'), { rotation: 0 }, { rotation: 1080, duration: o.nrAt - t, ease: 'none', immediateRender: true }, t);
    cs.forEach((c, k) => tl.to(c, { x: (k - 4.5) * 120, y: (k % 2 ? -1 : 1) * (300 + k * 30), rotation: (k - 5) * 40, opacity: 0, duration: .5, ease: 'power3.in' }, o.nrAt));
    tl.to([e.querySelector('.pb'), e.querySelector('.sp')], { opacity: 0, duration: .2 }, o.nrAt);
    MG.slam(e.querySelector('.nr'), o.nrAt + .25, -5); },
  // FREE: $0 lands, coins keep raining behind it, the OPEN SOURCE band sweeps in
  mk8: (o, e, t) => { MG.full(e, o.bg); MG.deco(e, 'squares', t, o.until - t);
    let cn = ''; for (let k = 0; k < 14; k++) cn += `<i style="left:${60 + (k * 73) % 960}px"></i>`;
    e.insertAdjacentHTML('beforeend', `<div class="mg-cn">${cn}</div><div class="mg-k12"><small>and it's completely</small><b class="z">$0</b><b class="f">FREE</b></div><div class="mg-band b2"><div class="mq">${(o.gh + ' OPEN SOURCE &nbsp;•&nbsp; ').repeat(6)}</div></div>`);
    MG.rise(e.querySelector('.mg-k12 small'), t + .05);
    e.querySelectorAll('.mg-cn i').forEach((c, k) => tl.fromTo(c, { y: -200, rotation: 0 }, { y: 2100, rotation: 360, duration: 1.4 + (k % 4) * .2, repeat: 1, ease: 'none', immediateRender: true }, t + (k % 7) * .18));
    MG.slam(e.querySelector('.z'), o.freeAt - .35); MG.slam(e.querySelector('.f'), o.freeAt, -6);
    const bd = e.querySelector('.mg-band'); tl.fromTo(bd, { x: 1400 }, { x: 0, duration: .4, ease: 'expo.out', immediateRender: true }, o.openAt);
    tl.fromTo(bd.querySelector('.mq'), { x: -900 }, { x: 0, duration: o.until - o.openAt, ease: 'none', immediateRender: true }, o.openAt); },
  // the repo pill on its own (no guide in this cut)
  mgpill: (o, e, t) => { e.className += ' ztg'; e.innerHTML = `<div class="zpw">${V22.pill(o)}</div>`; const pw = e.querySelector('.zpw');
    tl.fromTo(pw, { y: -60, opacity: 0 }, { y: 0, opacity: 1, duration: .45, ease: 'back.out(2)', immediateRender: true }, o.pillAt);
    tl.to(pw, { opacity: 0, y: -40, duration: .25 }, o.end - .3); },
});


// plain names -> scenes, per style (see SKILL.md, "Style packs"); kit scenes stay above the presenter's head
const STYLE_SCENES = {"fluid": {"bug-phone": "rfphone", "fix-list": "rffix", "clip-card": "rshot", "live-monitor": "rfmon", "drag-drop": "rfdrag", "findings": "rfsteps", "giant-words": "rfslam", "code-fix": "rfcode", "pull-request": "rfpr", "review-merge": "rfreview", "job-post": "rfjob", "launch-growth": "rfgrow", "share-sheet": "rfshare", "host": "rfhost", "follow-keyword": "rffollow", "tracker-dock": "rfdock", "paywall": "rftrial", "unlock": "rfunlock", "app-logo": "rflogo", "old-vs-new": "rfvs", "connections": "rfconn", "browser-plugin": "rfbrowser", "no-sign": "rfno", "price-tag": "rfprice"}, "code": {"code-morph": "rfmorph", "agent-at-work": "rfagent", "spotlight": "rfspot", "name-wall": "rfwall", "languages-flow": "rflangs"}, "devkit": {"battery": "rfpower", "repo-badges": "rfbadges", "agent-deck": "rfagents", "slash-menu": "rfslash", "hook-fire": "rfhook", "install": "rfinstall", "setup-toggles": "rftoggle", "usage-dashboard": "rfdash", "heatmap": "rfheat", "merge-orbit": "rfmerge", "boost-gauge": "rfboost"}, "objects": {"drawer": "pbdrawer", "wasted-phone": "pbwaste", "second-screen": "pbdual", "boot": "pbboot", "turn-landscape": "pbturn", "widget-grid": "pbgrid", "icon-wall": "pbwall", "live-stats": "pbmon", "phone-screenshot": "pbshot", "media-on-air": "pbmedia", "control-deck": "pbdeck", "layout-editor": "pbedit", "widget-picker": "pbpick", "os-tiles": "pbos", "dusty-phone": "pbrevive", "phone-stand": "pbpurpose"}, "world": {"studio-world": "rmworld2", "studio-world-lite": "rmworld"}, "social": {"icon-flip": "g8hook", "follower-growth": "g8grow", "repo-name": "g8repo", "skill-burst": "g8skills", "swipe-file": "g8viral", "hook-ranking": "g8ideas", "formula-cloud": "g8formulas", "caption-check": "g8caption", "carousel": "g8carousel", "week-planner": "g8cal", "profile-audit": "g8audit", "assistant-chat": "g8chat", "free-open-source": "g8free"}, "workshop": {"desk-lamp": "h9lamp", "flip-counter": "h9flap", "toolbox": "h9box", "pegboard": "h9peg", "corkboard": "h9cork", "bulb-notes": "h9bulb", "typewriter": "h9type", "receipt-printer": "h9rcpt", "clothesline": "h9line", "wall-calendar": "h9cal", "clipboard": "h9clip", "helper-robot": "h9bot", "conveyor": "h9belt", "price-padlock": "h9free", "phone-desk": "h9open", "new-hire": "w9hire", "task-board": "w9tasks", "repo-monitor": "w9repo", "assembly-line": "w9flow", "clapperboard": "w9slate", "idea-machine": "w9idea", "edit-timeline": "w9beats", "format-drawers": "w9formats", "bio-fix": "w9improve", "curtain-reveal": "w9more", "set-tour": "w9six", "red-pen": "w9human", "copy-link": "w9copy", "terminal-install": "w9term", "slash-autocomplete": "w9slash", "best-part": "w9best", "approve-stamp": "w9review", "ring-light": "w9creator"}, "showcase": {"laptop-phone": "x9hook", "laptop-stars": "x9stars", "puzzle-snap": "x9puzzle", "pedestal-swap": "x9name", "fly-to-phone": "x9swift", "podiums": "x9os", "build-terminal": "x9term", "app-install": "x9install", "crate": "x9crate", "crate-open": "x9feat", "hot-reload": "x9hot", "free-seal": "x9free", "comment-dm": "x9dm", "badge-dm": "x9dm2", "ig-dm": "x9ig", "dm-cards": "x9ig2", "room-build": "xa1", "star-space": "xa2", "blueprint": "xa3", "code-room": "xa4", "garage-crate": "xa5", "fire-edit": "xa6", "mint-free": "xa7"}, "flow": {"app-drop": "zt1", "needs-list": "zt2", "repo-stars": "zt3", "padlock-chain": "zt4", "name-build": "zt5", "tool-swap": "zt6", "host-tabs": "zt8", "compile": "zt9", "version-roll": "zt12", "scan-list": "zt13", "live-edit": "zt14", "race-lanes": "zt15", "price-swing": "zt16", "search-results": "zt0", "error-pile": "zte", "node-graph": "zg", "flip-cards": "zc3", "guide": "ztguide"}, "flood": {"backdrop": "mgbg", "kinetic-hook": "mk1", "ban-ring": "mk2", "puzzle-flat": "mf1", "letter-tiles": "mk3", "circle-swap": "mf2", "build-deploy": "mf3", "word-bars": "mk4", "seal-install": "mf4", "wave-word": "mk5", "rings-counter": "mk6", "morph-disc": "mf5", "shatter-word": "mk7", "coin-rain": "mk8", "repo-pill": "mgpill"}};
Object.values(STYLE_SCENES).forEach((m) => Object.values(m).forEach((v) => { const f = B[v]; if (!f || f.safe) return;   // a scene missing a key it needs stays empty instead of stopping the page
  B[v] = Object.assign((o, e, t) => { try { return f(o, e, t); } catch (err) { console.error(`beatreel: scene "${o.type}" failed (${err.message}); check its keys in docs/STYLES.md`); e.innerHTML = ''; } }, { safe: true }); }));
const KIT_BASE = {};   // plain name -> the scene's own name
Object.values(STYLE_SCENES).forEach((m) => Object.entries(m).forEach(([k, v]) => { KIT_BASE[k] = v; if (B[v] && !B[k]) B[k] = B[v]; }));
const KIT_SHIFT = { xa1: 220, mk1: 150 };   // whole-frame sets whose own headline sits where the top caption goes: moved down by default
const KIT_TYPES = new Set(Object.values(STYLE_SCENES).flatMap((m) => [...Object.keys(m), ...Object.values(m)]));
