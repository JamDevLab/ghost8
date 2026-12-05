<div align="center">

<img src="res/drawable-nodpi/preview.png" width="96" alt="">

# Ghost8

### Siebensegment-LCD-Zifferblatt für Wear OS

[English](README.md) · **Deutsch**

[![Release](https://img.shields.io/github/v/release/JamDevLab/ghost8)](https://github.com/JamDevLab/ghost8/releases/latest)
[![License: AGPL-3.0](https://img.shields.io/badge/License-AGPL--3.0-blue)](LICENSE)
[![CI](https://github.com/JamDevLab/ghost8/actions/workflows/ci.yml/badge.svg)](https://github.com/JamDevLab/ghost8/actions/workflows/ci.yml)

</div>

Ghost8 ist ein digitales Zifferblatt für Wear OS 4+ im Stil einer klassischen LCD-Anzeige: große Siebensegment-Ziffern, hinter denen die unbeleuchteten „Geistersegmente“ durchscheinen. Es ist von Hand im [Watch Face Format](https://developer.android.com/training/wearables/wff) von Google geschrieben. Auf der Uhr läuft also kein eigener Code, und die ganze APK ist unter 100 KB groß.

<p>
<img src="docs/screenshots/white.png" width="200" alt="Thema Weiß">
<img src="docs/screenshots/green.png" width="200" alt="Thema LCD-Grün">
<img src="docs/screenshots/amber.png" width="200" alt="Thema Bernstein">
<img src="docs/screenshots/ambient.png" width="200" alt="Always-on-Anzeige">
</p>

## Funktionen

- **Siebensegment-Uhrzeit**: Stunden und Minuten, 12 oder 24 Stunden nach Uhreinstellung, dazu Sekunden.
- **Geistersegmente**: Die unbeleuchteten Segmente der Uhrzeit scheinen schwach durch wie bei einem echten LCD (aus, niedrig, mittel oder hoch).
- **Datum** als TT/MM/JJ, TT.MM.JJ, TT-MM-JJ, MM/TT/JJ oder JJ-MM-TT, dazu der Wochentag mit zwei Buchstaben im 14-Segment-Stil.
- **Eigene Segmentschrift**: aus Code erzeugt, im Stil klassischer LCD-Uhren, mit echtem `/` und `%`. Alles außer der Uhrzeit nutzt einen proportionalen Schnitt, damit Werte und Symbole mittig bleiben.
- **Puls und Akku (Balkensymbol)** oben, an der Mittellinie geteilt: Symbol links, Wert rechts. **Schritte** unten.
- **Fünf Farbthemen**: Weiß, LCD-Grün, Bernstein, Rot, Cyan.
- **Schrittziel** im Strich unter der Uhrzeit: Der erreichte Teil leuchtet, der Rest ist grau (optional).
- **Zwei Plätze oben**, jeweils mit Puls, Akku, ungelesenen Benachrichtigungen oder nichts. Wahlweise an der Mittellinie geteilt oder als Symbol plus Wert zentriert. Beim Laden zeigt das Akkusymbol einen Blitz statt der Balken.
- **Ein- und ausblendbar**: Sekunden, Wochentag und Schritte. Die führende Null der Stunde lässt sich abschalten.
- **Always-on-Modus**: die Uhrzeit an derselben Stelle, wahlweise mit Datum, in drei Helligkeitsstufen.
- **Einstellungen auf Deutsch und Englisch.**

Thema und Optionen änderst du auf der Uhr: Zifferblatt lange drücken, dann **Anpassen** tippen.

## Datenschutz

- Keine Werbung, kein Tracking, keine Internet-Berechtigung. Das Zifferblatt zeigt nur Daten an, die Wear OS ihm übergibt.

## Schnellstart

1. `Ghost8-X.Y.Z.apk` aus dem [neuesten Release](https://github.com/JamDevLab/ghost8/releases/latest) herunterladen.
2. Auf der Uhr die **Entwickleroptionen** und **Debugging über WLAN** einschalten.
3. Mit [adb](https://developer.android.com/tools/adb) vom Computer installieren:

   ```sh
   adb pair <uhr-ip>:<pairing-port>
   adb connect <uhr-ip>:<port>
   adb install Ghost8-X.Y.Z.apk
   ```

4. Aktuelles Zifferblatt lange drücken, ans Ende wischen, **Hinzufügen** tippen und **Ghost8** wählen.

Den Download vorher mit `sha256sum -c SHA256SUMS.txt` prüfen.

## Entwicklung

Voraussetzungen: Java 17+, Android SDK (build-tools und eine Plattform), Google Chrome für die Vorschauen, Python 3 mit `fonttools` für die Schrift.

```sh
./build.sh validate      # Tests: WFF-Schema-Validator
./build.sh               # build/ghost8-<version>.apk, prüft auch den Speicherbedarf (Google-Tool)
tools/preview.sh all     # Vorschau und docs/screenshots neu aus der XML erzeugen
tools/icons.sh           # Symbole der Einstellungen (res/drawable-nodpi/icon_*.png) neu erzeugen
node tools/make-social.mjs  # docs/social-preview.png (Node 22+, Chrome)
python3 -m venv .venv && .venv/bin/pip install fonttools==4.69.1
.venv/bin/python -m unittest discover -s tools/font   # Tests der Schrift
.venv/bin/python tools/font/make_font.py              # res/font/ghost8_*.ttf neu erzeugen
```

`build.sh` lädt beim ersten Lauf Googles Validator-Jars nach `.tools/` und prüft ihre Prüfsummen. Gradle ist nicht nötig: Die APK enthält nur Ressourcen (`android:hasCode="false"`).

### Projektstruktur

| Pfad | Inhalt |
|---|---|
| `res/raw/watchface.xml` | Das ganze Zifferblatt (Layout, Daten, Einstellungen) |
| `res/font/` | Schriften Ghost8 LCD (inkl. Akku-, Herz-, Schritt-, Blitz- und Glocken-Symbol), erzeugt von `tools/font/make_font.py` |
| `tools/preview.html` | Kleiner Renderer für den hier genutzten Teil des WFF, für Vorschauen ohne Emulator |

### Bekannte Einschränkungen

- Die Vorschauen stammen aus einem Browser-Renderer. Auf der echten Uhr können Positionen um ein paar Pixel abweichen.
- Die Schrift hat nur A–Z, Ziffern und ein paar Zeichen. Wochentage mit anderen Buchstaben (z. B. Akzente) fallen auf die Systemschrift zurück.
- Der Puls zeigt 0, bis die Uhr ihn gemessen hat.

## Mitwirken

Issues und Pull Requests sind willkommen, siehe [CONTRIBUTING.md](CONTRIBUTING.md) und den [Verhaltenskodex](CODE_OF_CONDUCT.md). Sicherheitslücken bitte privat melden, wie in [SECURITY.md](SECURITY.md) beschrieben.

## KI-Unterstützung

Dieses Projekt wurde mit Hilfe von KI-Werkzeugen (Claude von Anthropic) entwickelt. Anforderungen, Designentscheidungen sowie Prüfung und Test der Ergebnisse liegen beim Maintainer.

## Lizenz

Ghost8 steht unter der [GNU Affero General Public License v3.0](LICENSE) oder neuer (AGPL-3.0-or-later). Copyright (C) 2026 JamDevLab. Drittkomponenten: [THIRD-PARTY-NOTICES.md](THIRD-PARTY-NOTICES.md).

### Haftungsausschluss

Ohne Gewährleistung (AGPL-3.0, Abschnitte 15 und 16). Puls- und Schrittwerte stammen von der Uhr und eignen sich nicht für medizinische Zwecke.

### Marken

Wear OS ist eine Marke der Google LLC. Dieses Projekt steht in keiner Verbindung zu Google und wird nicht von Google unterstützt.
