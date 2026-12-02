---
title: Kontakt
---

{%- assign i = site.data.gen_instanz -%}

# Kontakt und Beitragswege

- **E-Mail:** [{{ i.kontakt.email }}](mailto:{{ i.kontakt.email }}). {{ i.kontakt.hinweis }}
- **Repository:** [{{ i.instanz.repository }}](https://github.com/{{ i.instanz.repository }})

## Beitragswege

| Aktion | Formular | Ort |
|---|---|---|
{% for a in i.aktionen_liste %}| {{ a.label }} | [öffnen]({{ a.url }}) | {% if a.ziel == "zentral" %}zentrales Repository{% else %}diese Instanz{% endif %} |
{% endfor %}

Angenommene Use Cases und Begriffe legt die Trägerorganisation unter `beitraege/` ab;
von dort gehen sie als Pull Request an das zentrale Repository (Ziff. 6.3 der Vorgabe).
