/* wrnty tools — warranty / faulty-goods claim letter generator.
   Builds the letter from the form in the browser; nothing is sent anywhere.

   Every word of the letter is in LETTER below and every UI message in UI, so a
   locale file can replace them later (#30). The legal references are only
   used in the variant whose law they belong to:
     maker     the maker's own warranty — a contract, no statute cited
     eu        Directive (EU) 2019/771 arts 10, 11, 13, 14, 16
     uk        Consumer Rights Act 2015 ss 9, 19(14), 20, 22, 23, 24        */
(function (root, factory) {
  const api = factory(root.WrntyDates || (typeof require === 'function' ? require('./dates.js') : null));
  if (typeof module === 'object' && module.exports) module.exports = api;
  else root.WrntyLetter = api;
})(typeof self !== 'undefined' ? self : this, function (D) {
  'use strict';

  const LETTER = {
    to: 'To: {recipient}',
    dear: 'Dear Sir or Madam,',
    close: 'Yours faithfully,',
    subject: {
      maker: 'Subject: Warranty claim — {product}',
      eu: 'Subject: Faulty goods — claim under the legal guarantee — {product}',
      uk: 'Subject: Faulty goods — claim under the Consumer Rights Act 2015 — {product}'
    },
    modelLine: ' ({model})',
    refLine: ' (order or receipt reference: {ref})',
    bought: {
      maker: 'On {date} I bought this product: {product}{model}{ref}. It is covered by your {length}warranty, which is still in force.',
      eu: 'On {date} I bought the following from you: {product}{model}{ref}.',
      uk: 'On {date} I bought the following from you: {product}{model}{ref}.'
    },
    warrantyLength: '{length} ',
    fault: {
      maker: 'It has developed the following fault: {fault}',
      eu: 'The goods do not conform to the contract. The fault is: {fault}',
      uk: 'The goods are not of satisfactory quality, as section 9 of the Consumer Rights Act 2015 requires. The fault is: {fault}'
    },
    noticed: 'I first noticed this on {date}.',
    normalUse: 'I have used it normally and as the instructions describe.',
    basis: {
      eu: 'As the seller, you are liable for any lack of conformity that existed when the goods were delivered and becomes apparent within two years of delivery (Article 10 of Directive (EU) 2019/771{country}).',
      euCountry: ', as implemented in the law of {country}',
      euPresumed: 'Because the fault became apparent within one year of delivery, it is presumed to have existed at delivery unless you prove otherwise (Article 11).',
      ukPresumed: 'Because the fault appeared within six months of delivery, the goods are taken not to have conformed to the contract on the day they were delivered (section 19(14)).'
    },
    ask: {
      makerRepair: 'Under the terms of your warranty, I ask you to repair it free of charge.',
      makerReplacement: 'Under the terms of your warranty, I ask you to replace it with the same or an equivalent model.',
      makerRefund: 'Under the terms of your warranty, I ask you to refund the purchase price — or, if your terms do not provide for a refund, to repair or replace it free of charge.',
      euRepair: 'I ask you to repair the goods free of charge, within a reasonable time and without significant inconvenience to me (Articles 13(2) and 14).',
      euReplacement: 'I ask you to replace the goods free of charge, within a reasonable time and without significant inconvenience to me (Articles 13(2) and 14).',
      euRefundAfterAttempt: 'You have already tried to bring the goods into conformity and the fault has appeared again. I am therefore terminating the contract (Articles 13(4)(b) and 16) and ask you to reimburse the full price I paid. I will return the goods at your expense on receipt of your instructions.',
      euRefundFirst: 'I ask you to repair or replace the goods free of charge, within a reasonable time and without significant inconvenience to me (Articles 13(2) and 14). If you refuse, or do not do so within a reasonable time, I will terminate the contract and claim a full refund (Articles 13(4) and 16).',
      ukReject: 'I am exercising my short-term right to reject the goods (section 22) and ask for a full refund (section 20). Please tell me how you would like the goods returned; the cost of returning them is yours.',
      ukRepair: 'I require you to repair the goods under section 23, within a reasonable time and without significant inconvenience to me, and at your cost.',
      ukReplacement: 'I require you to replace the goods under section 23, within a reasonable time and without significant inconvenience to me, and at your cost.',
      ukFinalReject: 'You have already repaired or replaced the goods once and they still do not conform to the contract. I am therefore exercising my final right to reject under section 24 and ask for a refund.',
      ukRefundFirst: 'I require you to repair or replace the goods under section 23, within a reasonable time and without significant inconvenience to me, and at your cost. If that does not put the fault right, I will exercise my final right to reject under section 24 and ask for a refund.'
    },
    enclose: {
      maker: 'I enclose a copy of my proof of purchase. Please tell me how you would like the product sent or inspected, and confirm the next steps within 14 days of this letter.',
      seller: 'I enclose a copy of my proof of purchase. Please reply within 14 days of this letter to confirm how you will put this right.'
    },
    makerRights: 'This claim is in addition to, and does not affect, any rights I have against the seller under consumer law.'
  };

  const UI = {
    errors: {
      name: 'Enter your name — it goes at the top and the bottom of the letter.',
      recipient: 'Enter who the letter is to — the shop or the manufacturer.',
      product: 'Enter what you bought, for example “Bosch washing machine”.',
      purchased: 'Enter the date you bought it or it was delivered.',
      purchasedInvalid: 'That is not a real date. Use the date picker, or write it as YYYY-MM-DD.',
      purchasedFuture: 'The purchase date can’t be in the future.',
      noticedInvalid: 'That is not a real date. Use the date picker, or leave it empty.',
      fault: 'Describe the fault in a sentence or two — what it does, or doesn’t do.'
    },
    summaryTitle: 'Fix these to write the letter:',
    copied: 'Copied — paste it into an email or a document.',
    copyFailed: 'Your browser blocked copying. Select the letter text and copy it by hand.',
    notes: {
      euOverTwo: 'This is more than two years after the purchase date. Two years is the EU minimum; some countries give longer. Check the rules in your country before you send this.',
      euRefundFirst: 'Under EU rules a refund normally comes after a repair or replacement has failed, been refused, or not been done in reasonable time — or when the fault is serious. So this letter asks for a repair or replacement first and says you will claim a refund if that fails. If the fault is serious enough to justify an immediate refund, say so in the letter in your own words.',
      euMinor: 'A refund (ending the contract) is not available for a minor fault under EU rules — only a repair, replacement or price cut.',
      ukRefundFirst: 'After the first 30 days, the Consumer Rights Act gives the retailer one chance to repair or replace before you can reject for a refund. So this letter asks for a repair or replacement first and says you will reject the goods if that fails.',
      ukDeduction: 'If you reject the goods more than six months after delivery, the retailer may take a deduction from the refund for the use you have had (section 24(8)–(10)).',
      ukAfterSix: 'More than six months after delivery, the retailer can ask you to show the fault was there at delivery — for example with a repairer’s report.',
      ukOverFive: 'This is more than five years after the purchase date. In Scotland the claim may already be time-barred after five years; in England, Wales and Northern Ireland the limit for a court claim is six years. Get advice before relying on this letter.',
      ukReject: 'You are within 30 days of the purchase date, so this letter uses the short-term right to reject. The 30 days run from delivery — if it was delivered later than you bought it, you may have a little longer.',
      makerTerms: 'Read the warranty terms before you send this: they usually say how to make a claim (an online form, a phone line, a specific address) and what they cover. A letter like this is most useful when the first contact goes nowhere.'
    }
  };

  const t = (s, vars) => String(s).replace(/\{(\w+)\}/g, (_, k) => (vars && vars[k] != null ? vars[k] : ''));
  const sentence = s => {
    const v = String(s).trim().replace(/\s+/g, ' ');
    return /[.!?…]$/.test(v) ? v : v + '.';
  };

  // input: plain object from the form. Returns { text, notes }.
  function buildLetter(input, now, locale) {
    const v = input;
    const kind = v.kind;                 // 'maker' | 'eu' | 'uk'
    const remedy = v.remedy;             // 'repair' | 'replacement' | 'refund'
    const bought = D.parseISODate(v.purchased);
    const noticed = v.noticed ? D.parseISODate(v.noticed) : null;
    // A letter to a UK or EU seller reads day-month-year even from a US browser.
    const dateLocale = kind !== 'maker' && /^en(-US)?$/i.test(locale || '') ? 'en-GB' : locale;
    const fmt = d => D.formatDate(d, dateLocale);
    const days = D.diffDays(bought, now);
    const notes = [];
    const vars = {
      recipient: v.recipient.trim(),
      product: v.product.trim(),
      model: v.model && v.model.trim() ? t(LETTER.modelLine, { model: v.model.trim() }) : '',
      ref: v.ref && v.ref.trim() ? t(LETTER.refLine, { ref: v.ref.trim() }) : '',
      date: fmt(bought),
      length: v.length && v.length.trim() ? t(LETTER.warrantyLength, { length: v.length.trim() }) : '',
      fault: sentence(v.fault)
    };

    const header = [v.name.trim()];
    if (v.address && v.address.trim()) header.push(v.address.trim());
    const paras = [header.join('\n'), fmt(now), t(LETTER.to, vars), t(LETTER.subject[kind], vars), LETTER.dear];

    paras.push(t(LETTER.bought[kind], vars));
    let faultPara = t(LETTER.fault[kind], vars);
    if (noticed) faultPara += ' ' + t(LETTER.noticed, { date: fmt(noticed) });
    faultPara += ' ' + LETTER.normalUse;
    paras.push(faultPara);

    if (kind === 'maker') {
      paras.push(LETTER.ask['maker' + cap(remedy)]);
      paras.push(LETTER.enclose.maker);
      paras.push(LETTER.makerRights);
      notes.push(UI.notes.makerTerms);
    } else if (kind === 'eu') {
      let basis = t(LETTER.basis.eu, {
        country: v.country && v.country.trim() ? t(LETTER.basis.euCountry, { country: v.country.trim() }) : ''
      });
      // The presumption runs one year from delivery (art 11); judge it by when
      // the fault showed up if we know, else by today.
      const shownAt = noticed || now;
      if (D.diffDays(shownAt, D.addMonths(bought, 12)) > 0) basis += ' ' + LETTER.basis.euPresumed;
      paras.push(basis);
      if (remedy === 'refund') {
        paras.push(v.priorAttempt ? LETTER.ask.euRefundAfterAttempt : LETTER.ask.euRefundFirst);
        if (!v.priorAttempt) notes.push(UI.notes.euRefundFirst);
        notes.push(UI.notes.euMinor);
      } else {
        paras.push(LETTER.ask['eu' + cap(remedy)]);
      }
      paras.push(LETTER.enclose.seller);
      if (D.diffDays(now, D.addMonths(bought, 24)) <= 0) notes.unshift(UI.notes.euOverTwo);
    } else {
      const shownAt = noticed || now;
      // s 19(14): six months beginning with the day of delivery.
      const withinSix = D.diffDays(shownAt, D.addMonths(bought, 6)) > 0;
      if (withinSix) paras.push(LETTER.basis.ukPresumed);
      // s 22(3): 30 days beginning with the first day after delivery.
      const withinThirty = days <= 30;
      if (remedy === 'refund') {
        if (withinThirty) { paras.push(LETTER.ask.ukReject); notes.push(UI.notes.ukReject); }
        else if (v.priorAttempt) {
          paras.push(LETTER.ask.ukFinalReject);
          if (D.diffDays(now, D.addMonths(bought, 6)) <= 0) notes.push(UI.notes.ukDeduction);
        } else { paras.push(LETTER.ask.ukRefundFirst); notes.push(UI.notes.ukRefundFirst); }
      } else {
        paras.push(LETTER.ask['uk' + cap(remedy)]);
      }
      if (!withinSix) notes.push(UI.notes.ukAfterSix);
      paras.push(LETTER.enclose.seller);
      if (D.diffDays(now, D.addMonths(bought, 60)) <= 0) notes.unshift(UI.notes.ukOverFive);
    }

    paras.push(LETTER.close + '\n\n' + v.name.trim());
    return { text: paras.join('\n\n'), notes };
  }

  function cap(s) { return s.charAt(0).toUpperCase() + s.slice(1); }

  // -- DOM wiring (skipped under node) --------------------------------------
  if (typeof document !== 'undefined') {
    document.addEventListener('DOMContentLoaded', () => wire(document.getElementById('letter-form')));
  }

  function wire(form) {
    if (!form) return;
    // form.elements for the named controls; the warranty-length input is read
    // by id, because form.elements.length is the number of controls.
    const el = form.elements;
    const summary = document.getElementById('letter-errors');
    const outWrap = document.getElementById('letter-output');
    const out = document.getElementById('letter-text');
    const notesBox = document.getElementById('letter-notes');
    const status = document.getElementById('copy-status');
    const locale = navigator.language || document.documentElement.lang || 'en';
    const esc = s => String(s).replace(/[&<>"]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));

    // Show only the fields that belong to the chosen kind of letter.
    function syncKind() {
      const kind = el.kind.value;
      form.querySelectorAll('[data-show-for]').forEach(node => {
        node.hidden = !node.dataset.showFor.split(' ').includes(kind);
      });
      const lbl = document.getElementById('recipient-label');
      lbl.textContent = lbl.dataset[kind === 'maker' ? 'maker' : 'seller'];
    }
    form.querySelectorAll('input[name="kind"]').forEach(r => r.addEventListener('change', syncKind));
    syncKind();

    function setError(input, message) {
      const err = document.getElementById(input.id + '-error');
      if (message) input.setAttribute('aria-invalid', 'true');
      else input.removeAttribute('aria-invalid');
      err.textContent = message || '';
      err.hidden = !message;
    }

    function validate() {
      const now = D.today();
      const errors = [];
      const need = (input, msg) => { if (!input.value.trim()) errors.push([input, msg]); };
      need(el.name, UI.errors.name);
      need(el.recipient, UI.errors.recipient);
      need(el.product, UI.errors.product);
      if (!el.purchased.value.trim()) errors.push([el.purchased, UI.errors.purchased]);
      else {
        const d = D.parseISODate(el.purchased.value);
        if (!d) errors.push([el.purchased, UI.errors.purchasedInvalid]);
        else if (D.diffDays(now, d) > 0) errors.push([el.purchased, UI.errors.purchasedFuture]);
      }
      if (el.noticed.value.trim() && !D.parseISODate(el.noticed.value)) errors.push([el.noticed, UI.errors.noticedInvalid]);
      need(el.fault, UI.errors.fault);
      [el.name, el.recipient, el.product, el.purchased, el.noticed, el.fault]
        .forEach(f => setError(f, (errors.find(e => e[0] === f) || [])[1]));
      return errors;
    }

    form.addEventListener('submit', e => {
      e.preventDefault();
      const errors = validate();
      if (errors.length) {
        summary.innerHTML = '<h2>' + esc(UI.summaryTitle) + '</h2><ul>' +
          errors.map(([f, m]) => '<li><a href="#' + f.id + '">' + esc(m) + '</a></li>').join('') + '</ul>';
        summary.hidden = false;
        summary.focus();
        return;
      }
      summary.hidden = true;
      const { text, notes } = buildLetter({
        kind: el.kind.value, remedy: el.remedy.value,
        name: el.name.value, address: el.address.value, recipient: el.recipient.value,
        product: el.product.value, model: el.model.value, ref: el.ref.value,
        purchased: el.purchased.value, noticed: el.noticed.value, fault: el.fault.value,
        length: document.getElementById('length').value, country: el.country.value,
        priorAttempt: el.priorAttempt.checked && el.kind.value !== 'maker'
      }, D.today(), locale);
      out.textContent = text;
      notesBox.innerHTML = notes.map(n => '<p>' + esc(n) + '</p>').join('');
      status.textContent = '';
      outWrap.hidden = false;
      document.getElementById('letter-heading').focus();
    });

    [el.name, el.recipient, el.product, el.purchased, el.noticed, el.fault].forEach(f =>
      f.addEventListener('input', () => { if (f.getAttribute('aria-invalid') === 'true') validate(); }));

    document.getElementById('copy-letter').addEventListener('click', async () => {
      try {
        await navigator.clipboard.writeText(out.textContent);
        status.textContent = UI.copied;
      } catch (_) {
        status.textContent = UI.copyFailed;
        const range = document.createRange();
        range.selectNodeContents(out);
        const sel = window.getSelection();
        sel.removeAllRanges();
        sel.addRange(range);
      }
    });
  }

  return { buildLetter, LETTER, UI };
});
