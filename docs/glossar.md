---
title: Glossar
---

{%- assign z = site.data.gen_instanz.zentral.glossar -%}

# Glossar

Die Begriffe stammen aus dem [DIDAS-Glossar]({{ z.website }}). Übernommen werden
die Begriffe, auf die die übernommenen Use Cases verweisen; das Glossar führt keine
Sektoren. Neue Begriffe:
[Formular dieser Instanz](https://github.com/{{ site.data.gen_instanz.instanz.repository }}/issues/new?template=glossar.yml)
oder [Formular des Glossars](https://github.com/{{ z.repository }}/issues/new?template=new-term.yml).

{% assign gs = site.data.gen_shared["glossar"] | sort: "titel" %}
{% if gs and gs.size > 0 %}
<table>
<thead><tr><th>Begriff</th><th>Definition</th></tr></thead>
<tbody>
{%- for g in gs -%}
<tr><td><a href="{{ g.link }}">{{ g.titel }}</a></td><td>{{ g.text | markdownify }}</td></tr>
{%- endfor -%}
</tbody>
</table>
{% else %}
<p class="offen">Noch keine Begriffe übernommen.</p>
{% endif %}
