---
title: Use cases
---

{%- assign i = site.data.gen_instance -%}
{%- assign c = i.central.use_cases -%}

# Use cases and credentials

The use cases and credentials on this page come from the central
[use-case repository]({{ c.website }}) of DIDAS. Copied are the entries of the chosen
sectors and the entries marked `{{ i.instance.id }}` in `contexts` (spec §6.2a). The stage
changes only in the central repository; the status of this instance is shown next to it.

<p>
  <a class="button" href="https://github.com/{{ c.repository }}/issues/new?template=use-case-candidate.yml">Use-case candidate {% include didas.html %}</a>
  <a class="button" href="https://github.com/{{ c.repository }}/issues/new?template=credential-signal.yml">Credential need / supply signal {% include didas.html %}</a>
  <a class="button" href="https://github.com/{{ c.repository }}/issues/new?template=change-entry.yml">Change to an entry {% include didas.html %}</a>
  <a class="button" href="{{ c.project_board }}">Project board</a>
</p>

## Use cases

{% assign ucs = site.data.gen_shared["use-cases"] %}
{% if ucs and ucs.size > 0 %}
<table>
<thead><tr><th>Use case</th><th>Stage {% include didas.html %}</th><th>Status in this instance</th><th>Verifier</th><th>Trust flows</th></tr></thead>
<tbody>
{%- for e in ucs -%}
{%- assign tfs = site.data.gen_shared["trust-flows"] | where_exp: "t", "t.use_cases contains e.id" -%}
<tr>
<td><a href="{{ e.page | relative_url }}">{{ e.title }}</a><br><code>{{ e.id }}</code></td>
<td><span class="stage">{{ e.stage }}</span>&nbsp;·&nbsp;<a href="{{ e.link }}" title="Entry in the central DIDAS repository">{% include didas.html %}</a></td>
<td>{{ e.instance_status }}</td>
<td>{{ e.verifier }}{% if e.verifier_question != "" %} ({{ e.verifier_question }}){% endif %}</td>
<td>{% for t in tfs %}<a href="{{ t.page | relative_url }}">{{ t.title }}</a>{% unless forloop.last %}, {% endunless %}{% endfor %}</td>
</tr>
{%- endfor -%}
</tbody>
</table>
{% else %}
<p class="open">No use cases copied yet. They appear after the next sync (sync-shared.yml) once sectors are chosen.</p>
{% endif %}

## Credentials

{% assign cs = site.data.gen_shared["credentials"] %}
{% if cs and cs.size > 0 %}
<table>
<thead><tr><th>Credential</th><th>Supply</th><th>Stage {% include didas.html %}</th></tr></thead>
<tbody>
{%- for e in cs -%}
<tr><td><a href="{{ e.page | relative_url }}">{{ e.title }}</a></td><td>{{ e.supply }}</td><td><span class="stage">{{ e.stage }}</span>&nbsp;·&nbsp;<a href="{{ e.link }}" title="Entry in the central DIDAS repository">{% include didas.html %}</a></td></tr>
{%- endfor -%}
</tbody>
</table>
{% else %}
<p class="open">No credentials copied yet.</p>
{% endif %}

## Scenarios of this instance

Instance-specific variants are under [Scenarios](scenarios/).
