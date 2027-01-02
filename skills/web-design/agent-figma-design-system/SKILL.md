---
name: agent-figma-design-system
description: Use when an AI agent designs or edits product UI screens inside a design file (for example Figma through its plugin API or MCP), to keep output consistent across many screens with token-only colours, one markdown rule file with reasons, blocks named from real screens, a scripted audit after every batch, and corrections turned into permanent rules.
---

# Agent-driven product design in a design system

Make an agent produce consistent screens at volume by putting the team's judgement into files it reads every session, instead of repeating the same comments. The agent handles volume; design decisions stay with the designers.

Credit: [@marcelkargul, X Article "how we use AI agents for product design in 2026."](https://x.com/marcelkargul/status/2122430710053019994) (Kargul Studio), based on 490 screens for their own product.
Reference doc: https://github.com/rzzo/merlin-stack/blob/master/docs/web-design/ux-process/agent-figma-design-system.md

## 1. Token system the agent can't break

- Make every colour a variable (foundations → raw palette; theme → one brand colour scale; tokens → what a value is for, e.g. `text/sub-600`, `bg/weak-50`, `state/error/base`).
- The agent only binds to tokens and never types a hex value.
- Watch fallback colours: a design tool may store a fallback when a variable is bound, and an agent can write the wrong one (black). Screenshots resolve variables, so this looks fine in a screenshot.

## 2. One markdown file as the agent's memory

- Keep every decision in one file (e.g. `design-system.md`); every new session starts from it.
- One sentence per rule, plus the reason and the date. The reason matters more than the rule, because it guides cases nobody wrote down.
- Examples: "44px buttons: 18px icon, 8px gap"; "sheet top edge: 54px or 102px, never in between (anything else cuts the iOS nav bar in half)"; "light brand colours: if it can't hit 4.5:1 contrast against white, the button gets darker."

## 3. Blocks from real screens, not theory

- Don't build a component library upfront. Draw real screens, notice what keeps getting rebuilt, then name it.
- Example mobile blocks: list card; sheet (menus, pickers, filters); form sheet (fields + full-width primary button at the bottom); dock (summary left, next action right); bottom bar; empty state (icon, one title, one sentence, one button max).
- Once a screen is a stack of named blocks, the agent builds it the same way every time.

## 4. Audit after every batch

Run the same script over the whole file after each batch. Checks:
- fallback colours match token values
- no raw hex anywhere
- every text node uses a text style
- icon strokes follow icon size
- clip only on frames with effects
- buttons match size, radius, padding rules

Reported results: one pass caught 112 icon vectors with the wrong stroke weight; another found clip wrongly set on 858 frames.

## 5. Every correction becomes a permanent rule

When a designer pushes back: 1. fix the screen; 2. write the rule + reason into the markdown file; 3. add an audit check if it can be automated; 4. apply it to every screen already drawn. Example: "pull the gaps to 8px" → 59 buttons updated, audit check added.

## Checklist

- Variables only; the agent never touches hex values.
- One rule file; one sentence each, reason + date.
- Draw real screens first; name what you keep rebuilding.
- Audit what screenshots can't catch, after every batch.
- When the agent gets something wrong, fix the rule, not just the screen.
