---
title: Projects
permalink: /projects/
---
<ul class="project-list">
{% for p in site.data.projects %}
  <li class="project">
    <h2>{% if p.links.post %}<a href="{{ p.links.post | relative_url }}">{{ p.title }}</a>{% else %}{{ p.title }}{% endif %}</h2>
    <div class="post-meta">{{ p.dates }}</div>
    {% if p.summary and p.summary != "" %}<p>{{ p.summary }}</p>{% else %}<p class="muted">Write-up coming soon.</p>{% endif %}
    {% if p.links.repo %}<p><a href="{{ p.links.repo }}">Code on GitHub</a></p>{% endif %}
    {% if p.tags %}<ul class="tags">{% for t in p.tags %}<li>{{ t }}</li>{% endfor %}</ul>{% endif %}
  </li>
{% endfor %}
</ul>
