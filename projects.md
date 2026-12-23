---
title: Projects
permalink: /projects/
---
<ul class="project-list">
{% for p in site.data.projects %}
  <li class="project">
    <div class="project-meta">
      <span class="project-date">{{ p.dates }}</span>
      {% if p.tags %}<ul class="tags">{% for t in p.tags %}<li>{{ t }}</li>{% endfor %}</ul>{% endif %}
    </div>
    <div class="project-body">
      <h2>{% if p.links.post %}<a href="{{ p.links.post | relative_url }}">{{ p.title }}</a>{% else %}{{ p.title }}{% endif %}</h2>
      {% if p.summary and p.summary != "" %}<p>{{ p.summary }}</p>{% else %}<p class="muted">Write-up coming soon.</p>{% endif %}
      {% if p.links.repo %}<a class="project-link" href="{{ p.links.repo }}">Code on GitHub <span aria-hidden="true">↗</span></a>{% endif %}
    </div>
  </li>
{% endfor %}
</ul>
