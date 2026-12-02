---
title: Anwendungsfälle
---

# Anwendungsfälle dieser Instanz

Je Anwendungsfall eine Datei in `docs/anwendungsfaelle/`. Bezieht sich ein
Anwendungsfall auf einen zentralen Use Case, nennt die Datei ihn in `zentral_id`
und den Stand in dieser Instanz in `status_instanz`, z. B. «in Erprobung». Die
zentrale Stufe wird hier nicht geführt (Ziff. 6a.2 und 6a.4 der Vorgabe).

{% assign fs = site.pages | where_exp: "p", "p.path contains 'anwendungsfaelle/'" | where_exp: "p", "p.name != 'index.md'" %}
{% for f in fs %}- [{{ f.title }}]({{ f.url | relative_url }}){% if f.status_instanz %}: {{ f.status_instanz }}{% endif %}
{% endfor %}
