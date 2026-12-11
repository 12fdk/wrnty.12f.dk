/* wrnty tools — "Is it still under warranty?"
   Everything runs here in the browser; nothing is sent anywhere.
   UI strings live in STRINGS so a locale file can replace them later (#30). */
(function () {
  'use strict';
  const D = window.WrntyDates;

  const STRINGS = {
    errDateMissing: 'Enter the date you bought it or it was delivered.',
    errDateInvalid: 'That is not a real date. Use the date picker, or write it as YYYY-MM-DD.',
    errLengthMissing: 'Enter how long the warranty lasts, for example 1 year or 24 months.',
    errLengthRange: 'Enter a length between 1 month and 50 years.',
    summaryTitle: 'Fix these to see the result:',
    verdictActive: 'Yes — still under warranty.',
    verdictEnding: 'Yes, but not for long — the warranty ends soon.',
    verdictExpired: 'No — the warranty has ended.',
    verdictFuture: 'That date is in the future — the warranty has not started yet.',
    daysLeft: { one: '{n} day left', other: '{n} days left' },
    daysAgo: { one: 'ended {n} day ago', other: 'ended {n} days ago' },
    daysUntilStart: { one: 'starts in {n} day', other: 'starts in {n} days' },
    endsToday: 'ends today',
    factCoveredUntil: 'Covered until',
    factClaimBy: 'Safest to claim by',
    factStatus: 'Status',
    activeBody: 'If it breaks before {end}, claim under the warranty — the maker or whoever issued it. Keep the receipt with the product details; most claims ask for proof of purchase.',
    endingBody: 'If anything is already wrong with it — a noise, a flicker, a battery that drains fast — report it before {end}. A fault reported in time is usually handled even if the repair happens later; check the terms.',
    expiredBody: 'The {length} warranty ran out on {end}. That is not always the end of the road: in many countries you also have rights against the seller that run on a separate clock — see below.',
    futureBody: 'Check the date. If it is right, the cover runs until {end}.',
    safeNote: 'Terms differ on whether the anniversary itself is the last covered day or the day after it. Claim by {safe} and the question never comes up.',
    legalHeading: 'Your rights against the seller (separate from the warranty)',
    legalNoRegion: 'Choose where you bought it to see the separate legal-guarantee dates that may apply.',
    legal: {
      euPresumption: '<strong>Until {date}</strong>: a fault that shows up is presumed to have been there at delivery — the seller has to prove otherwise. Some EU countries extend this to two years.',
      euGuarantee: '<strong>Until {date}</strong>: the EU minimum legal guarantee. The seller must put right a fault that existed at delivery and shows up within two years — repair or replacement first, then a price cut or refund. Several countries give longer.',
      ukReject: '<strong>Until {date}</strong>: the short-term right to reject — return faulty goods for a full refund (30 days from delivery).',
      ukPresumption: '<strong>Until {date}</strong>: a fault is presumed to have been there at delivery, so the retailer has to prove it wasn’t. After this, you may need to show it was (for example with an independent report).',
      ukLimitEwn: '<strong>Until {date}</strong>: the general time limit for a court claim for breach of contract in England, Wales and Northern Ireland (six years). It is a limit on suing, not a promise that goods last six years — they must be reasonably durable for what they are.',
      ukLimitSct: '<strong>Until {date}</strong>: in Scotland, the obligation is extinguished after five years without a claim. It is a limit, not a promise that goods last five years — they must be reasonably durable for what they are.'
    },
    legalUs: 'In the US there is no general federal minimum warranty. The Magnuson–Moss Warranty Act sets rules for written warranties, and implied warranties come from state law, so the time limits depend on your state.',
    legalOther: 'Many countries give you a statutory right against the seller for goods that were faulty when sold, on top of any warranty. Ask your national consumer body what applies where you live.',
    legalPast: '(passed)',
    lengthYears: { one: '{n}-year', other: '{n}-year' },
    lengthMonths: { one: '{n}-month', other: '{n}-month' }
  };

  const lang = document.documentElement.lang || 'en';
  const locale = navigator.language || lang;
  const plural = new Intl.PluralRules(lang);
  const t = (s, vars) => String(s).replace(/\{(\w+)\}/g, (_, k) => (vars && k in vars ? vars[k] : ''));
  const tp = (forms, n) => t(forms[plural.select(n)] || forms.other, { n: n.toLocaleString(locale) });
  const fmt = d => D.formatDate(d, locale);
  const esc = s => String(s).replace(/[&<>"]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));

  const form = document.getElementById('checker-form');
  if (!form) return;
  const out = document.getElementById('checker-result');
  const summary = document.getElementById('checker-errors');
  const fields = {
    // By id, not form.elements: form.elements.length is the control count.
    date: document.getElementById('purchased'),
    length: document.getElementById('length'),
    unit: document.getElementById('unit'),
    region: document.getElementById('region')
  };

  function setError(input, message) {
    const err = document.getElementById(input.id + '-error');
    if (message) {
      input.setAttribute('aria-invalid', 'true');
      err.textContent = message;
      err.hidden = false;
    } else {
      input.removeAttribute('aria-invalid');
      err.textContent = '';
      err.hidden = true;
    }
  }

  function validate() {
    const errors = [];
    const start = D.parseISODate(fields.date.value);
    if (!fields.date.value.trim()) errors.push([fields.date, STRINGS.errDateMissing]);
    else if (!start) errors.push([fields.date, STRINGS.errDateInvalid]);

    const raw = fields.length.value.trim();
    const n = Number(raw);
    const months = fields.unit.value === 'years' ? n * 12 : n;
    if (!raw) errors.push([fields.length, STRINGS.errLengthMissing]);
    else if (!Number.isInteger(n) || months < 1 || months > 600) errors.push([fields.length, STRINGS.errLengthRange]);

    [fields.date, fields.length].forEach(f => setError(f, (errors.find(e => e[0] === f) || [])[1]));
    return { errors, start, n, months };
  }

  function showSummary(errors) {
    if (!errors.length) { summary.hidden = true; summary.innerHTML = ''; return; }
    summary.innerHTML = '<h2>' + esc(STRINGS.summaryTitle) + '</h2><ul>' +
      errors.map(([f, m]) => '<li><a href="#' + f.id + '">' + esc(m) + '</a></li>').join('') + '</ul>';
    summary.hidden = false;
    summary.focus();
  }

  function render(start, n, months) {
    const now = D.today();
    const s = D.warrantyStatus(start, months, now);
    const lengthLabel = tp(fields.unit.value === 'years' ? STRINGS.lengthYears : STRINGS.lengthMonths, n);
    const vars = { end: fmt(s.end), safe: fmt(s.safeEnd), length: lengthLabel };

    let status, body;
    if (s.state === 'future') {
      status = tp(STRINGS.daysUntilStart, -D.diffDays(now, start));
      body = STRINGS.futureBody;
    } else if (s.state === 'expired') {
      status = tp(STRINGS.daysAgo, -s.daysLeft);
      body = STRINGS.expiredBody;
    } else {
      status = s.daysLeft === 0 ? STRINGS.endsToday : tp(STRINGS.daysLeft, s.daysLeft);
      body = s.state === 'ending' ? STRINGS.endingBody : STRINGS.activeBody;
    }
    const verdict = { active: STRINGS.verdictActive, ending: STRINGS.verdictEnding,
      expired: STRINGS.verdictExpired, future: STRINGS.verdictFuture }[s.state];

    let html = '<p class="result-verdict"><span class="state-dot" aria-hidden="true"></span>' + esc(verdict) + '</p>' +
      '<dl class="result-facts">' +
      '<div class="result-fact"><dt>' + esc(STRINGS.factCoveredUntil) + '</dt><dd>' + esc(vars.end) + '</dd></div>' +
      '<div class="result-fact"><dt>' + esc(STRINGS.factStatus) + '</dt><dd>' + esc(status) + '</dd></div>' +
      '<div class="result-fact"><dt>' + esc(STRINGS.factClaimBy) + '</dt><dd>' + esc(vars.safe) + '</dd></div>' +
      '</dl>' +
      '<p>' + esc(t(body, vars)) + '</p>' +
      '<p class="result-note">' + esc(t(STRINGS.safeNote, vars)) + '</p>';

    const region = fields.region.value;
    html += '<h3>' + esc(STRINGS.legalHeading) + '</h3>';
    const milestones = D.legalMilestones(region, start);
    if (milestones.length) {
      html += '<ul class="timeline">' + milestones.map(m => {
        const past = D.diffDays(now, m.date) < 0;
        return '<li' + (past ? ' class="is-past"' : '') + '><span>' +
          t(STRINGS.legal[m.key], { date: esc(fmt(m.date)) }) +
          (past ? ' <em>' + esc(STRINGS.legalPast) + '</em>' : '') + '</span></li>';
      }).join('') + '</ul>';
    } else if (region === 'us') {
      html += '<p>' + esc(STRINGS.legalUs) + '</p>';
    } else if (region === 'other') {
      html += '<p>' + esc(STRINGS.legalOther) + '</p>';
    } else {
      html += '<p>' + esc(STRINGS.legalNoRegion) + '</p>';
    }

    out.className = 'result result--' + s.state;
    out.innerHTML = html;
  }

  form.addEventListener('submit', e => {
    e.preventDefault();
    const { errors, start, n, months } = validate();
    showSummary(errors);
    if (errors.length) { out.innerHTML = ''; return; }
    render(start, n, months);
  });

  // Re-validate a field as soon as it is fixed, not on every keystroke before.
  [fields.date, fields.length].forEach(f => f.addEventListener('input', () => {
    if (f.getAttribute('aria-invalid') === 'true') validate();
  }));

})();
