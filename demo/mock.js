// Demo mode: the real panel talks to a small local Python server. Here there is no server:
// this file answers the page's requests with the invented data in data.js and stops the clock
// at the moment that data was "written", so the demo always looks the same.
(function () {
  'use strict';
  const D = window.DEMO_DATA;

  // 1. Clock: starts at D.ora and then runs normally (the panel shows the time and relative ages).
  const RealDate = Date;
  const start = RealDate.now();
  const now = () => D.ora + (RealDate.now() - start);
  class DemoDate extends RealDate {
    constructor(...a) { if (a.length) super(...a); else super(now()); }
    static now() { return now(); }
  }
  window.Date = DemoDate;

  // 2. Fake backend.
  const reply = (body, status = 200) => Promise.resolve(new Response(
    body === null ? null : JSON.stringify(body),
    { status, headers: { 'Content-Type': 'application/json; charset=utf-8' } }));
  const chat = { microfono: 'Off', testo: '' };
  const DETTATO = 'Draft the Christmas post with the photo of the red bike and send it for approval.';

  function fakeChat(q) {
    const azione = q.get('azione') || 'leggi';
    if (azione === 'rispondi' || azione === 'proponi') return { ...chat, inviato: true, domanda: false };
    if (azione === 'cambia') {
      chat.microfono = chat.microfono === 'Off' ? 'On' : 'Off';
      if (chat.microfono === 'Off') chat.testo = (chat.testo ? chat.testo + ' ' : '') + DETTATO;
    } else if (azione === 'spegni') {
      chat.microfono = 'Off';
    } else if (azione === 'invia') {
      if (!chat.testo) return { errore: 'Nothing to send: the chat is empty' };
      chat.microfono = 'Off'; chat.testo = '';
      return { ...chat, inviato: true };
    }
    return { ...chat, inviato: false };
  }

  const realFetch = window.fetch.bind(window);
  window.fetch = function (input, init) {
    const url = new URL(typeof input === 'string' ? input : input.url, location.href);
    const path = '/' + url.pathname.split('/').pop();
    if (path === '/stato') return reply(D.stato);
    if (path === '/anteprima') {
      const a = D.anteprime[url.searchParams.get('sessione')];
      return a ? reply(a) : reply(null, 404);
    }
    if (path === '/chat') return reply(fakeChat(url.searchParams));
    if (path === '/apri' || path === '/tema') return reply(null, 204);
    return realFetch(input, init);
  };
})();
