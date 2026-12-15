"""Local server for the Claude touch panel (a 2560x720 touch strip under the main monitor, Edge in kiosk mode).

It reads the Claude desktop app's own files to know which Claude Code sessions are working, waiting for you or
finished, serves the panel page and acts on the Claude window for it. It listens on 127.0.0.1 only.

  GET  /                                  the panel page
  GET  /stato                             {"pronto": bool, "eta": seconds or null, "pannello": {...}}
  GET  /anteprima?sessione=<id>           card preview of one session: question, plan, current step, last message
  POST /apri?sessione=<id> | link=<url> | nuova=1      open a session, a link from the data, or a new session
  POST /chat?azione=leggi|cambia|spegni|invia|rispondi|proponi&sessione=<id>   mic, text and Send in the Claude window
  POST /tema?valore=chiaro|scuro          remember the light/dark theme across kiosk restarts
  /anteprima, /apri, /chat and /tema need the header "X-Pannello: 1" (a page from another site cannot add it).

Run:  pythonw server.py [--data extra.json] [--watchdog] [--brightness]
Try:  python server.py --demo ../demo/data.js --port 8795
Windows, Python 3.11+, standard library only.
"""
from __future__ import annotations

import argparse
import base64
import html
import json
import os
import re
import subprocess
import sys
import tempfile
import threading
import time
from datetime import datetime, timezone
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Callable
from urllib.parse import parse_qs, quote, urlparse

PORTA = 8767
QUI = Path(__file__).resolve().parent
# Claude Code's own folder (transcripts in projects/); CLAUDE_CONFIG_DIR moves it, as it does for Claude Code
CLAUDE = Path(os.environ.get('CLAUDE_CONFIG_DIR') or Path.home() / '.claude')
CARTELLA_STATO = Path.home() / '.claude' / 'touch-panel'
TEMI = ('chiaro', 'scuro')
RE_TEMA_PAGINA = re.compile(rb'(<html\b[^>]*\bdata-tema=")(?:chiaro|scuro)(")')
# the static demo page loads a fake backend; served by this server it must talk to the real one
RE_SCRIPT_DEMO = re.compile(rb'<script\s+src="(?:data|mock)\.js"\s*>\s*</script>\s*', re.I)
# Edge profile of the kiosk window: start_panel.ps1 uses the same name, the watchdog closes only these Edge processes
PROFILO_EDGE = 'claude-touch-panel-edge'

RE_SESSIONE = re.compile(r'^local_[0-9a-f-]{8,64}$')
RE_LINK_NUOVA = re.compile(r'^claude://code/new(?:\?[^\s\'"<>`]+)?$')
RE_LINK_WEB = re.compile(r'^https://[^\s\'"<>`]+$')


def link_ammesso(link: str, nei_dati: set) -> bool:
    """claude://code/new links, or https links that the loaded data itself shows on the page."""
    if len(link) > 2000:
        return False
    return bool(RE_LINK_NUOVA.match(link)) or (link in nei_dati and bool(RE_LINK_WEB.match(link)))


def link_sessione(sessione: str) -> str | None:
    return f'claude://claude.ai/epitaxy/{sessione}' if RE_SESSIONE.match(sessione) else None


def link_nuova(cartella: Path | None) -> str:
    """The app's "new session" page, in `cartella` if given."""
    return f'claude://code/new?folder={quote(str(cartella), safe="")}' if cartella else 'claude://code/new'


def link_nei_dati(dati) -> set:
    """Every string under a "link" key, at any depth."""
    out: set = set()
    if isinstance(dati, dict):
        for k, v in dati.items():
            if k == 'link' and isinstance(v, str):
                out.add(v)
            else:
                out |= link_nei_dati(v)
    elif isinstance(dati, list):
        for v in dati:
            out |= link_nei_dati(v)
    return out


def _sposta(iso: str | None, delta_ms: float) -> str | None:
    if not iso:
        return iso
    t = datetime.fromisoformat(iso.replace('Z', '+00:00')).timestamp() * 1000 + delta_ms
    return datetime.fromtimestamp(t / 1000, tz=timezone.utc).isoformat(timespec='milliseconds').replace('+00:00', 'Z')


def sposta_orari(dati: dict, ora_ms: float) -> dict:
    """Demo only: scrittoMs becomes now and session and limit times move by the same amount."""
    delta = ora_ms - float(dati.get('scrittoMs') or ora_ms)
    out = json.loads(json.dumps(dati))
    out['scrittoMs'] = ora_ms
    for s in out.get('sessioni') or []:
        s['ultimaAttivita'] = _sposta(s.get('ultimaAttivita'), delta)
    for lim in out.get('limiti') or []:
        lim['azzeramento'] = _sposta(lim.get('azzeramento'), delta)
    return out


def trova_cartella_app() -> Path:
    """Data folder of the Claude desktop app: %APPDATA%\\Claude for the usual installer, the package copy under
    %LOCALAPPDATA%\\Packages for the Store/MSIX one. The first that holds claude-code-sessions wins."""
    candidati = [Path(os.environ[v]) / 'Claude' for v in ('APPDATA', 'LOCALAPPDATA') if os.environ.get(v)]
    if os.environ.get('LOCALAPPDATA'):
        pacchetti = Path(os.environ['LOCALAPPDATA']) / 'Packages'
        try:
            candidati += sorted(pacchetti.glob('*Claude*/LocalCache/Roaming/Claude'))
        except OSError:
            pass
    for c in candidati:
        if (c / 'claude-code-sessions').is_dir():
            return c
    return candidati[0] if candidati else Path('Claude')


# Sessions come from the files the desktop app keeps for each one (<app>\claude-code-sessions\<org>\<user>\
# local_*.json). They are updated even for idle sessions. Internal, undocumented format: if it changes, the panel
# shows no sessions rather than wrong ones.
APP = trova_cartella_app()
CARTELLA_APP = APP / 'claude-code-sessions'
MINUTO = 60_000
ORA_MS = 60 * MINUTO
FINITA_MS = 12 * ORA_MS
DOMANDA_MS = 72 * ORA_MS
# ferma = neither working nor waiting, but active or opened in the last 3 hours (faces in the bar only)
FERMA_MS = 3 * ORA_MS
RANGO = {'domanda': 0, 'finita': 1, 'lavora': 2, 'ferma': 3}


# The blue "unread" dot of Claude's sidebar is not in the session files but in the app's embedded browser storage
# (Local Storage, key "epitaxy-unread-v1" of claude.ai: {"state": {"unreadIds": [...]}}), a LevelDB database like
# Chrome's. Read-only reader: .ldb tables (snappy-compressed blocks) and the .log journal; the highest sequence number
# wins. Internal format: if it cannot be read, the panel falls back to timestamps.
CARTELLA_MEMORIA_APP = APP / 'Local Storage' / 'leveldb'
CHIAVE_NON_LETTE = b'_https://claude.ai\x00\x01epitaxy-unread-v1'
_TABELLE: dict = {}  # file -> ((size, mtime), (sequence, type, value) or None)


def _varint(b: bytes, i: int) -> tuple[int, int]:
    n = s = 0
    while True:
        c = b[i]
        i += 1
        n |= (c & 0x7F) << s
        if c < 0x80:
            return n, i
        s += 7


def _snappy(src: bytes) -> bytes:
    _, i = _varint(src, 0)
    out = bytearray()
    while i < len(src):
        tag = src[i]
        i += 1
        t = tag & 3
        if t == 0:
            ln = tag >> 2
            if ln >= 60:
                k = ln - 59
                ln = int.from_bytes(src[i:i + k], 'little')
                i += k
            ln += 1
            out += src[i:i + ln]
            i += ln
            continue
        if t == 1:
            ln, off = ((tag >> 2) & 7) + 4, ((tag >> 5) << 8) | src[i]
            i += 1
        elif t == 2:
            ln, off = (tag >> 2) + 1, int.from_bytes(src[i:i + 2], 'little')
            i += 2
        else:
            ln, off = (tag >> 2) + 1, int.from_bytes(src[i:i + 4], 'little')
            i += 4
        inizio = len(out) - off
        if off >= ln:
            out += out[inizio:inizio + ln]
        else:  # overlapping copy
            for k in range(ln):
                out.append(out[inizio + k])
    return bytes(out)


def _voci_blocco(blocco: bytes):
    """(key, value) pairs of a LevelDB table block (keys with a shared prefix)."""
    n_ripartenze = int.from_bytes(blocco[-4:], 'little')
    fine = len(blocco) - 4 - 4 * n_ripartenze
    i, chiave = 0, b''
    while i < fine:
        condiviso, i = _varint(blocco, i)
        proprio, i = _varint(blocco, i)
        lv, i = _varint(blocco, i)
        chiave = chiave[:condiviso] + blocco[i:i + proprio]
        i += proprio
        yield chiave, blocco[i:i + lv]
        i += lv


def _leggi_blocco(dati: bytes, off: int, dim: int) -> bytes:
    grezzo, tipo = dati[off:off + dim], dati[off + dim]
    return _snappy(grezzo) if tipo == 1 else grezzo


def _cerca_in_tabella(dati: bytes, chiave: bytes):
    """Most recent (sequence, type, value) of `chiave` in an .ldb table; None if absent."""
    piede = dati[-48:]
    if int.from_bytes(piede[-8:], 'little') != 0xDB4775248B80FB57:
        return None
    _, i = _varint(piede, 0)
    _, i = _varint(piede, i)  # metaindex (not needed)
    off_indice, i = _varint(piede, i)
    dim_indice, _ = _varint(piede, i)
    migliore = None
    for _, maniglia in _voci_blocco(_leggi_blocco(dati, off_indice, dim_indice)):
        off, j = _varint(maniglia, 0)
        dim, _ = _varint(maniglia, j)
        for k, v in _voci_blocco(_leggi_blocco(dati, off, dim)):
            if k[:-8] == chiave:
                coda = int.from_bytes(k[-8:], 'little')
                if migliore is None or (coda >> 8) > migliore[0]:
                    migliore = (coda >> 8, coda & 0xFF, v)
    return migliore


def _cerca_in_registro(dati: bytes, chiave: bytes):
    """Most recent (sequence, type, value) of `chiave` in the .log journal (32 KB blocks, batched writes)."""
    lotti, parziale, i = [], b'', 0
    while i + 7 <= len(dati):
        resto_blocco = 32768 - (i % 32768)
        if resto_blocco < 7:
            i += resto_blocco
            continue
        lung, tipo = int.from_bytes(dati[i + 4:i + 6], 'little'), dati[i + 6]
        pezzo = dati[i + 7:i + 7 + lung]
        i += 7 + lung
        if tipo == 1:
            lotti.append(pezzo)
        elif tipo == 2:
            parziale = pezzo
        elif tipo == 3:
            parziale += pezzo
        elif tipo == 4:
            lotti.append(parziale + pezzo)
        elif tipo == 0 and lung == 0:
            break
    migliore = None
    for lotto in lotti:
        if len(lotto) < 12:
            continue
        seq, n, j = int.from_bytes(lotto[:8], 'little'), int.from_bytes(lotto[8:12], 'little'), 12
        for r in range(n):
            tipo = lotto[j]
            j += 1
            lk, j = _varint(lotto, j)
            k = lotto[j:j + lk]
            j += lk
            v = b''
            if tipo == 1:
                lv, j = _varint(lotto, j)
                v = lotto[j:j + lv]
                j += lv
            if k == chiave and (migliore is None or seq + r > migliore[0]):
                migliore = (seq + r, tipo, v)
    return migliore


def non_lette(cartella: Path = CARTELLA_MEMORIA_APP) -> set | None:
    """Sessions with the blue dot in Claude's sidebar; None if the app storage cannot be read."""
    if not cartella.is_dir():
        return None
    migliore = None
    try:
        for f in list(cartella.glob('*.ldb')) + list(cartella.glob('*.log')):
            st = f.stat()
            impronta = (st.st_size, st.st_mtime_ns)
            voce = _TABELLE.get(str(f))
            if not voce or voce[0] != impronta:
                dati = f.read_bytes()
                trovato = _cerca_in_tabella(dati, CHIAVE_NON_LETTE) if f.suffix == '.ldb' else \
                    _cerca_in_registro(dati, CHIAVE_NON_LETTE)
                voce = (impronta, trovato)
                _TABELLE[str(f)] = voce
            if voce[1] and (migliore is None or voce[1][0] > migliore[0]):
                migliore = voce[1]
        for f in list(_TABELLE):  # files compacted away
            if not Path(f).exists():
                del _TABELLE[f]
    except (OSError, IndexError, ValueError):
        return None
    if not migliore or migliore[1] != 1 or not migliore[2]:
        return None
    valore = migliore[2]
    try:
        testo = valore[1:].decode('latin-1') if valore[0] == 1 else valore[1:].decode('utf-16-le')
        return set(json.loads(testo)['state']['unreadIds'])
    except (ValueError, KeyError, TypeError):
        return None


def _ms(valore) -> int:
    try:
        return int(valore or 0)
    except (TypeError, ValueError):
        return 0


def in_turno(d: dict, ora_ms: float, righe: list[dict] | None = None) -> bool:
    """Is a turn in progress? First choice is the transcript (`righe`, newest first): every user message is followed
    by a Claude line with stop_reason "end_turn" when the turn ends, so a user message after the last end of turn
    means working. This matters because in a resumed session the app does not update latestUserFrameAt and
    lastActivityAt during the turn. Without a transcript, or for turns started by themselves (notifications, messages
    from other sessions), the app fields: lastTurnEdgeAt marks both the start and the end of a turn; after the end,
    activity is within 200 ms of the edge and the user message comes first; during a turn the edge is the start, right
    after the message, and activity goes on after it. A turn without an end counts for at most 2 hours, unless a
    question is open."""
    attivita, bordo, utente = _ms(d.get('lastActivityAt')), _ms(d.get('lastTurnEdgeAt')), _ms(d.get('latestUserFrameAt'))
    iniziato = utente > bordo + 2000 or abs(utente - bordo) <= 2000 or attivita - bordo > 1500
    dai_campi = bool(bordo or utente) and iniziato and ora_ms - max(attivita, utente) < 2 * ORA_MS
    segno, quando = _segno_turno(righe or [])
    if segno == 'utente':
        ultima = max(_ts(righe[0]), quando, attivita)
        return ora_ms - ultima < 2 * ORA_MS or _domanda_in_sospeso(righe) is not None
    if segno == 'fine':
        # Claude lines after the last end of turn: a turn started by a subagent, another session or a notification,
        # without a user message. The transcript says so even when the app fields stay still
        dopo = [e for e in righe if _ts(e) > quando]
        if any(e['type'] == 'assistant' for e in dopo):
            return ora_ms - max(_ts(dopo[0]), attivita) < 2 * ORA_MS or _domanda_in_sospeso(righe) is not None
        # a turn started without a user message after the last end of turn: the app fields say so, but only if the
        # transcript has lines after that end. The Stop hook moves the edge by seconds, and the app moves the
        # activity when you open the session
        return dai_campi and bordo > quando + 2000 and _ts(righe[0]) > quando
    if righe:
        # only tools and results in the tail, no message and no end of turn: a long turn still running; a finished
        # turn always has its end line last
        return ora_ms - max(_ts(righe[0]), attivita) < 2 * ORA_MS or _domanda_in_sospeso(righe) is not None
    return dai_campi


def _ts(e: dict) -> int:
    try:
        return int(datetime.fromisoformat(str(e.get('timestamp')).replace('Z', '+00:00')).timestamp() * 1000)
    except ValueError:
        return 0


def _segno_turno(righe: list[dict]) -> tuple[str | None, int]:
    """('utente', ms) if the last mark in the transcript is a user message, ('fine', ms) if it is an end of turn (or
    an interruption), (None, 0) if the tail has neither."""
    for e in righe:
        m = e.get('message') or {}
        if e['type'] == 'assistant':
            if m.get('stop_reason') == 'end_turn':
                return 'fine', _ts(e)
            continue
        if e.get('isMeta'):
            continue
        contenuto = m.get('content')
        if isinstance(contenuto, list) and any(isinstance(b, dict) and b.get('type') == 'tool_result' for b in contenuto):
            continue
        testo = contenuto if isinstance(contenuto, str) else ' '.join(
            str(b.get('text') or '') for b in (contenuto or []) if isinstance(b, dict))
        return ('fine' if testo.lstrip().startswith('[Request interrupted') else 'utente'), _ts(e)
    return None, 0


# Multiple-choice questions and plans to approve leave no trace in the session file, only in the transcript: until
# the user answers, the last dialogue line is the tool call
CARTELLA_TRASCRIZIONI = CLAUDE / 'projects'
DOMANDE = {'AskUserQuestion', 'ExitPlanMode'}
CODA_BYTE = 256 * 1024
RE_CLI = re.compile(r'^[0-9a-f-]{8,64}$')
# `nota` of a session waiting for you (the question text when there is one)
NOTA_PIANO = 'plan to approve'
NOTA_DOMANDA = 'multiple-choice question'


def _domanda_in_sospeso(righe: list[dict]) -> dict | None:
    """The AskUserQuestion or ExitPlanMode call still without an answer, from the newest line back to the last user
    message. The last line is not enough: with several tools in the same message the others finish and write their
    results after the question."""
    risposte: set = set()
    for e in righe:
        blocchi = _blocchi(e)
        if e['type'] == 'user':
            if e.get('isMeta'):
                continue
            esiti = {b.get('tool_use_id') for b in blocchi if b.get('type') == 'tool_result'}
            if not esiti:
                return None  # a user message: nothing pending before it
            risposte |= esiti
            continue
        for b in blocchi:
            if b.get('type') == 'tool_use' and b.get('name') in DOMANDE and b.get('id') not in risposte:
                return b
    return None


def _nota_domanda(aperta: dict | None) -> str | None:
    if not aperta:
        return None
    if aperta['name'] == 'ExitPlanMode':
        return NOTA_PIANO
    return str((((aperta.get('input') or {}).get('questions') or [{}])[0]).get('question') or NOTA_DOMANDA)


# transcript tails already read: re-read only when the file changes (the page asks for the state every 5 seconds)
_CODE: dict = {}


def _coda(cli, base: Path) -> list[dict]:
    """Dialogue lines (user and Claude, no subagents) of the transcript tail, newest first."""
    if not isinstance(cli, str) or not RE_CLI.match(cli):
        return []
    chiave = (cli, str(base))
    voce = _CODE.get(chiave)
    f = voce[0] if voce else next(iter(base.glob(f'*/{cli}.jsonl')), None)
    if f is None:
        return []
    try:
        st = f.stat()
        if voce and voce[1] == (st.st_size, st.st_mtime_ns):
            return voce[2]
        with f.open('rb') as fh:
            fh.seek(max(0, st.st_size - CODA_BYTE))
            righe = fh.read().decode('utf-8', 'replace').splitlines()
    except OSError:
        _CODE.pop(chiave, None)
        return []
    out = []
    for riga in reversed(righe):
        try:
            e = json.loads(riga)
        except ValueError:
            continue
        if isinstance(e, dict) and e.get('type') in ('user', 'assistant') and not e.get('isSidechain'):
            out.append(e)
    _CODE[chiave] = (f, (st.st_size, st.st_mtime_ns), out)
    return out


def _blocchi(e: dict) -> list[dict]:
    contenuto = (e.get('message') or {}).get('content')
    return [b for b in contenuto if isinstance(b, dict)] if isinstance(contenuto, list) else []


# what a working session is doing, said in plain words from the last tool it called
STRUMENTI = {
    'Bash': ('running a command', 'description'), 'PowerShell': ('running a command', 'description'),
    'Read': ('reading', 'file_path'), 'Edit': ('editing', 'file_path'), 'Write': ('writing', 'file_path'),
    'Grep': ('searching in files', None), 'Glob': ('looking for files', None),
    'Agent': ('handed a task to an agent', 'description'), 'Task': ('handed a task to an agent', 'description'),
    'WebSearch': ('searching the web', 'query'), 'WebFetch': ('reading a web page', None),
    'Skill': ('using the skill', 'skill'), 'SendMessage': ('writing to another session', None),
}
# MCP servers built into the desktop app; other servers are named as they are, or "a connector" for bare ids
CONNETTORI = {
    'Claude_Browser': 'the browser', 'claude-in-chrome': 'Chrome', 'scheduled-tasks': 'scheduled tasks',
    'ccd_session_mgmt': 'the sessions',
}
RE_ID_SERVER = re.compile(r'^[0-9a-f-]{20,}$', re.I)
# housekeeping tools: they do not say what the session is doing, look at the one before
DI_SERVIZIO = {'ToolSearch', 'advisor'}


def _cosa_fa(b: dict) -> str | None:
    nome = str(b.get('name') or '')
    if nome in DI_SERVIZIO or nome in DOMANDE or nome.startswith('mcp__ccd_turn') or nome.startswith('mcp__ccd_view'):
        return None
    inp = b.get('input') if isinstance(b.get('input'), dict) else {}
    if nome.startswith('mcp__'):
        server = nome.split('__')[1]
        chi = CONNETTORI.get(server) or ('a connector' if RE_ID_SERVER.match(server) or not server else server)
        return f'using {chi}'
    verbo, campo = STRUMENTI.get(nome, (f'using {nome}', None))
    dettaglio = str(inp.get(campo) or '').strip() if campo else ''
    if not dettaglio:
        return verbo
    if campo == 'file_path':
        nome_file = re.split(r'[\\/]', dettaglio)[-1]
        return f'{verbo} {nome_file}'[:140]
    return f'{verbo}: {dettaglio}'[:140] if campo in ('description', 'query') else f'{verbo} {dettaglio}'[:140]


def _pulisci(testo: str, quanto: int, segni: str = '*`#') -> str:
    """Claude text for the card: without the markdown marks in `segni`, shortened."""
    t = re.sub(r'\[([^\]]+)\]\([^)]*\)', r'\1', testo)
    t = re.sub(f'[{re.escape(segni)}]+', '', t)
    t = re.sub(r'\n{3,}', '\n\n', t).strip()
    return t if len(t) <= quanto else f'{t[:quanto - 1].rstrip()}…'


# Closing line of a Claude message that says what is left for you ("Your move: ..."). Set from --your-move-marker;
# the Italian "A te resta" is always accepted too. Only at the start of a line (also after ** or a dash): a sentence
# that quotes the marker inside the text splits nothing
MARCATORE_RESTA = 'Your move:'
RE_RESTA = re.compile('')


def imposta_marcatore(marcatore: str) -> None:
    global RE_RESTA
    nomi = []
    for m in (marcatore, MARCATORE_RESTA, 'A te resta'):
        parole = re.sub(r'[\s:]+$', '', str(m or '')).split()
        if parole and parole not in nomi:
            nomi.append(parole)
    alternative = '|'.join(r'\s+'.join(re.escape(p) for p in parole) for parole in nomi)
    RE_RESTA = re.compile(rf'^[ \t*_>-]*(?:{alternative})(?!\w)\W*', re.I | re.M)


imposta_marcatore(MARCATORE_RESTA)


def _ultima_resta(testo: str):
    trovata = None
    for trovata in RE_RESTA.finditer(testo):
        pass
    return trovata


def testo_md(testo: str, quanto: int = 4000) -> str:
    """The message with its structure (lists, headings, bold) for the card, without the closing line, links and
    code blocks."""
    trovata = _ultima_resta(testo)
    if trovata:
        testo = testo[:trovata.start()]
    # code blocks are no use on the panel, and their "# comment" lines would look like headings
    testo = re.sub(r'```.*?(```|$)', '', testo, flags=re.S)
    return _pulisci(testo, quanto, segni='`')


def dividi_resta(testo: str) -> tuple[str, str | None]:
    """Last Claude message split into the story and the closing "Your move: ..." line, which the panel always
    shows even when the story is long."""
    trovata = _ultima_resta(testo)
    if not trovata:
        return _pulisci(testo, 4000), None
    return _pulisci(testo[:trovata.start()], 4000), _pulisci(testo[trovata.end():], 1500) or None


# End-of-turn choices: at the end of a turn the session may call wrap_up with a question and answer buttons; until the
# user writes, the question is open. Only answer buttons (those with "action" are app actions, e.g. commit)
WRAP_UP = 'mcp__ccd_turn__wrap_up'


def _da_utente(e: dict) -> bool:
    """A transcript line that is a user message (not a tool result)."""
    if e.get('type') != 'user' or e.get('isMeta'):
        return False
    contenuto = (e.get('message') or {}).get('content')
    return not (isinstance(contenuto, list) and any(isinstance(b, dict) and b.get('type') == 'tool_result' for b in contenuto))


def _proposta(b: dict) -> dict | None:
    inp = b.get('input') if isinstance(b.get('input'), dict) else {}
    domanda = str(inp.get('ask') or '').strip()
    scelte = [str(a.get('label')).strip() for a in (inp.get('actions') or [])
              if isinstance(a, dict) and a.get('label') and not a.get('action')]
    return {'testo': _pulisci(domanda, 400), 'opzioni': scelte[:2]} if domanda and scelte else None


def anteprima_da_coda(righe: list[dict], in_corso: bool) -> dict:
    """Open question (text, header, options), plan to approve, current step, last Claude message, its closing line
    and the end-of-turn choices."""
    out = {'domanda': None, 'piano': None, 'pianoMd': None, 'fa': None, 'messaggio': None, 'messaggioMd': None,
           'resta': None, 'proposta': None}
    aperta = _domanda_in_sospeso(righe) if in_corso else None
    if aperta:
        inp = aperta.get('input') if isinstance(aperta.get('input'), dict) else {}
        if aperta['name'] == 'ExitPlanMode':
            out['piano'] = _pulisci(str(inp.get('plan') or ''), 4000)  # the card scrolls: almost the whole text
            out['pianoMd'] = testo_md(str(inp.get('plan') or ''))
        else:
            q = (inp.get('questions') or [{}])[0]
            out['domanda'] = {
                'testo': _pulisci(str(q.get('question') or ''), 2000),
                'intestazione': str(q.get('header') or ''),
                'opzioni': [{'etichetta': str(o.get('label') or ''), 'descrizione': _pulisci(str(o.get('description') or ''), 600)}
                            for o in (q.get('options') or [])[:4] if isinstance(o, dict)],
                'multipla': bool(q.get('multiSelect')),
                # with several questions at once the panel shows the first and you answer on the monitor
                'quante': len(inp.get('questions') or []),
            }
    for e in righe:
        if e['type'] == 'user':
            if _da_utente(e):
                break  # before the user message comes the previous turn: its message and choices are not current
            continue
        for b in reversed(_blocchi(e)):
            if b.get('type') == 'tool_use' and b.get('name') in DOMANDE:
                continue
            if b.get('type') == 'tool_use' and b.get('name') == WRAP_UP:
                if not in_corso and out['proposta'] is None:
                    out['proposta'] = _proposta(b)
                continue
            if b.get('type') == 'tool_use' and in_corso and out['fa'] is None:
                out['fa'] = _cosa_fa(b)
            elif b.get('type') == 'text' and out['messaggio'] is None and str(b.get('text') or '').strip():
                out['messaggio'], out['resta'] = dividi_resta(str(b['text']))
                # the same with lists and bold, for the card; "messaggio" stays plain text
                out['messaggioMd'] = testo_md(str(b['text']))
        # after the turn, keep looking for the wrap_up, which comes before the final message
        if out['messaggio'] and (out['fa'] if in_corso else out['proposta'] is not None):
            break
    return out


def anteprima(sessione: str, ora_ms: float, base: Path = CARTELLA_APP, trascrizioni: Path = CARTELLA_TRASCRIZIONI,
              lette_da_app: Callable[[], set | None] | None = None) -> dict | None:
    """Everything the card shows about one session; None if the session is not found."""
    if not RE_SESSIONE.match(sessione):
        return None
    for f in base.glob(f'*/*/{sessione}.json'):
        try:
            d = json.loads(f.read_text(encoding='utf-8'))
        except (OSError, ValueError):
            return None
        righe = _coda(d.get('cliSessionId'), trascrizioni)
        corso = in_turno(d, ora_ms, righe)
        dati = anteprima_da_coda(righe, corso)
        domanda = (dati['domanda'] or {}).get('testo') or (NOTA_PIANO if dati['piano'] else None)
        return {
            'id': sessione, 'titolo': d.get('title') or sessione, 'routine': bool(d.get('scheduledTaskId')),
            'stato': stato_sessione(d, ora_ms, domanda, corso, (lambda b: None if b is None else sessione in b)(
                lette_da_app() if lette_da_app else None)) or 'ferma',
            'ultimaAttivita': _iso(_ms(d.get('lastActivityAt'))), **dati,
        }
    return None


def _exe_di(hwnd) -> str:
    """Executable (lowercase) of a window's process; '' if it cannot be read."""
    import ctypes
    from ctypes import wintypes
    u, k = ctypes.windll.user32, ctypes.windll.kernel32
    pid = wintypes.DWORD()
    u.GetWindowThreadProcessId(hwnd, ctypes.byref(pid))
    h = k.OpenProcess(0x1000, False, pid.value)  # PROCESS_QUERY_LIMITED_INFORMATION
    if not h:
        return ''
    try:
        buf, n = ctypes.create_unicode_buffer(1024), wintypes.DWORD(1024)
        return Path(buf.value).name.lower() if k.QueryFullProcessImageNameW(h, 0, buf, ctypes.byref(n)) else ''
    finally:
        k.CloseHandle(h)


def claude_davanti() -> bool:
    """Bring the Claude window to the foreground. The kiosk window takes the foreground on every tap, and Windows does
    not let an app opened by a background process come forward by itself. Known trick: a fake Alt press plus
    AttachThreadInput unlock SetForegroundWindow. True if Claude ends up in front."""
    import ctypes
    from ctypes import wintypes
    u, k = ctypes.windll.user32, ctypes.windll.kernel32
    trovate = []

    @ctypes.WINFUNCTYPE(wintypes.BOOL, wintypes.HWND, wintypes.LPARAM)
    def guarda(h, _):
        # main window: visible, with a title, no owner, of the claude.exe process
        if u.IsWindowVisible(h) and u.GetWindowTextLengthW(h) > 0 and not u.GetWindow(h, 4) and _exe_di(h) == 'claude.exe':
            trovate.append(h)
            return False
        return True

    u.EnumWindows(guarda, 0)
    if not trovate:
        return False
    claude, davanti = trovate[0], u.GetForegroundWindow()
    if davanti == claude:
        return True
    if u.IsIconic(claude):
        u.ShowWindow(claude, 9)  # SW_RESTORE
    mio, suo = k.GetCurrentThreadId(), u.GetWindowThreadProcessId(davanti, None)
    u.AttachThreadInput(mio, suo, True)
    try:
        premi([(0x12, 0x38, 0), (0x12, 0x38, 0x0002)])  # Alt down and up
        u.SetForegroundWindow(claude)
        u.BringWindowToTop(claude)
    finally:
        u.AttachThreadInput(mio, suo, False)
    time.sleep(0.2)
    return u.GetForegroundWindow() == claude


# Claude chat from the panel: the script uses Windows UI Automation on the Claude window to toggle its microphone,
# read the chat text and press Send (only if the monitor shows the session of the card). Works with Claude behind
# other windows
SCRIPT_CHAT = QUI / 'chat_claude.ps1'
# proponi: presses one of the end-of-turn buttons in the Claude window, like a click
AZIONI_CHAT = {'leggi', 'cambia', 'spegni', 'invia', 'rispondi', 'proponi'}


def chat_claude(azione: str, titolo: str = '', opzioni: list | None = None, multipla: bool = False,
                nuova: bool = False) -> dict:
    """{'microfono': 'On'|'Off', 'testo': ..., 'sessione': ..., 'inviato': bool, 'domanda': bool} or
    {'errore': reason}. `opzioni`: the labels chosen to answer the open question. `nuova`: mic and Send on the app's
    "new session" page (the panel's + button)."""
    if azione not in AZIONI_CHAT:
        return {'errore': 'invalid action'}
    comando = ['powershell', '-NoProfile', '-ExecutionPolicy', 'Bypass', '-File', str(SCRIPT_CHAT), '-Azione', azione]
    if titolo:
        comando += ['-Titolo', titolo]
    if nuova:
        comando += ['-Nuova', 'si']
    if opzioni:
        comando += ['-Opzioni', base64.b64encode(json.dumps([str(o) for o in opzioni]).encode('utf-8')).decode('ascii'),
                    '-Multipla', 'si' if multipla else 'no']
    try:
        r = subprocess.run(comando, capture_output=True, timeout=20,
                           creationflags=0x08000000)  # CREATE_NO_WINDOW: no console window under pythonw
    except (OSError, subprocess.TimeoutExpired) as e:
        return {'errore': f'Claude chat not reachable ({type(e).__name__})'}
    righe = r.stdout.decode('utf-8', 'replace').strip().splitlines()
    try:
        dati = json.loads(righe[-1]) if righe else {}
    except ValueError:
        dati = {}
    if not isinstance(dati, dict) or not dati:
        return {'errore': 'unreadable reply from the chat script'}
    if 'testo' in dati:
        dati['testo'] = str(dati['testo'] or '').strip()
    return dati


def premi(sequenza: list[tuple[int, int, int]]) -> int:
    """Keys with SendInput: (virtual key, scan code, flags). Returns how many Windows accepted."""
    import ctypes
    from ctypes import wintypes

    class TASTO(ctypes.Structure):
        _fields_ = [('wVk', wintypes.WORD), ('wScan', wintypes.WORD), ('dwFlags', wintypes.DWORD),
                    ('time', wintypes.DWORD), ('dwExtraInfo', ctypes.c_size_t)]

    class MOUSE(ctypes.Structure):  # only for the right size of the union
        _fields_ = [('dx', wintypes.LONG), ('dy', wintypes.LONG), ('mouseData', wintypes.DWORD),
                    ('dwFlags', wintypes.DWORD), ('time', wintypes.DWORD), ('dwExtraInfo', ctypes.c_size_t)]

    class UNIONE(ctypes.Union):
        _fields_ = [('ki', TASTO), ('mi', MOUSE)]

    class INGRESSO(ctypes.Structure):
        _fields_ = [('type', wintypes.DWORD), ('u', UNIONE)]

    ingressi = (INGRESSO * len(sequenza))()
    for i, (vk, scan, segni) in enumerate(sequenza):
        ingressi[i].type = 1  # INPUT_KEYBOARD
        ingressi[i].u.ki = TASTO(vk, scan, segni, 0, 0)
    return int(ctypes.windll.user32.SendInput(len(sequenza), ingressi, ctypes.sizeof(INGRESSO)))


def stato_sessione(d: dict, ora_ms: float, domanda: str | None = None, in_corso: bool | None = None,
                   non_letta: bool | None = None) -> str | None:
    """domanda = a multiple-choice question is open (`domanda`, from the transcript) or the app's summary says your
    action is needed; finita = finished since you last opened it; lavora = turn in progress; ferma = none of these,
    active or opened recently (faces in the bar only). Scheduled tasks show up when they ask something, while they
    work and for 3 hours after, as ferma; never finita."""
    if d.get('isArchived'):
        return None
    attivita, fine_turno = _ms(d.get('lastActivityAt')), _ms(d.get('lastTurnEdgeAt'))
    vista = _ms(d.get('lastFocusedAt'))
    routine = bool(d.get('scheduledTaskId'))
    riassunto = d.get('postTurnSummary') if isinstance(d.get('postTurnSummary'), dict) else {}
    riassunto_attuale = bool(riassunto) and d.get('postTurnSummaryFor') == d.get('lastAssistantUuid')
    if in_turno(d, ora_ms) if in_corso is None else in_corso:
        return 'domanda' if domanda else 'lavora'
    # action asked in the summary: waiting until you open the session after the end of the turn. Multiple-choice
    # questions stay until you answer
    if (riassunto_attuale and str(riassunto.get('needs_action') or '').strip() and ora_ms - attivita <= DOMANDA_MS
            and vista <= fine_turno):
        return 'domanda'
    # "finita" = the blue dot in Claude's sidebar (finished, or waiting for you to read something), routines included:
    # from the app's unread list (`non_letta`). If it cannot be read, from timestamps: the app updates lastFocusedAt
    # when you open the session, not while you look at it, so a turn that ended within 5 minutes of opening was seen
    if non_letta is not None:
        if non_letta:
            return 'finita'
    elif fine_turno > vista + 5 * MINUTO and ora_ms - fine_turno <= FINITA_MS:
        return 'finita'
    # already seen: stays in the bar for 3 hours
    if ora_ms - max(attivita, vista) <= FERMA_MS:
        return 'ferma'
    return None


# Families: the main session of a family is found by walking spawnedFrom up (the parent); the walk stops at a
# session without a parent, a detached one (lineageDetached), or when the parent is gone or archived. Parents are
# read only when needed and cached until their file changes
_MADRI: dict = {}  # file -> (mtime_ns, (title, parent id, detached, archived))


def _scheda_famiglia(f: Path) -> tuple | None:
    try:
        mt = f.stat().st_mtime_ns
    except OSError:
        return None
    voce = _MADRI.get(str(f))
    if voce and voce[0] == mt:
        return voce[1]
    try:
        d = json.loads(f.read_text(encoding='utf-8'))
    except (OSError, ValueError):
        return None
    sp = d.get('spawnedFrom') if isinstance(d.get('spawnedFrom'), dict) else {}
    dati = (d.get('title') or f.stem, sp.get('sessionId'), bool(d.get('lineageDetached')), bool(d.get('isArchived')))
    _MADRI[str(f)] = (mt, dati)
    return dati


def famiglia(cartella: Path, sessione: str, titolo: str, madre: str | None, staccata: bool) -> dict:
    """{'id', 'titolo'} of the main session of the family of `sessione` (itself if it is the main one)."""
    testa = {'id': sessione, 'titolo': titolo}
    if staccata:
        return testa
    for _ in range(10):  # guard against loops
        if not madre or not RE_SESSIONE.match(madre):
            break
        dati = _scheda_famiglia(cartella / f'{madre}.json')
        if dati is None or dati[3]:  # parent gone or archived: the family starts from the child
            break
        testa = {'id': madre, 'titolo': dati[0]}
        if dati[2]:
            break
        madre = dati[1]
    return testa


def _iso(ms: int) -> str | None:
    if not ms:
        return None
    return datetime.fromtimestamp(ms / 1000, tz=timezone.utc).isoformat(timespec='milliseconds').replace('+00:00', 'Z')


def leggi_sessioni(base: Path, ora_ms: float, cache: dict, trascrizioni: Path = CARTELLA_TRASCRIZIONI,
                   lette_da_app: Callable[[], set | None] | None = None) -> list[dict] | None:
    """Session list for the panel, already sorted; None if the app folder is missing. Reads only files touched in the
    last 3 days (plus those with the blue dot, from `lette_da_app`) and caches them until they change (there are
    hundreds, some large); transcript tails too."""
    if not base.is_dir():
        return None
    limite_s = (ora_ms - DOMANDA_MS) / 1000
    blu = lette_da_app() if lette_da_app else None
    out = []
    visti: set = set()
    for f in base.glob('*/*/local_*.json'):
        try:
            st = f.stat()
        except OSError:
            continue
        if st.st_mtime < limite_s and not (blu and f.stem in blu):
            continue
        visti.add(str(f))
        voce = cache.get(str(f))
        if not voce or voce[0] != st.st_mtime_ns:
            try:
                d = json.loads(f.read_text(encoding='utf-8'))
            except (OSError, ValueError):
                continue
            if not isinstance(d, dict):
                continue
            campi = {k: d.get(k) for k in ('sessionId', 'title', 'isArchived', 'lastActivityAt', 'lastTurnEdgeAt',
                                           'latestUserFrameAt', 'lastFocusedAt', 'scheduledTaskId', 'postTurnSummary',
                                           'postTurnSummaryFor', 'lastAssistantUuid', 'cliSessionId', 'lineageDetached')}
            sp = d.get('spawnedFrom') if isinstance(d.get('spawnedFrom'), dict) else {}
            campi['madre'] = sp.get('sessionId')
            voce = (st.st_mtime_ns, campi)
            cache[str(f)] = voce
        d = voce[1]
        righe = _coda(d.get('cliSessionId'), trascrizioni)
        corso = in_turno(d, ora_ms, righe)
        domanda = _nota_domanda(_domanda_in_sospeso(righe) if corso else None)
        stato = stato_sessione(d, ora_ms, domanda, corso, None if blu is None else d.get('sessionId') in blu)
        if not stato or not str(d.get('sessionId') or '').startswith('local_'):
            continue
        riassunto = d.get('postTurnSummary') if isinstance(d.get('postTurnSummary'), dict) else {}
        nota = (domanda or riassunto.get('needs_action')) if stato == 'domanda' else \
            riassunto.get('status_detail') if stato == 'finita' else ''
        titolo = d.get('title') or d['sessionId']
        out.append({
            'id': d['sessionId'], 'titolo': titolo, 'sezione': '', 'stato': stato,
            'ultimaAttivita': _iso(_ms(d.get('lastActivityAt'))), 'contesto': None, 'nota': str(nota or ''),
            'routine': bool(d.get('scheduledTaskId')), '_ms': _ms(d.get('lastActivityAt')),
            'famiglia': famiglia(f.parent, d['sessionId'], titolo, d.get('madre'), bool(d.get('lineageDetached'))),
        })
    # keep in memory only this round's sessions and transcript tails
    for k in [k for k in list(cache) if k not in visti]:
        cache.pop(k, None)
    cli_visti = {v[1].get('cliSessionId') for k, v in list(cache.items()) if isinstance(v, tuple)}
    for k in [k for k in list(_CODE) if k[0] not in cli_visti]:
        _CODE.pop(k, None)
    # same state: your sessions before scheduled tasks
    out.sort(key=lambda s: (RANGO[s['stato']], s['routine'], -s['_ms'] if s['stato'] in ('lavora', 'ferma') else s['_ms']))
    for s in out:
        del s['_ms']
    return out


class DatiExtra:
    """Optional JSON file (--data) for the screens this server does not compute: any of the keys below, same schema
    as the page's "pannello". Re-read when it changes; a half-written file keeps the last good copy."""
    CHIAVI = ('marketing', 'progetti', 'daFare', 'ufficio', 'limiti', 'routine')

    def __init__(self, percorso: Path | None):
        self.percorso = percorso
        self.impronta = None
        self.dati: dict = {}

    def leggi(self) -> dict:
        if self.percorso is None:
            return {}
        try:
            st = self.percorso.stat()
        except OSError:
            return self.dati
        impronta = (st.st_size, st.st_mtime_ns)
        if impronta != self.impronta:
            try:
                d = json.loads(self.percorso.read_text(encoding='utf-8-sig'))
            except (OSError, ValueError):
                return self.dati
            if isinstance(d, dict):
                self.dati, self.impronta = d, impronta
        return self.dati


class Stato:
    """/stato: sessions read from the app files, always fresh, plus the optional data file."""

    def __init__(self, sessioni_app: Callable[[float], list | None], extra: DatiExtra):
        self.sessioni_app = sessioni_app
        self.extra = extra

    def link_ammessi(self) -> set:
        return link_nei_dati(self.extra.leggi())

    def leggi(self, ora_ms: float) -> dict:
        try:  # an odd session file or transcript line must not switch the panel off
            sessioni = self.sessioni_app(ora_ms)
        except Exception:  # noqa: BLE001
            sessioni = None
        extra = self.extra.leggi()
        if sessioni is None and not extra:
            return {'pronto': False}
        scritto = extra.get('scrittoMs')
        scritto = float(scritto) if isinstance(scritto, (int, float)) else None
        pannello = {'versione': 1, 'scrittoMs': scritto if scritto is not None else ora_ms, 'sessioni': sessioni or []}
        for k in DatiExtra.CHIAVI:
            pannello[k] = extra.get(k)
        if pannello['progetti'] is None:  # the page shows "no active projects" for [], an error text for null
            pannello['progetti'] = []
        if isinstance(pannello['marketing'], dict):
            pannello['marketing'] = {'fermi': [], **pannello['marketing']}
        # the sidebar section is not in the app's session files: a data file may give it as sessioni[].sezione
        sezioni = {s.get('id'): s.get('sezione') for s in extra.get('sessioni') or [] if isinstance(s, dict)}
        for s in pannello['sessioni']:
            if not s.get('sezione') and sezioni.get(s.get('id')):
                s['sezione'] = sezioni[s['id']]
        # eta = age of the data file's figures (limits, routines): only when the file says when it was written
        eta = None if scritto is None else round(max(0.0, (ora_ms - scritto) / 1000))
        return {'pronto': True, 'eta': eta, 'pannello': pannello}


def carica_demo(percorso: Path) -> tuple[dict, dict, float]:
    """(pannello, previews by id, eta) from a demo file: a bare "pannello", {"pannello": ...}, {"stato": {"pannello":
    ...}, "anteprime": {...}}, or the demo page's data.js (window.DEMO_DATA = {...};)."""
    testo = percorso.read_text(encoding='utf-8-sig').strip()
    if not testo.startswith('{'):
        testo = testo[testo.index('{'):testo.rindex('}') + 1]
    d = json.loads(testo)
    anteprime = d.get('anteprime') if isinstance(d.get('anteprime'), dict) else {}
    contenitore = d.get('stato') if isinstance(d.get('stato'), dict) else d
    pannello = contenitore.get('pannello') if isinstance(contenitore.get('pannello'), dict) else d
    eta = contenitore.get('eta') if isinstance(contenitore.get('eta'), (int, float)) else pannello.get('_etaEsempio', 3)
    return pannello, anteprime, float(eta)


class StatoDemo:
    """--demo: a fixed "pannello", times shifted so that it always looks written a few seconds ago."""

    def __init__(self, percorso: Path):
        self.pannello, self.anteprime, self.eta = carica_demo(percorso)

    def link_ammessi(self) -> set:
        return link_nei_dati(self.pannello)

    def leggi(self, ora_ms: float) -> dict:
        return {'pronto': True, 'eta': round(self.eta), 'pannello': sposta_orari(self.pannello, ora_ms)}

    def anteprima(self, sessione: str) -> dict | None:
        """The card of a demo session: from the "anteprime" map if given, else from the session's "anteprima"."""
        delta = time.time() * 1000 - float(self.pannello.get('scrittoMs') or time.time() * 1000)
        if sessione in self.anteprime:
            out = json.loads(json.dumps(self.anteprime[sessione]))
            out['ultimaAttivita'] = _sposta(out.get('ultimaAttivita'), delta)
            return out
        for s in self.pannello.get('sessioni') or []:
            if s.get('id') == sessione:
                base = {'domanda': None, 'piano': None, 'fa': None, 'messaggio': s.get('nota') or None, 'resta': None}
                out = {'id': sessione, 'titolo': s.get('titolo'), 'stato': s.get('stato'), 'routine': bool(s.get('routine')),
                       'ultimaAttivita': _sposta(s.get('ultimaAttivita'), delta), **base, **(s.get('anteprima') or {})}
                if out['messaggio'] and not out.get('messaggioMd'):
                    out['messaggioMd'] = testo_md(out['messaggio'])
                if out['messaggio'] and not out['resta']:
                    out['messaggio'], out['resta'] = dividi_resta(out['messaggio'])
                return out
        return None


def chat_finta() -> Callable[..., dict]:
    """Demo stand-in for the Claude window: the mic toggles and "dictates" a fixed sentence."""
    prova = {'microfono': 'Off', 'testo': ''}

    def chat(azione: str, titolo: str, opzioni: list | None = None, multipla: bool = False,
             nuova: bool = False) -> dict:
        inviato = False
        if azione in ('rispondi', 'proponi'):
            print('answer', azione, titolo, opzioni, flush=True)
            return {**prova, 'sessione': titolo, 'inviato': True, 'domanda': False}
        if azione == 'cambia':
            prova['microfono'] = 'On' if prova['microfono'] == 'Off' else 'Off'
            if prova['microfono'] == 'Off':
                prova['testo'] = (prova['testo'] + ' ' if prova['testo'] else '') + \
                    'Draft the newsletter for next week and send it to me for approval.'
        elif azione == 'spegni':
            prova['microfono'] = 'Off'
        elif azione == 'invia':
            if not prova['testo']:
                return {'errore': 'Nothing to send: the chat is empty'}
            prova.update(microfono='Off', testo='')
            inviato = True
        print('chat', azione, titolo, prova, flush=True)
        return {**prova, 'sessione': titolo, 'inviato': inviato}

    return chat


def segna_vista(cartella: Path, sessione: str, ora_ms: float) -> None:
    """Seen-mark: one file per session opened from the panel, holding the time in ms, for other tools to read."""
    cartella.mkdir(parents=True, exist_ok=True)
    (cartella / sessione).write_text(str(int(ora_ms)), encoding='utf-8')


def titolo_pagina(pagina: Path) -> str:
    """The page <title>, which is also the title of the kiosk window."""
    try:
        m = re.search(rb'<title>\s*(.*?)\s*</title>', pagina.read_bytes(), re.S | re.I)
    except OSError:
        m = None
    return html.unescape(m.group(1).decode('utf-8', 'replace')) if m else 'Claude'


def crea_gestore(
    stato,
    apri: Callable[[str], None],
    viste: Path,
    pagina: Path,
    registro: Path | None = None,
    anteprima_di: Callable[[str], dict | None] | None = None,
    chat: Callable[..., dict] | None = None,
    davanti: Callable[[], bool] | None = None,
    tema: Path | None = None,
    cartella_nuova: Path | None = None,
):
    """stato: Stato or StatoDemo. anteprima_di: the card of a session. chat(azione, titolo, ...): mic, text and Send in
    the Claude window. tema: file of the chosen theme; None = remembered only while the server runs."""
    tema_in_memoria = {'tema': None}

    def tema_salvato() -> str | None:
        if tema is None:
            return tema_in_memoria['tema']
        try:
            t = tema.read_text(encoding='utf-8').strip()
        except OSError:
            return None
        return t if t in TEMI else None

    def salva_tema(valore: str) -> None:
        if tema is None:
            tema_in_memoria['tema'] = valore
            return
        tema.parent.mkdir(parents=True, exist_ok=True)
        tema.write_text(valore, encoding='utf-8')

    class Gestore(BaseHTTPRequestHandler):
        def _da_qui(self) -> bool:
            """Only requests for 127.0.0.1 or localhost on this port (against DNS rebinding, where a hostile page
            would talk to the server under its own name and X-Pannello alone is not enough); Origin, if any, the same."""
            porta = self.server.server_address[1]
            nomi = {f'127.0.0.1:{porta}', f'localhost:{porta}'}
            origine = self.headers.get('Origin')
            if self.headers.get('Host') in nomi and (origine is None or origine in {f'http://{n}' for n in nomi}):
                return True
            self._annota(f"refused: Host {str(self.headers.get('Host'))[:60]} Origin {str(origine)[:60]}")
            self._invia(403, b'host not allowed', 'text/plain; charset=utf-8')
            return False

        def do_GET(self):  # noqa: N802
            if not self._da_qui():
                return
            url = urlparse(self.path)
            percorso = url.path
            if percorso in ('/', '/index.html'):
                try:
                    corpo = RE_SCRIPT_DEMO.sub(b'', pagina.read_bytes())
                except OSError:
                    self._invia(500, b'panel page not found', 'text/plain; charset=utf-8')
                    return
                scelto = tema_salvato()
                if scelto:  # the page starts with the chosen theme, without a flash of the other one
                    corpo = RE_TEMA_PAGINA.sub(rb'\g<1>' + scelto.encode() + rb'\g<2>', corpo, count=1)
                self._invia(200, corpo, 'text/html; charset=utf-8')
            elif percorso == '/stato':
                corpo = json.dumps(stato.leggi(time.time() * 1000), ensure_ascii=False).encode('utf-8')
                self._invia(200, corpo, 'application/json; charset=utf-8')
            elif percorso == '/anteprima':
                # transcript text: only for the panel page (another site cannot add the header)
                if self.headers.get('X-Pannello') != '1':
                    self._rifiuta('missing X-Pannello header')
                    return
                sessione = (parse_qs(url.query).get('sessione') or [''])[0]
                if not RE_SESSIONE.match(sessione):
                    self._rifiuta(f'invalid session: {sessione[:80]}')
                    return
                dati = anteprima_di(sessione) if anteprima_di else None
                if dati is None:
                    self._invia(404, b'session not found', 'text/plain; charset=utf-8')
                    return
                self._invia(200, json.dumps(dati, ensure_ascii=False).encode('utf-8'), 'application/json; charset=utf-8')
            elif percorso in ('/apri', '/chat', '/tema'):
                self._invia(405, b'use POST', 'text/plain; charset=utf-8')
            else:
                self._invia(404, b'not found', 'text/plain; charset=utf-8')

        def do_POST(self):  # noqa: N802
            if not self._da_qui():
                return
            url = urlparse(self.path)
            if url.path not in ('/apri', '/chat', '/tema'):
                self._invia(404, b'not found', 'text/plain; charset=utf-8')
                return
            if self.headers.get('X-Pannello') != '1':
                self._rifiuta('missing X-Pannello header')
                return
            if url.path == '/tema':
                valore = (parse_qs(url.query).get('valore') or [''])[0]
                if valore not in TEMI:
                    self._rifiuta(f'invalid theme: {valore[:20]}')
                    return
                try:
                    salva_tema(valore)
                except OSError as e:
                    self._annota(f'theme not saved: {e}')
                    self._invia(500, b'theme not saved', 'text/plain; charset=utf-8')
                    return
                self._annota(f'theme: {valore}')
                self._invia(204, b'', 'text/plain; charset=utf-8')
                return
            if url.path == '/chat':
                self._chat(parse_qs(url.query))
                return
            q = parse_qs(url.query)
            sessione = (q.get('sessione') or [''])[0]
            link = (q.get('link') or [''])[0]
            if sessione:
                bersaglio = link_sessione(sessione)
                if not bersaglio:
                    self._rifiuta(f'invalid session: {sessione[:80]}')
                    return
            elif link and link_ammesso(link, stato.link_ammessi()):
                bersaglio = link
            elif (q.get('nuova') or [''])[0] == '1':
                bersaglio = link_nuova(cartella_nuova)
            else:
                self._rifiuta(f'link not allowed: {link[:80]}')
                return
            try:
                apri(bersaglio)
            except OSError as e:  # e.g. no program registered for claude://
                self._annota(f'open failed: {bersaglio[:80]}: {e}')
                self._invia(500, b'open failed', 'text/plain; charset=utf-8')
                return
            if sessione:
                segna_vista(viste, sessione, time.time() * 1000)
            # bring Claude to the front on the monitor: opened by a background process, Windows leaves it behind
            if davanti and bersaglio.startswith('claude://'):
                threading.Timer(0.6, davanti).start()
            self._annota(f'opened: {bersaglio[:70]}')
            self._invia(204, b'', 'text/plain; charset=utf-8')

        def _chat(self, q: dict):
            """Mic, text and Send in the Claude window; Send needs the session of the card (its title)."""
            azione = (q.get('azione') or ['leggi'])[0]
            sessione = (q.get('sessione') or [''])[0]
            if azione not in AZIONI_CHAT or (sessione and not RE_SESSIONE.match(sessione)):
                self._rifiuta(f'invalid request: {azione[:20]} {sessione[:80]}')
                return
            titolo, opzioni, scheda = '', None, {}
            # new session: no title, the script checks that the monitor shows the "new session" page
            nuova = (q.get('nuova') or [''])[0] == '1' and azione not in ('rispondi', 'proponi')
            if azione in ('invia', 'rispondi', 'proponi') and not nuova:
                scheda = (anteprima_di(sessione) if anteprima_di and sessione else None) or {}
                titolo = str(scheda.get('titolo') or '')
                if not titolo:
                    self._invia(409, json.dumps({'errore': 'session not found'}).encode('utf-8'), 'application/json')
                    return
            if azione in ('rispondi', 'proponi'):
                try:
                    opzioni = json.loads((q.get('opzioni') or ['[]'])[0])
                except ValueError:
                    opzioni = None
                if not isinstance(opzioni, list) or not opzioni or not all(isinstance(o, str) and o for o in opzioni):
                    self._rifiuta('invalid options')
                    return
                # only labels that the card of that session really shows ("proponi" presses the lowest button with
                # that name in the window)
                if azione == 'rispondi':
                    ammesse = {str(o.get('etichetta')) for o in ((scheda.get('domanda') or {}).get('opzioni') or [])
                               if isinstance(o, dict)}
                else:
                    ammesse = {str(o) for o in ((scheda.get('proposta') or {}).get('opzioni') or [])}
                if not set(opzioni) <= ammesse:
                    # usually the session went back to work and the box on the monitor is gone
                    self._annota(f'refused: option not on the card ({", ".join(opzioni)[:80]})')
                    self._invia(409, json.dumps({'errore': 'That choice is gone: the session is working again'},
                                                ensure_ascii=False).encode('utf-8'), 'application/json; charset=utf-8')
                    return
                # first the card's session on the monitor, then the click: otherwise the script may look for the
                # button in another session
                bersaglio = link_sessione(sessione)
                if bersaglio:
                    try:
                        apri(bersaglio)
                        time.sleep(1.5)
                    except OSError as e:
                        self._annota(f'open failed: {bersaglio[:80]}: {e}')
            multipla = (q.get('multipla') or [''])[0] == '1'
            dati = chat(azione, titolo, opzioni, multipla, nuova) if chat else {'errore': 'Claude chat not available'}
            if azione != 'leggi':  # reading runs every second while you dictate: no log lines
                self._annota(f'claude chat ({azione}{", new" if nuova else ""}'
                             f'{": " + ", ".join(opzioni) if opzioni else ""}): '
                             f'{dati.get("errore") or dati.get("microfono")}{" sent" if dati.get("inviato") else ""}'
                             f'{" (seen: " + str(dati["visti"])[:300] + ")" if dati.get("visti") else ""}')
            self._invia(409 if dati.get('errore') else 200, json.dumps(dati, ensure_ascii=False).encode('utf-8'),
                        'application/json; charset=utf-8')

        def _annota(self, riga: str):
            if registro:
                registro.parent.mkdir(parents=True, exist_ok=True)
                with registro.open('a', encoding='utf-8') as f:
                    f.write(f'{time.strftime("%Y-%m-%d %H:%M:%S")} {riga}\n')

        def _rifiuta(self, motivo: str):
            self._annota(f'refused: {motivo}')
            self._invia(400, motivo.encode('utf-8'), 'text/plain; charset=utf-8')

        def _invia(self, codice: int, corpo: bytes, tipo: str):
            self.send_response(codice)
            self.send_header('Cache-Control', 'no-store')
            if codice != 204:  # a 204 reply has neither body nor length
                self.send_header('Content-Type', tipo)
                self.send_header('Content-Length', str(len(corpo)))
            self.end_headers()
            if corpo and codice != 204:
                self.wfile.write(corpo)

        def log_message(self, *args):  # no line per request (pythonw has no console)
            pass

    return Gestore


# Window watchdog (--watchdog): the kiosk window can close by itself (strip switched off and on, position changed);
# if it is missing for two checks in a row the server reopens it with start_panel.ps1
SCRIPT_AVVIO = QUI / 'start_panel.ps1'


def finestra_pannello_aperta(titolo: str) -> bool:
    """A visible Edge window whose title starts with `titolo`."""
    import ctypes
    from ctypes import wintypes
    u = ctypes.windll.user32
    trovata = []

    @ctypes.WINFUNCTYPE(wintypes.BOOL, wintypes.HWND, wintypes.LPARAM)
    def guarda(h, _):
        if u.IsWindowVisible(h):
            buf = ctypes.create_unicode_buffer(256)
            u.GetWindowTextW(h, buf, 256)
            if buf.value.startswith(titolo) and _exe_di(h) == 'msedge.exe':
                trovata.append(h)
                return False
        return True

    u.EnumWindows(guarda, 0)
    return bool(trovata)


def numero_schermi() -> int:
    import ctypes
    return int(ctypes.windll.user32.GetSystemMetrics(80))  # SM_CMONITORS: screens Windows sees switched on


def riapri_pannello(porta: int, titolo: str) -> None:
    """Close the panel's Edge processes left without a window (matched by profile folder) and run start_panel.ps1."""
    def sq(s: str) -> str:  # PowerShell single-quoted string
        return "'" + str(s).replace("'", "''") + "'"
    comando = ("Get-CimInstance Win32_Process -Filter \"Name='msedge.exe'\" | Where-Object { $_.CommandLine "
               f"-like {sq('*' + PROFILO_EDGE + '*')} }} | ForEach-Object {{ try {{ Stop-Process -Id $_.ProcessId "
               "-Force -ErrorAction Stop } catch {} }; Start-Sleep -Seconds 2; "
               f"& {sq(SCRIPT_AVVIO)} -Port {int(porta)} -WindowTitle {sq(titolo)}")
    subprocess.Popen(['powershell', '-NoProfile', '-ExecutionPolicy', 'Bypass', '-WindowStyle', 'Hidden',
                      '-Command', comando], creationflags=0x08000000)


def sorveglia_finestra(annota: Callable[[str], None], aperta: Callable[[], bool], riapri: Callable[[], None],
                       ogni_s: float = 60, giri: int | None = None,
                       schermi: Callable[[], int] = numero_schermi) -> None:
    """Every minute: window missing twice in a row = reopen, then wait 5 minutes (the strip may be off; the start
    script waits up to 3). With a single screen (strip unplugged or off) it does not reopen, otherwise it would
    restart every few minutes forever; when the screen comes back the watch resumes."""
    mancante, giro, senza_schermo = 0, 0, False
    while giri is None or giro < giri:
        giro += 1
        time.sleep(ogni_s)
        try:
            if aperta():
                mancante = 0
                continue
            if schermi() < 2:
                if not senza_schermo:
                    annota('only one screen: the strip is missing, the panel will reopen when it is back')
                senza_schermo, mancante = True, 0
                continue
            if senza_schermo:
                annota('the strip is back: reopening the panel if its window is missing')
                senza_schermo = False
            mancante += 1
            if mancante >= 2:
                annota('panel window gone: reopening it')
                riapri()
                mancante = 0
                time.sleep(4 * ogni_s)
        except Exception as e:  # noqa: BLE001  the watchdog must never stop the server
            annota(f'window watchdog: {type(e).__name__}')


# Brightness sync (--brightness): the strip follows the main monitor via DDC/CI (VCP code 0x10). The main monitor is
# only read, never written
LUMINOSITA_OGNI_S = 30
LUMINOSITA_SCARTO = 0   # points added to the main monitor's value: 0 = same percentage
LUMINOSITA_MINIMA = 20  # the strip does not go below this (in the dark an auto-brightness main monitor goes very low)


def luminosita_voluta(principale: int | None, striscia: int | None, striscia_max: int = 100) -> int | None:
    """Value to write on the strip, or None: read failed or already aligned. It compares with the value read from the
    strip, not the last one written, so it realigns by itself after a restart or a screen switched off and on."""
    if principale is None or striscia is None:
        return None
    voluta = max(LUMINOSITA_MINIMA, min(striscia_max or 100, principale + LUMINOSITA_SCARTO))
    return None if voluta == striscia else voluta


def scegli_schermi(schermi: list[dict], nome_principale: str | None = None) -> tuple[dict, dict] | None:
    """(main, strip) among the physical monitors {'nome', 'larghezza', 'altezza', ...}: the strip by shape (at least
    3 times wider than tall, the same at any Windows scaling), the main one by name substring if given, otherwise the
    only other monitor. Exactly one of each, or None."""
    striscia = [s for s in schermi if s.get('altezza') and s['larghezza'] / s['altezza'] >= 3]
    altri = [s for s in schermi if s not in striscia]
    if nome_principale:
        altri = [s for s in altri if nome_principale.lower() in str(s.get('nome', '')).lower()]
    return (altri[0], striscia[0]) if len(altri) == 1 and len(striscia) == 1 else None


def giro_luminosita(nome_principale: str | None = None) -> str | None:
    """One DDC/CI round: read both monitors and, if needed, write the strip only. A log line when it writes or when
    something is off, otherwise None. Monitors are enumerated and released every round (a strip switched off and on
    changes the handles)."""
    import ctypes
    from ctypes import wintypes

    class MONITOR_FISICO(ctypes.Structure):
        _fields_ = [('handle', wintypes.HANDLE), ('nome', wintypes.WCHAR * 128)]

    class INFO(ctypes.Structure):
        _fields_ = [('cbSize', wintypes.DWORD), ('rcMonitor', wintypes.RECT), ('rcWork', wintypes.RECT),
                    ('dwFlags', wintypes.DWORD)]

    user32, dxva2 = ctypes.windll.user32, ctypes.windll.dxva2
    schermi, da_chiudere = [], []

    @ctypes.WINFUNCTYPE(wintypes.BOOL, wintypes.HMONITOR, wintypes.HDC, ctypes.POINTER(wintypes.RECT), wintypes.LPARAM)
    def ciascuno(hmon, _dc, _r, _lp):
        info = INFO()
        info.cbSize = ctypes.sizeof(info)
        user32.GetMonitorInfoW(hmon, ctypes.byref(info))
        n = wintypes.DWORD()
        if not dxva2.GetNumberOfPhysicalMonitorsFromHMONITOR(hmon, ctypes.byref(n)) or not n.value:
            return True
        fisici = (MONITOR_FISICO * n.value)()
        if not dxva2.GetPhysicalMonitorsFromHMONITOR(hmon, n, fisici):
            return True
        da_chiudere.append((n.value, fisici))
        r = info.rcMonitor
        for m in fisici:
            schermi.append({'nome': m.nome, 'larghezza': r.right - r.left, 'altezza': r.bottom - r.top,
                            'handle': m.handle})
        return True

    def leggi(handle) -> tuple[int | None, int]:
        tipo, valore, massimo = wintypes.DWORD(), wintypes.DWORD(), wintypes.DWORD()
        ok = dxva2.GetVCPFeatureAndVCPFeatureReply(handle, 0x10, ctypes.byref(tipo), ctypes.byref(valore),
                                                   ctypes.byref(massimo))
        return (valore.value, massimo.value) if ok else (None, 0)

    user32.EnumDisplayMonitors(None, None, ciascuno, 0)
    try:
        coppia = scegli_schermi(schermi, nome_principale)
        if not coppia:
            return 'brightness: main monitor or strip not found (' + ', '.join(s['nome'] for s in schermi) + ')'
        principale, striscia = coppia
        valore_principale, _ = leggi(principale['handle'])
        valore_striscia, massimo_striscia = leggi(striscia['handle'])
        voluta = luminosita_voluta(valore_principale, valore_striscia, massimo_striscia)
        if voluta is None:
            return None if valore_principale is not None and valore_striscia is not None else 'brightness: read failed'
        if not dxva2.SetVCPFeature(striscia['handle'], 0x10, voluta):
            return 'brightness: write to the strip failed'
        return f'brightness strip {valore_striscia} -> {voluta} (main {valore_principale})'
    finally:
        for n, fisici in da_chiudere:
            dxva2.DestroyPhysicalMonitors(n, fisici)


def segui_luminosita(annota: Callable[[str], None], giro: Callable[[], str | None] = giro_luminosita,
                     ogni_s: float = LUMINOSITA_OGNI_S, giri: int | None = None) -> None:
    """Every 30 seconds align the strip with the main monitor; only new lines go to the log (a screen switched off
    does not flood it)."""
    ultima, n = None, 0
    while giri is None or n < giri:
        n += 1
        try:
            riga = giro()
        except Exception as e:  # noqa: BLE001  brightness must never stop the server
            riga = f'brightness: {type(e).__name__}'
        if riga and riga != ultima:
            annota(riga)
        ultima = riga
        time.sleep(ogni_s)


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(description='Local server for the Claude touch panel.')
    p.add_argument('--port', type=int, default=PORTA, help=f'port on 127.0.0.1 (default {PORTA})')
    p.add_argument('--page', type=Path, help='panel page (default: index.html next to this file, else ../demo/index.html)')
    p.add_argument('--data', type=Path, help='JSON file with any of the keys ' + ', '.join(DatiExtra.CHIAVI) +
                   ' (same schema as the page), merged into the panel and re-read when it changes')
    p.add_argument('--demo', type=Path, help='serve this fixed panel JSON (or the demo data.js) instead of reading '
                   'the Claude app; nothing is opened or clicked')
    p.add_argument('--state-dir', type=Path, default=CARTELLA_STATO,
                   help='log, theme and seen-marks (default ~/.claude/touch-panel)')
    p.add_argument('--app-dir', type=Path, help='Claude desktop app data folder (default: found under %%APPDATA%% or '
                   '%%LOCALAPPDATA%%)')
    p.add_argument('--claude-dir', type=Path, default=CLAUDE,
                   help='Claude Code folder holding projects/ transcripts (default: CLAUDE_CONFIG_DIR or ~/.claude)')
    p.add_argument('--your-move-marker', default=MARCATORE_RESTA,
                   help='start of the closing line that says what is left for you (default "Your move:"; '
                   '"A te resta:" is always accepted too)')
    p.add_argument('--new-session-folder', type=Path, help='folder for sessions started with the panel\'s + button')
    p.add_argument('--watchdog', action='store_true', help='reopen the kiosk window with start_panel.ps1 if it closes')
    p.add_argument('--window-title', help='title prefix of the kiosk window (default: the page <title>)')
    p.add_argument('--brightness', action='store_true', help='make the strip follow the main monitor brightness '
                   '(DDC/CI)')
    p.add_argument('--main-monitor', help='substring of the main monitor name, if more than one other monitor')
    a = p.parse_args(argv)

    imposta_marcatore(a.your_move_marker)
    pagina = a.page or next((x for x in (QUI / 'index.html', QUI.parent / 'demo' / 'index.html') if x.is_file()),
                            QUI / 'index.html')
    registro = a.state_dir / 'server.log'

    def annota(riga: str) -> None:
        try:
            registro.parent.mkdir(parents=True, exist_ok=True)
            with registro.open('a', encoding='utf-8') as f:
                f.write(f'{time.strftime("%Y-%m-%d %H:%M:%S")} {riga}\n')
        except OSError:
            pass

    if a.demo:
        demo = StatoDemo(a.demo)
        gestore = crea_gestore(
            demo, apri=lambda link: print('open', link, flush=True),  # in the demo nothing is opened
            viste=Path(tempfile.gettempdir()) / 'claude-touch-panel-demo-seen', pagina=pagina,
            registro=None,  # demo answers must not look like real ones in the log
            anteprima_di=demo.anteprima, chat=chat_finta(), davanti=None, tema=None,
            cartella_nuova=a.new_session_folder)
    else:
        app = a.app_dir or APP
        sessioni_dir, memoria_dir = app / 'claude-code-sessions', app / 'Local Storage' / 'leveldb'
        trascrizioni = a.claude_dir / 'projects'
        cache: dict = {}
        stato = Stato(lambda ora: leggi_sessioni(sessioni_dir, ora, cache, trascrizioni,
                                                 lette_da_app=lambda: non_lette(memoria_dir)),
                      DatiExtra(a.data))
        gestore = crea_gestore(
            stato, apri=os.startfile,  # ShellExecute: claude:// to the app, https:// to the default browser
            viste=a.state_dir / 'seen', pagina=pagina, registro=registro,
            anteprima_di=lambda s: anteprima(s, time.time() * 1000, sessioni_dir, trascrizioni,
                                             lette_da_app=lambda: non_lette(memoria_dir)),
            chat=chat_claude, davanti=claude_davanti, tema=a.state_dir / 'theme.txt',
            cartella_nuova=a.new_session_folder)
    try:
        server = ThreadingHTTPServer(('127.0.0.1', a.port), gestore)
    except OSError:
        print(f'port {a.port} is busy: is the panel server already running?', file=sys.stderr)
        return 0  # usually the server is already running (autostart plus a manual start)
    if a.watchdog:
        titolo = a.window_title or titolo_pagina(pagina)
        threading.Thread(target=sorveglia_finestra, daemon=True, args=(
            annota, lambda: finestra_pannello_aperta(titolo), lambda: riapri_pannello(a.port, titolo))).start()
    if a.brightness:
        threading.Thread(target=segui_luminosita, daemon=True, args=(
            annota, lambda: giro_luminosita(a.main_monitor))).start()
    print(f'Claude touch panel on http://localhost:{a.port}/ ({"demo" if a.demo else "live"}, page {pagina})', flush=True)
    server.serve_forever()
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
