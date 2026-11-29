// Market & money scenes: a split-flap board, a leaderboard, a cash counter, slot reels, a tile wall, a stock quote,
// a crowd, a stock certificate, a division, an employee badge, a team, a receipt, a question, a brokerage app,
// an ownership pie, a two-lane race and a street sign with ticker tape. Registered into beats.js as extra scene types.
(window.BEATREEL_PACKS = window.BEATREEL_PACKS || []).push(({ tl, esc, vis, on, CK }) => {
  const slam = (el, t, big) => tl.fromTo(el, { scale: big || 1.6, opacity: 0, filter: 'blur(10px)' }, { scale: 1, opacity: 1, filter: 'blur(0px)', duration: .5, ease: 'expo.out', immediateRender: true }, t);
  const pop = (el, t, from) => tl.fromTo(el, Object.assign({ scale: .55, opacity: 0, filter: 'blur(6px)' }, from || {}), { scale: 1, opacity: 1, x: 0, y: 0, rotation: 0, filter: 'blur(0px)', duration: .5, ease: 'back.out(1.4)', immediateRender: true }, t);
  const count = (el, from, to, t, d, fmt) => { const v = { x: from }; el.textContent = fmt ? fmt(from) : from; tl.to(v, { x: to, duration: d, ease: 'power2.out', onUpdate: () => { el.textContent = fmt ? fmt(v.x) : Math.round(v.x); } }, t); };
  const type = (el, s, t, cps) => { const st = { n: 0 }; el.textContent = ''; tl.to(st, { n: s.length, duration: Math.max(.15, s.length * (cps || .02)), ease: 'none', onUpdate: () => { el.textContent = s.slice(0, Math.round(st.n)); } }, t); };
  const rings = (host, t, color) => { const b = document.createElement('div'); b.className = 'mk-rings'; b.innerHTML = '<i></i><i></i><i></i>'; if (color) b.style.setProperty('--c', color); host.appendChild(b);
    b.querySelectorAll('i').forEach((r, k) => { vis(r, t + k * .08, t + k * .08 + .9); tl.fromTo(r, { scale: .4, opacity: .9 }, { scale: 1.6 + k * .3, opacity: 0, duration: .9, ease: 'power2.out', immediateRender: false }, t + k * .08); }); };
  const flip = (cell, ch, at, n) => { const s = '#$%&*0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZ'; const st = { p: 0 };
    tl.to(st, { p: 1, duration: .028 * n + .05, ease: 'none', onUpdate: () => { const k = Math.floor(st.p * n); cell.textContent = st.p >= 1 ? ch : s[(k * 7 + ch.charCodeAt(0)) % s.length]; } }, at);
    tl.set(st, { p: 0 }, 0); tl.set(cell, { textContent: ' ' }, 0); };
  const logo = (x) => (x && (x.logo || x.logoSvg || x.svg)) || '';
  const fmtNum = (o) => (v) => (o.prefix ?? '') + (o.decimals ? v.toFixed(o.decimals) : Math.round(v).toLocaleString('en-US')) + (o.suffix ?? '');
  const crown = '<svg viewBox="0 0 64 48"><path d="M4 14l14 12L32 4l14 22 14-12-6 30H10z" fill="#ffc83d" stroke="#8a5a00" stroke-width="2.4" stroke-linejoin="round"/><circle cx="4" cy="14" r="4" fill="#ffc83d"/><circle cx="32" cy="4" r="4" fill="#ffc83d"/><circle cx="60" cy="14" r="4" fill="#ffc83d"/></svg>';

  const H = 720;   // with a presenter, these scenes fit in the top 720 px of the scene area (above Kai's head)
  const pack = {
    // a split-flap departures board flips letter by letter; an optional stamp lands
    flapboard: (o, e, t) => { e.className += ' mk-flp';
      e.innerHTML = `${logo(o) ? `<div class="mk-flg"><span>${logo(o)}</span></div>` : ''}<div class="mk-bd">${o.rows.map((r) => `<div class="mk-row">${r.t.split('').map(() => '<i> </i>').join('')}</div>`).join('')}</div>${o.stamp ? `<div class="mk-st">${esc(o.stamp)}</div>` : ''}`;
      if (logo(o)) slam(e.querySelector('.mk-flg'), t + .05, 1.6);
      const bd = e.querySelector('.mk-bd'); tl.fromTo(bd, { scale: 1.25, rotationX: 30, opacity: 0, transformPerspective: 1600 }, { scale: 1, rotationX: 0, opacity: 1, duration: .8, ease: 'expo.out', immediateRender: true }, t);
      e.querySelectorAll('.mk-row').forEach((r, k) => { const R = o.rows[k]; r.querySelectorAll('i').forEach((c, j) => flip(c, R.t[j], (R.at ?? t + .2 + k * .5) + j * .03, 6 + (j % 3) * 2)); if (R.cls) r.classList.add(R.cls); });
      if (o.stamp) tl.fromTo(e.querySelector('.mk-st'), { scale: 2.6, opacity: 0, rotation: -18 }, { scale: 1, opacity: 1, rotation: -7, duration: .45, ease: 'back.out(2)', immediateRender: true }, o.stampAt ?? t + 1.6); },

    // a leaderboard: the newcomer drops in at #1, the rest are pushed down, a crown lands
    leaderboard: (o, e, t) => { e.className += ' mk-rec';
      const rows = [o.top, ...o.rows];
      e.innerHTML = `<div class="mk-rh">${esc(o.title || '')}</div><div class="mk-rl">${rows.map((r, k) => `<div class="mk-rr ${k ? '' : 'top'}"><b class="mk-n">${k + 1}</b>${logo(r) ? `<i>${logo(r)}</i>` : ''}<span>${esc(r.n)}<small>${esc(r.y || '')}</small></span><em>${esc(r.v)}</em></div>`).join('')}</div><div class="mk-cr">${crown}</div>`;
      pop(e.querySelector('.mk-rh'), t + .02, { y: -20 });
      const rr = e.querySelectorAll('.mk-rr'), H = 150, drop = o.dropAt ?? t + .6;
      rr.forEach((r, k) => { if (k) { tl.fromTo(r, { y: -H, opacity: 0 }, { y: -H, opacity: 1, duration: .35, ease: 'power2.out', immediateRender: true }, Math.min(t + .1 + k * .1, drop - .45)); tl.to(r, { y: 0, duration: .45, ease: 'back.out(1.5)' }, drop); } });
      tl.fromTo(rr[0], { y: -420, opacity: 0, scale: 1.15 }, { y: 0, opacity: 1, scale: 1, duration: .55, ease: 'back.out(1.4)', immediateRender: true }, drop);
      tl.fromTo(e.querySelector('.mk-cr'), { y: -200, opacity: 0, rotation: -30 }, { y: 0, opacity: 1, rotation: -12, duration: .5, ease: 'back.out(2)', immediateRender: true }, o.crownAt ?? drop + .5); },

    // money counts up while bill stacks rise and bills rain
    cash: (o, e, t) => { e.className += ' mk-csh';
      let rain = ''; for (let k = 0; k < 16; k++) rain += `<s style="left:${(k * 61 + 13) % 880}px;--r:${(k * 37) % 60 - 30}deg"></s>`;
      const st = o.stacks || [40, 62, 88, 100, 76, 55], ca = o.countAt ?? t + .2, cd = o.countDur || 1;
      e.innerHTML = `<div class="mk-rain">${rain}</div><div class="mk-num"></div><div class="mk-sub">${esc(o.sub || '')}</div><div class="mk-stk">${st.map((h) => `<div style="--h:${h}"><i></i></div>`).join('')}</div>`;
      const n = e.querySelector('.mk-num'); count(n, 0, o.to, ca, cd, fmtNum(Object.assign({ prefix: '$', decimals: 1, suffix: 'B' }, o)));
      tl.fromTo(n, { scale: .6, opacity: 0 }, { scale: 1, opacity: 1, duration: .4, ease: 'expo.out', immediateRender: true }, t + .05);
      if (o.sub) slam(e.querySelector('.mk-sub'), o.subAt ?? ca + cd, 1.5);
      e.querySelectorAll('.mk-stk i').forEach((s, k) => tl.fromTo(s, { scaleY: 0 }, { scaleY: 1, duration: .9, ease: 'power3.out', transformOrigin: '50% 100%', immediateRender: true }, ca + k * .07));
      e.querySelectorAll('.mk-rain s').forEach((s, k) => tl.fromTo(s, { y: -300 - (k % 4) * 120, rotation: 0, opacity: 1 }, { y: 1100, rotation: 220, duration: 1.6, ease: 'none', immediateRender: true }, t + (k % 5) * .12));
      tl.fromTo(n, { scale: 1 }, { scale: 1.12, duration: .15, yoyo: true, repeat: 1, immediateRender: false }, ca + cd); },

    // slot-machine reels spin and land, one by one
    slots: (o, e, t) => { e.className += ' mk-slt';
      const strip = (fin) => { let s = ''; for (let k = 0; k < 14; k++) s += `<b>${'$0123456789MBT'[(k * 5) % 14]}</b>`; return s + `<b class="f">${esc(fin)}</b>`; };
      e.innerHTML = `${o.title ? `<div class="mk-sh">${esc(o.title)}</div>` : ''}<div class="mk-mc">${o.reels.map((r) => `<div class="mk-rl"><div class="mk-sp">${strip(r.v)}</div><small>${esc(r.cap || '')}</small></div>`).join('')}</div><div class="mk-lv"><i></i></div>`;
      if (o.title) pop(e.querySelector('.mk-sh'), t + .02, { y: -20 });
      tl.fromTo(e.querySelector('.mk-mc'), { scale: .8, opacity: 0 }, { scale: 1, opacity: 1, duration: .5, ease: 'expo.out', immediateRender: true }, t);
      tl.fromTo(e.querySelector('.mk-lv i'), { rotation: 0 }, { rotation: 50, duration: .25, yoyo: true, repeat: 1, ease: 'power2.inOut', transformOrigin: '50% 100%', immediateRender: false }, t + .2);
      const at = (k) => o.reels[k].at ?? t + .9 + k * .4;
      e.querySelectorAll('.mk-sp').forEach((s, k) => tl.fromTo(s, { y: 0 }, { y: -14 * 170, duration: Math.max(.3, at(k) - t - .3), ease: 'power3.out', immediateRender: true }, t + .3));
      e.querySelectorAll('.mk-rl').forEach((r, k) => tl.fromTo(r, { boxShadow: '0 0 0 0 rgba(255,209,102,0)' }, { boxShadow: '0 0 0 8px rgba(255,209,102,.9)', duration: .2, yoyo: true, repeat: 1, immediateRender: false }, at(k))); },

    // a wall of tiles floods in from the centre while a big number counts up
    tilewall: (o, e, t) => { e.className += ' mk-shw';
      const C = 20, R = 14; let g = ''; for (let r = 0; r < R; r++) for (let c = 0; c < C; c++) g += `<i style="left:${c * 44}px;top:${r * 44}px" data-d="${Math.hypot(c - C / 2, r - R / 2).toFixed(1)}"></i>`;
      e.innerHTML = `<div class="mk-wg">${g}</div><div class="mk-wc"><b>0</b><span>${esc(o.label || '')}</span></div>`;
      e.querySelectorAll('.mk-wg i').forEach((c) => tl.fromTo(c, { scale: 0 }, { scale: 1, duration: .25, ease: 'back.out(2)', immediateRender: true }, t + .1 + (+c.dataset.d) * .07));
      const ca = o.countAt ?? t + .3; count(e.querySelector('.mk-wc b'), 0, o.n, ca, o.countDur || .9, fmtNum(o));
      tl.fromTo(e.querySelector('.mk-wc'), { scale: .5, opacity: 0 }, { scale: 1, opacity: 1, duration: .45, ease: 'back.out(1.8)', immediateRender: true }, ca - .1); },

    // a stock quote: the price counts up and its marker overshoots the expected range
    quote: (o, e, t) => { e.className += ' mk-qt';
      const p = (v) => ((v - o.min) / (o.max - o.min) * 100).toFixed(1) + '%', pa = o.priceAt ?? t + .2;
      e.innerHTML = `<div class="mk-qh">${logo(o) ? `<i>${logo(o)}</i>` : ''}<b>${esc(o.sym)}</b><span>${esc(o.name || '')}</span></div><div class="mk-qp">$0.00</div>
        <div class="mk-rg"><div class="mk-band" style="left:${p(o.lo)};width:calc(${p(o.hi)} - ${p(o.lo)})"><small>${esc(o.range || `expected $${o.lo}–$${o.hi}`)}</small></div><div class="mk-mk"><i></i><b>$${o.price}</b></div></div>${o.tag ? `<div class="mk-ab">${esc(o.tag)}</div>` : ''}`;
      pop(e.querySelector('.mk-qh'), t + .05, { y: -20 });
      count(e.querySelector('.mk-qp'), 0, o.price, pa, .7, (v) => '$' + v.toFixed(2));
      tl.fromTo(e.querySelector('.mk-mk'), { left: p(o.min) }, { left: p(o.price), duration: .9, ease: 'back.out(1.6)', immediateRender: true }, pa);
      tl.fromTo(e.querySelector('.mk-band'), { scaleX: 0 }, { scaleX: 1, duration: .5, ease: 'expo.out', transformOrigin: '0 50%', immediateRender: true }, t + .2);
      if (o.tag) tl.fromTo(e.querySelector('.mk-ab'), { scale: 2.2, opacity: 0, rotation: -14 }, { scale: 1, opacity: 1, rotation: -5, duration: .4, ease: 'back.out(2)', immediateRender: true }, o.tagAt ?? pa + .9); },

    // a crowd of people fills in; the count runs
    crowd: (o, e, t) => { e.className += ' mk-crw';
      const C = 15, R = 9; let g = ''; for (let r = 0; r < R; r++) for (let c = 0; c < C; c++) g += `<i style="left:${c * 58}px;top:${r * 64}px" class="${(c * 7 + r * 3) % 9 ? '' : 'h'}" data-d="${(c + r * 1.3).toFixed(2)}"><svg viewBox="0 0 24 24"><circle cx="12" cy="7" r="4.4"/><path d="M3.5 22c.8-5 4.3-8 8.5-8s7.7 3 8.5 8z"/></svg></i>`;
      e.innerHTML = `<div class="mk-cc"><b>0</b><span>${esc(o.label || '')}</span></div><div class="mk-cg">${g}</div>`;
      e.querySelectorAll('.mk-cg i').forEach((c) => tl.fromTo(c, { y: 30, opacity: 0 }, { y: 0, opacity: 1, duration: .3, ease: 'expo.out', immediateRender: true }, t + .1 + (+c.dataset.d) * .055));
      const ca = o.countAt ?? t + .3; count(e.querySelector('.mk-cc b'), 0, o.n, ca, .9, fmtNum(o));
      pop(e.querySelector('.mk-cc'), ca - .15, { y: -20 }); },

    // a stock certificate drops, an option grant slides over it with vesting bars
    certificate: (o, e, t) => { e.className += ' mk-crt';
      const a1 = o.c1At ?? t + .05, a2 = o.c2At ?? t + .8;
      e.innerHTML = `<div class="mk-c1"><div class="mk-in"><small>${esc(o.co || '')}</small><b>${esc(o.c1 || 'Stock Certificate')}</b><span>${esc(o.c1s || '')}</span><div class="mk-seal">${logo(o)}</div></div></div>
        <div class="mk-c2"><small>${esc(o.c2k || 'grant')}</small><b>${esc(o.c2 || 'STOCK OPTIONS')}</b><div class="mk-vs">${(o.vest || []).map((v) => `<i><u></u><s>${esc(v)}</s></i>`).join('')}</div></div>`;
      tl.fromTo(e.querySelector('.mk-c1'), { y: -700, rotation: -12, opacity: 0 }, { y: 0, rotation: -4, opacity: 1, duration: .7, ease: 'back.out(1.2)', immediateRender: true }, a1);
      tl.fromTo(e.querySelector('.mk-c2'), { x: 700, rotation: 12, opacity: 0 }, { x: 0, rotation: 5, opacity: 1, duration: .6, ease: 'expo.out', immediateRender: true }, a2);
      e.querySelectorAll('.mk-vs u').forEach((u, k) => tl.fromTo(u, { scaleX: 0 }, { scaleX: 1, duration: .3, ease: 'power2.out', transformOrigin: '0 50%', immediateRender: true }, a2 + .4 + k * .12));
      pop(e.querySelector('.mk-seal'), a1 + .5, { y: 0 }); },

    // a division writes itself and the answer slams in
    divide: (o, e, t) => { e.className += ' mk-div';
      const aa = o.aAt ?? t + .05, ba = o.bAt ?? t + .4, na = o.ansAt ?? ba + .5;
      e.innerHTML = `<div class="mk-eq"><b>${esc(o.a)}</b><i>÷</i><b>${esc(o.b)}</b></div><div class="mk-ln"></div><div class="mk-ans">${esc(o.ans)}</div><div class="mk-ps">${esc(o.per || '')}</div>`;
      [...e.querySelectorAll('.mk-eq > *')].forEach((x, k) => tl.fromTo(x, { y: 50, opacity: 0 }, { y: 0, opacity: 1, duration: .45, ease: 'expo.out', immediateRender: true }, [aa, ba - .15, ba][k]));
      tl.fromTo(e.querySelector('.mk-ln'), { scaleX: 0 }, { scaleX: 1, duration: .4, ease: 'power3.inOut', immediateRender: true }, na - .3);
      slam(e.querySelector('.mk-ans'), na, 1.8); if (o.per) pop(e.querySelector('.mk-ps'), o.perAt ?? na + .4, { y: 24 }); },

    // an ID badge swings in on a lanyard; a money tag pops with rings
    badge: (o, e, t) => { e.className += ' mk-bdg';
      e.innerHTML = `<div class="mk-ly"></div><div class="mk-bc"><div class="mk-bh">${logo(o)}<b>${esc(o.co || '')}</b></div><img src="${o.av}"><b class="mk-bn">${esc(o.role || 'EMPLOYEE')}</b><small>${esc(o.sub || '')}</small></div>${o.tag ? `<div class="mk-tag">${esc(o.tag)}</div>` : ''}`;
      const bc = e.querySelector('.mk-bc'); tl.fromTo([bc, e.querySelector('.mk-ly')], { y: -900 }, { y: 0, duration: .7, ease: 'back.out(1.1)', immediateRender: true }, t);
      tl.fromTo(bc, { rotation: 10 }, { rotation: 0, duration: 1.4, ease: 'elastic.out(1, .35)', transformOrigin: '50% -200px', immediateRender: true }, t + .3);
      if (o.tag) { const ta = o.tagAt ?? t + 1; tl.fromTo(e.querySelector('.mk-tag'), { scale: 2.4, opacity: 0, rotation: 16 }, { scale: 1, opacity: 1, rotation: 6, duration: .45, ease: 'back.out(2)', immediateRender: true }, ta); rings(e.querySelector('.mk-tag'), ta + .1, '#2fbf6a'); } },

    // a team: the number slams, then each person pops in with a face and a name
    team: (o, e, t) => { e.className += ' mk-fnd';
      e.innerHTML = `<div class="mk-fh"><b>${o.people.length}</b><span>${esc(o.label || '')}</span></div><div class="mk-fg">${o.people.map((p) => `<div class="mk-fp"><img src="${p.av}"><b>${esc(p.n)}</b></div>`).join('')}</div>`;
      slam(e.querySelector('.mk-fh'), o.numAt ?? t + .05, 1.4);
      const pa = o.peopleAt ?? t + .4; e.querySelectorAll('.mk-fp').forEach((p, k) => tl.fromTo(p, { y: 80, scale: .5, opacity: 0 }, { y: 0, scale: 1, opacity: 1, duration: .5, ease: 'back.out(1.8)', immediateRender: true }, pa + k * .09)); },

    // a receipt prints line by line out of a slot; the last line can be highlighted
    receipt: (o, e, t) => { e.className += ' mk-rcp'; e.style.height = (250 + o.lines.length * 86) + 'px';
      e.innerHTML = `<div class="mk-slot"></div><div class="mk-pp"><div class="mk-pi"><b class="mk-ph">${esc(o.title || 'RECEIPT')}</b>${o.lines.map((l) => `<div class="mk-pl ${l.cls || ''}"><span>${esc(l.k)}</span><b>${esc(l.v)}</b></div>`).join('')}<div class="mk-zz"></div></div></div>`;
      const pi = e.querySelector('.mk-pi'), Hh = 120 + o.lines.length * 86, la = (k) => o.lines[k].at ?? t + .5 + k * .45;
      tl.fromTo(pi, { y: -Hh }, { y: -Hh + 120, duration: .3, ease: 'power2.out', immediateRender: true }, t + .1);
      o.lines.forEach((l, k) => tl.to(pi, { y: -Hh + 120 + (k + 1) * 86, duration: .28, ease: 'steps(6)' }, la(k)));
      tl.to(pi, { y: 0, duration: .3, ease: 'power2.out' }, la(o.lines.length - 1) + .3);
      if (o.stampAt) on(e.querySelectorAll('.mk-pl')[o.lines.length - 1], o.stampAt); },

    // a big question mark, then a lock flips to a globe (private -> public, or any two words)
    question: (o, e, t) => { e.className += ' mk-qs';
      e.innerHTML = `<div class="mk-qq">?</div><div class="mk-qr"><div class="mk-qa"><svg viewBox="0 0 24 24"><rect x="5" y="11" width="14" height="10" rx="2"/><path d="M8 11V7a4 4 0 0 1 8 0v4"/></svg><b>${esc(o.a || 'private')}</b></div><i>→</i><div class="mk-qb"><svg viewBox="0 0 24 24"><circle cx="12" cy="12" r="9"/><path d="M3 12h18M12 3c3 3 3 15 0 18M12 3c-3 3-3 15 0 18"/></svg><b>${esc(o.b || 'public')}</b></div></div>`;
      tl.fromTo(e.querySelector('.mk-qq'), { scale: 0, rotation: -40 }, { scale: 1, rotation: 0, duration: .6, ease: 'back.out(1.8)', immediateRender: true }, t + .05);
      tl.to(e.querySelector('.mk-qq'), { rotation: 8, duration: .25, yoyo: true, repeat: 3, ease: 'sine.inOut' }, t + .7);
      const aa = o.aAt ?? t + .5, ba = o.bAt ?? aa + .6; pop(e.querySelector('.mk-qa'), aa, { y: 30 }); pop(e.querySelector('.mk-qr > i'), ba - .15, { y: 0 }); pop(e.querySelector('.mk-qb'), ba, { y: 30 }); },

    // a brokerage app: the ticker is typed, the quote and chart draw, BUY is tapped, the order fills
    broker: (o, e, t) => { e.className += ' mk-brk';
      const line = o.line || [20, 30, 28, 45, 60, 58, 80, 95], qa = o.quoteAt ?? t + .7, ba = o.buyAt ?? qa + .9;
      const pts = line.map((v, k) => `${(k / (line.length - 1) * 560).toFixed(0)},${(160 - v * 1.5).toFixed(0)}`).join(' ');
      e.innerHTML = `<div class="mk-ph2"><div class="mk-sr"><svg viewBox="0 0 24 24"><circle cx="11" cy="11" r="7"/><path d="M20 20l-4-4"/></svg><code></code></div>
        <div class="mk-qc"><div class="mk-qt2"><b>${esc(o.sym)}</b><span>${esc(o.name || '')}</span></div><div class="mk-qv"><b>${esc(o.price)}</b><em>${esc(o.chg || '')}</em></div><svg class="mk-sp2" viewBox="0 0 560 170"><polyline pathLength="1" points="${pts}"/></svg></div>
        <div class="mk-buy">${esc(o.btn || 'BUY')}</div><div class="mk-fill">${CK}<span>${esc(o.filled || 'order filled')}</span></div><div class="mk-tap"></div></div>`;
      tl.fromTo(e.querySelector('.mk-ph2'), { y: 300, opacity: 0, rotation: 6 }, { y: 0, opacity: 1, rotation: 0, duration: .6, ease: 'expo.out', immediateRender: true }, t);
      type(e.querySelector('.mk-sr code'), o.sym, t + .35, .08);
      tl.fromTo(e.querySelector('.mk-qc'), { y: 30, opacity: 0 }, { y: 0, opacity: 1, duration: .4, ease: 'expo.out', immediateRender: true }, qa);
      tl.fromTo(e.querySelector('.mk-sp2 polyline'), { strokeDashoffset: 1 }, { strokeDashoffset: 0, duration: .7, ease: 'power2.inOut', immediateRender: true }, qa + .1);
      pop(e.querySelector('.mk-buy'), qa + .25, { y: 20 });
      const tap = e.querySelector('.mk-tap'); tl.fromTo(tap, { scale: 0, opacity: 0 }, { scale: 1, opacity: .9, duration: .15, immediateRender: true }, ba); tl.to(tap, { scale: 2.2, opacity: 0, duration: .4 }, ba + .15);
      tl.fromTo(e.querySelector('.mk-buy'), { scale: 1 }, { scale: .92, duration: .1, yoyo: true, repeat: 1, immediateRender: false }, ba);
      pop(e.querySelector('.mk-fill'), ba + .3, { y: 20 }); },

    // an ownership pie: one small slice slides out as "you", the logo sits in the middle
    pie: (o, e, t) => { e.className += ' mk-pie';
      const R = 300, cx = 330, a1 = o.slice || 14, arc = (a0, a, r) => { const p = (x) => [cx + r * Math.cos((x - 90) * Math.PI / 180), cx + r * Math.sin((x - 90) * Math.PI / 180)]; const [x0, y0] = p(a0), [x1, y1] = p(a0 + a); return `M${cx} ${cx} L${x0.toFixed(1)} ${y0.toFixed(1)} A${r} ${r} 0 ${a > 180 ? 1 : 0} 1 ${x1.toFixed(1)} ${y1.toFixed(1)}Z`; };
      e.innerHTML = `<svg viewBox="0 0 660 660"><path class="mk-big" d="${arc(a1, 360 - a1 - .01, R)}"/><path class="mk-you" d="${arc(0, a1, R)}"/><circle cx="${cx}" cy="${cx}" r="120" class="mk-hole"/></svg><div class="mk-lg2">${logo(o)}</div><div class="mk-yl">${esc(o.you || 'you')}</div><div class="mk-pc2">${esc(o.cap || '')}</div>`;
      tl.fromTo(e.querySelector('svg'), { rotation: -120, scale: .4, opacity: 0 }, { rotation: 0, scale: 1, opacity: 1, duration: .8, ease: 'expo.out', immediateRender: true }, t);
      const ya = o.youAt ?? t + .8, la = o.logoAt ?? t + .4, m = (a1 / 2 - 90) * Math.PI / 180;
      tl.fromTo(e.querySelector('.mk-you'), { x: 0, y: 0 }, { x: Math.cos(m) * 70, y: Math.sin(m) * 70, duration: .5, ease: 'back.out(2)', immediateRender: true }, ya);
      pop(e.querySelector('.mk-yl'), ya + .15, { y: 20 }); slam(e.querySelector('.mk-lg2'), la, 1.6); if (o.cap) pop(e.querySelector('.mk-pc2'), o.capAt ?? ya + .4, { y: 20 }); },

    // a two-lane race: cars with logos drive, the lane sign flips to a second label
    race: (o, e, t) => { e.className += ' mk-trk'; const u = o.until ?? t + 2.5;
      e.innerHTML = `<div class="mk-sign"><span class="s1">${esc(o.s1)}</span><span class="s2">${esc(o.s2 || '')}</span></div><div class="mk-road">${o.cars.map((c) => `<div class="mk-lane"><div class="mk-car" style="--c:${c.c || '#4f7cff'}"><i>${logo(c)}</i><b>${esc(c.n)}</b></div></div>`).join('')}<div class="mk-dash"></div></div>`;
      pop(e.querySelector('.mk-sign'), t + .05, { y: -30 });
      const s1 = e.querySelector('.s1'), s2 = e.querySelector('.s2');
      if (o.s2) { const sa = o.switchAt ?? t + 1.2; vis(s2, sa); tl.fromTo(s2, { rotationX: 90 }, { rotationX: 0, duration: .4, ease: 'back.out(2)', immediateRender: false }, sa); tl.to(s1, { rotationX: -90, opacity: 0, duration: .25 }, sa - .1); } else vis(s2, 99);
      tl.fromTo(e.querySelector('.mk-dash'), { backgroundPositionX: 0 }, { backgroundPositionX: -1600, duration: u - t, ease: 'none', immediateRender: true }, t);
      e.querySelectorAll('.mk-car').forEach((c, k) => { const C = o.cars[k], x0 = C.x0 ?? 80 + k * 60, x1 = C.x1 ?? 360 + k * 60;
        tl.fromTo(c, { x: -700 }, { x: x0, duration: .7, ease: 'expo.out', immediateRender: true }, t + .1 + k * .1);
        tl.to(c, { x: x1, duration: Math.max(.3, u - t - .9), ease: 'sine.inOut' }, t + .8);
        tl.to(c, { y: -6, duration: .1, yoyo: true, repeat: 15, ease: 'sine.inOut' }, t + .8); }); },

    // a street sign drops onto a pole while two ticker tapes scroll
    street: (o, e, t) => { e.className += ' mk-wst';
      const tape = (o.tape || []).map((x) => `<span class="${x.up ? 'u' : x.dn ? 'd' : ''}">${esc(x.t)}</span>`).join('');
      e.innerHTML = `<div class="mk-pole"></div><div class="mk-ss"><b>${esc(o.sign || 'WALL ST')}</b></div><div class="mk-tp"><div class="mk-tr">${tape}${tape}</div></div><div class="mk-tp b"><div class="mk-tr">${tape}${tape}</div></div>`;
      tl.fromTo(e.querySelector('.mk-pole'), { scaleY: 0 }, { scaleY: 1, duration: .5, ease: 'expo.out', transformOrigin: '50% 100%', immediateRender: true }, t + .05);
      tl.fromTo(e.querySelector('.mk-ss'), { y: -600, rotation: -10 }, { y: 0, rotation: -3, duration: .7, ease: 'back.out(1.6)', immediateRender: true }, o.signAt ?? t + .2);
      e.querySelectorAll('.mk-tr').forEach((r, k) => tl.fromTo(r, { x: k ? -1400 : 0 }, { x: k ? 0 : -1400, duration: 6, ease: 'none', immediateRender: true }, t)); },
  };
  for (const k of Object.keys(pack)) { const f = pack[k]; pack[k] = (o, e, t) => { f(o, e, t); if (!e.dataset.maxh) e.dataset.maxh = o.maxH ?? H; }; }
  return pack;
});
