---
title: Home
---

# {{ site.data.gen_instance.instance.title }}

{{ site.data.gen_instance.instance.description }} Host organisation:
{{ site.data.gen_instance.host_organisation.name }}.

## Background

<p class="open">To be completed by the host organisation: reason for the project, sectors concerned, state of work.</p>

## Legal basis

<p class="open">To be completed by the host organisation: legislation with exact references (SR number and article).</p>

## Goal

<p class="open">To be completed by the host organisation: result of the consultation as a verifiable statement.</p>

## Process

The consultation follows the phases on the page [Process](process.html).
Participants first accept the [participation terms](participation.html).

## Sectors

{% assign s = site.data.gen_instance.sector_titles %}
{% if s.size > 0 %}The instance takes over the central entries of these sectors (ISIC Rev. 5 / NOGA 2025):
{% for x in s %}{{ x.code }} {{ x.title }}{% unless forloop.last %}; {% endunless %}{% endfor %}.
{% else %}<p class="open">No sectors chosen yet (config/instance.yml, sectors).</p>{% endif %}
