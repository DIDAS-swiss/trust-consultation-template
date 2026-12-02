"""Die Formulare der Instanz (Kapitel 5 der Vorgabe) als Daten.

scripts/instanz.py forms schreibt daraus .github/ISSUE_TEMPLATE/*.yml. Die
Auswahlwerte des Pflichtfelds «Anwendungsfall» stammen aus config/instanz.yml
(Ziff. 5.3); alle anderen Felder sind hier festgelegt und gelten für jede
Instanz.
"""

HINWEIS = ("**Hinweis:** Tragen Sie keine vertraulichen Geschäftsinformationen und keine "
           "echten Personendaten ein. Das Issue ist für alle sichtbar, die das Repository sehen. "
           "Vertrauliches gehört in den geschlossenen Austausch der Teilnehmenden.")

PRUEFSTELLEN_FRAGEN = [
    "identity: Wer sind Sie?",
    "qualification: Was dürfen oder können Sie?",
    "attestation: Trifft diese Angabe zu?",
    "permission: Sind Sie berechtigt, etwas zu tun oder zu erhalten?",
    "membership: Gehören Sie zu einer Gruppe?",
]


def _ta(fid, label, description="", required=False, placeholder=""):
    f = {"type": "textarea", "id": fid, "attributes": {"label": label}}
    if description:
        f["attributes"]["description"] = description
    if placeholder:
        f["attributes"]["placeholder"] = placeholder
    if required:
        f["validations"] = {"required": True}
    return f


def _in(fid, label, description="", required=False):
    f = _ta(fid, label, description, required)
    f["type"] = "input"
    return f


def _dd(fid, label, options, description="", required=False):
    f = {"type": "dropdown", "id": fid, "attributes": {"label": label, "options": list(options)}}
    if description:
        f["attributes"]["description"] = description
    if required:
        f["validations"] = {"required": True}
    return f


# datei, name, beschreibung, titel-präfix, label, felder (ohne Hinweis und Anwendungsfall)
FORMULARE = [
    ("frage.yml", "Frage", "Frage an die Trägerorganisation oder an DIDAS", "[Frage] ", "frage", [
        _dd("adressat", "Gerichtet an", ["Trägerorganisation", "DIDAS"], required=True),
        _ta("frage", "Frage", "Eine Frage je Issue. Die Antwort gilt für alle Teilnehmenden.", required=True),
        _ta("kontext", "Bezug", "Seite, Abschnitt oder Dokument, auf das sich die Frage bezieht."),
    ]),
    ("anforderung.yml", "Anforderung", "Anforderung an die Spezifikation des Vorhabens", "[Anforderung] ", "anforderung", [
        _ta("anforderung", "Anforderung",
            "In Normsprache: «muss», «darf», «kann». Eine Anforderung je Issue.", required=True),
        _ta("begruendung", "Begründung", "Weshalb die Anforderung nötig ist.", required=True),
        _ta("quellen", "Quellen", "Rechtsgrundlage, Norm oder Dokument, mit Fundstelle."),
    ]),
    ("use-case.yml", "Use Case", "Vorschlag eines neuen Anwendungsfalls", "[Use Case] ", "use-case", [
        _in("titel", "Titel", "Eine Prüfentscheidung, z. B. «Berechtigung beim Zutritt prüfen».", required=True),
        _ta("zusammenfassung", "Zusammenfassung", "40 bis 70 Wörter: wer entscheidet was, gestützt auf welche Angaben.", required=True),
        _in("pruefstelle", "Prüfstelle (Rolle)", "Die prüfende Stelle als Rolle, z. B. «Zutrittskontrolle».", required=True),
        _dd("pruefstellen_frage", "Frage der Prüfstelle", PRUEFSTELLEN_FRAGEN, required=True),
        _ta("fakten", "Zu beweisende Angaben", "Eine Angabe je Zeile, keine Dokumente.", required=True),
        _ta("credentials", "Credentials", "Welche Credentials die Angaben liefern, soweit bekannt."),
        _in("sektoren", "Sektoren", "Zweistellige Abteilungen nach ISIC/NOGA, durch Komma getrennt, z. B. 47."),
        _ta("quellen", "Quellen", "Eine Quelle je Zeile, mit Link."),
    ]),
    ("glossar.yml", "Glossarbegriff", "Neuer oder geänderter Begriff", "[Begriff] ", "glossar", [
        _dd("aenderungsart", "Art", ["Neuer Begriff", "Änderung eines Begriffs"], required=True),
        _in("begriff", "Begriff", "Der Begriff in der Grundform.", required=True),
        _ta("definition", "Definition", "Ein Satz, ohne den Begriff selbst zu verwenden.", required=True),
        _ta("quellen", "Quellen", "Norm, Rechtsgrundlage oder Publikation, mit Fundstelle.", required=True),
    ]),
    ("test.yml", "Testplan", "Anmeldung eines Tests in der Sandbox", "[Test] ", "test", [
        _ta("ziel", "Ziel des Tests", "Was der Test zeigen soll, als prüfbare Aussage.", required=True),
        _ta("ablauf", "Ablauf", "Nach vorlagen/testplan.md: Schritte, Rollen, erwartetes Ergebnis.", required=True),
        _in("zeitraum", "Zeitraum", "Geplanter Beginn und geplantes Ende.", required=True),
        _dd("personendaten", "Personendaten", [
            "Keine Personendaten",
            "Nur Testdaten",
            "Echte Personendaten nach vorlagen/testkonzept-personendaten.md",
        ], required=True),
    ]),
    ("fehler.yml", "Fehler", "Fehler in Inhalt oder Website", "[Fehler] ", "fehler", [
        _in("ort", "Ort", "URL oder Datei, in der der Fehler auftritt.", required=True),
        _ta("beschreibung", "Beschreibung", "Was falsch ist.", required=True),
        _ta("erwartet", "Erwartet", "Was richtig wäre, mit Quelle, wo nötig."),
    ]),
]

# Aktionen nach Ziff. 4.8: (schlüssel, beschriftung, formular der instanz, (repo-schlüssel, formular zentral))
AKTIONEN = [
    ("use_case", "Use Case erfassen", "use-case.yml", ("use_cases", "use-case-candidate.yml")),
    ("credential", "Credential Need oder Credential-Angebot erfassen", None, ("use_cases", "credential-signal.yml")),
    ("aenderung", "Bestehenden Eintrag ändern oder Aufstieg der Stufe beantragen", None, ("use_cases", "change-entry.yml")),
    ("glossar", "Neuen Begriff im Glossar erfassen", "glossar.yml", ("glossar", "new-term.yml")),
    ("trustflow", "Trust Flow vorschlagen oder ändern", None, ("trustflow", "new-flow.yml")),
    ("frage", "Frage stellen", "frage.yml", None),
]
# immer in der Instanz
AKTIONEN_FEST = [
    ("test", "Test anmelden", "test.yml"),
    ("fehler", "Fehler melden", "fehler.yml"),
]


def form(datei, name, beschreibung, praefix, label, felder, anwendungsfaelle):
    body = [{"type": "markdown", "attributes": {"value": HINWEIS}},
            _dd("anwendungsfall", "Anwendungsfall", anwendungsfaelle,
                "Der Anwendungsfall des Vorhabens, auf den sich der Beitrag bezieht.", required=True)]
    body += felder
    return {"name": name, "description": beschreibung, "title": praefix, "labels": [label], "body": body}
