# Beiträge

## Wege

1. **Issue** mit einem der Formulare: Frage, Anforderung, Use Case, Glossarbegriff,
   Testplan, Fehler. Jedes Formular verlangt den Anwendungsfall.
2. **Pull Request** für Änderungen an `docs/`, `vorlagen/` und `beitraege/`.
3. Änderungen an `shared/` sind nicht zulässig; sie gehen an das zentrale Repository.

## Sprachen

Die Website und die Vorlagen sind deutsch. Beiträge sind auf Deutsch, Französisch,
Italienisch oder Englisch zulässig.

## Vertrauliche Informationen

1. Issues und Pull Requests dürfen keine vertraulichen Geschäftsinformationen und
   keine echten Personendaten enthalten.
2. Vertrauliches gehört in den geschlossenen Austausch der Teilnehmenden.
3. Inhalte, die verbindlich oder veröffentlicht werden sollen, werden ins Repository
   überführt. Das Repository verweist nicht auf vertrauliche Inhalte.

## Schreibregeln

Die Regeln gelten für alle Texte im Repository und auf der Website, auch für
automatisch erzeugte Texte (Ziff. 9.4 der Vorgabe).

1. Texte folgen den Regeln technischer und rechtlicher Dokumentation: Begriffe
   einheitlich nach Glossar, nummerierte Bestimmungen, Quellenangaben zu
   Rechtsgrundlagen mit Fundstelle.
2. Normsprache mit fester Bedeutung: «muss» bezeichnet eine Pflicht, «darf» eine
   Erlaubnis, «kann» eine Möglichkeit.
3. Deutsche Texte folgen der Schweizer Rechtschreibung: «ss» statt «ß».
4. Ausgeschlossen sind rhetorische Gegenüberstellungen, Schlagwortsätze, wertende
   Adjektive ohne Beleg, Füllformulierungen und einleitende Absicherungen.
5. Jede Aussage nennt ihre Quelle oder ist als Einschätzung, Annahme oder offene
   Frage gekennzeichnet.
6. Personen werden nicht genannt; Organisationen nur, wenn sie zugestimmt haben.

`scripts/checks.py` prüft den automatisch prüfbaren Teil (Liste in
`scripts/schreibregeln.yml`).

## Prüfungen

Jeder Pull Request durchläuft `checks.yml`: Konfiguration, Formulare, Front Matter,
Schreibschutz von `shared/` und der Stufe, Links, Schreibregeln.
