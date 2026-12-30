---
title: Projects
permalink: /projects/
---
<div class="project-list">
{% for p in site.data.projects %}
  {% include card.html title=p.title url=p.links.post image=p.image image_alt=p.image_alt accent=p.accent meta=p.dates text=p.summary result=p.result tags=p.tags repo=p.links.repo class="card-wide" %}
{% endfor %}
</div>
