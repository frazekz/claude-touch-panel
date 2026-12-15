# Claude Touch Panel

A touchscreen status panel for Claude Code sessions, sitting on a 14.5" strip display under my main monitor.
It shows which sessions are working, which are waiting for me and which are done. One tap opens a session on the
main monitor or starts a new one by voice.

I built it for my own job as a marketing manager, so its data screens show marketing numbers, projects and tasks.
The session part works for anyone who uses Claude Code. The data screens can be adapted to sales, engineering,
administration or any other area: Projects and To do take any list from your data file, while the Status tiles are
drawn for marketing figures and need a few changes (I'd ask Claude Code, which is how they were built).

The GIFs and screenshots use **invented data**: a fictional e-bike brand, with made-up tasks, numbers and session
names. This public edition is a **cleaned, reduced port** of the panel on my desk, not a drop-in copy of the live
setup. On my desk it runs in Italian; here the labels are in English.

**[Try the live demo](https://frazekz.github.io/claude-touch-panel/demo/)** (best in a desktop browser).

![The panel touring its four screens](docs/tour.gif)

> [!NOTE]
> **How this was built.** I work in marketing, not software. I built this panel in November and December 2026 by
> talking to Claude Code (the Code tab of the Claude desktop app). I described what I wanted, tried it on the real
> screen and asked for changes, one small step at a time. I made every decision; Claude wrote all of the code, the
> demo data and this README.

## What's different

Other people have built screens for Claude Code too, and some of them do one thing better than this one. The points
below are the differences that are actually in this repo. It is not a claim that this panel is "better" overall.

**It reads the Claude desktop app, not the terminal.** The faces are the sessions of the app's Code tab, with the
same blue unread dot as its sidebar, read straight from the app's own files: there are no hooks to install.
[steima/claude-second-screen](https://github.com/steima/claude-second-screen) is a browser dashboard of colour-coded
session cards fed by Claude Code hooks, and Claude Code's own
[Agent View](https://rits.shanghai.nyu.edu/ai/anthropic-ships-agent-view-a-multi-session-dashboard-for-claude-code/)
(`claude agents`) is a table of background sessions in the terminal.

**A tap acts on the real app.** Tapping a face opens that session on the main monitor. **Dictate** and **Send** press
the app's own microphone and Send button through Windows UI Automation, so the panel needs no speech recognition of
its own. [Cyberviber](https://www.promptzone.com/henrik_nair/cyberviber-a-15-touch-screen-for-multi-session-claude-monitoring-4fl4.md)
is a $15 touch screen whose tap brings the right terminal window forward.

**Built for one display on one desk.** The layout is made for the 2560×720 Corsair Xeneon Edge, the strip's
brightness follows the main monitor over DDC/CI, and browsing the panel doesn't take the text cursor away from the
window you're typing in.
[marcimastro98/Xenon](https://github.com/marcimastro98/Xenon) also started from the Xeneon Edge, as a general set of
PC widgets that includes a Claude Code widget. [HermannBjorgvin/Clawdmeter](https://github.com/HermannBjorgvin/Clawdmeter)
is a small ESP32 display for Claude Code usage.

**Your own screens next to the sessions.** Three screens show what you put in a JSON file: numbers, projects and
tasks. Mine are fed by scheduled Claude Code routines.

## What it does

**Top bar: one face per session.** Each Claude Code session in the desktop app gets a face, and its colour shows the
state: orange is waiting for you, blue is working, grey is idle, and the "happy" face has just finished.
A blue dot means unread, as in the app's sidebar. Sub-sessions started from a session orbit its face as small
satellites, and scheduled routines share one face with a clock badge. Tap a face and that session opens on the main
monitor. The bar also shows the 5-hour and weekly usage limits, the clock and a day/night switch.

**Voice card.** **New** opens a card for a new session. **Dictate** turns on the microphone of the Claude desktop app
itself, the card shows what you said, and **Send** starts the session.

**Session card.** The same card can show any session:

- **Questions:** when Claude asks a multiple-choice question, the options become big buttons. Tap one to choose it,
  then tap again to send it.
- **Plans:** a plan waiting for approval says so.
- **Messages:** the last message shows with its structure (headings, lists, bold), and the closing
  **"Your move"** line gets its own box. That line is what is left for you to do.

In the demo, tapping a face opens this card. On my desk I prefer to answer on the monitor, so there a tap only opens
the session; add `?schede=1` to the page address to get the card on the panel too.

| Dictating a new session | Answering a question (session card) |
|---|---|
| ![Dictating a new session](docs/voice.gif) | ![Answering a question from the panel](docs/question.gif) |

**Four screens.** You swipe or tap between them:

| Screen | What's on it |
|---|---|
| **Status** | A wall of tiles: leads, costs, orders, website clicks, budget, today's agenda, and one "stuck" item at a time (overdue task, stalled project). |
| **Projects** | Each project as a pill with a traffic light and its milestones (2/4…), grouped into *Your move*, *Stalled*, *To watch* and *On track*. |
| **To do** | Tasks and decisions by day: overdue, today, tomorrow, this week, later. |
| **Office** *(beta)* | A pixel-art office where every scheduled routine is a desk and its face shows how the last run went. Tap a department to see its agenda. The "project runner" plays a sample run as a simulation. |

The Status, Projects and To do screens are built around my marketing work (here with invented numbers). The panel
doesn't compute any of that: it comes from a JSON file (see [Your own data](#your-own-data)). Take those screens as an
example: a sales team could show its pipeline and quotes, an engineering team its tickets and releases, an
administration office its deadlines and invoices. The Office screen is **work in progress**: it reads an optional block of the same
file and is not part of the setup steps below.

![Office screen (beta)](docs/office.gif)

## Hardware

| Part | What I use | Notes |
|---|---|---|
| Touch display | **Corsair Xeneon Edge**, 14.5", 2560×720, touch | Mounted under the main monitor. |
| Main monitor | Dell U3225QE (32") | Its brightness drives the strip's brightness (see below). |
| Video | DisplayPort from an NVIDIA RTX 4070 SUPER | Uses the HDMI-to-DisplayPort cable from the box, because the card has no USB-C video. |
| Power and touch | USB | **Gotcha:** the PC's USB-C ports didn't power it, not even the front one. It works through a USB-C to USB-A adapter on a USB-A port, or through the Dell monitor's USB-C. |

Setup notes:

- **iCUE in Desktop mode.** The Xeneon Edge's widget mode draws over normal windows. In Desktop mode it behaves like
  a plain second screen.
- **Touch mapped to the strip.** Windows' *Tablet PC Settings* tool (`MultiDigiMon -touch`) tells it which screen the
  touch belongs to. Without it, taps land on the main monitor.
- **Edge in kiosk mode,** full screen on the strip, with its own profile folder. Touching the strip doesn't take the
  text cursor away from the window you're typing in; only a tap on a session brings the Claude window forward.
- **Starts at login** with a shortcut in the Startup folder (`shell:startup`).

## The details I like most

- **The brightness follows the main monitor.** Every 30 seconds the server reads the Dell's brightness over DDC/CI
  (VCP code `0x10`) and sets the same percentage on the Xeneon, never below 20%. With the Dell's auto-brightness on,
  the strip follows it too. The strip is recognised by its shape (more than 3× wider than tall).
- **Same unread dot as the app.** The blue dot is read from the desktop app's own Local Storage. That's a LevelDB
  folder, opened read-only with a tiny Snappy decoder written in plain Python.
- **Everything goes through the real app.** Dictate, Send and the answer buttons act on the Claude window through
  Windows UI Automation (a PowerShell script). Dictate presses the app's microphone button and reads the text back.
- **"Your move".** My sessions end every reply with a line saying what is left for me. The panel splits it out into
  its own box, so I can see at a glance what I have to do. You can set the marker with `--your-move-marker`.
- **Families.** A session and the sessions it started share one face. The card shows them as tabs, so you can jump
  between parent and children.
- **Theme saved on the server.** The kiosk window runs without saved browser data, so day/night is stored by the
  server and survives restarts.
- **Watchdog.** If the kiosk window closes, the server opens it again. It skips this when Windows sees only one
  screen (strip unplugged), so it doesn't fill the main monitor.
- **Honest about stale data.** If limits and routines haven't been refreshed for 20 minutes, a band says so instead of
  showing old numbers as current. This needs the write time in your data file (`scrittoMs`).
- **Night mode** for evenings: one tap, warm dark palette.

| Day | Night |
|---|---|
| ![Status screen, day](docs/status-day.png) | ![Status screen, night](docs/status-night.png) |

## How it works

```mermaid
flowchart LR
  A["Claude desktop app files<br/>sessions · unread state · transcripts"] --> S["panel/server.py<br/>Python standard library<br/>127.0.0.1:8767"]
  D["your data file (optional)<br/>limits · numbers · tasks · projects"] --> S
  S -- "/stato every 5 s" --> P["demo/index.html<br/>Edge kiosk on the strip"]
  P -- "tap: /apri" --> S
  S -- "claude:// link" --> C["Claude window<br/>on the main monitor"]
  P -- "/chat" --> S
  S -- "UI Automation<br/>chat_claude.ps1" --> C
  S -- "DDC/CI" --> X["strip brightness"]
```

- **`panel/server.py`** is one file that uses only the Python standard library. It reads the app's session files
  (`claude-code-sessions`), the end of each transcript (`~/.claude/projects/…/<id>.jsonl`) to know if a turn is
  running or a question is open, and the unread state. It serves the page and a JSON snapshot.
- **`demo/index.html`** is the whole panel in one file: HTML, CSS and JavaScript, with no build step. Served by the
  server it talks to the real backend; opened on its own it loads `mock.js` and `data.js`, a fake backend with the
  invented data.
- **`panel/chat_claude.ps1`** handles the microphone, the text field, Send and the answer buttons in the Claude window.
- **`panel/start_panel.ps1`** starts the server if needed, waits for the second screen and opens the kiosk window on
  it.

**Safety:** the server listens on `127.0.0.1` only and checks `Host`/`Origin`. The endpoints that act (`/apri`,
`/chat`, `/tema`, `/anteprima`) need an `X-Pannello: 1` header, which a page from another site can't add. It only
opens `claude://` links, `https://` links found in your own data, or a session id. The page itself loads its fonts
from Google Fonts; add `?font=no` to the address to skip them.

The code speaks Italian, because that's the language I worked in. A small glossary: *stato* = status,
*scheda* = card, *sessione* = session, *pannello* = panel, *faccia* = face, *famiglia* = family of sessions,
*da fare* = to do, *progetti* = projects, *ufficio* = office, *resta* = what's left for you.

## Try the demo

No install needed: the [live demo](https://frazekz.github.io/claude-touch-panel/demo/) runs in the browser with the
invented data. The layout is 2560×720 and scales down to fit the window. To run it locally, open `demo/index.html` from
a clone, or serve it:

```powershell
python -m http.server 8000 --directory demo
```

You can also run it through the real server with the demo data:

```powershell
python panel\server.py --demo demo\data.js --port 8795
```

## Run it on your own machine

You need:

- Windows 10 or 11
- the Claude desktop app with Claude Code sessions
- Python 3.11+
- Microsoft Edge
- any second screen (the layout is designed for 2560×720)

1. Clone the repo and start the server:
   ```powershell
   python panel\server.py
   ```
   Open http://127.0.0.1:8767: the top bar shows your own sessions. The other screens stay empty until you give
   them data.
2. Open the kiosk on the second screen:
   ```powershell
   powershell -NoProfile -ExecutionPolicy Bypass -File panel\start_panel.ps1
   ```
3. Turn on the extras you want (pass them to `server.py`, or to the script with `-ServerArgs`):

   | Option | What it does |
   |---|---|
   | `--data my-data.json` | Fills Status, Projects, To do, Office, limits and routines from your JSON file. It is re-read when it changes. |
   | `--watchdog` | Reopens the kiosk window if it closes. |
   | `--brightness` | Makes the strip follow the main monitor's brightness over DDC/CI. |
   | `--main-monitor "DELL"` | Picks the main monitor by name when you have more than two screens. |
   | `--your-move-marker "Next:"` | The line in Claude's replies to show as "Your move" (default `Your move:`). |
   | `--new-session-folder C:\work` | The folder for sessions started with the **New** button. |

4. To start it at login, put a shortcut in `shell:startup` that runs:
   ```
   powershell -NoProfile -ExecutionPolicy Bypass -WindowStyle Hidden -File "<repo>\panel\start_panel.ps1" -ServerArgs '--watchdog','--brightness'
   ```

The log files are in `%USERPROFILE%\.claude\touch-panel\`.

## Your own data

The `--data` file is plain JSON with any of the keys `limiti`, `routine`, `marketing`, `daFare`, `progetti` and
`ufficio`. The schema is the same as the page's: [`demo/data.js`](demo/data.js) is a complete example, under
`stato.pannello`. Two more keys are optional:

- `scrittoMs`: when the file was written, in milliseconds since 1970. It turns on the stale-data band.
- `sessioni`: a list of `{"id": "local_…", "sezione": "…"}` that puts sessions into named groups in the top bar.

The usage limits are recognised by their labels, `5 hours` and `Week`. I fill mine with scheduled Claude Code
routines that read our CRM, task planner, ads and analytics accounts. Anything that writes a JSON file will do: a
script, a cron job, or Claude itself.

## Structure

```text
README.md
LICENSE                 # MIT
demo/
  index.html            # the whole panel: HTML, CSS and JavaScript in one file
  data.js               # invented demo data (window.DEMO_DATA)
  mock.js               # fake backend for the static demo: clock, /stato, /chat
panel/
  server.py             # local server, Python standard library only
  chat_claude.ps1       # microphone, text, Send and answers in the Claude window (UI Automation)
  start_panel.ps1       # starts the server and the Edge kiosk on the strip
docs/                   # GIFs and screenshots of the demo
```

## Design decisions

<details>
<summary>Why the panel is shaped this way</summary>

- **Read the app's files instead of asking for hooks.** The sessions I care about live in the desktop app, so the
  panel reads what the app already writes. Nothing has to be installed into Claude Code, at the cost of depending on
  files that are not a public interface.
- **Act through the app, never around it.** The panel opens sessions with `claude://` links and presses the app's own
  buttons. It never writes into a transcript or sends a message by itself.
- **One HTML file, no build step.** The page is a single file that I could change by asking for one edit at a time,
  and that also works as a static demo with no server.
- **Standard library only.** The server runs on any Python 3.11+ with nothing to install, which keeps the autostart
  shortcut simple.
- **Fixed size, fixed place.** The layout is drawn for 2560×720 and the panel is meant to be glanced at, not read.
  Big numbers, one stuck item at a time, and a single "Your move" line per session.

</details>

## Limits

- **Windows only.** It uses UI Automation, Win32 calls for the screens and brightness, and Edge kiosk mode.
- **It reads undocumented files of the Claude desktop app.** An app update can change them and break the session
  list, the unread dot or the voice buttons.
- **The voice buttons are found by their labels in the Claude window.** English and Italian are built in; for another
  app language, add its labels at the top of `panel/chat_claude.ps1`.
- **Not included:**
  - the small Claude Code plugin I use to write the usage limits and routine status into a file. In this repo they
    come from your data file.
  - my test suite, because it is built on real transcripts.
- **The Office screen is a beta** and still changing.
- **This public version is a port of the one on my desk.** The server, the session list and the page were re-tested
  in this form. The launcher, the watchdog, the brightness loop and the voice buttons were carried over from the
  running setup but not re-run as published here.

## Changelog

A short history of this *public* edition only.

- First public edition: the panel page with invented data, the server with the optional data file, the launcher,
  GIFs and screenshots.

## Credits

- Fonts: [Inter](https://rsms.me/inter/) and [Source Serif 4](https://github.com/adobe-fonts/source-serif), loaded
  from Google Fonts.
- The projects named under [What's different](#whats-different) are listed for comparison. None of their code is
  used here.

## License

The code in this repository is released under the [MIT License](LICENSE), Copyright (c) 2026 frazekz. The
screenshots and GIFs may be reused under the same terms.
