---
title: Glossary
---

{%- assign c = site.data.gen_instance.central.glossary -%}

# Glossary

The terms come from the [DIDAS Glossary]({{ c.website }}). Copied are the terms the
copied use cases refer to; the glossary has no sectors. New terms:
[form of this instance](https://github.com/{{ site.data.gen_instance.instance.repository }}/issues/new?template=glossary.yml)
or [form of the glossary](https://github.com/{{ c.repository }}/issues/new?template=new-term.yml).

{% assign gs = site.data.gen_shared["glossary"] | sort: "title" %}
{% if gs and gs.size > 0 %}
<table>
<thead><tr><th>Term</th><th>Definition</th></tr></thead>
<tbody>
{%- for g in gs -%}
<tr><td><a href="{{ g.link }}">{{ g.title }}</a></td><td>{{ g.text | markdownify }}</td></tr>
{%- endfor -%}
</tbody>
</table>
{% else %}
<p class="open">No terms copied yet.</p>
{% endif %}
