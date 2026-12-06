---
name: meeting-to-actions
description: Turn a meeting transcript or rough notes into decisions, action items with owners and dates, and open questions. Use when the user pastes a transcript, call notes or a recording summary and wants follow-ups.
license: MIT
---

# Meeting to actions

## Output format

```markdown
# <Meeting name> - <date>

Attendees: <names found in the notes>

## Decisions
- <Decision, stated as a fact> (decided by <name if stated>)

## Action items
- [ ] <Verb-first task> - **<owner>** - due <date or "no date given">

## Open questions
- <Question> - <who should answer, if clear>

## Summary
<3-5 sentences, only if the user wants it or the meeting was long>
```

## Rules

- An action item needs a verb and an owner. If the notes say "someone should look at X", list it with owner `unassigned` - do not guess a person.
- Keep dates exactly as stated ("by Friday"). Only convert to a calendar date if the meeting date is known, and show both.
- A decision is something agreed, not something discussed. Discussions without an outcome go to Open questions.
- Keep names exactly as written in the source. Do not add people who were not mentioned.
- Leave out small talk, repeated points and filler.
- If the transcript is ambiguous about who agreed to what, say so under Open questions rather than smoothing it over.
