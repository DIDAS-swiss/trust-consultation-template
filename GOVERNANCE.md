# Rollen und Entscheidungswege

## 1 Rollen

1.1 **DIDAS** pflegt die Vorlage und die zentralen Repositories, prüft Beiträge an
die zentralen Repositories und moderiert in der Startphase.

1.2 Die **Trägerorganisation** verantwortet die Instanz und deren Inhalte und
entscheidet über Freigaben in der Instanz.

1.3 **Beitragende** erstellen Issues, Pull Requests und Kommentare im Rahmen der
Teilnahmebedingungen.

## 2 Entscheidungswege

2.1 Pull Requests in der Instanz gibt die Trägerorganisation frei (CODEOWNERS).

2.2 Ein Use-Case- oder Glossar-Issue gilt als angenommen, wenn die
Trägerorganisation das Label `angenommen` setzt. Der Workflow
`issue-to-beitrag.yml` legt es unter `beitraege/` ab.

2.3 Beiträge an die zentralen Repositories prüft und übernimmt DIDAS nach deren
GOVERNANCE.md.

2.4 Die Stufe eines Use Cases oder Credentials wird nur im zentralen Repository
geändert (`signal`, `candidate`, `qualified`, `active`, `maintained`,
`deprecated`). Eine Instanz beantragt den Aufstieg mit Evidenz aus
`beitraege/evidenz/`.

2.5 Den Stand eines Anwendungsfalls in der Instanz führt die Trägerorganisation in
`status_instanz`, getrennt von der zentralen Stufe.

## 3 Offene Punkte (Vorschläge, Entscheid ausstehend)

3.1 **Sichtbarkeit:** Die Vorlage ist öffentlich. Eine Instanz kann zunächst privat
sein und wird geöffnet, sobald die Trägerorganisation sie freigibt. Öffentlich werden
insbesondere Spezifikation, Use Cases, Glossarbegriffe und Frontend-Abläufe;
Backend-Details bleiben vertraulich, sofern sie nicht anonymisiert sind.

3.2 **Annahme der Teilnahmebedingungen:** per E-Mail an die Kontaktadresse der
Instanz; das Register führt die Trägerorganisation ausserhalb des Repositorys;
Zugang zu einer privaten Instanz erst nach der Annahme.

3.3 **Abgrenzung zum geschlossenen Austausch:** Chat, Termine, Unterlagen mit Angaben
einzelner Firmen und vertrauliche Dokumente gehören in den geschlossenen Austausch;
Spezifikation, Use Cases, Glossar, Vorlagen, Antworten mit Geltung für alle und
anonymisierte Evidenz gehören ins Repository.

3.4 **Übertragung:** Eine Instanz kann in die GitHub-Organisation der
Trägerorganisation übertragen werden. Der Abgleich bleibt danach lauffähig.
