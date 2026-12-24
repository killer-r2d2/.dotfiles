# Persönliche Git-Prüfungen für Husky

Das Modul ergänzt den lokalen AI-Workflow unter macOS. Die Projektdateien und das lokale `core.hooksPath` bleiben unverändert. Es verwendet die vorhandenen Befehle `workflow.py pre-commit` und `workflow.py commit-msg`.

## Einrichtung

Nach der Basisinstallation im Ordner mit dieser README ausführen.

```zsh
/usr/bin/python3 -I install.py --dry-run
/usr/bin/python3 -I install.py
```

Das Modul sichert die betroffenen Dateien unter `~/.local/state/ai-workflow/husky/`. Es legt die Quellen unter `~/.dotfiles/ai/husky` und die verwendeten Skripte unter `~/.config/ai/husky` ab. Es ergänzt die persönliche Husky-Initialisierung und die Git-Konfiguration im XDG-Konfigurationsverzeichnis, standardmäßig `~/.config`. Eine zweite Ausführung mit demselben Stand ändert nichts.

## Verhalten

- **Vorhandene Hooks in Husky 9** laufen zuerst. Nach erfolgreichem Skriptende prüft ein EXIT-Trap den aktualisierten Index oder die Commit-Nachricht. Ein fehlgeschlagener Projekt-Hook bleibt ein Fehler. Ist in der persönlichen Initialisierung schon ein EXIT-Trap eingerichtet, bleibt er erhalten und die persönliche Prüfung läuft vor dem Projekt-Hook.
- **Fehlende Projekt-Hooks** laden die Initialisierung in Husky 9 gar nicht. Zwei [konfigurierte Git-Hooks](https://git-scm.com/docs/git-hook) ergänzen diese Ereignisse bei Git-Versionen mit Unterstützung für `git hook list`. Das Skript prüft den wirksamen Hook-Pfad und überspringt die bereits über Husky abgedeckten Fälle. Bei älteren Layouts mit dem Pfad `.husky` laufen die konfigurierten Prüfungen vor den Projekt-Hooks.
- **Apple-Git 2.39.5** ignoriert die zusätzlichen Konfigurationseinträge. Bei Projekten mit ausschließlich pre-commit prüft diese Version über Husky nur den Index. Für beide Prüfungen den aktuellen [Homebrew-Git](https://formulae.brew.sh/formula/git) mit `brew install git` installieren und Git-Clients gegebenenfalls auf das Homebrew-Binary umstellen. Die Konfiguration ist bereits vorbereitet.
- **Andere Projekte** verwenden ihre bestehende Hook-Konfiguration. Die Ergänzung respektiert `HUSKY=0`. Lokale Prüfungen sind keine Garantie für die CI. Bei Git-Clients mit einer eigenen Konfigurationsdatei oder ohne Unterstützung für Git-Hooks hängt die Ausführung vom Client ab.

## Überprüfen

In einem Husky-Repository zeigt der erste Befehl weiterhin den Pfad des Projekts. Die beiden letzten Befehle zeigen bei einer unterstützten Git-Version die Einträge `ai-husky-index` und `ai-husky-message` sowie eventuell die Husky-Skripte an.

```zsh
git config --show-origin --get core.hooksPath
git hook list pre-commit
git hook list commit-msg
```

Die Tests legen nur temporäre Repositories an. Sie verwenden standardmäßig einen minimalen Husky-Dispatcher.

```zsh
/usr/bin/python3 -I ~/.dotfiles/ai/husky/test.py
```

## Rücknahme

Vor dem Entfernen der Basisinstallation zuerst dieses Modul zurücknehmen. Verwende den bei der Einrichtung ausgegebenen Sicherungsordner. Eine Änderung seit der Installation bricht die Rücknahme vor dem Schreiben ab.

```zsh
/usr/bin/python3 -I ~/.dotfiles/ai/husky/install.py --rollback /absoluter/Pfad/zur/Sicherung --dry-run
/usr/bin/python3 -I ~/.dotfiles/ai/husky/install.py --rollback /absoluter/Pfad/zur/Sicherung
```
