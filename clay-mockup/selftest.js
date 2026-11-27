(async () => {
  const q = (s) => document.querySelector(s), qa = (s) => [...document.querySelectorAll(s)];
  const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
  const click = (el) => { el.dispatchEvent(new PointerEvent('pointerdown', { bubbles: true })); el.click(); };
  const key = (el, k) => el.dispatchEvent(new KeyboardEvent('keydown', { key: k, bubbles: true }));
  const type = (el, v) => { el.value = v; el.dispatchEvent(new Event('input', { bubbles: true })); };
  const vis = (el) => !!el && el.getClientRects().length > 0 && getComputedStyle(el).visibility !== 'hidden';
  const hash = decodeURIComponent(location.hash.slice(1));

  if (hash.startsWith('shot=')) {
    const steps = hash.slice(5).split(',');
    for (const s of steps) {
      const [k, v] = s.split(':');
      if (k === 'tab') click(q('#t-' + v));
      else if (k === 'set') click(q(`.ctl [data-k=${v.split('=')[0]}] [data-v='${v.split('=')[1]}']`));
      else if (k === 'hc') q('.ctl [data-k=hc]').click();
      else if (k === 'act') click(q(`[data-act=${v}]`));
      else if (k === 'click') click(q(v));
      else if (k === 'taps') { const e = q('#empty'), r = e.getBoundingClientRect(); for (let i = 0; i < 3; i++) { const x = r.left + r.width * (.25 + i * .25), y = r.top + r.height * .3; e.dispatchEvent(new PointerEvent('pointermove', { bubbles: true, clientX: x - 40, clientY: y })); e.dispatchEvent(new PointerEvent('pointermove', { bubbles: true, clientX: x, clientY: y })); e.dispatchEvent(new PointerEvent('pointerdown', { bubbles: true, clientX: x, clientY: y })); await sleep(140); } }
      else if (k === 'wait') await sleep(+v);
      else if (k === 'sc') q(v).scrollTop = 1e5;
      else if (k === 'scroll') window.scrollTo(0, +v);
      else if (k === 'type') type(q('#msg'), v);
    }
    return;
  }
  if (hash.startsWith('eval=')) { await sleep(300); const pre = document.createElement('pre'); pre.id = 'selftest'; try { pre.textContent = String(eval(hash.slice(5))); } catch (e) { pre.textContent = 'ERR ' + e.message; } document.body.append(pre); return; }
  if (hash !== 'test') return;

  const out = [];
  const ok = (c, m) => out.push((c ? 'PASS ' : 'FAIL ') + m);
  try {
    const root = q('#clay');
    ok(root.style.getPropertyValue('--bg') === '#262421', 'ember canvas token applied');
    ok(vis(q('#p-pv')) && !vis(q('#p-st')), 'Preview tab shows first');
    ok(qa('#r-rec .row').length === 5 && qa('#r-pin .row').length === 1, `rail rows ${qa('#r-pin .row').length}+${qa('#r-rec .row').length}`);
    ok(q('#c-fl').textContent === 'Needs you' && q('#c-st').textContent === '3 bots · waiting for you', 'header shows pending approval: ' + q('#c-st').textContent);
    ok(qa('.col .who').length === 4 && qa('#bots .bb').length === 3, 'senders and bot chips rendered ' + qa('.col .who').length + '/' + qa('#bots .bb').length);
    ok(qa('svg.i').length > 12 && !q('i[data-i]'), 'icons replaced ' + qa('svg.i').length + ' ' + qa('i[data-i]').map(e=>e.dataset.i).join());

    const fails = [];
    for (const mode of ['ember', 'paper']) for (const acc of ['clay', 'sage', 'slate', 'ink']) for (const hc of [false, true]) {
      click(q(`.ctl [data-k=mode] [data-v=${mode}]`)); click(q(`.ctl [data-k=acc] [data-v=${acc}]`));
      const cb = q('.ctl [data-k=hc]'); if (cb.checked !== hc) cb.click();
      qa('#ct tr').forEach((tr) => { if (tr.textContent.includes('Fails')) fails.push(`${mode}/${acc}/${hc ? 'hc' : 'std'}: ${tr.textContent}`); });
      if (q('#ct').children.length !== 17) fails.push('table rows ' + q('#ct').children.length);
    }
    ok(!fails.length, 'contrast passes in all 16 combinations' + (fails.length ? ' -> ' + fails.join(' | ') : ''));
    const minRatio = {}; // report the weakest pair per combination for the record
    if (q('.ctl [data-k=hc]').checked) q('.ctl [data-k=hc]').click();
    click(q('[data-act=reset]'));
    ok(root.dataset.mode === 'ember' && root.dataset.snd === 'id' && q('.ctl [data-k=mode] [data-v=ember]').getAttribute('aria-pressed') === 'true', 'Reset restores defaults and controls');

    for (const s of ['dot', 'ini', 'id']) {
      click(q(`.ctl [data-k=snd] [data-v=${s}]`));
      const w = q('.col .who'), sel = { id: '.av', dot: '.dt', ini: '.in' }[s];
      ok(vis(w.querySelector(sel)) && qa('.av,.dt,.in').filter((e) => e.closest('.col') && vis(e)).every((e) => e.matches(sel)), 'sender style ' + s);
    }
    const r = q('#k-rad'); r.value = '16'; r.dispatchEvent(new Event('input', { bubbles: true }));
    ok(root.style.getPropertyValue('--r') === '16px' && q('[data-out=rad]').value === '16 px', 'corner slider syncs both copies');
    click(q(`.ctl [data-k=font] [data-v=sans]`));
    ok(getComputedStyle(q('.col .md')).fontFamily.includes('system-ui'), 'sans replies');
    click(q(`.ctl [data-k=font] [data-v=serif]`));
    ok(getComputedStyle(q('.col .md')).fontFamily.includes('Iowan'), 'serif replies');

    const m = q('#msg');
    ok(q('#b-send').disabled, 'send disabled when empty');
    type(m, '@all how does Clay handle code?');
    ok(!q('#b-send').disabled, 'send enabled with text');
    const before = qa("[data-tx='clay'] .bm").length;
    click(q('#b-send'));
    ok(qa("[data-tx='clay'] .hm").pop().textContent === '@all how does Clay handle code?' && m.value === '', 'human bubble posted');
    await sleep(1300);
    ok(!!q("[data-tx='clay'] .cur") && q('#b-send').getAttribute('aria-label') === 'Stop every bot (Esc)' && q('#c-st').textContent.includes('replying'), 'streaming caret, Stop button, replying status');
    ok(q("[data-tx='clay'] .bm:last-child .wl").textContent === 'Writing', 'working label switches to Writing');
    await sleep(9000);
    ok(qa("[data-tx='clay'] .bm").length === before + 3 && !q("[data-tx='clay'] .work") && !q("[data-tx='clay'] .cur"), '@all streams all three bots then settles');
    ok(q('#b-send').getAttribute('aria-label') === 'Send (↵)', 'send button restored');

    type(m, 'stop test'); click(q('#b-send')); await sleep(1500); key(root, 'Escape');
    ok(!q("[data-tx='clay'] .work") && q("[data-tx='clay'] .bm:last-child .note").textContent === 'Stopped.', 'Esc stops a stream');

    click(q("[data-tx='clay'] .apv [data-act=allow1]"));
    ok(q("[data-tx='clay'] .apv .res").textContent === 'Allowed once' && q('#c-fl').hidden, 'approval resolves and flag clears');
    await sleep(1500);
    ok(!!q('#wt [data-w]') && !!q("[data-tx='clay'] .apv .steps svg.ok"), 'allowed command runs and adds the worktree');

    click(q('#p-st [data-act=deny]')); ok(q('#p-st .apv .res').textContent === 'Denied' && !q('#p-st .apv .steps'), 'deny on the States card');

    click(q('[data-act=net]'));
    type(m, 'offline?');
    ok(vis(q('#ban')) && q('#b-send').disabled && q('#ban-h').textContent.includes('next try in 5 s.'), 'offline banner disables send');
    click(q('[data-act=trynow]')); await sleep(900);
    ok(!vis(q('#ban')) && !q('#b-send').disabled, 'Try now reconnects');
    type(m, '');

    click(q('#b-tm'));
    ok(vis(q('#m-th')) && document.activeElement === q('#m-th [role=menuitem]'), 'thread menu opens with focus');
    key(q('#m-th'), 'ArrowDown');
    ok(document.activeElement === qa('#m-th [role=menuitem]:not(:disabled)')[1], 'arrow keys skip disabled items');
    key(q('#m-th'), 'Escape');
    ok(!vis(q('#m-th')) && document.activeElement === q('#b-tm'), 'Escape closes menu and returns focus');
    click(q('[data-act=del]'));
    ok(vis(q('#dlg')) && document.activeElement === q('[data-act=dlgc]') && q('#dlg-h').textContent === 'Delete Clay theme review?', 'delete dialog opens on Cancel');
    key(q('#dlg'), 'Tab'); ok(document.activeElement === q('[data-act=dlgok]'), 'dialog traps Tab');
    key(q('#dlg'), 'Escape'); ok(!vis(q('#dlg')), 'Escape closes dialog');
    click(q('[data-act=del]')); click(q('[data-act=dlgok]'));
    ok(!q('[data-th=clay]') && q('#c-t').textContent !== 'Clay theme review', 'thread deleted');
    const undo = qa('.toast button').find((b) => b.textContent === 'Undo'); ok(!!undo, 'undo toast');
    click(undo);
    ok(!!q('[data-th=clay]') && q('#c-t').textContent === 'Clay theme review', 'undo restores thread');

    click(q('[data-th=bm]'));
    ok(vis(q("[data-tx='bm'] .errbox")) && !vis(q("[data-tx='clay']")), 'failed thread shows error box');
    click(q("[data-tx='bm'] [data-act=retry]")); await sleep(4000);
    ok(!q("[data-tx='bm'] .errbox") && q("[data-tx='bm'] .bm:last-child .md p").textContent.length > 20, 'Try again streams a reply');
    click(q('[data-th=lt]'));
    ok(!q('[data-th=lt]').classList.contains('un'), 'opening clears unread');

    click(q('#b-rp'));
    ok(vis(q('#rp')) && vis(q('#rp-d')), 'right panel opens on Dashboard');
    click(q('[data-f=working]'));
    ok(qa('#dash .row').length >= 1 && qa('#dash .sd').every((e) => e.dataset.s === 'working'), 'dashboard working filter');
    click(q('[data-f=done]')); ok(qa('#dash .row').length >= 1 && qa('#dash .sd').every((e) => e.dataset.s === 'done'), 'done filter'); click(q('[data-f=all]'));
    click(q('#rt-f')); ok(q('#fprev').textContent.includes('--bg') && qa('#tree .row').length === 7, 'files tab with live CSS preview');
    q('#rt-f').focus(); key(q('#rt-f'), 'ArrowRight'); ok(vis(q('#rp-w')) && document.activeElement === q('#rt-w'), 'panel tabs arrow keys');
    click(q('#b-rp')); ok(!vis(q('#rp')), 'right panel closes');

    click(q('.bb')); ok(vis(q('#pop-bot')) && q('#pb-h').textContent === 'Muck', 'bot settings opens');
    const pr = q('#pb-r'); pr.value = '1'; pr.dispatchEvent(new Event('input', { bubbles: true }));
    ok(q('[data-act=bot][data-b="0"] .ef').textContent === 'low · asks first' && q('#pb-ro').value === 'Low', 'reasoning slider updates chip');
    key(root, 'Escape'); ok(!vis(q('#pop-bot')), 'bot settings closes');

    click(q('#b-plus')); click(q('#m-plus [role=menuitem]'));
    ok(q('#atts .att') && q('#atts .att').textContent.includes('screenshot.png'), 'attachment chip');
    click(q('#atts [data-act=attx]')); ok(!q('#atts .att'), 'attachment removed');
    click(q('[data-act=tldr]')); ok(m.placeholder === 'TL;DR mode: short answers', 'TL;DR placeholder'); click(q('[data-act=tldr]'));
    click(q('[data-act=arch]')); ok(qa('#r-rec .row.arc').length === 2 && q('[data-act=arch]').textContent === 'Archived (2) · Hide', 'archived shows');
    click(q('[data-act=arch]'));

    click(q('[data-act=blank]'));
    ok(vis(q('#empty')) && q('#c-t').textContent === 'New thread', 'empty thread view');
    await sleep(200);
    const cv = q('#fld'); ok(cv.width > 200 && cv.height > 100, `field canvas sized ${cv.width}x${cv.height}`);
    const e = q('#empty'), er = e.getBoundingClientRect();
    e.dispatchEvent(new PointerEvent('pointermove', { bubbles: true, clientX: er.left + 50, clientY: er.top + 50 }));
    q('.ex [data-act=ex]').dispatchEvent(new PointerEvent('pointerdown', { bubbles: true, clientX: er.left + 200, clientY: er.top + 200 }));
    q('.ctl [data-k=rm]').click(); const px = cv.getContext('2d').getImageData(0, 0, cv.width, cv.height).data; let lit = 0; for (let i = 3; i < px.length; i += 4) if (px[i] > 0) lit++; q('.ctl [data-k=rm]').click();
    ok(lit > 500, 'field paints glyphs (still frame): ' + lit + ' lit pixels');
    click(q('.ex [data-act=ex]')); ok(m.value === '@all what would you change first?', 'example fills composer');
    click(q('#b-send')); await sleep(200);
    ok(vis(q("[data-tx^='n'] .hm")) && q('#c-t').textContent.startsWith('@all what'), 'first message turns the empty room into a thread');
    await sleep(9000);

    click(q('[data-act=gear]'));
    ok(vis(q('#settings')) && !vis(q('#cmp')) && qa('#skins .skin').length === 8, 'settings view with 8 skins');
    click(q('#settings [data-k=mode] [data-v=paper]'));
    ok(root.dataset.mode === 'paper' && q('.ctl [data-k=mode] [data-v=paper]').getAttribute('aria-pressed') === 'true', 'settings and toolbar stay in sync');
    ok(q('#settings [data-v=logo]').disabled, 'logo ripple is disabled');
    q('#settings [data-k=tex]').click(); ok(q('#fnote').textContent.startsWith('The field is off'), 'field toggle');
    q('#settings [data-k=tex]').click();
    click(q('#settings [data-k=shape] [data-v=circle]')); ok(q('#fnote').textContent.includes('circles'), 'ripple shape');
    click(q('[data-act=moon]')); ok(root.dataset.mode === 'ember', 'moon toggles mode');

    click(q('#t-st')); ok(vis(q('#p-st')) && qa('#bmx .btn').length === 20 && qa('#sp-rows .row').length === 8, 'States sheet');
    click(q('#t-tk'));
    ok(q('#css').textContent.includes(":root[data-deck-theme='clay'] {") && q('#css').textContent.includes('--deck-font-reading'), 'CSS export');
    click(q('[data-act=exp]'));
    ok(window.__staged && window.__staged.length <= 4000 && window.__staged.includes('--deck-accent') && q('#exp-s').textContent.startsWith('Asked Deck'), 'CSS staged via discuss: ' + (window.__staged || '').length + ' chars');
    q('#t-tk').focus(); key(q('#t-tk'), 'ArrowLeft'); ok(vis(q('#p-st')), 'top tabs arrow keys');
    click(q('#t-pv'));

    q('.ctl [data-k=rm]').click();
    ok(root.hasAttribute('data-rm') && getComputedStyle(q('.sd[data-s=working]') || q('.dots i')).animationName === 'none', 'reduce motion stops animation');
    click(q('[data-act=stream]')); ok(!q("[data-tx='clay'] .work") && q('#b-send').getAttribute('aria-label') === 'Send (↵)', 'reduced motion shows replies at once');
    q('.ctl [data-k=rm]').click();

    const text = document.body.innerText;
    ok(!/NaN|undefined|Infinity|\[object/.test(text), 'no NaN/undefined/[object] in text');
    ok(!qa('#clay button:not([disabled])').some((b) => !b.dataset.act && !b.dataset.v && !b.dataset.th && !b.dataset.f && b.getAttribute('role') !== 'tab' && !b.onclick), 'every enabled button is wired');
  } catch (err) { out.push('FAIL exception ' + err.message + ' ' + (err.stack || '').split('\n')[1]); }
  out.push('ERRORS ' + JSON.stringify(window.__errs));
  const pre = document.createElement('pre'); pre.id = 'selftest'; pre.textContent = out.join('\n'); document.body.append(pre);
  document.title = 'DONE';
})();
