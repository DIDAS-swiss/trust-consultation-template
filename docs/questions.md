---
title: Questions
---

{%- assign i = site.data.gen_instance -%}

# Questions and answers

Questions go through the
[form "Question"](https://github.com/{{ i.instance.repository }}/issues/new?template=question.yml).
The host organisation answers in the issue.

1. An answer that applies to all participants is labelled `for-all` and listed here.
2. A question that reveals an obstacle to using swiyu is labelled `change-request`.
   It becomes a file under `contributions/change-requests/`, and contribute.yml submits
   it to [swiyu-change-requests]({{ i.central.change_requests.website }}) (spec §6.3a).
3. A question about a central use case or credential leads, where needed, to a
   "Change to an entry" in the use-case repository.

## Answered questions for all

{% assign qs = site.data.gen_questions %}
{% if qs and qs.size > 0 %}{% for q in qs %}- [#{{ q.number }} {{ q.title }}]({{ q.url }})
{% endfor %}{% else %}<p class="open">No answered questions yet.</p>{% endif %}
