---
title: Start
---

# {{ site.data.gen_instanz.instanz.titel }}

{{ site.data.gen_instanz.instanz.beschreibung }} Trägerorganisation:
{{ site.data.gen_instanz.traegerorganisation.name }}.

## Ausgangslage

<p class="offen">Von der Trägerorganisation zu ergänzen: Anlass des Vorhabens, betroffene Branchen, Stand der Arbeiten.</p>

## Rechtsgrundlage

<p class="offen">Von der Trägerorganisation zu ergänzen: Erlasse mit Fundstelle (SR-Nummer und Artikel).</p>

## Ziel

<p class="offen">Von der Trägerorganisation zu ergänzen: Ergebnis der Konsultation als prüfbare Aussage.</p>

## Ablauf

Die Konsultation folgt den Phasen auf der Seite [Ablauf](ablauf.html).
Teilnehmende nehmen vorher die [Teilnahmebedingungen](teilnahme.html) an.

## Sektoren

{% assign s = site.data.gen_instanz.sektoren_titel %}
{% if s.size > 0 %}Die Instanz übernimmt die zentralen Einträge dieser Sektoren (ISIC Rev. 5 / NOGA 2025):
{% for x in s %}{{ x.kennung }} {{ x.titel }}{% unless forloop.last %}; {% endunless %}{% endfor %}.
{% else %}<p class="offen">Noch keine Sektoren gewählt (config/instanz.yml, sektoren).</p>{% endif %}
