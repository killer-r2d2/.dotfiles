# Gemeinsamer Workflow für macOS

Dieses Paket verbindet lokale Sitzungen von Codex, Cursor Agent und Claude Code mit denselben Regeln und Git-Prüfungen. Es nutzt zsh, Git und das Python 3.9 oder neuer aus den Apple Command Line Tools. Der Installer benötigt weder sudo noch Netzwerkzugriff.

## Installation

Öffne `Installieren.command` im Finder. Alternativ stehen im Paketordner diese Befehle zur Verfügung.

```zsh
./install.sh --dry-run
./install.sh
```

1. Der Installer kopiert die editierbaren Quellen nach `~/.dotfiles/ai`. Bestehende Versionen mit unbekannten Änderungen bleiben geschützt. Git-Branch, Index und Commits im Dotfiles-Repository bleiben unangetastet. Die neuen Dateien sind zunächst unversioniert.
2. Unter `~/.config/ai` legt er eine lokale ausführbare Kopie an. Damit ändert ein Branch-Wechsel in den Dotfiles keine laufenden Hooks. Passe später die Quellen unter `~/.dotfiles/ai` an und starte `~/.dotfiles/ai/install.sh` erneut.
3. Die Agenteneinstellungen werden ergänzt. Private Einstellungen und Sicherungen bleiben außerhalb des Dotfiles-Ordners. Der Installer akzeptiert die geprüfte ursprüngliche und die überarbeitete Codex-Version. Bei abweichenden Codex-Regeln oder einer unbekannten alten workflow.py bricht er vor dem Schreiben ab. Das gilt auch für ungültiges JSON und symbolische Links an den zu ersetzenden Dateien.
4. Starte neue Sitzungen. Prüfe in Codex unter **Einstellungen → Hooks** oder über `/hooks` die aufgelisteten Befehle und gib die gewünschten neuen Hooks frei. Der Installer setzt keine Vertrauensfreigaben und aktiviert keine zentral deaktivierten Hooks.

## So laden die Agenten die Regeln

| Agent | Anbindung |
| --- | --- |
| [Codex](https://developers.openai.com/codex/hooks/) | Der Installer synchronisiert die gemeinsame AGENTS.md nach ~/.codex/AGENTS.md. Er ergänzt fehlende Registrierungen in hooks.json. Der bisherige Pfad ~/.codex/hooks/workflow.py leitet Aufrufe weiter. |
| [Claude Code](https://code.claude.com/docs/en/memory) | Bei einer neuen Installation importiert `~/.claude/rules/ai-workflow.md` die gemeinsamen Regeln. Die persönliche `CLAUDE.md` und ihr mögliches Linkziel bleiben unverändert. Der Installer ergänzt [Hooks](https://code.claude.com/docs/en/hooks) in einer regulären settings.json und setzt die Commit-Attribution auf leer, sofern sie noch nicht konfiguriert ist. |
| [Cursor Agent](https://cursor.com/docs/agent/hooks) | ~/.cursor/hooks.json lädt die Regeln per sessionStart, prüft Shell-Befehle vor der Ausführung und erinnert nach Bearbeitungen an Tests. Die User Rules der Oberfläche bleiben erhalten. |

Die Standardpfade für Codex und Claude berücksichtigen beim Installieren gesetzte Variablen CODEX_HOME und CLAUDE_CONFIG_DIR. Nutze für benutzerdefinierte Umgebungen das Terminal. Cursor benötigt Unterstützung für sessionStart und additional_context. Beim Einsatz in der Cloud sind die lokalen Dateien nicht verfügbar. Nutze dort versionierte Projektregeln und CI.

Falls auch `~/.claude/settings.json` ein symbolischer Link ist, bleibt er erhalten. Der Installer legt dann die Claude-Hooks separat unter `~/.config/ai/claude-hooks.json` ab und meldet dies. Ergänze in diesem Fall die dort aufgeführten Einträge in den jeweiligen Ereignislisten unter `hooks` in deiner eigenen Konfiguration. Behalte vorhandene Einträge bei. Erst danach sind die zusätzlichen Claude-Hooks registriert. Die gemeinsame Regeldatei funktioniert unabhängig davon. Ein bereits vom früheren Installer gesetzter Import in einer regulären CLAUDE.md bleibt bestehen.

## Git und vorhandene Hooks

Der Installer ergänzt `core.hooksPath` in der Git-Konfiguration unter `~/.config/git/config` oder XDG_CONFIG_HOME. Die Einstellung betrifft auch manuelle lokale Commits. Ein vorhandener eigener globaler Hook-Pfad oder GIT_CONFIG_GLOBAL bleibt unverändert. In diesem Fall meldet der Installer, dass die zentralen Git-Hooks dort nicht aktiv sind. Repository-Einstellungen wie Husky haben Vorrang. Prüfe pro Repository den effektiven Pfad mit

```zsh
git config --show-origin --get core.hooksPath
```

- **pre-commit** führt zuerst den ausführbaren lokalen Hook aus. Danach prüft er main/master, bestimmte sensible Dateinamen, bekannte Token-Muster und Whitespace im Index.
- **commit-msg** prüft nach dem lokalen Hook die Nachricht auf Conventional-Commit-Format, Jira-Key aus dem Branch und Co-Authored-By. Für die automatisch erzeugte Merge-Betreffzeile bei vorhandenem MERGE_HEAD entfällt die Format- und Ticketprüfung. Die Sprache prüft das Skript nicht.
- Der Dispatcher leitet die in `install.py` unter `FORWARD` aufgelisteten Ereignisse einschließlich pre-push, post-checkout und post-commit an ausführbare Dateien im gemeinsamen Git-Hook-Ordner weiter. Eigene Hook-Typen und Spezialfälle wie push-to-checkout, proc-receive und fsmonitor-watchman benötigen eine separate Integration. Prüfe dies vor dem Einsatz mit Server-Repositories.
- In Projekten mit eigenem Hook-Pfad können die bestehenden Hooks nach ihren Prüfungen `"$HOME/.config/ai/workflow.py" pre-commit` bzw. `"$HOME/.config/ai/workflow.py" commit-msg -- "$1"` aufrufen. Der Installer verändert keine Projektdateien.
- Lokale [Git-Hooks](https://git-scm.com/docs/githooks) können umgangen werden. Der Token-Scan erfasst nur einige Muster in Textänderungen. Verbindliche Teamregeln gehören zusätzlich in die CI.

## Nutzung

```zsh
workflow="$HOME/.config/ai/workflow.py"
"$workflow" verify --dry-run
"$workflow" before-stage
git add -- src/navigation.js
git diff --cached
"$workflow" check 'fix(navigation): correct dropdown hover (STW-18)' --paths src/navigation.js
```

Ersetze im Beispiel Ticket, Betreff und Pfade durch die beabsichtigten Änderungen. Bei Umbenennungen beide Pfade angeben. `before-stage` meldet einen belegten Index. `check` vergleicht die vollständige Pfadliste. Beide sind explizite Schritte. Ein nativer Git-Hook kennt die beabsichtigte Auswahl und die Herkunft einzelner Hunks nicht. Kontrolliere den Diff auch bei Änderungen innerhalb derselben Datei.

`new` erstellt einen Worktree mit dem bisherigen Branch-Präfix codex/. Prüfe vor `setup` die Installationsskripte im neuen Worktree. `setup`, `format` und `verify` können Projektcode ausführen. Nutze diese Befehle nur in vertrauenswürdigen Projekten.

## Tests und Rücknahme

```zsh
cd ~/.dotfiles/ai
/usr/bin/python3 -I tests/workflow_test.py ./workflow.py
/usr/bin/python3 -I tests/integration.py
```

Beide Tests verwenden temporäre Verzeichnisse. Die Tests prüfen lokale Git-Commits, Hook-Daten und Einstellungen. Sie starten keine Agenten und installieren keine Abhängigkeiten.

Die Sicherungen liegen unter `~/.local/state/ai-workflow` und können private Konfigurationen enthalten. Halte sie lokal. Prüfe die Rücknahme der letzten Installation mit

```zsh
~/.dotfiles/ai/install.sh --rollback --dry-run
~/.dotfiles/ai/install.sh --rollback
```

Die Rücknahme stellt die vorherigen Dateien wieder her, einschließlich der Git-Einstellungen. Sie entfernt bei der Erstinstallation neu angelegte Dateien, auch die damaligen Kopien unter ~/.dotfiles/ai. Bei zwischenzeitlich geänderten betroffenen Dateien bricht sie ab. Leere Ordner und private Sicherungen bleiben bestehen.
