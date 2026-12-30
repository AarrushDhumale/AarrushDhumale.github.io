# aarrushdhumale.github.io

Personal blog: projects and research write-ups. Built with Jekyll 3.10, the same version GitHub Pages uses, and served by GitHub Pages straight from `main`.

## One-time setup

```bash
sudo apt install -y ruby-full ruby-dev build-essential
gem install --user-install bundler
export PATH="$HOME/.local/share/gem/ruby/3.3.0/bin:$PATH"   # add to ~/.bashrc
bundle config set --local path vendor/bundle
bundle install
```

## Preview locally

```bash
bundle exec jekyll serve --drafts --livereload
# open http://localhost:4000
```

`--drafts` also shows the posts in `_drafts/`, including `feature-tour.md`, which demonstrates every feature.

## Write a post

1. Create `_posts/YYYY-MM-DD-short-slug.md`:

   ```yaml
   ---
   title: "Learning which GPU kernels should share a GPU"
   date: 2026-11-20
   tags: [rl, cuda]
   description: One sentence for link previews and the RSS feed.
   math: true      # only if the post has equations
   mermaid: true   # only if it has ```mermaid flowcharts
   charts: true    # only if it has interactive charts
   slides: false   # only to hide "View as slides"
   cover: /assets/covers/my-post.svg   # optional art for the card and post header (16:9)
   accent: green   # optional colour: blue, green, amber, purple, coral
   ---
   ```

   The URL becomes `/short-slug/`. To work on a post without publishing it, put it in `_drafts/` with no date in the filename.

2. **Slides**: a line with only `---` starts a new slide. In reading mode it shows as a thin rule.

3. **Diagrams**: draw in Excalidraw (excalidraw.com or the VS Code extension) and keep the `.excalidraw` source in `posts-src/<slug>/`. Export SVG with *dark mode* on and *background* off into `assets/posts/<slug>/`, then:

   ```liquid
   {% include figure.html src="overview.svg" size="wide" caption="What the caption says" %}
   ```

   - `size`: `wide`, `medium`, `small`, or leave it out for text width.
   - Screenshots: add `width="600"` for a fixed width.

   **Margin notes**: inline in a paragraph, `{% raw %}{% include note.html id="cost" text="A side comment." %}{% endraw %}`. Each note on a page needs its own `id`. They sit in the margin on wide screens and open on tap elsewhere.

   **Step-through figures**: add the diagram and its steps to `_data/steppers.yml`, then `{% raw %}{% include stepper.html id="agent-loop" %}{% endraw %}`.

4. **Callouts**: write a blockquote, then put the class on the next line:

   ```markdown
   > The one thing to remember.
   {: .insight}
   ```

   The classes are `.note`, `.insight` and `.warn`.

5. **Highlights**: `<mark>Sneak peek</mark>`.

6. **Math**: `$$...$$` inside a sentence is inline. `$$` on its own lines, with blank lines around it, is a display equation.

7. **Charts**: `<div class="chart"><canvas data-chart='{ Chart.js config JSON }'></canvas></div>`. Colors come from the site theme automatically.

8. Publish: `git add -A && git commit -m "Post: ..." && git push`. The site updates in about a minute.

## Projects page

Edit `_data/projects.yml`. When a write-up exists, fill in `summary` and set `links.post: /short-slug/`. Each entry can also have `image` and `image_alt`, an `accent` colour and a one-line `result`.


## Cover art

`python3 posts-src/covers/covers.py` rewrites `assets/covers/`. Add a function there for a new cover.

## Settings

`_config.yml` holds:
- **Resume link** (`social.resume`): upload a copy of your resume *without* your phone number to `assets/`, then set the path.
- **Email subscriptions** (`followit_action`): create a free form at follow.it, then paste its action URL.

## Layout of this repo

| Path | What it is |
|---|---|
| `_layouts/` | page templates: home, post, page |
| `_includes/` | figure, slides button, subscribe form, math/mermaid/chart loaders |
| `assets/css/site.css` | all styling; colors are CSS variables at the top |
| `assets/js/post.js` | slide mode, contents list, figure and note numbers, figure zoom, table wrappers |
| `assets/js/stepper.js` | step-through figures |
| `assets/js/share.js` | "share this passage" |
| `assets/posts/<slug>/` | images for each post |
| `assets/covers/` | cover art for posts and projects |
| `_data/` | projects list and step-through figure steps |
| `posts-src/` | editable diagram sources (not published) |
