/* wrnty tools — calendar arithmetic shared by the warranty checker and the
   claim-letter generator. Pure functions, no DOM: runs in the browser (as
   window.WrntyDates) and in node (module.exports) so it can be tested.

   Every date is a UTC midnight Date built from a calendar day. Local-time
   Dates shift by an hour across daylight-saving changes and turn "days left"
   into 29.958; UTC days are exactly 86 400 000 ms apart. */
(function (root, factory) {
  const api = factory();
  if (typeof module === 'object' && module.exports) module.exports = api;
  else root.WrntyDates = api;
})(typeof self !== 'undefined' ? self : this, function () {
  'use strict';

  const DAY = 86400000;

  // "2026-03-14" → Date (UTC midnight), or null if it isn't a real calendar day.
  function parseISODate(value) {
    const m = /^(\d{4})-(\d{2})-(\d{2})$/.exec(String(value || '').trim());
    if (!m) return null;
    const y = +m[1], mo = +m[2], d = +m[3];
    if (mo < 1 || mo > 12 || d < 1 || d > daysInMonth(y, mo - 1)) return null;
    return new Date(Date.UTC(y, mo - 1, d));
  }

  function toISODate(date) {
    return date.toISOString().slice(0, 10);
  }

  // Today as a calendar day in the viewer's own time zone.
  function today(now) {
    const n = now || new Date();
    return new Date(Date.UTC(n.getFullYear(), n.getMonth(), n.getDate()));
  }

  function daysInMonth(year, monthIndex) {
    return new Date(Date.UTC(year, monthIndex + 1, 0)).getUTCDate();
  }

  // Calendar months, clamped to the end of a shorter month:
  // 31 January + 1 month = 28 (or 29) February, never 3 March.
  function addMonths(date, months) {
    const y = date.getUTCFullYear(), m = date.getUTCMonth(), d = date.getUTCDate();
    const total = m + months;
    const ty = y + Math.floor(total / 12);
    const tm = ((total % 12) + 12) % 12;
    return new Date(Date.UTC(ty, tm, Math.min(d, daysInMonth(ty, tm))));
  }

  function addDays(date, days) {
    return new Date(date.getTime() + days * DAY);
  }

  // Whole days from a to b (positive when b is later).
  function diffDays(a, b) {
    return Math.round((b.getTime() - a.getTime()) / DAY);
  }

  function formatDate(date, locale) {
    return new Intl.DateTimeFormat(locale || undefined, {
      day: 'numeric', month: 'long', year: 'numeric', timeZone: 'UTC'
    }).format(date);
  }

  // A warranty of `months` starting on `start`, seen from `now`.
  // `end` is the anniversary — the date most terms are written against.
  // Some terms count the day before as the last covered day, so `safeEnd`
  // is the date to claim by if you want no argument about it.
  function warrantyStatus(start, months, now) {
    const end = addMonths(start, months);
    const safeEnd = addDays(end, -1);
    const daysLeft = diffDays(now, end);
    let state;
    if (diffDays(now, start) > 0) state = 'future';
    else if (daysLeft < 0) state = 'expired';
    else if (daysLeft <= 60) state = 'ending';
    else state = 'active';
    return { start, end, safeEnd, daysLeft, state };
  }

  // The statutory dates that run from delivery, by jurisdiction. Each one is a
  // separate right against the seller and has nothing to do with the
  // manufacturer's warranty. Sources are cited on the pages that use this.
  //   eu      Directive (EU) 2019/771 arts 10–11 — the EU-wide minimum.
  //   uk-ewn  Consumer Rights Act 2015 ss 19(14), 22 + Limitation Act 1980 s 5
  //           (England & Wales) / Limitation (NI) Order 1989 art 4.
  //   uk-sct  Same Act + Prescription and Limitation (Scotland) Act 1973 s 6.
  function legalMilestones(region, delivery) {
    switch (region) {
      case 'eu':
        return [
          { key: 'euPresumption', date: addDays(addMonths(delivery, 12), -1) },
          { key: 'euGuarantee', date: addDays(addMonths(delivery, 24), -1) }
        ];
      case 'uk-ewn':
      case 'uk-sct':
        return [
          // s 22(3): 30 days beginning with the first day after delivery.
          { key: 'ukReject', date: addDays(delivery, 30) },
          // s 19(14): six months beginning with the day of delivery.
          { key: 'ukPresumption', date: addDays(addMonths(delivery, 6), -1) },
          { key: region === 'uk-sct' ? 'ukLimitSct' : 'ukLimitEwn',
            date: addMonths(delivery, region === 'uk-sct' ? 60 : 72) }
        ];
      default:
        return [];
    }
  }

  return {
    parseISODate, toISODate, today, daysInMonth, addMonths, addDays,
    diffDays, formatDate, warrantyStatus, legalMilestones
  };
});
