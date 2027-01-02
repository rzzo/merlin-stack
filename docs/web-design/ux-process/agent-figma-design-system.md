# AI agents for product design in Figma: tokens, one rule file, named blocks, audits

- **Source:** [@marcelkargul, X Article "how we use AI agents for product design in 2026."](https://x.com/marcelkargul/status/2122430710053019994) (2026-11-16)
- **Author:** @marcelkargul (Kargul Studio)
- **Date added:** 2027-01-02

## Summary

How the studio designed 490 screens (desktop and mobile) for its own product with Claude Code editing the Figma file directly through the plugin API.
The fix for bad agent output "wasn't better prompts. it was files": a token system the agent can't break, one markdown rule file, blocks named from real screens, an audit after every batch, and every correction turned into a permanent rule.

## Setup

- Designers owned every screen; the product lead wrote a 24-page brief.
- Claude Code worked inside Figma through the plugin API, editing the file directly: "not generating images. not 'suggesting' layouts."
- Designers caught mistakes; Claude fixed them and wrote the rule so it never happened again.
- Starting problem: asked to add a screen, it came back "completely wrong. black fallback colours behind every token, icons with five different stroke weights, frames clipping content they shouldn't", because "everything that makes our work feel right lived in our heads."

## The five fixes

### 1. A token system Claude can't break

- Every colour in the file is a Figma variable. Claude only binds to tokens and never types a hex value.
- Layers: foundations → raw palette (244 variables); theme → one brand colour, 12-step scale; tokens → what a value is for (`text/sub-600`, `bg/weak-50`, `state/error/base`).
- First issue: Figma stores a fallback colour when you bind a variable, and Claude was writing black. Screenshots looked fine because screenshots resolve variables; the real file showed the problem.

### 2. One markdown file as Claude's memory

- "sessions end. context compresses. Claude forgets." Every decision goes into one file, `design-system.md`, and every new session starts from it.
- One sentence each, with the reason and the date.
- Real examples from the article:
  - "44px buttons: 18px icon, 8px gap. set after icon sizes drifted across mobile."
  - "sheet top edge: 54px or 102px. never in between. anything else cuts the iOS nav bar in half."
  - "light brand colours: if it can't hit 4.5:1 contrast against white, the button gets darker. a yellow brand still needs to be readable."
- "the reason matters more than the rule. when Claude hits a case nobody wrote down, the reason is what it works from."

### 3. Blocks from real screens, not theory

- No component library upfront. Designers drew real screens, noticed what kept getting rebuilt, and only then named it.
- Six blocks carried almost every mobile screen:

| Block | Used for |
|---|---|
| list card | invoices, contracts, clients, meetings, notes |
| sheet | menus, pickers, filters |
| form sheet | fields + full-width primary button at the bottom |
| dock | summary left, next action right |
| bottom bar | replaced a floating card after designers said it looked like "a box inside a box" |
| empty state | icon, one title, one sentence, one button max |

- "once a screen is a stack of named blocks, Claude builds it the same way every time."

### 4. An audit after every batch

- "Claude's screenshots don't catch everything." After every batch, Claude runs the same script over the whole file:
  - fallback colours match token values
  - no raw hex anywhere
  - every text node uses a text style
  - icon strokes follow icon size
  - clip only on frames with effects
  - buttons match size, radius, padding rules
- Results: one pass caught 112 icon vectors with the wrong stroke weight; another found clip incorrectly set on 858 frames.

### 5. Every correction becomes a permanent rule

When the team pushes back: 1. Claude fixes the screen. 2. Writes the rule + reason into the markdown file. 3. Adds an audit check if it can be automated. 4. Applies it to every screen already drawn.
Example: "pull the gaps to 8px" → rule written, 59 buttons updated across all mobile pages, audit check added. "we never say the same thing twice. corrections compound."

## Numbers

- 244 desktop frames, 246 mobile frames.
- Meetings module alone: 44 mobile screens (lobby, the call, notes, scheduling, empty states, error states), audited after each section.

## The honest part

"Claude handled the volume. it did not make a single design decision. taste, judgement, 'this doesn't feel right' - all our team." What changed is where that judgement goes: into files Claude reads every session.

## Checklist from the article

- Variables only. Agent never touches hex values.
- One rule file. One sentence each, reason + date.
- Draw real screens first. Name what you keep rebuilding.
- Audit what screenshots can't catch. Run it after every batch.
- When Claude gets something wrong, fix the rule, not just the screen.

## Gotchas

- Screenshots resolve variables, so a wrong fallback colour or unbound value can look correct in a screenshot. Inspect the file or run a script.
- Rules without reasons don't help on cases nobody wrote down.

## Related

- [Layered design tokens](layered-design-tokens.md)
- [@marcelkargul overview](marcelkargul-overview.md)
- [Taste Skill 2.6](taste-skill-2-6.md)
- Skill: `agent-figma-design-system`
