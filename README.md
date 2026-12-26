# 7vWPumpe

- `7vwpumpe.yaml` ist der Einstieg für das ESP32 DevKit V1 (GPIO16/17).
- `7vwpumpe-esp8266.yaml` ist der Einstieg für den Wemos D1 mini (GPIO3/1).
- `7vwpumpe-common.yaml` enthält die gemeinsamen Sensoren, Schreibfunktionen und Einstellungen. Änderungen an Anlagenadressen erfolgen dort.

Beide Varianten verwenden denselben Gerätenamen. Nur eine Variante gleichzeitig unter diesem Namen betreiben. Vor einem Wechsel die bisherige Instanz außer Betrieb nehmen oder Gerätename und gegebenenfalls Entitätszuordnung bewusst anpassen.

Die lokalen Zugangsdaten stehen in der ignorierten `secrets.yaml`. Die externe Komponente wird weiterhin vom konfigurierten GitHub-Branch geladen. Die lokale Änderung der Komponente wird dadurch erst nach Veröffentlichung auf diesem Branch verwendet.

Historische Anlagendokumentation liegt unter [legacy-vitocal](../docs/legacy-vitocal/README.md). Die dort beschriebenen alten YAML-Pfade und Teststände dienen der Nachvollziehbarkeit.

## Lokale CLI

ESPHome 2026.12.2 wurde in `.esphome/cli-venv` installiert. Aus diesem Verzeichnis:

```bash
.esphome/cli-venv/bin/esphome config 7vwpumpe.yaml
.esphome/cli-venv/bin/esphome compile 7vwpumpe.yaml
.esphome/cli-venv/bin/esphome compile 7vwpumpe-esp8266.yaml
```

Die Builds verwenden getrennte Verzeichnisse unter `.esphome/build`. Der erste Build lädt die Toolchains und Frameworks herunter. ESPHome legt dafür auch Dateien in `~/.cache/esphome` ab. Die Befehle oben übertragen keine Firmware.
