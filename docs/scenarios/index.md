---
title: Scenarios
---

# Scenarios of this instance

One file per scenario in `docs/scenarios/`. If a scenario refers to a central use case,
the file names it in `central_id` and the state in this instance in `instance_status`,
e.g. "in trial". The central stage is not kept here (spec §6a.2, §6a.4).

{% assign fs = site.pages | where_exp: "p", "p.path contains 'scenarios/'" | where_exp: "p", "p.name != 'index.md'" %}
{% for f in fs %}- [{{ f.title }}]({{ f.url | relative_url }}){% if f.instance_status %}: {{ f.instance_status }}{% endif %}
{% endfor %}
