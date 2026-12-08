---
title: Contact
---

{%- assign i = site.data.gen_instance -%}

# Contact and contribution paths

- **E-mail:** [{{ i.contact.email }}](mailto:{{ i.contact.email }}). {{ i.contact.note }}
- **Repository:** [{{ i.instance.repository }}](https://github.com/{{ i.instance.repository }})

## Contribution paths

| Action | Form | Where |
|---|---|---|
{% for a in i.action_list %}| {{ a.label }} | [open]({{ a.url }}) | {% if a.target == "central" %}{% include didas.html %} DIDAS repository{% else %}this instance{% endif %} |
{% endfor %}

The host organisation stores accepted use cases and terms under `contributions/`; from
there they go as a pull request to the central repository (spec §6.3).
