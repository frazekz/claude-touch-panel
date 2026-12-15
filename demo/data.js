// Demo data: everything here is INVENTED (a fictional e-bike brand). No real people, companies or numbers.
window.DEMO_DATA = {
 "ora": 1797324060000,
 "stato": {
  "pronto": true,
  "eta": 4,
  "pannello": {
   "versione": 1,
   "scrittoMs": 1797324056000,
   "scrittore": "local_00000000-0000-0000-0000-000000000001",
   "sessioni": [
    {
     "id": "local_00000000-0000-0000-0000-0000000000a1",
     "titolo": "December newsletter: subject line test",
     "sezione": "🟦 Marketing",
     "stato": "domanda",
     "ultimaAttivita": "2026-12-15T08:34:00Z",
     "contesto": 41,
     "anteprima": {
      "domanda": {
       "testo": "Where we left off: the December newsletter goes to 2,400 active subscribers. Do I send version A (10% discount) or version B (gift guide)?",
       "intestazione": "Newsletter",
       "multipla": false,
       "opzioni": [
        {
         "etichetta": "Version A",
         "descrizione": "Discount in the subject line, sent tomorrow at 9."
        },
        {
         "etichetta": "Version B",
         "descrizione": "Gift guide in the subject line, sent tomorrow at 9."
        },
        {
         "etichetta": "A/B test",
         "descrizione": "Half and half: the one with more clicks after 4 hours wins."
        }
       ]
      }
     }
    },
    {
     "id": "local_00000000-0000-0000-0000-0000000000a2",
     "titolo": "Product sheets in three languages",
     "sezione": "🟦 Marketing",
     "stato": "finita",
     "ultimaAttivita": "2026-12-15T08:38:00Z",
     "contesto": 58,
     "anteprima": {
      "messaggio": "Product sheets are ready in English, German and Italian and uploaded to the website: the old PDFs are replaced and the model pages point to the new files.\n\nYour move: the post in the sales channel with the link to the sheets folder.",
      "proposta": {
       "testo": "Shall I publish the post in the sales channel now?",
       "opzioni": [
        "Yes, publish it",
        "Tomorrow morning"
       ]
      }
     }
    },
    {
     "id": "local_00000000-0000-0000-0000-0000000000a3",
     "titolo": "Site audit: pages with no internal links",
     "sezione": "⬛ System",
     "stato": "lavora",
     "ultimaAttivita": "2026-12-15T08:40:36Z",
     "contesto": 15,
     "anteprima": {
      "fa": "is running a command: checking internal links on the 7 pages",
      "messaggio": "Found 7 pages with no internal links; now looking for blog posts that can link to them."
     }
    },
    {
     "id": "local_00000000-0000-0000-0000-0000000000a4",
     "titolo": "Newsletter: pulling the active subscribers",
     "sezione": "",
     "stato": "lavora",
     "ultimaAttivita": "2026-12-15T08:40:00Z",
     "contesto": null,
     "famiglia": {
      "id": "local_00000000-0000-0000-0000-0000000000a1",
      "titolo": "December newsletter: subject line test"
     },
     "anteprima": {
      "fa": "is using the CRM",
      "messaggio": "**List pulled:** 2,400 subscribers who opened at least one email in the last 6 months.\n\n- **Duplicates:** 38 identical addresses, kept the most recent.\n- **Unsubscribed:** 12 removed from the list.\n- **Ready:** 2,350 contacts split by language.\n\nWhen you give the go-ahead, the session will:\n1. send the newsletter tomorrow at 9;\n2. log the send in the CRM;\n3. report opens and clicks to you on Thursday.\n\n**Your move:** pick the subject line version."
     }
    },
    {
     "id": "local_00000000-0000-0000-0000-0000000000a5",
     "titolo": "Panel: families in the top bar",
     "sezione": "",
     "stato": "lavora",
     "ultimaAttivita": "2026-12-15T08:40:48Z",
     "contesto": null,
     "famiglia": {
      "id": "local_00000000-0000-0000-0000-0000000000a6",
      "titolo": "Touch panel for the second screen"
     },
     "anteprima": {
      "fa": "is editing index.html",
      "messaggio": "Grouping the faces by family."
     }
    },
    {
     "id": "local_00000000-0000-0000-0000-0000000000a7",
     "titolo": "[HEARTBEAT] 💓 Morning round of the routines",
     "sezione": "",
     "stato": "lavora",
     "routine": true,
     "ultimaAttivita": "2026-12-15T08:40:30Z",
     "contesto": null,
     "anteprima": {
      "routine": true,
      "fa": "is reading the mail",
      "messaggio": "Morning round: forwarding new emails to the open sessions, then tasks and numbers."
     }
    },
    {
     "id": "local_00000000-0000-0000-0000-0000000000a8",
     "titolo": "[SEO] 🔗 Backlink outreach: cycling blogs (Tuesday 08:30)",
     "sezione": "",
     "stato": "ferma",
     "routine": true,
     "ultimaAttivita": "2026-12-15T07:40:00Z",
     "contesto": null,
     "anteprima": {
      "routine": true,
      "messaggio": "Today’s run is done: 5 first contacts with cycling blogs, no bounces.\n\n**Your move:** decide whether to pitch a guest post on winter maintenance by hand."
     }
    },
    {
     "id": "local_00000000-0000-0000-0000-0000000000a9",
     "titolo": "January content plan",
     "sezione": "",
     "stato": "ferma",
     "ultimaAttivita": "2026-12-15T08:16:00Z",
     "contesto": null
    },
    {
     "id": "local_00000000-0000-0000-0000-0000000000aa",
     "titolo": "2027 trade fairs: first shortlist",
     "sezione": "",
     "stato": "ferma",
     "ultimaAttivita": "2026-12-15T07:31:00Z",
     "contesto": null
    }
   ],
   "limiti": [
    {
     "etichetta": "5 hours",
     "percentuale": 37,
     "azzeramento": "2026-12-15T10:59:00Z"
    },
    {
     "etichetta": "Week",
     "percentuale": 18,
     "azzeramento": "2026-12-17T20:41:00Z"
    }
   ],
   "routine": {
    "totale": 8,
    "problemi": []
   },
   "marketing": {
    "aggiornato": "15/12 09:03",
    "qualificati90": 41,
    "qualificatiAl": "14/12",
    "soglia": 25,
    "qualificatiMese": 9,
    "ordiniAnno": "385000",
    "quotaOrdini": 18,
    "ordiniMese": "27500",
    "richiesteAl": "14/12",
    "richiesteLead": 312,
    "richiesteFiere": 28,
    "richiesteOpp": 97,
    "richiesteEur": "1480000",
    "richiesteSenzaValore": 21,
    "budget": 71,
    "lead7": "12",
    "lead7prima": "15",
    "spesa7": "310.00",
    "costoLead": "25.83",
    "costoQualificato": 290,
    "obiettivoQualificato": 350,
    "clic7": "214",
    "clic7prima": "221",
    "fermi": [],
    "allarmi": [
     {
      "tag": "REPORT",
      "voce": "Half-finished sessions (2)",
      "scadenza": "15/12",
      "giorni": 0,
      "proposta": "resume or close them"
     },
     {
      "tag": "NEWSLETTER",
      "voce": "Newsletter subject line: version A or B",
      "scadenza": "16/12",
      "giorni": 1,
      "proposta": null
     },
     {
      "tag": "SOCIAL",
      "voce": "Christmas post to approve",
      "scadenza": "18/12",
      "giorni": 3,
      "proposta": null
     },
     {
      "tag": "SITE",
      "voce": "Warranty page with a broken link",
      "scadenza": "21/12",
      "giorni": 6,
      "proposta": null
     },
     {
      "tag": "SEO",
      "voce": "Old price in AI summaries",
      "scadenza": "31/12",
      "giorni": 16,
      "proposta": null
     }
    ],
    "settimane": [
     {
      "da": "2026-10-26",
      "lead": 9,
      "qualificati": 2,
      "clic": 180,
      "parziale": false,
      "fiere": 0
     },
     {
      "da": "2026-11-02",
      "lead": 11,
      "qualificati": 3,
      "clic": 195,
      "parziale": false,
      "fiere": 0
     },
     {
      "da": "2026-11-09",
      "lead": 7,
      "qualificati": 1,
      "clic": 172,
      "parziale": false,
      "fiere": 0
     },
     {
      "da": "2026-11-16",
      "lead": 13,
      "qualificati": 4,
      "clic": 205,
      "parziale": false,
      "fiere": 0
     },
     {
      "da": "2026-11-23",
      "lead": 21,
      "qualificati": 6,
      "clic": 240,
      "parziale": false,
      "fiere": 9
     },
     {
      "da": "2026-11-30",
      "lead": 15,
      "qualificati": 3,
      "clic": 221,
      "parziale": false,
      "fiere": 4
     },
     {
      "da": "2026-12-07",
      "lead": 12,
      "qualificati": 4,
      "clic": 214,
      "parziale": false,
      "fiere": 0
     },
     {
      "da": "2026-12-14",
      "lead": 5,
      "qualificati": 1,
      "clic": 0,
      "parziale": true,
      "fiere": 0
     }
    ],
    "fonti": [
     {
      "fonte": "Website",
      "n": 21
     },
     {
      "fonte": "Google Ads",
      "n": 14
     },
     {
      "fonte": "Instagram",
      "n": 9
     },
     {
      "fonte": "Other",
      "n": 5
     }
    ],
    "fontiDal": "15/11",
    "fontiAl": "15/12",
    "fiere30": 13,
    "sito": {
     "settimane": [
      {
       "da": "2026-08-24",
       "clic": 150
      },
      {
       "da": "2026-08-31",
       "clic": 162
      },
      {
       "da": "2026-09-07",
       "clic": 158
      },
      {
       "da": "2026-09-14",
       "clic": 171
      },
      {
       "da": "2026-09-21",
       "clic": 166
      },
      {
       "da": "2026-09-28",
       "clic": 175
      },
      {
       "da": "2026-10-05",
       "clic": 181
      },
      {
       "da": "2026-10-12",
       "clic": 190
      },
      {
       "da": "2026-10-19",
       "clic": 186
      },
      {
       "da": "2026-10-26",
       "clic": 197
      },
      {
       "da": "2026-11-02",
       "clic": 205
      },
      {
       "da": "2026-11-09",
       "clic": 199
      },
      {
       "da": "2026-11-16",
       "clic": 211
      },
      {
       "da": "2026-11-23",
       "clic": 224
      },
      {
       "da": "2026-11-30",
       "clic": 218
      },
      {
       "da": "2026-12-07",
       "clic": 231
      }
     ],
     "media": 189.0,
     "scorsa": true,
     "dr": {
      "n": 22,
      "al": "07/12",
      "prima": 19,
      "primaMese": "November"
     },
     "parole": {
      "n": 73,
      "al": "07/12",
      "prima": 64,
      "primaMese": "November"
     }
    }
   },
   "daFare": [
    {
     "titolo": "New collection photos: choose the photographer",
     "data": "2026-12-10",
     "tono": "late",
     "tipo": "task",
     "area": "Trade fairs and presence",
     "link": "https://tasks.example.com/demo/0"
    },
    {
     "titolo": "Half-finished sessions: resume or close them",
     "data": "2026-12-14",
     "tono": "late",
     "tipo": "decisione",
     "area": "",
     "link": "https://tasks.example.com/demo/1"
    },
    {
     "titolo": "Newsletter: pick the subject line version",
     "data": "2026-12-15",
     "tono": "today",
     "tipo": "decisione",
     "area": "",
     "link": "https://tasks.example.com/demo/2"
    },
    {
     "titolo": "Lapsed customers: check the CRM list",
     "data": "2026-12-15",
     "tono": "today",
     "tipo": "task",
     "area": "Customer base",
     "link": "https://tasks.example.com/demo/3"
    },
    {
     "titolo": "2027 price list: confirm the prices",
     "data": "2026-12-16",
     "tono": "tomorrow",
     "tipo": "task",
     "area": "Sales support",
     "link": "https://tasks.example.com/demo/4"
    },
    {
     "titolo": "Lapsed customers: first send",
     "data": "2026-12-16",
     "tono": "tomorrow",
     "tipo": "task",
     "area": "Customer base",
     "link": "https://tasks.example.com/demo/5"
    },
    {
     "titolo": "Sitemap: check that Google has re-read it",
     "data": "2026-12-17",
     "tono": "week",
     "tipo": "task",
     "area": "SEO and website",
     "link": "https://tasks.example.com/demo/6"
    },
    {
     "titolo": "Maintenance guide: final review",
     "data": "2026-12-18",
     "tono": "slitta",
     "tipo": "task",
     "area": "SEO and website",
     "link": "https://tasks.example.com/demo/7"
    },
    {
     "titolo": "Christmas post to approve",
     "data": "2026-12-18",
     "tono": "week",
     "tipo": "decisione",
     "area": "",
     "link": "https://tasks.example.com/demo/8"
    },
    {
     "titolo": "Lapsed customers: second send",
     "data": "2026-12-18",
     "tono": "week",
     "tipo": "task",
     "area": "Customer base",
     "link": "https://tasks.example.com/demo/9"
    },
    {
     "titolo": "Guest post promised by a blog",
     "data": "2026-12-21",
     "tono": "week",
     "tipo": "task",
     "area": "SEO and website",
     "link": "https://tasks.example.com/demo/10"
    },
    {
     "titolo": "New warranty page: draft",
     "data": "2026-12-23",
     "tono": "slitta",
     "tipo": "task",
     "area": "SEO and website",
     "link": "https://tasks.example.com/demo/11"
    },
    {
     "titolo": "January Instagram campaign",
     "data": "2026-12-28",
     "tono": "later",
     "tipo": "task",
     "area": "Advertising",
     "link": "https://tasks.example.com/demo/12"
    },
    {
     "titolo": "March trade fair: registration",
     "data": "2027-01-04",
     "tono": "later",
     "tipo": "task",
     "area": "Trade fairs and presence",
     "link": "https://tasks.example.com/demo/13"
    }
   ],
   "progetti": [
    {
     "tag": "NEWSLETTER",
     "titolo": "Monthly newsletter with A/B test",
     "prossimo": "newsletter send Wed 16/12",
     "attesa": null,
     "file": "x",
     "evidenza": 0,
     "link": "claude://code/new?q=Resume%20project%20A&folder=C%3A%5Cexample",
     "fasi": [
      {
       "nome": "Clean list",
       "fatta": true,
       "data": "20/11"
      },
      {
       "nome": "First test",
       "fatta": true,
       "data": "02/12"
      },
      {
       "nome": "December send",
       "fatta": false,
       "data": "16/12"
      },
      {
       "nome": "Routine",
       "fatta": false,
       "data": null
      }
     ],
     "semaforo": {
      "colore": "verde",
      "motivo": "your move: pick the subject line",
      "tocca": true,
      "fermo": 0,
      "entro": "16/12"
     }
    },
    {
     "tag": "SEO",
     "titolo": "Model pages on page one",
     "prossimo": "pilot verdict Thu 31/12",
     "attesa": null,
     "file": "x",
     "evidenza": 1,
     "link": "claude://code/new?q=Resume%20project%20B&folder=C%3A%5Cexample",
     "fasi": [
      {
       "nome": "Baseline",
       "fatta": true,
       "data": "10/11"
      },
      {
       "nome": "Pilot",
       "fatta": false,
       "data": "31/12"
      },
      {
       "nome": "All models",
       "fatta": false,
       "data": null
      },
      {
       "nome": "Abroad",
       "fatta": false,
       "data": null
      }
     ],
     "semaforo": {
      "colore": "verde",
      "motivo": "next step by 31/12",
      "tocca": false,
      "fermo": 0,
      "entro": "31/12"
     }
    },
    {
     "tag": "PHOTO",
     "titolo": "New collection photos",
     "prossimo": "choose the photographer, then the studio shoot",
     "attesa": "photographer since 09/12",
     "file": "x",
     "evidenza": 2,
     "link": "claude://code/new?q=Resume%20project%20C&folder=C%3A%5Cexample",
     "fasi": null,
     "semaforo": {
      "colore": "giallo",
      "motivo": "waiting for the photographer for 6 days",
      "tocca": false,
      "fermo": 0,
      "entro": null
     }
    },
    {
     "tag": "WINBACK",
     "titolo": "Lapsed customers: win-back campaign",
     "prossimo": "first send Wed 16/12",
     "attesa": null,
     "file": "x",
     "evidenza": 3,
     "link": "claude://code/new?q=Resume%20project%20D&folder=C%3A%5Cexample",
     "fasi": [
      {
       "nome": "List",
       "fatta": true,
       "data": "07/12"
      },
      {
       "nome": "Three sends",
       "fatta": false,
       "data": "22/12"
      },
      {
       "nome": "Results",
       "fatta": false,
       "data": null
      }
     ],
     "semaforo": {
      "colore": "verde",
      "motivo": "next step by 16/12",
      "tocca": false,
      "fermo": 0,
      "entro": "16/12"
     }
    },
    {
     "tag": "BLOG",
     "titolo": "Maintenance guides on the blog",
     "prossimo": "final review Fri 18/12",
     "attesa": null,
     "file": "x",
     "evidenza": null,
     "link": "claude://code/new?q=Resume%20project%20E&folder=C%3A%5Cexample",
     "fasi": null,
     "semaforo": {
      "colore": "rosso",
      "motivo": "stalled for 18 days",
      "tocca": false,
      "fermo": 18,
      "entro": null
     }
    },
    {
     "tag": "FAIRS",
     "titolo": "2027 trade fairs",
     "prossimo": "pick the three main fairs",
     "attesa": "colleague since 02/12",
     "file": "x",
     "evidenza": null,
     "link": "claude://code/new?q=Resume%20project%20F&folder=C%3A%5Cexample",
     "fasi": null,
     "semaforo": {
      "colore": "giallo",
      "motivo": "waiting for a colleague for 13 days",
      "tocca": false,
      "fermo": 0,
      "entro": null
     }
    },
    {
     "tag": "SITE",
     "titolo": "New warranty page",
     "prossimo": "page draft by 23/12",
     "attesa": null,
     "file": "x",
     "evidenza": null,
     "link": "claude://code/new?q=Resume%20project%20G&folder=C%3A%5Cexample",
     "fasi": null,
     "semaforo": {
      "colore": "verde",
      "motivo": "next step by 23/12",
      "tocca": false,
      "fermo": 0,
      "entro": "23/12"
     }
    },
    {
     "tag": "SALES",
     "titolo": "Product sheets in three languages",
     "prossimo": "post in the sales channel",
     "attesa": null,
     "file": "x",
     "evidenza": null,
     "link": "claude://code/new?q=Resume%20project%20H&folder=C%3A%5Cexample",
     "fasi": [
      {
       "nome": "Copy",
       "fatta": true,
       "data": "25/11"
      },
      {
       "nome": "Translations",
       "fatta": true,
       "data": "10/12"
      },
      {
       "nome": "Publishing",
       "fatta": true,
       "data": "15/12"
      },
      {
       "nome": "Announcement",
       "fatta": false,
       "data": null
      }
     ],
     "semaforo": {
      "colore": "giallo",
      "motivo": "your move: approve the post",
      "tocca": true,
      "fermo": 0,
      "entro": null
     }
    }
   ],
   "ufficio": {
    "scrivanie": [
     {
      "id": "morning-round",
      "nome": "Front desk",
      "mestiere": "sees, sorts and asks: numbers, checks, mail for the open sessions",
      "livelli": [
       "reads"
      ],
      "stato": "running",
      "tono": "ok",
      "ultimo": "today 9:00",
      "giro": "15/12 09:20",
      "esito": null,
      "prossimo": "today 14:00",
      "reparto": null,
      "ingresso": true
     },
     {
      "id": "monthly-report",
      "nome": "Report",
      "mestiere": "monthly report of the marketing numbers",
      "livelli": [
       "runs"
      ],
      "stato": "succeeded",
      "tono": "ok",
      "ultimo": "01/12",
      "giro": "01/12 16:10",
      "esito": "report sent, 3-month leads above the threshold, 2 bets about to expire",
      "prossimo": "04/01",
      "reparto": "Leadership and numbers",
      "ingresso": false
     },
     {
      "id": "seo-routine",
      "nome": "SEO and GEO",
      "mestiere": "ranking watch, proposals, case studies",
      "livelli": [
       "reads",
       "proposes",
       "runs"
      ],
      "stato": "succeeded",
      "tono": "ok",
      "ultimo": "11/12",
      "giro": "11/12 10:15",
      "esito": "no alerts, 231 clicks, above average, 1 case study in draft",
      "prossimo": "Fri 10:00",
      "reparto": "Search and website",
      "ingresso": false
     },
     {
      "id": "backlink-outreach",
      "nome": "Backlinks",
      "mestiere": "emails to cycling blogs and magazines",
      "livelli": [
       "runs"
      ],
      "stato": "succeeded",
      "tono": "ok",
      "ultimo": "today",
      "giro": "15/12 08:42",
      "esito": "5 first contacts, 2 follow-ups, 0 replies",
      "prossimo": "Tue 8:30",
      "reparto": "Search and website",
      "ingresso": false
     },
     {
      "id": "linkedin-routine",
      "nome": "LinkedIn",
      "mestiere": "replies, leads and tasks in the CRM",
      "livelli": [
       "runs"
      ],
      "stato": "succeeded",
      "tono": "ok",
      "ultimo": "14/12",
      "giro": "14/12 14:20",
      "esito": "6 replies, 2 leads in the CRM, 1 to decide",
      "prossimo": "today 14:00",
      "reparto": "Ads and leads",
      "ingresso": false
     },
     {
      "id": "ads-routine",
      "nome": "Google Ads",
      "mestiere": "watch, monthly, quarterly",
      "livelli": [
       "reads",
       "proposes"
      ],
      "stato": "succeeded",
      "tono": "ok",
      "ultimo": "14/12",
      "giro": "14/12 10:30",
      "esito": "no alerts, cost per lead about average",
      "prossimo": "21/12",
      "reparto": "Ads and leads",
      "ingresso": false
     },
     {
      "id": "social-routine",
      "nome": "Social",
      "mestiere": "posts of the week in draft",
      "livelli": [
       "prepares"
      ],
      "stato": "succeeded",
      "tono": "ok",
      "ultimo": "11/12",
      "giro": "11/12 11:40",
      "esito": "4 drafts ready, Christmas post to approve",
      "prossimo": "Fri 11:30",
      "reparto": "Communication",
      "ingresso": false
     },
     {
      "id": "after-sales",
      "nome": "After-sales",
      "mestiere": "reads customer replies to the service check-up",
      "livelli": [
       "prepares"
      ],
      "stato": "succeeded",
      "tono": "ok",
      "ultimo": "14/12",
      "giro": "14/12 09:50",
      "esito": "9 new replies: 3 tasks proposed to sales, 6 with no follow-up",
      "prossimo": "tomorrow 9:40",
      "reparto": "Customers and email",
      "ingresso": false
     },
     {
      "id": "security-check",
      "nome": "IT security check",
      "mestiere": null,
      "livelli": [
       "reads"
      ],
      "stato": "succeeded",
      "tono": "ok",
      "ultimo": "01/12",
      "giro": "01/12 16:10",
      "esito": "no critical alerts",
      "prossimo": "04/01",
      "reparto": null,
      "ingresso": false
     }
    ],
    "manutenzione": {
     "aperte": 12,
     "scadute": 1,
     "seduta": "Mon 21/12",
     "versione": "v3.2",
     "ore": "18.5%",
     "oreSopra": false,
     "guasti": 0
    },
    "reparti": [
     {
      "nome": "Leadership and numbers",
      "segno": "⬜",
      "cosa": "goals and plan, markets and competitors, monthly numbers",
      "chiamata": "CRM analyst, mail and calendar analyst",
      "passa": "you: decisions; management: monthly report",
      "prefissi": [
       "STRATEGY",
       "REPORT"
      ],
      "leve": [
       "Strategy and markets"
      ],
      "agenda": {
       "scadenze": [],
       "attese": [],
       "fermi": []
      }
     },
     {
      "nome": "Search and website",
      "segno": "🟩",
      "cosa": "getting found on Google and in AI answers: SEO, GEO, backlinks, website pages",
      "chiamata": "SEO analyst, site audit, site edits",
      "passa": "Communication: articles to write; management: rankings and visits",
      "prefissi": [
       "SEO",
       "GEO",
       "SITE"
      ],
      "leve": [
       "SEO and website"
      ],
      "agenda": {
       "scadenze": [
        {
         "titolo": "Sitemap: check that Google has re-read it",
         "data": "2026-12-17",
         "dove": "Search and website",
         "tono": "week",
         "chi": null,
         "tipo": "task"
        },
        {
         "titolo": "Maintenance guide: final review",
         "data": "2026-12-18",
         "dove": "Search and website",
         "tono": "slitta",
         "chi": null,
         "tipo": "task"
        },
        {
         "titolo": "Guest post promised by a blog",
         "data": "2026-12-21",
         "dove": "Search and website",
         "tono": "week",
         "chi": null,
         "tipo": "task"
        },
        {
         "titolo": "New warranty page: draft",
         "data": "2026-12-23",
         "dove": "Search and website",
         "tono": "slitta",
         "chi": null,
         "tipo": "task"
        },
        {
         "titolo": "Model pages on page one: Pilot",
         "data": "2026-12-31",
         "tipo": "traguardo",
         "tono": "later"
        }
       ],
       "attese": [],
       "fermi": []
      }
     },
     {
      "nome": "Ads and leads",
      "segno": "🟥",
      "cosa": "paid campaigns and LinkedIn contacts",
      "chiamata": "Google Ads analyst",
      "passa": "sales: leads and tasks in the CRM; management: cost per lead",
      "prefissi": [
       "ADS",
       "LINKEDIN"
      ],
      "leve": [
       "Advertising",
       "LinkedIn outbound"
      ],
      "agenda": {
       "scadenze": [
        {
         "titolo": "January Instagram campaign",
         "data": "2026-12-28",
         "dove": "Ads and leads",
         "tono": "later",
         "chi": null,
         "tipo": "task"
        }
       ],
       "attese": [],
       "fermi": []
      }
     },
     {
      "nome": "Communication",
      "segno": "🟪",
      "cosa": "what we say and show: posts, blog, case studies, trade fairs, design",
      "chiamata": "blog articles, case studies, design",
      "passa": "Search: pages to publish; social: posts of the week",
      "prefissi": [
       "SOCIAL",
       "BLOG",
       "FAIRS",
       "PHOTO"
      ],
      "leve": [
       "Content and social",
       "Trade fairs and presence"
      ],
      "agenda": {
       "scadenze": [
        {
         "titolo": "New collection photos: choose the photographer",
         "data": "2026-12-10",
         "dove": "Communication",
         "tono": "late",
         "chi": null,
         "tipo": "task"
        },
        {
         "titolo": "March trade fair: registration",
         "data": "2027-01-04",
         "dove": "Communication",
         "tono": "later",
         "chi": null,
         "tipo": "task"
        }
       ],
       "attese": [
        {
         "titolo": "2027 trade fairs",
         "chi": "waiting for a colleague since 02/12"
        },
        {
         "titolo": "New collection photos",
         "chi": "waiting for the photographer since 09/12"
        }
       ],
       "fermi": []
      }
     },
     {
      "nome": "Customers and email",
      "segno": "🟧",
      "cosa": "people who already own a bike and customers to win back: newsletter, after-sales, CRM data",
      "chiamata": "",
      "passa": "sales: after-sales tasks; support: complaints and technical questions",
      "prefissi": [
       "NEWSLETTER",
       "WINBACK",
       "CRM"
      ],
      "leve": [
       "Customer base"
      ],
      "agenda": {
       "scadenze": [
        {
         "titolo": "Lapsed customers: check the CRM list",
         "data": "2026-12-15",
         "dove": "Customers and email",
         "tono": "today",
         "chi": null,
         "tipo": "task"
        },
        {
         "titolo": "Lapsed customers: first send",
         "data": "2026-12-16",
         "dove": "Customers and email",
         "tono": "tomorrow",
         "chi": null,
         "tipo": "task"
        },
        {
         "titolo": "Lapsed customers: second send",
         "data": "2026-12-18",
         "dove": "Customers and email",
         "tono": "week",
         "chi": null,
         "tipo": "task"
        }
       ],
       "attese": [],
       "fermi": []
      }
     },
     {
      "nome": "Sales support",
      "segno": "🔶",
      "cosa": "product sheets, price lists and materials that help sales",
      "chiamata": "product sheets, sales materials",
      "passa": "sales: materials and contacts; product: data to confirm",
      "prefissi": [
       "SALES"
      ],
      "leve": [
       "Sales support"
      ],
      "agenda": {
       "scadenze": [
        {
         "titolo": "2027 price list: confirm the prices",
         "data": "2026-12-16",
         "dove": "Sales support",
         "tono": "tomorrow",
         "chi": null,
         "tipo": "task"
        }
       ],
       "attese": [],
       "fermi": []
      }
     }
    ],
    "oggi": "2026-12-15",
    "ingresso": {
     "ordine": [
      {
       "ora": "9:00",
       "nome": "Front desk",
       "reparto": null,
       "fatto": true,
       "stato": "running"
      },
      {
       "ora": "8:30",
       "nome": "Backlinks",
       "reparto": "Search and website",
       "fatto": true,
       "stato": "succeeded"
      },
      {
       "ora": "14:00",
       "nome": "Front desk",
       "reparto": null,
       "fatto": false,
       "stato": null
      },
      {
       "ora": "14:00",
       "nome": "LinkedIn",
       "reparto": "Ads and leads",
       "fatto": false,
       "stato": null
      }
     ],
     "smistare": [
      {
       "titolo": "Christmas post to approve",
       "data": "2026-12-18",
       "dove": "ingresso",
       "tono": "week",
       "chi": null,
       "tipo": "decisione"
      }
     ],
     "altrove": [
      {
       "titolo": "Half-finished sessions: resume or close them",
       "data": "2026-12-14",
       "dove": "ingresso",
       "tono": "late",
       "chi": null,
       "tipo": "decisione"
      },
      {
       "titolo": "Newsletter: pick the subject line version",
       "data": "2026-12-15",
       "dove": "ingresso",
       "tono": "today",
       "chi": null,
       "tipo": "decisione"
      },
      {
       "titolo": "Christmas post to approve",
       "data": "2026-12-18",
       "dove": "ingresso",
       "tono": "week",
       "chi": null,
       "tipo": "decisione"
      }
     ],
     "fermi": [],
     "tocca": 2
    }
   }
  }
 },
 "anteprime": {
  "local_00000000-0000-0000-0000-0000000000a1": {
   "id": "local_00000000-0000-0000-0000-0000000000a1",
   "titolo": "December newsletter: subject line test",
   "stato": "domanda",
   "routine": false,
   "ultimaAttivita": "2026-12-15T08:34:00Z",
   "domanda": {
    "testo": "Where we left off: the December newsletter goes to 2,400 active subscribers. Do I send version A (10% discount) or version B (gift guide)?",
    "intestazione": "Newsletter",
    "multipla": false,
    "opzioni": [
     {
      "etichetta": "Version A",
      "descrizione": "Discount in the subject line, sent tomorrow at 9."
     },
     {
      "etichetta": "Version B",
      "descrizione": "Gift guide in the subject line, sent tomorrow at 9."
     },
     {
      "etichetta": "A/B test",
      "descrizione": "Half and half: the one with more clicks after 4 hours wins."
     }
    ]
   },
   "piano": null,
   "fa": null,
   "messaggio": null,
   "resta": null
  },
  "local_00000000-0000-0000-0000-0000000000a2": {
   "id": "local_00000000-0000-0000-0000-0000000000a2",
   "titolo": "Product sheets in three languages",
   "stato": "finita",
   "routine": false,
   "ultimaAttivita": "2026-12-15T08:38:00Z",
   "domanda": null,
   "piano": null,
   "fa": null,
   "messaggio": "Product sheets are ready in English, German and Italian and uploaded to the website: the old PDFs are replaced and the model pages point to the new files.",
   "resta": "the post in the sales channel with the link to the sheets folder.",
   "proposta": {
    "testo": "Shall I publish the post in the sales channel now?",
    "opzioni": [
     "Yes, publish it",
     "Tomorrow morning"
    ]
   },
   "messaggioMd": "Product sheets are ready in English, German and Italian and uploaded to the website: the old PDFs are replaced and the model pages point to the new files."
  },
  "local_00000000-0000-0000-0000-0000000000a3": {
   "id": "local_00000000-0000-0000-0000-0000000000a3",
   "titolo": "Site audit: pages with no internal links",
   "stato": "lavora",
   "routine": false,
   "ultimaAttivita": "2026-12-15T08:40:36Z",
   "domanda": null,
   "piano": null,
   "fa": "is running a command: checking internal links on the 7 pages",
   "messaggio": "Found 7 pages with no internal links; now looking for blog posts that can link to them.",
   "resta": null,
   "messaggioMd": "Found 7 pages with no internal links; now looking for blog posts that can link to them."
  },
  "local_00000000-0000-0000-0000-0000000000a4": {
   "id": "local_00000000-0000-0000-0000-0000000000a4",
   "titolo": "Newsletter: pulling the active subscribers",
   "stato": "lavora",
   "routine": false,
   "ultimaAttivita": "2026-12-15T08:40:00Z",
   "domanda": null,
   "piano": null,
   "fa": "is using the CRM",
   "messaggio": "List pulled: 2,400 subscribers who opened at least one email in the last 6 months.\n\n- Duplicates: 38 identical addresses, kept the most recent.\n- Unsubscribed: 12 removed from the list.\n- Ready: 2,350 contacts split by language.\n\nWhen you give the go-ahead, the session will:\n1. send the newsletter tomorrow at 9;\n2. log the send in the CRM;\n3. report opens and clicks to you on Thursday.",
   "resta": "pick the subject line version.",
   "messaggioMd": "**List pulled:** 2,400 subscribers who opened at least one email in the last 6 months.\n\n- **Duplicates:** 38 identical addresses, kept the most recent.\n- **Unsubscribed:** 12 removed from the list.\n- **Ready:** 2,350 contacts split by language.\n\nWhen you give the go-ahead, the session will:\n1. send the newsletter tomorrow at 9;\n2. log the send in the CRM;\n3. report opens and clicks to you on Thursday."
  },
  "local_00000000-0000-0000-0000-0000000000a5": {
   "id": "local_00000000-0000-0000-0000-0000000000a5",
   "titolo": "Panel: families in the top bar",
   "stato": "lavora",
   "routine": false,
   "ultimaAttivita": "2026-12-15T08:40:48Z",
   "domanda": null,
   "piano": null,
   "fa": "is editing index.html",
   "messaggio": "Grouping the faces by family.",
   "resta": null,
   "messaggioMd": "Grouping the faces by family."
  },
  "local_00000000-0000-0000-0000-0000000000a7": {
   "id": "local_00000000-0000-0000-0000-0000000000a7",
   "titolo": "[HEARTBEAT] 💓 Morning round of the routines",
   "stato": "lavora",
   "routine": true,
   "ultimaAttivita": "2026-12-15T08:40:30Z",
   "domanda": null,
   "piano": null,
   "fa": "is reading the mail",
   "messaggio": "Morning round: forwarding new emails to the open sessions, then tasks and numbers.",
   "resta": null,
   "messaggioMd": "Morning round: forwarding new emails to the open sessions, then tasks and numbers."
  },
  "local_00000000-0000-0000-0000-0000000000a8": {
   "id": "local_00000000-0000-0000-0000-0000000000a8",
   "titolo": "[SEO] 🔗 Backlink outreach: cycling blogs (Tuesday 08:30)",
   "stato": "ferma",
   "routine": true,
   "ultimaAttivita": "2026-12-15T07:40:00Z",
   "domanda": null,
   "piano": null,
   "fa": null,
   "messaggio": "Today’s run is done: 5 first contacts with cycling blogs, no bounces.",
   "resta": "decide whether to pitch a guest post on winter maintenance by hand.",
   "messaggioMd": "Today’s run is done: 5 first contacts with cycling blogs, no bounces."
  },
  "local_00000000-0000-0000-0000-0000000000a9": {
   "id": "local_00000000-0000-0000-0000-0000000000a9",
   "titolo": "January content plan",
   "stato": "ferma",
   "routine": false,
   "ultimaAttivita": "2026-12-15T08:16:00Z",
   "domanda": null,
   "piano": null,
   "fa": null,
   "messaggio": null,
   "resta": null
  },
  "local_00000000-0000-0000-0000-0000000000aa": {
   "id": "local_00000000-0000-0000-0000-0000000000aa",
   "titolo": "2027 trade fairs: first shortlist",
   "stato": "ferma",
   "routine": false,
   "ultimaAttivita": "2026-12-15T07:31:00Z",
   "domanda": null,
   "piano": null,
   "fa": null,
   "messaggio": null,
   "resta": null
  }
 }
};
