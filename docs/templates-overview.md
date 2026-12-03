---
title: Templates
---

# Templates

Document templates in Markdown. The source of each template is in `templates/`.

| Template | Source |
|---|---|
{% for v in site.data.gen_templates %}| [{{ v.title }}]({{ v.page | relative_url }}) | [{{ v.name }}.md]({{ v.source }}) |
{% endfor %}
