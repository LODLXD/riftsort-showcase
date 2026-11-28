// Version history in plain language, shown in the web UI. Newest entry first.
// New version: add an entry here and set the same number in frontend/package.json,
// pi/pyproject.toml and pi/src/riftsort/__init__.py (a test checks this).
export const CHANGELOG = [
  {
    version: '0.1.1',
    date: '2026-11-28',
    notes: [
      'Öffentliche Fassung: Dokumentation und Code-Kommentare auf Englisch.',
      'An der Funktion ändert sich nichts.',
    ],
  },
  {
    version: '0.1.0',
    date: '2026-11-23',
    notes: [
      'Erstes Gerüst: Web-UI zeigt, ob der Pi erreichbar ist.',
      'Datenbank mit täglichem Backup vorbereitet.',
      'Steuerung, Handbetrieb, Kamera und Sammlung folgen in den nächsten Versionen.',
    ],
  },
];

export const APP_VERSION = CHANGELOG[0].version;
