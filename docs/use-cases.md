---
title: Use Cases
---

{%- assign i = site.data.gen_instanz -%}
{%- assign z = i.zentral.use_cases -%}

# Use Cases und Credentials

Die Use Cases und Credentials dieser Seite stammen aus dem zentralen
[Use-Case-Repository]({{ z.website }}) von DIDAS. Übernommen werden Einträge der
gewählten Sektoren und Einträge mit der Markierung `{{ i.instanz.kennung }}`
(Ziff. 6.2a der Vorgabe). Die Stufe wird nur im zentralen Repository geändert; der
Status dieser Instanz steht daneben.

<p>
  <a class="knopf" href="https://github.com/{{ z.repository }}/issues/new?template=use-case-candidate.yml">Use-case candidate (zentral)</a>
  <a class="knopf" href="https://github.com/{{ z.repository }}/issues/new?template=credential-signal.yml">Credential need / supply signal (zentral)</a>
  <a class="knopf" href="https://github.com/{{ z.repository }}/issues/new?template=change-entry.yml">Change to an entry (zentral)</a>
  <a class="knopf" href="{{ z.project_url | default: z.project_board }}">Project Board</a>
</p>

## Use Cases

{% assign ucs = site.data.gen_shared["use-cases"] %}
{% if ucs and ucs.size > 0 %}
<table>
<thead><tr><th>Use Case</th><th>Stufe (zentral)</th><th>Status in dieser Instanz</th><th>Prüfstelle</th><th>Trust Flows</th></tr></thead>
<tbody>
{%- for e in ucs -%}
{%- assign tfs = site.data.gen_shared["trustflow"] | where_exp: "t", "t.use_cases contains e.id" -%}
<tr>
<td><a href="{{ e.seite | relative_url }}">{{ e.titel }}</a><br><code>{{ e.id }}</code></td>
<td><span class="stufe">{{ e.stufe }}</span> · <a href="{{ e.link }}">zentral</a></td>
<td>{{ e.status_instanz }}</td>
<td>{{ e.pruefstelle }}{% if e.pruefstellen_frage != "" %} ({{ e.pruefstellen_frage }}){% endif %}</td>
<td>{% for t in tfs %}<a href="{{ t.seite | relative_url }}">{{ t.titel }}</a>{% unless forloop.last %}, {% endunless %}{% endfor %}</td>
</tr>
{%- endfor -%}
</tbody>
</table>
{% else %}
<p class="offen">Noch keine Use Cases übernommen. Sie erscheinen nach dem nächsten Abgleich (sync-shared.yml), sobald Sektoren gewählt sind.</p>
{% endif %}

## Credentials

{% assign cs = site.data.gen_shared["credentials"] %}
{% if cs and cs.size > 0 %}
<table>
<thead><tr><th>Credential</th><th>Angebot</th><th>Stufe (zentral)</th></tr></thead>
<tbody>
{%- for e in cs -%}
<tr><td><a href="{{ e.seite | relative_url }}">{{ e.titel }}</a></td><td>{{ e.angebot }}</td><td><span class="stufe">{{ e.stufe }}</span> · <a href="{{ e.link }}">zentral</a></td></tr>
{%- endfor -%}
</tbody>
</table>
{% else %}
<p class="offen">Noch keine Credentials übernommen.</p>
{% endif %}

## Anwendungsfälle dieser Instanz

Instanzspezifische Ausprägungen stehen unter [Anwendungsfälle](anwendungsfaelle/).
