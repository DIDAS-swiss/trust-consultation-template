---
title: Trust Flows
---

{%- assign z = site.data.gen_instanz.zentral.trustflow -%}

# Trust Flows

Die Trust Flows stammen aus dem zentralen
[Trust-Flow-Diagram-Repository](https://github.com/{{ z.repository }}). Übernommen
werden die Familien der gewählten Sektoren und Einträge mit passender Markierung.
Neue oder geänderte Trust Flows gehen über das
[Formular des Trust-Flow-Repositorys](https://github.com/{{ z.repository }}/issues/new?template=new-flow.yml)
oder als Datei unter `beitraege/trustflow/`.

{% assign tfs = site.data.gen_shared["trustflow"] %}
{% if tfs and tfs.size > 0 %}
<table>
<thead><tr><th>Trust Flow</th><th>Status (zentral)</th><th>Flows</th><th>Use Cases</th></tr></thead>
<tbody>
{%- for t in tfs -%}
<tr><td><a href="{{ t.seite | relative_url }}">{{ t.titel }}</a> · <a href="{{ t.link }}">zentral</a></td><td>{{ t.status_zentral }}</td><td>{{ t.flows | size }}</td>
<td>{% for u in t.use_cases %}<a href="{{ '/eintraege/use-cases/' | append: u | append: '.html' | relative_url }}">{{ u }}</a>{% unless forloop.last %}, {% endunless %}{% endfor %}</td></tr>
{%- endfor -%}
</tbody>
</table>
{% else %}
<p class="offen">Noch keine Trust Flows übernommen.</p>
{% endif %}
