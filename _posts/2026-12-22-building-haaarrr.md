---
title: "haaarrr: a coding agent I designed to see what the others hide"
tags: [agents, python, tooling]
description: Why I designed a terminal coding agent with no agent framework, what I learned from studying other harnesses, and how the pieces fit together.
---

## Why build another coding agent

Tools like Claude Code and Codex are capable, but they show you little of what they are doing. Two things bothered me in particular.

**Agents are opaque.** Their subagent spawning is well optimized, but it is hard to see:

- which subagent belongs to which agent;
- what task each one is working on;
- which one failed, and why.

**Files are invisible.** There is no clear view of the whole project's file structure. I also could not see which files a command was reading, writing or editing while it ran.

haaarrr is a terminal coding agent written in Python, with no agent framework. It is built so those things are on screen.

{% include figure.html src="tui.png" size="wide" caption="The full-screen interface in a real session on a small demo project. The conversation is on the left. The Files panel, with read and edit marks, and the Workflow log are on the right. Usage and Activity sit in the status bar." %}

---

## The real goal: learning how agent workflows work

A better tool was the second goal. The first was to understand how robust agentic workflows work, and the fastest way I found was to build one.

Before writing anything, I studied existing harnesses, ranked them by how much they do, and chose the features I could understand well enough to implement.

### What I looked at

<div class="table-wide" markdown="1">

| Harness | Shape | Tools and agents | Safety model |
|---|---|---|---|
| [Pi](https://www.mariozechner.at/posts/2025-11-30-pi-coding-agent/) | A minimal terminal agent by Mario Zechner. System prompt and tool definitions together stay under 1,000 tokens. | Four tools: `read`, `write`, `edit`, `bash`. Read-only `grep`, `find` and `ls` are off by default. No built-in subagent tool, plan mode or MCP. | None by design: "full YOLO mode". Sessions can branch and export to HTML. |
| [OpenCode](https://opencode.ai/docs/) | Terminal, desktop and web clients that talk to an agent over an HTTP API. | Primary agents `build` and `plan`. Subagents `general` and `explore`, which run in child sessions. MCP supported. | Rules resolve to `allow`, `ask` or `deny`, and the last matching rule wins. |
| [Claude Code](https://code.claude.com/docs/en/overview) | A terminal agent with a very large extension surface. | Subagents are Markdown files with their own context window and a restricted tool list, nesting up to three layers by default. Over 30 hook events. | Six permission modes. Rules are checked deny, then ask, then allow. A panel lists running subagents, and `/tasks` opens a transcript. |
| [Hermes Agent](https://github.com/NousResearch/hermes-agent) | An agent platform from Nous Research, with a terminal UI and a messaging gateway (Telegram, Discord, Slack and others). | Isolated subagents for parallel work. Memory that the agent curates, searchable session history, and skills the agent writes for itself. MCP and cron. | Command approval, and six terminal backends including Docker, SSH and cloud sandboxes. |
| [OpenClaw](https://docs.openclaw.ai/) | A personal assistant that connects chat apps to agents. A "Gateway" process owns sessions, routing and channels. | Several isolated agents, routed per sender or workspace. Skills and scheduled jobs. | Tools run on the host unless you configure a sandbox. Inbound messages count as untrusted, and senders are paired by default. |
{: .compare}

</div>

> **How to read this.** Pi, OpenCode and Claude Code are coding agents that live in your terminal or editor. Hermes and OpenClaw are broader assistants that happen to code. So they do not compete directly, but they show how far the idea can stretch. I read each project's own pages, and I only list what those pages state. These projects change quickly, so this is a snapshot from December 2026.
{: .note}

### What I took from each

The comparison made one thing clear: **there is no single right amount of agent.** Pi removes almost everything and gets a tiny, readable core. Claude Code and OpenCode add structure around the same loop. Hermes and OpenClaw wrap it in memory and channels.

haaarrr sits in the middle on purpose. It is small enough to read end to end, but it has the pieces that make a harness useful and safe. This is what I borrowed, and where I went my own way.

<div class="table-wide" markdown="1">

| Idea | Seen in | In haaarrr | Where it differs |
|---|---|---|---|
| A small set of exact tools | Pi | Six core tools, plus symbol search and a repo map | Pi stops at four on purpose. I added more, and every tool is a small, separate file. |
| Allow, ask and deny rules | OpenCode, Claude Code | Rules plus hard policies, in `permissions.py` | OpenCode lets the last match win. Claude Code checks deny, ask, allow. Mine is deny, then allow, then ask, and a policy deny beats even `yolo`. |
| Subagents with their own scope | Claude Code, OpenCode | Child agents get a scoped tool registry, hard spawn limits, and writers run one at a time | Limits are constants in code: two levels deep and three running at once. Claude Code allows three layers and lets you change it. |
| Seeing what each agent is doing | Claude Code (a panel and `/tasks`), Pi (avoids hidden subagents) | An agent tree: every agent shows its task, status and cost | The tree is the main view, not a side panel. |
| Hooks | Claude Code | Nine events, such as `PreToolUse` and `PreCompact`, run as commands | Claude Code has more than three times as many events. |
| Skills as files | Hermes, Claude Code | `SKILL.md` files, 11 built in, and a `use_skill` tool | Mine are written by hand. Hermes lets the agent write its own. |
| Resumable sessions | Pi | Append-only JSONL, continue and resume | No branching or export yet. Pi has both. |
| A server or gateway | OpenCode, OpenClaw | Not built | On the roadmap. |
| Memory across sessions | Hermes | Not built | On the roadmap. |
{: .compare}

</div>

---

## The plan

I did not start by writing code. I first researched what makes a harness a useful tool for developers, both for writing code and for answering questions about it. Then I wrote a step-by-step plan that decided which modules come first and what each stage must do before the next begins.

Some of the interface ideas, such as the file tree and the separate workflow space, came from using Claude Code and OpenCode myself.

{% include figure.html src="stages.svg" size="wide" caption="The eleven stages, in four groups. Left to right is the build order. Extensions came after the eleventh stage." %}

The order is deliberate. Permissions come right after the first tools, because an agent that can run shell commands needs them before it needs anything clever. Subagents come after workflows, because you cannot tell whether delegation helps until single-agent behaviour is solid.

---

## The architecture

At the centre is a loop. The model asks for a tool, the harness runs it, the result goes back to the model, and this repeats until the model answers without asking for a tool.

{% include figure.html src="agent-loop.svg" size="wide" caption="One turn. Steps 1 and 2 are the model call, 3 to 5 are the tool call, and 6 feeds the result back." %}

Around that loop sit four things: the interfaces that drive it, the providers it talks to, the guardrails every tool call passes through, and the tools themselves.

{% include figure.html src="architecture.svg" size="wide" caption="The main parts. Everything below the agent core only runs when the loop asks for it, and no tool runs before the guardrails have seen it." %}

A few decisions shaped everything else. The full list with trade-offs is in the repo's `DESIGN.md`.

- **No SDK, no framework.** The providers use `httpx` and parse streaming responses in the project itself. That makes streaming, tool-call fragments and errors visible, and it makes retry and caching easier to understand. The cost is more code and more provider differences to handle yourself.
- **Edits are exact text replacement.** The text must occur once and the agent must have read the file first. Line numbers shift and models often write bad patches. An exact match gives a clear error the model can act on.
- **Errors are data.** Providers and tools return errors as values, not exceptions, so the model can read a failure and change course.
- **One internal message format.** All tool results from one turn go back in one message, which keeps parallel tool calls correct whatever the provider.

---

## Deciding what runs without asking

Every tool call passes through a permission check before it runs.

{% include figure.html src="permissions.svg" size="wide" caption="The decision order from `permissions.py`. A deny always beats an allow, so one broad allow rule can never punch a hole in a restriction." %}

{% include figure.html src="permission.png" size="wide" caption="An approval request before the agent edits a file. You can allow once, always allow that action, or deny it." %}

The classifier behind `auto-safe` is the part I trust least, and `SECURITY.md` says so. It reads shell commands as text, and text is easy to get wrong.

> TODO: add the real example once the newline bug is fixed (a two-line command with `rm` on the second line was rated safe). This is the strongest "where the agent was wrong" story, and it needs a test and a fix before the post goes up.
{: .warn}

---

## Making agents visible

This is the part that answers my opening complaints.

**Conversation and workflow are separate.** The main chat shows only what you and the model say. Every tool call, diff, workflow step, budget notice and chain of thought goes in a separate Workflow panel on the side.

{% include figure.html src="explain.png" size="wide" caption="An answer about how the agent loop works. The Files panel marks the file the agent read, and the Workflow panel shows the read behind it." %}

**Agents are a tree.** A request can spawn subagents, and the main chat shows only their summary.

{% include figure.html src="subagents.png" size="wide" caption="A summary from two subagents: one reviewed the code and one checked test coverage." %}

Select Activity to see the tree behind that answer. It draws the main agent and every subagent it spawned, each with its stored task prompt, status and cost.

{% include figure.html src="activity.png" size="wide" caption="The Activity view for the two subagents above. Each card shows the agent's role, status, task and cost." %}

**Files are a tree too.** The Files panel shows the project structure and marks files the agent has read, written or edited, with a tabbed viewer, quick open and an outline.

{% include figure.html src="viewer.png" size="wide" caption="The file viewer with syntax colouring, folding and a jump-to-symbol list." %}

**Usage is visible.** Select Usage to see tokens, cache, cost, budget and how full the context is.

{% include figure.html src="usage.png" size="wide" caption="The Usage window at the start of a session." %}

---

## How I built it

I designed and directed haaarrr. Coding agents wrote the code. My focus was on what to build first, what each piece had to do, and what to change when something did not feel right in use.

**The staging.** I did not start from a full architecture. I started from the question of how an agent turn actually works, then put everything into eleven ordered stages. The order was the design: a working loop and basic tools first; permissions immediately after, before the agent could run shell commands unchecked; sessions and context next; orchestration only once single-agent behaviour was solid; efficiency and skills last, because they need real behaviour to improve. I could stop after any stage and still have a usable tool.

**The interface.** My first interface was a plain REPL, deliberately. It let me watch the loop before adding presentation. The TUI came later and was shaped by the opening complaints. If tool calls and thinking stay in the chat, the answer is buried, so Workflow moved to its own panel. If the project structure is invisible, a Files panel with read and edit marks and a viewer fixes that. And if subagents are hidden, Activity draws the tree with each task, status and cost. The layout follows from what I wanted to see, not from a dashboard template.

**What changed along the way.** The first plan was a reading list; I replaced it with a template of stubbed files so the project could teach me each layer as I built it. The scaffold started in TypeScript, then I had it ported to Python because that was the language I wanted to work in. The first provider targeted Anthropic; I switched it to OpenRouter before implementation. Later, real sessions exposed interface clutter and trust gaps that diagrams and tests had missed, so I sent those back for fixes.

**What I took away.** Building the harness taught me more than reading about one. The most useful design pressure was using it myself: the interface became clear once I saw real transcripts, and the security model sharpened once I saw what a downloaded project could set. If I did it again, I would bring both forward and test on a real task sooner.

The architecture, stage list and contribution guide are in the [GitHub repository](https://github.com/AarrushDhumale/haaarrrness).

---

## What it can't do yet

- Linux only. Other systems are untested.
- The shell sandbox is off by default.
- MCP works over stdio only.
- The evaluation tasks are small and are not benchmark results.
- No server mode or chat gateway, which is what OpenCode and OpenClaw have.

The full list is in the repo's `ROADMAP.md`.

---

## What I would do next

- Run part of Terminal-Bench or SWE-bench in containers, so the claims can be tested on real tasks.
- Session branching and export. Pi has both.
- Memory that persists across sessions, which Hermes does.
- A server mode so one agent can serve several interfaces, which OpenCode does.

---

## Sources

- Mario Zechner, [What I learned building an opinionated and minimal coding agent](https://www.mariozechner.at/posts/2025-11-30-pi-coding-agent/)
- [OpenCode docs](https://opencode.ai/docs/)
- Claude Code docs: [overview](https://code.claude.com/docs/en/overview), [subagents](https://code.claude.com/docs/en/sub-agents), [permissions](https://code.claude.com/docs/en/permissions), [hooks](https://code.claude.com/docs/en/hooks-guide)
- [Hermes Agent on GitHub](https://github.com/NousResearch/hermes-agent)
- [OpenClaw docs](https://docs.openclaw.ai/)
