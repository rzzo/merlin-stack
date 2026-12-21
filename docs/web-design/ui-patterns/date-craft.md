# Date craft: date and time input that understands people

- **Source:** [itsbatu.com/skills/date-craft](https://www.itsbatu.com/skills/date-craft/)
- **Upstream:** [batuhankarasakal/Skills, skills/date-craft](https://github.com/batuhankarasakal/Skills/tree/main/skills/date-craft)
- **Author:** Batuhan Karasakal
- **License:** MIT (Copyright (c) 2026 Batuhan Karasakal)
- **Updated (source):** 2026-12-20
- **Date added:** 2026-12-20

## Summary

Rules, a zero-dependency runtime (`date-craft.js` + `date-craft.css`) and a checker for date and time UI.
Core idea: accept what people type and say back what was understood, in words; count every day in the user's own time zone; let every change slide from where it was, so a date never jumps, blinks or means two things.

## The problems it fixes

- Date fields want `MM/DD/YYYY` and don't say so; "fri 3pm" gives "Invalid date".
- 03/04 is March 4 to one person and April 3 to another.
- A due date "2026-12-24" parsed with `new Date()` is UTC midnight, so it shows Dec 23 in New York.
- "Today" from `toISOString()` is tomorrow after 9 pm in New York.
- A range picker shows nothing until both ends are clicked, and changes height between five- and six-week months.
- "3 minutes ago" stays all afternoon; "3:00 PM" doesn't say whose 3 PM.

## Rules

**Typing**
- Accept words, not a pattern: today, tomorrow (tmrw, tmr), yesterday, tonight, now; fri, "this fri", "next fri", "last fri"; "in 2 weeks", "3 days ago", "+3d"; "dec 24", "24 dec", "the 3rd"; "end of month", "eom", "eow"; "next week", "this weekend", "q1", "ytd"; times (3pm, 15:30, noon, morning); ranges ("dec 21 - jan 8", "mon - fri", "3-4pm", "last 7 days"); ISO. Never a mask, never "Invalid date" for something a person would understand.
- Weekdays: "fri" is the next Friday after today; "this fri" is this week's Friday (the next one if passed); "next fri" is next week's; "last fri" the most recent. Weeks start where the locale starts them. The reading is always shown in words, because people disagree about "next Friday".
- Lean to the future unless the field is about the past (`prefer: "past"` for filters, logs, birthdays). "dec 24" in December is this year, in January next year; "3pm" after 3 pm is tomorrow. A range end with no year that falls before its start moves to next year.
- Hours without am/pm: 1–6 afternoon, 7–11 morning, 12 noon, 0 and 13–23 are 24-hour. With a colon in a 24-hour locale ("3:30" in en-GB) it's literal. "midnight" is 00:00; say "end of day" for 23:59.

**Echo and ambiguity**
- Echo every parsed value beside the field in full: weekday, month name, day, year only if not this year, time, relative hint ("Fri, Dec 18, 3:00 PM · in 9 days"). The echo is linked with `aria-describedby` and announced on commit, not per keystroke.
- Don't flicker while typing: complete the half-typed last word ("next f" → friday); if completions agree, use that answer, otherwise hold the last answer dimmed (55%). A hint ("Try “tomorrow 3pm”, “next fri” or “dec 24”") only after 700 ms idle; invalid only on blur or submit.
- Never print 01/02. Show the month as a word (`month: "short"`) in the locale's order. Numeric dates are for data (ISO). A typed numeric date is read in the locale's order; if both readings are real dates, the chip shows the month by name and what it isn't ("Mar 4 · not Apr 3"); if only one is a date (24/12), take it.
- Year only when not this year. A range across years names both; a range in one month says the month once ("Dec 3 – 9"); use `Intl.DateTimeFormat#formatRange` with an en dash and thin spaces.

**Time zones and calendar math**
- A day is a calendar day in the user's zone (their setting, then the device's). "Today", "tomorrow", the today mark and range boundaries are counted there.
- Plain dates (due date, birthday) stay plain: store "2026-12-24", never a midnight instant, never `new Date("2026-12-24")`. Never take today from `toISOString()`. Instants (meeting, log line) are stored as UTC and shown in a zone.
- Add months and days by calendar: Jan 31 + 1 month is Feb 28 (29), never Mar 3; days with `setDate(d + 1)`, never 86,400,000 ms. A wall time that doesn't exist (2:30 on the spring-forward night) moves to the first time that does.
- One clock per page: parser, picker today, relative labels and presets read the same `now` (injectable for tests).

**Range calendar**
- Every month is six weeks tall. With two or more months, days outside the month are blank.
- After the first day, the band previews from it to the pointer or keyboard focus in a lighter tint (4.5% of text colour), moving end outlined. Committing settles the band to 7% and fills both ends. A backwards pick is put in order. Escape drops the preview and keeps the old range.
- Drag across months; a point between days or months keeps the last day so the band doesn't blink. Holding a drag on the prev/next arrow for 600 ms turns the month. Releasing on the same day is a click.
- The band is one shape behind the days, rounded (8 px) only at week-row and month ends.
- Presets or typed ranges move the months only if the range isn't visible; then the end is shown in the last month. One month is a slide; a jump is a 24 px directional fade.
- Data presets end today: Today, Yesterday, Last 7 days (today + 6 before), Last 30 days, This month, Last month, This quarter, This year, all inclusive. Scheduling pickers get future presets (Tomorrow, Next week, In 2 weeks). The matching preset reads pressed (`aria-pressed`).
- Summary under the months: range in words, length in days (inclusive), zone ("GMT+3 · Istanbul").

**Shared times and relative labels**
- A time others will read carries its zone: "3:00 PM GMT+3", or the viewer's zone with the event's a switch away. Zone = offset that day plus a known place ("GMT−5 · New York"). Switching slides the values; a "+1 day" / "−1 day" marker shows when the calendar day changes.
- Relative: "now" under a minute, minutes under an hour, hours under a day, then calendar days, weeks under 8, months under 12, years; feeds switch to the absolute date after a week (`absoluteAfter`). Update exactly when the label would change, on one shared timer that sleeps while the tab is hidden. No animation on self-changing labels. Always `<time datetime="ISO">` with absolute date, time and zone in `title`.

## Motion timings

| Change | Timing |
|---|---|
| Chip text swap | 260 ms `cubic-bezier(.65,0,.25,1)`; old out 220 ms, new 40 ms behind; width 240 ms |
| Half-typed word, chip dims | opacity 200 ms `cubic-bezier(.23,1,.32,1)` |
| Hint after no parse | 700 ms idle |
| Phrase highlight in a sentence | 200 ms `cubic-bezier(.2,0,0,1)` |
| Range preview / commit | band 120 ms preview, 200 ms commit, end fill 160 ms; summary 260 ms |
| Months slide | 360 ms `cubic-bezier(.65,0,.25,1)` |
| Zone switch | 260 ms; day marker 260 ms |

Large displays (days over ~70 px): slow durations ~1.5×, hold a second between changes, keep easings.

**Look (CSS defaults):** 13 px text on 20 px lines, tabular figures; 14 px frame radius, 8 px for days, presets, chips; 36 px day cells with a 32 px pill; hairlines 8%; today in red accent; band 7% (4.5% preview; 9% / 5.5% dark). Tokens read shadcn-style variables first (`--foreground`, `--primary`, `--radius` …). Dark mode follows `.dark` or the system setting.

**Keyboard and screen readers:** real `<input>` with visible label and an example placeholder; Enter commits, ↑/↓ step a day (Shift: a week), Escape restores. Calendar months are `role="grid"`; one day has `tabindex="0"` (arrows: day/week, Home/End: week ends, PageUp/PageDown: month, Shift: year). Announce the outcome once through one polite live region. Presets are toggle buttons with `aria-pressed`. Reduced motion: values change in place, no slides; the runtime checks `matchMedia` because CSS can't stop `el.animate()`.

## Workflow

1. **Find dates that read wrong:** `node <skill>/scripts/check-date-craft.mjs src`. Flags: date fields with no format hint, numeric month/day formats, date-only strings parsed as UTC midnight, today from `toISOString()`, times with no zone, typed text passed to `new Date()`, relative labels rendered once, `<time>` without `datetime`, `setMonth(getMonth() + 1)`, days added as 24 h of ms. `✗` is almost certainly a problem; `?` needs a look.
2. **Write the date sheet:** one line per date the product shows or takes: plain date or instant, whose zone and whether the viewer can switch, what people type, future or past lean, prose format, presets, range and what its length means, which labels are relative and when they turn absolute. Most products need 8–12 lines.
3. **Bring in the runtime and CSS, or keep the library.** Copy `scripts/date-craft.js` and `date-craft.css` (one ES module, no dependencies, ~21 KB gzipped). Otherwise map `--dc-ink`, `--dc-surface`, `--dc-primary`, `--dc-accent`, `--dc-radius`.
   Existing react-day-picker (shadcn Calendar), MUI, Mantine or flatpickr: keep it and fix it: `numberOfMonths={2}` with `fixedWeeks` and `showOutsideDays={false}`, a `modifiers` preview from anchor to hovered day (`onDayMouseEnter`, don't clear on `onDayMouseLeave` between days), `weekStartsOn` from the locale, `timeZone` set, presets ending today, a summary line; use `parse()` for the text input and `relative()` for timestamps.
4. **Wire it.**

```js
import { dateField, rangePicker, relative, parse, plainDay } from "./lib/date-craft.js";

const zone = user.timeZone;                                       // their setting, else the device's
const due = dateField(document.getElementById("due"), {
  chip: document.querySelector(".dc-chip"), timeZone: zone, locale: user.locale,
  onChange: r => save({ due: r.allDay ? plainDay(r.start, zone) : r.start.toISOString() }),   // plain dates stay plain
});
const range = rangePicker(document.getElementById("range"), {
  presets: true, timeZone: zone, value: { start: "2026-12-03", end: "2026-12-09" },
  onChange: v => setFilter({ from: v.from, to: v.to }),          // "2026-12-21", "2027-01-08", inclusive
});
relative(document.body, { timeZone: zone });
parse("dec 21 - jan 8", { timeZone: zone })                      // { start, end, allDay: true, days: 19 }
```

   React: keep the value in React; the runtime owns parsing, echo, band and timer. Hold the last reading in a ref while a word is half typed; animate a React-rendered chip with `swap()`; render relative labels with `suppressHydrationWarning`; call `relative(document.body)` once at the app root and `destroy()` on unmount. Vue/Svelte: template ref + `onMounted` / `onMount`.
5. **Verify:** type "next fri 3pm" key by key (no error flash); "3/4" in en-US and en-GB; device in America/New_York with user zone Europe/Istanbul; at 21:30 a saved plain date reloads as the same day in Los Angeles; add a day across DST; drag across the month gap; Escape restores; keyboard only; relative labels change once at each boundary; reduced motion; run the checker again. State what could not be checked.

## Edge cases

- All-day vs timed: "dec 24" is a calendar day, "dec 24 3pm" an instant. Store differently; never show a time for an all-day value ("Dec 24, 12:00 AM" is a bug).
- All-day ranges are inclusive ("Dec 21 – 28" is 8 days); exclusive-end APIs get `to + 1 day` at the edge, never in the UI. "11pm - 1am" ends the next day.
- Recurring events belong to a zone; when it changes clocks other zones see it move an hour. Show the event's zone.
- Two-digit years are 20xx. A weekday that disagrees with the date keeps the date and marks the conflict.
- `find()` ignores words that are only sometimes dates ("may", "sun", "mar", "now", "second"), bare quarters and bare numbers; takes the longest, then latest phrase. Removing the phrase from a title on save is the product's choice; never silently.
- Days outside min/max are `aria-disabled`, not removed. Clamp presets and say so in the summary.
- Locale data comes from `Intl`; non-Gregorian calendars and RTL need `Intl.DateTimeFormat` calendar option and mirrored arrows. The parser's words are English; pair with a locale parser (chrono-node) for other languages and keep the chip.
- Old browsers: `getWeekInfo` falls back to Monday (Sunday for en-US, ja, he, pt-BR); `formatRange` to "A – B"; `shortOffset` needs a 2022+ browser.

## Checker

```
node scripts/check-date-craft.mjs [dirs…] [--only <rules>] [--json] [--check] [--all]
rules: format-hint, ambiguous, utc-parse, utc-day, timezone, parse, relative, month-math, day-math
```

Reads JS/TS, JSX/TSX, Vue, Svelte, Astro, HTML, ERB, PHP, and Python/Ruby for strftime. Regex heuristic, not a parser: it can't tell a displayed date from an API date, reads format examples in prose as formats, and can't see a parent that re-renders a relative label. Confirm each finding in context.

## Gotchas

- note: the runtime, CSS and checker are not copied into this library. Install the upstream skill to get them: `npx skills@latest add batuhankarasakal/Skills --skill date-craft` (or the `date-craft.skill` package).
- Out of scope upstream: input masks, form validation timing, popover opening, focus return, invalid-field shake, table date columns; upstream points to its sibling skills for those.
- A date mask like `__/__/____` is what this skill replaces.

## Related

- [Fitting many actions into a table row](table-row-actions.md)
- [Taste Skill 2.6: frontend art direction and plain-language copy](../ux-process/taste-skill-2-6.md)
- [Starting a UX project](../ux-process/ux-project-kickoff.md)
- Skill: `date-craft`
