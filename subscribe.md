---
title: Subscribe
permalink: /subscribe/
---
I'm open to contributions and always glad to talk with developers working on related problems. Email me at [aarrush.dhumale@gmail.com](mailto:aarrush.dhumale@gmail.com).

{% if site.followit_action != "" %}
If you'd like to keep up with new posts, subscribe below.
{% else %}
If you'd like to keep up with new posts, add the [RSS feed]({{ '/feed.xml' | relative_url }}) to your reader.
{% endif %}

{% if site.followit_action != "" %}{% include subscribe-form.html id="page" %}{% endif %}
