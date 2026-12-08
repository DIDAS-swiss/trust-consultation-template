---
title: Trust flows
---

{%- assign c = site.data.gen_instance.central.trust_flows -%}

# Trust flows

The trust flows come from the central
[Trust Flow Diagram Repository](https://github.com/{{ c.repository }}). Copied are the
families of the chosen sectors and entries with a matching marking. New or changed
trust flows go through the
[form of the trust flow repository](https://github.com/{{ c.repository }}/issues/new?template=new-flow.yml)
or as a file under `contributions/trust-flows/`.

{% assign tfs = site.data.gen_shared["trust-flows"] %}
{% if tfs and tfs.size > 0 %}
<table>
<thead><tr><th>Trust flow</th><th>Status {% include didas.html %}</th><th>Flows</th><th>Use cases</th></tr></thead>
<tbody>
{%- for t in tfs -%}
<tr><td><a href="{{ t.page | relative_url }}">{{ t.title }}</a> · <a href="{{ t.link }}" title="Entry in the central DIDAS repository">{% include didas.html %}</a></td><td>{{ t.central_status }}</td><td>{{ t.flows | size }}</td>
<td>{% for u in t.use_cases %}<a href="{{ '/entries/use-cases/' | append: u | append: '.html' | relative_url }}">{{ u }}</a>{% unless forloop.last %}, {% endunless %}{% endfor %}</td></tr>
{%- endfor -%}
</tbody>
</table>
{% else %}
<p class="open">No trust flows copied yet.</p>
{% endif %}
