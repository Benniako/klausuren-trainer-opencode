# Klausuren-Trainer FH Aachen

Interaktiver Klausuren-Trainer mit Lern-Modus, Klausur-Modus, Fortschritts-Dashboard und Zugriff auf Originalmaterialien.

## Start

```bash
npm install
npm run dev
```

Danach im Browser öffnen:

```text
http://localhost:3000
```

Der Server nutzt standardmäßig Port `3000`. Für Deployments kann `PORT` gesetzt werden.

## Wichtige Befehle

```bash
npm run validate   # prüft Themenzuordnung der Fragen
npm run generate   # generiert Klausuren trainer data/klausuren-trainer.html
npm run check      # validate + generate
npm run build      # Alias für generate
```

## Struktur

```text
server.js                         Express-Server
Klausuren trainer data/
  generate_final_html.py           HTML-Generator
  test_topics.py                   Validierung der Themenzuordnung
  klausuren-trainer.html           generierte App
  _data/questions_validated.json   geprüfte Fragen
  _data/topics.json                Themenstruktur
  _data/summaries.json             Zusammenfassungen
bwl/, vwl/, wpr/, Perso/, mathe und statistik/
  Originalmaterialien
```

## Hinweise

- `node_modules/` wird nicht versioniert.
- Die App ist statisch; der Express-Server liefert nur HTML und Materialien aus.
- Änderungen an Daten oder Generator danach mit `npm run check` prüfen.
