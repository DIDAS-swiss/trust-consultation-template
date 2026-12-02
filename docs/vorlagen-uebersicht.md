---
title: Vorlagen
---

# Vorlagen

Dokumentvorlagen im Format Markdown. Die Quelle jeder Vorlage liegt in `vorlagen/`.

| Vorlage | Quelle |
|---|---|
{% for v in site.data.gen_vorlagen %}| [{{ v.titel }}]({{ v.seite | relative_url }}) | [{{ v.name }}.md]({{ v.quelle }}) |
{% endfor %}
