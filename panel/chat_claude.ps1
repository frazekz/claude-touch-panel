# Claude chat from the touch panel: Claude's own microphone, the dictated text shown on the panel, Send from the panel.
# Uses Windows UI Automation on the Claude desktop window:
# - microphone: the "Hold to record" button next to Send is a toggle (TogglePattern);
# - text: the "Prompt" field (ValuePattern);
# - send: the chat's Send button (InvokePattern, the one on the row of the Prompt field), only if the monitor shows
#   the requested session: the page document is named "<session title> - Claude Code";
# - answer to a multiple-choice question: each option is a toggle button "<label> <description>" above the chat,
#   with its own Send; the chosen options are switched on and that Send is pressed;
# - end-of-turn choice (proponi): the button named like the answer, the lowest one, near the chat.
# The window labels depend on the app language: English and Italian are built in, add yours with the -*Labels
# parameters.
# Usage: powershell -NoProfile -File chat_claude.ps1 -Azione leggi|cambia|spegni|invia|rispondi|proponi
#        [-Titolo "<title>"] [-Opzioni <base64 of JSON ["label", ...]>] [-Multipla si|no] [-Nuova si|no]
#        (leggi = read, cambia = toggle mic, spegni = mic off, invia = send, rispondi = answer, proponi = choose;
#        base64 avoids quoting problems on the command line)
# Replies with one JSON line: {"microfono":"On|Off","testo":"...","sessione":"...","inviato":false} or {"errore":"..."}.
param(
  [ValidateSet('leggi', 'cambia', 'spegni', 'invia', 'rispondi', 'proponi')][Alias('Action')][string]$Azione = 'leggi',
  [Alias('Title')][string]$Titolo = '',
  [Alias('Options')][string]$Opzioni = 'W10=',
  [ValidateSet('si', 'no')][Alias('Multiple')][string]$Multipla = 'no',
  # new session by voice: mic and Send only if the monitor shows the "new session" page, which has no
  # "<title> - Claude Code" document
  [ValidateSet('si', 'no')][Alias('NewSession')][string]$Nuova = 'no',
  # UI labels of the Claude window (English, Italian)
  [string[]]$MicLabels = @('Hold to record', 'Tieni premuto per registrare'),
  [string]$MicPattern = '(?i)record|registr|dictat|dett|microph|microf',
  [string[]]$SendLabels = @('Send', 'Invia'),
  [string[]]$PromptLabels = @('Prompt'),
  [string]$DocumentSuffix = ' - Claude Code'
)
$ErrorActionPreference = 'Stop'
# ASCII-only JSON (accented letters escaped): the output to Python does not depend on the console code page
function Fine($dati) {
  $json = $dati | ConvertTo-Json -Compress
  $sb = New-Object System.Text.StringBuilder
  foreach ($c in $json.ToCharArray()) {
    if ([int]$c -gt 127) { [void]$sb.AppendFormat('\u{0:x4}', [int]$c) } else { [void]$sb.Append($c) }
  }
  $sb.ToString()
  exit 0
}
try {
  Add-Type -AssemblyName UIAutomationClient, UIAutomationTypes
  $A = [System.Windows.Automation.AutomationElement]
  $giu = [System.Windows.Automation.TreeScope]::Descendants
  $p = Get-Process claude -ErrorAction SilentlyContinue | Where-Object { $_.MainWindowHandle -ne 0 } | Select-Object -First 1
  if (-not $p) { Fine @{ errore = 'Claude is not open' } }
  $radice = $A::FromHandle($p.MainWindowHandle)
  function Condizione($proprieta, $valore) { New-Object System.Windows.Automation.PropertyCondition($proprieta, $valore) }
  function Trova($nome, $tipo) {
    $c = New-Object System.Windows.Automation.AndCondition((Condizione $A::NameProperty $nome), (Condizione $A::ControlTypeProperty $tipo))
    $radice.FindFirst($giu, $c)
  }
  # first element found among several possible names (one per app language)
  function TrovaUno($nomi, $tipo) {
    foreach ($n in $nomi) { $e = Trova $n $tipo; if ($e) { return $e } }
    return $null
  }
  $Pulsante = [System.Windows.Automation.ControlType]::Button

  # session open on the monitor
  $aperta = ''
  foreach ($d in $radice.FindAll($giu, (Condizione $A::ControlTypeProperty ([System.Windows.Automation.ControlType]::Document)))) {
    $n = [string]$d.Current.Name
    if ($n.Length -gt $DocumentSuffix.Length -and $n.EndsWith($DocumentSuffix)) { $aperta = $n.Substring(0, $n.Length - $DocumentSuffix.Length); break }
  }

  # microphone: by name; while recording the name may change, then a toggle whose name talks about recording
  $mic = TrovaUno $MicLabels $Pulsante
  if (-not $mic) {
    foreach ($b in $radice.FindAll($giu, (Condizione $A::ControlTypeProperty $Pulsante))) {
      if ($b.Current.Name -match $MicPattern -and
          $b.GetSupportedPatterns() -contains [System.Windows.Automation.TogglePattern]::Pattern) { $mic = $b; break }
    }
  }
  if (-not $mic) { Fine @{ errore = 'Claude microphone not found: open the session on the monitor' } }
  $interruttore = $mic.GetCurrentPattern([System.Windows.Automation.TogglePattern]::Pattern)

  $campo = TrovaUno $PromptLabels ([System.Windows.Automation.ControlType]::Edit)
  function Testo { if ($campo) { [string]$campo.GetCurrentPattern([System.Windows.Automation.ValuePattern]::Pattern).Current.Value } else { '' } }
  $rigaChat = if ($campo) { $campo.Current.BoundingRectangle.Y + $campo.Current.BoundingRectangle.Height / 2 } else { [double]::MaxValue }

  # Send buttons: the chat one sits next to the microphone, on the same row even when the text wraps on several
  # lines; the one of an open question sits above the Prompt field (measuring from the field centre fails with a
  # long dictated text, because the field grows)
  function Classifica($candidati, [double]$rigaMic, [double]$cimaCampo) {
    $chat = $null; $domanda = $null
    foreach ($c in $candidati) {
      $r = $c.r
      if ([math]::Abs(($r.Y + $r.Height / 2) - $rigaMic) -lt 60) { $chat = $c } elseif ($r.Y + $r.Height -lt $cimaCampo - 10) { $domanda = $c }
    }
    , @($chat, $domanda)
  }
  function CercaInvia {
    $rm = $mic.Current.BoundingRectangle
    $cima = if ($campo) { [math]::Min($campo.Current.BoundingRectangle.Y, $rm.Y) } else { $rm.Y }
    $candidati = @(foreach ($b in $radice.FindAll($giu, (Condizione $A::ControlTypeProperty $Pulsante))) {
      if ($b.Current.Name -in $SendLabels) { [pscustomobject]@{ el = $b; r = $b.Current.BoundingRectangle } }
    })
    $scelti = Classifica $candidati ($rm.Y + $rm.Height / 2) $cima
    $script:inviaChat = if ($scelti[0]) { $scelti[0].el } else { $null }
    $script:inviaDomanda = if ($scelti[1]) { $scelti[1].el } else { $null }
    $script:visti = ($candidati | ForEach-Object { "$($_.el.Current.Name) y=$([int]$_.r.Y)" }) -join ', '
  }
  $inviaChat = $null; $inviaDomanda = $null; $visti = ''
  CercaInvia
  function SessioneGiusta {
    if ($Nuova -eq 'si') {
      if ($aperta) { Fine @{ errore = "The monitor shows the session $aperta, not the new one: tap + again" } }
      return
    }
    if (-not $Titolo -or $aperta -ne $Titolo) {
      Fine @{ errore = "The monitor shows another session ($aperta): tap the face again" }
    }
  }

  $inviato = $false
  switch ($Azione) {
    'cambia' { if ($Nuova -eq 'si') { SessioneGiusta }; $interruttore.Toggle(); Start-Sleep -Milliseconds 300 }
    'spegni' { if ([string]$interruttore.Current.ToggleState -eq 'On') { $interruttore.Toggle(); Start-Sleep -Milliseconds 300 } }
    'invia' {
      SessioneGiusta
      if ($inviaDomanda) { Fine @{ errore = 'A question is open: pick an option' } }
      if ([string]$interruttore.Current.ToggleState -eq 'On') { $interruttore.Toggle(); Start-Sleep -Milliseconds 1500 }
      # right after the mic is switched off Claude may still be writing the text: wait up to 6 seconds
      for ($i = 0; $i -lt 20 -and -not ($inviaChat -and $inviaChat.Current.IsEnabled -and (Testo).Trim()); $i++) {
        Start-Sleep -Milliseconds 300; CercaInvia
      }
      if (-not (Testo).Trim()) { Fine @{ errore = 'Nothing to send: the chat is empty' } }
      if (-not $inviaChat -or -not $inviaChat.Current.IsEnabled) {
        $rm = $mic.Current.BoundingRectangle
        Fine @{ errore = "The Claude Send button is not available (microphone y=$([int]$rm.Y); seen: $visti)" }
      }
      $inviaChat.GetCurrentPattern([System.Windows.Automation.InvokePattern]::Pattern).Invoke()
      Start-Sleep -Milliseconds 500
      $inviato = $true
    }
    'proponi' {
      # end-of-turn button: its name is the answer; press the lowest one, near the chat, as a person would. If it is
      # missing, the error says which buttons are above the chat
      SessioneGiusta
      $scelta = [string](@([System.Text.Encoding]::UTF8.GetString([Convert]::FromBase64String($Opzioni)) | ConvertFrom-Json)[0])
      if (-not $scelta) { Fine @{ errore = 'No choice given' } }
      $tutti = @($radice.FindAll($giu, (Condizione $A::ControlTypeProperty $Pulsante)))
      $uguali = @($tutti | Where-Object { $n = [string]$_.Current.Name; $n.Trim() -eq $scelta -or $n.Trim().StartsWith("$scelta ") })
      if (-not $uguali.Count) {
        $vicini = ($tutti | Where-Object { $_.Current.BoundingRectangle.Y -gt $rigaChat - 500 -and $_.Current.BoundingRectangle.Y -lt $rigaChat } |
          ForEach-Object { $n = $_.Current.Name; if ($n.Length -gt 25) { $n.Substring(0, 25) } else { $n } }) -join ' | '
        # a plain sentence for the card; the buttons seen go only to the server log
        Fine @{ errore = 'The choice is no longer on the monitor: the session is working again or the box is closed'; visti = $vicini }
      }
      $giusto = $uguali | Sort-Object { $_.Current.BoundingRectangle.Y } | Select-Object -Last 1
      $giusto.GetCurrentPattern([System.Windows.Automation.InvokePattern]::Pattern).Invoke()
      Start-Sleep -Milliseconds 500
      $inviato = $true
    }
    'rispondi' {
      SessioneGiusta
      if (-not $inviaDomanda) { Fine @{ errore = 'No open question on the monitor' } }
      $scelte = @([System.Text.Encoding]::UTF8.GetString([Convert]::FromBase64String($Opzioni)) | ConvertFrom-Json)
      if (-not $scelte.Count) { Fine @{ errore = 'No option chosen' } }
      $interruttori = @()
      foreach ($b in $radice.FindAll($giu, (Condizione $A::ControlTypeProperty $Pulsante))) {
        if ($b.Current.BoundingRectangle.Y -lt $rigaChat - 80 -and
            $b.GetSupportedPatterns() -contains [System.Windows.Automation.TogglePattern]::Pattern) { $interruttori += $b }
      }
      foreach ($s in $scelte) {
        $trovato = $interruttori | Where-Object { $_.Current.Name -eq $s -or $_.Current.Name.StartsWith("$s ") } | Select-Object -First 1
        if (-not $trovato) {
          $visti = ($interruttori | ForEach-Object { $n = $_.Current.Name; if ($n.Length -gt 30) { $n.Substring(0, 30) } else { $n } }) -join ' | '
          Fine @{ errore = "Option not found on the monitor: $s (seen: $visti)" }
        }
        $t = $trovato.GetCurrentPattern([System.Windows.Automation.TogglePattern]::Pattern)
        # single choice: the first option already reads "On" but is only highlighted; without a toggle Send sends
        # nothing. Always toggle; with multiple choice only if it is off, so as not to switch it off
        if ($Multipla -ne 'si' -or [string]$t.Current.ToggleState -ne 'On') { $t.Toggle(); Start-Sleep -Milliseconds 300 }
      }
      $inviaDomanda.GetCurrentPattern([System.Windows.Automation.InvokePattern]::Pattern).Invoke()
      Start-Sleep -Milliseconds 500
      $inviato = $true
    }
  }
  Fine @{ microfono = [string]$interruttore.Current.ToggleState; testo = (Testo); sessione = $aperta; inviato = $inviato;
          domanda = [bool]$inviaDomanda }
} catch {
  Fine @{ errore = $_.Exception.Message }
}
