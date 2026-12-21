---
name: date-craft
description: Use when building or reviewing date and time UI, such as date fields, natural-language date input, date or range pickers, calendars, booking, due dates, reminders, report date filters, activity-feed timestamps, or meeting times across time zones; covers parsing what people type, echoing it in words, avoiding ambiguous 01/02 and UTC off-by-one days, range preview and presets, zoned times, and self-updating relative labels.
---

# Date craft: date and time input that understands people

Doc: https://github.com/rzzo/merlin-stack/blob/master/docs/web-design/ui-patterns/date-craft.md

Source (MIT): [date-craft](https://www.itsbatu.com/skills/date-craft/) by Batuhan Karasakal, [batuhankarasakal/Skills](https://github.com/batuhankarasakal/Skills/tree/main/skills/date-craft). That repo has the full rules, a zero-dependency runtime (`date-craft.js`, `date-craft.css`) and the checker. To get them:

```bash
npx skills@latest add batuhankarasakal/Skills --skill date-craft
```

This skill distills the rules so they can be applied with or without the runtime.

Core idea: accept what people type and say back what was understood, in words; count every day in the user's own time zone; let every change slide from where it was.

## 1. Find the problems

Look for (upstream ships `scripts/check-date-craft.mjs` for this): date fields with no format hint; numeric month/day formats (`MM/DD`, `month: "2-digit"`, `toLocaleDateString()` with no options); date-only strings parsed as UTC midnight (`new Date("2026-12-24")`); "today" from `toISOString()`; times shown with no zone; typed text passed to `new Date()`; relative labels rendered once and never updated; `<time>` without `datetime`; `setMonth(getMonth() + 1)`; days added as 86,400,000 ms. Read each hit in context.

## 2. Write a date sheet

One line per date the product shows or takes: plain date or instant; whose zone, and whether the viewer can switch; what people type; future or past lean; its format in prose; presets; whether it is a range and what its length means; which labels are relative and when they turn absolute.

## 3. Apply the rules

**Input**
- Parse words: today, tomorrow, fri / this fri / next fri / last fri, "in 2 weeks", "dec 24", "the 3rd", "end of month", "next week", times, ranges ("dec 21 - jan 8", "last 7 days"), ISO. No mask, no "Invalid date" for understandable input.
- "fri" = next Friday after today; "this fri" = this week's Friday; "next fri" = next week's Friday. Weeks start per locale.
- Lean future by default; past for filters, logs, birthdays. "3pm" after 3 pm is tomorrow.
- Hours without am/pm: 1–6 afternoon, 7–11 morning, 12 noon.
- Echo the reading beside the field: weekday, month name, day, year only if not this year, time, relative hint ("Fri, Dec 18, 3:00 PM · in 9 days"). Link it with `aria-describedby`; announce on commit only.
- While typing, complete a half-typed word; if unsure, hold the last answer dimmed. Hint only after ~700 ms idle; mark invalid only on blur or submit.
- Never print 01/02: show the month as a word. For typed numeric dates, read in the locale's order and, if both readings are valid, show "Mar 4 · not Apr 3".

**Zones and math**
- "Today", "tomorrow", the today mark and range edges are counted in the user's zone (their setting, then the device's).
- Plain dates stay plain strings ("2026-12-24"); instants are stored as UTC and shown in a zone.
- Add months and days on the calendar: Jan 31 + 1 month = Feb 28/29; days via `setDate(d + 1)`. A nonexistent DST wall time moves forward.
- Use one `now` for parser, picker, relative labels and presets.
- All-day values never show a time. All-day ranges are inclusive; convert to an exclusive end only at the API edge.

**Range calendar**
- Two months, each always six weeks tall; outside days blank when months sit side by side.
- After the first day, preview the band to the pointer or focus in a lighter tint; commit on the second pick or drag release; Escape restores the old range.
- Drag across months without the band blinking between cells or months.
- Move months only when the chosen range isn't visible; show its end.
- Data presets end today (Today, Yesterday, Last 7 days, Last 30 days, This month, Last month, This quarter, This year); scheduling pickers use future presets.
- Summary line: range in words, length in days, zone it's counted in.

**Times and relative labels**
- A time others read carries its zone ("3:00 PM GMT+3" or "GMT−5 · New York"); switching zones shows "+1 day" / "−1 day" when the date changes.
- Relative: "now", minutes, hours, then calendar days, weeks, months, years; feeds go absolute after a week. Update exactly when the label changes, on one timer paused while the tab is hidden. Use `<time datetime>` with the absolute date, time and zone in `title`.

**Access**
- Real `<input>` with a visible label and example placeholder. Calendar is a `role="grid"` with one tab stop; arrows, Home/End, PageUp/PageDown, Enter, Escape. Announce outcomes once in a polite live region. Honour `prefers-reduced-motion`.

Existing react-day-picker/shadcn, MUI, Mantine or flatpickr can stay: set two months with fixed weeks and no outside days, add a hover preview that isn't cleared between days, locale week start, a time zone, presets ending today, and a summary line.

## 4. Verify

Type "next fri 3pm" key by key with no error flash; "3/4" in en-US and en-GB; user zone different from device zone; a saved plain date reloads as the same day in another zone; add a day across DST; drag across the month gap; Escape; keyboard only; relative labels change once at each boundary; reduced motion. Say what could not be checked.
