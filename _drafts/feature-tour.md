---
title: "Feature tour: everything a post can do"
date: 2026-11-12
tags: [template]
description: A reference post that shows every formatting feature of this blog.
math: true
mermaid: true
charts: true
---

> This is a draft. It lives in `_drafts/`, so it never goes live. Preview it with `bundle exec jekyll serve --drafts`, and copy pieces from it into real posts.
{: .note}

<mark>Sneak peek</mark>: every `---` line in a post starts a new slide. Click **View as slides** above to see this post as a deck, then use the arrow keys, swipe, or the buttons at the bottom.

Select any sentence in this post and a **Share** button appears. It builds an image of the section and drafts for X and LinkedIn.

---

## Hand-drawn diagrams

Draw in [Excalidraw](https://excalidraw.com), turn on dark mode in the export dialog, uncheck "Background", and export SVG into `assets/posts/<post-slug>/`. Then embed it:

{% include figure.html src="pipeline.svg" size="wide" caption="A `wide` figure breaks out of the text column. Click it to zoom." %}

{% include figure.html src="pipeline.svg" size="medium" caption="`medium` is about two-thirds of the column." %}

---

## Margin notes

A side comment sits in the margin on wide screens.{% include note.html id="demo" text="Like this one. On a phone, tap the number to open it." %} Keep each one short, and use a different `id` for every note on the page.

---

## Callouts

> A plain blockquote, for quoting a paper or a person.

> **Note** callouts hold side information the reader can skip.
{: .note}

> **Insight** callouts hold the one idea you want the reader to remember from a section.
{: .insight}

> **Watch out** callouts flag pitfalls and caveats.
{: .warn}

---

## Code

```python
def choose(ctx, arms, alpha=0.4):
    """LinUCB: pick the arm with the highest upper confidence bound."""
    scores = [a.theta @ ctx + alpha * a.ucb(ctx) for a in arms]
    return arms[max(range(len(arms)), key=scores.__getitem__)]
```

Inline code looks like `torch.cuda.Stream()`.

---

## Tables

| Configuration | Latency (ms) | Speed-up | Notes |
|---|--:|--:|---|
| default | 12.4 | 1.00× | driver defaults |
| tuned (search) | 3.1 | 4.00× | random search |
| tuned (learned) | 1.7 | 7.29× | sample numbers only |

---

## Math

Inline math goes between double dollar signs inside a sentence: $$\text{softmax}(x_i) = e^{x_i} / \sum_j e^{x_j}$$.

A display equation goes on its own lines:

$$
\text{Attention}(Q, K, V) = \text{softmax}\!\left(\frac{QK^\top}{\sqrt{d_k}}\right) V
$$

---

## Flowcharts (Mermaid)

```mermaid
flowchart LR
  A[Profile kernels] --> B[Train predictor]
  B --> C[RL agent]
  C -->|fine-tune| D[Real GPU]
```

---

## Interactive charts

Hover the points. The data below is a placeholder.

<div class="chart"><canvas data-chart='{"type":"line","data":{"labels":[100,150,200,250,300],"datasets":[{"label":"default scheduler","data":[1.0,1.2,1.3,1.35,1.38]},{"label":"learned scheduler","data":[1.0,1.35,1.6,1.75,1.82]}]},"options":{"plugins":{"title":{"display":true,"text":"Throughput vs. power cap (sample data)"}},"scales":{"x":{"title":{"display":true,"text":"power cap (W)"}},"y":{"title":{"display":true,"text":"relative throughput"}}}}}'></canvas></div>

---

## Screenshots

Screenshots get a thin border. Set `width` to show them at their natural size:

{% include figure.html src="pipeline.svg" width="420" caption="Use `width=\"420\"` for a fixed size." %}
