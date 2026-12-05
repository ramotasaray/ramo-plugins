---
name: session-handoff
description: >-
  Entrega el resumen de fin de sesión dentro de un solo bloque de código, para que un agente nuevo retome sin perder contexto. Antes tría los ajustes pendientes y documenta lo que deba sobrevivir a la sesión. Trigger: "/session-handoff", "session handoff", "hand off", "wrap up session", "handoff summary", o cualquier pedido de resumir antes de limpiar el contexto.
argument-hint: "en qué se va a usar la próxima sesión (opcional)"
---

# Session Handoff

Produce a repeatable end-of-session summary so the user can `/clear` and start a fresh agent without losing continuity. The next agent should be able to pick up by reading this summary alone.

This is a **context-handoff artifact**, not a status report. The audience is a future instance of you, not a stakeholder.

The skill body is English. The frontmatter `description` stays bilingual on purpose — Spanish prose with the English trigger phrases quoted — because the user types triggers in both languages. Do not "fix" it.

Also invoke proactively if the user says they're about to `/clear` without having run it yet.

## Persistence check — runs every time, before the gate

The handoff lives for one session. Some things from this session must live longer: a session weeks from now, on the same project, will need them. This check catches them so the user never has to ask "document what matters". It runs on every invocation, including when the gate recommends a cold `/clear`. That case needs it most: nobody writes a summary, so anything not on disk is lost.

### The bar

Same axis as the triage, longer horizon: **would a session a month from now redo work or decide wrong without this, AND is it impossible to recover from the files?** The default is zero entries. Most sessions write nothing.

Qualifies:
- A decision with its reason and the options rejected. Files show what was chosen, never what was rejected.
- A dead end that cost real effort, with why it failed.
- An external fact that lives in no file: an API limit, a price, a deadline.
- A quote from a client or stakeholder that constrains the work or will be cited later. Its exact wording is the value: a paraphrase loses it.
- A change of project direction or status: paused, scope cut, the client decided X.

Does not qualify: what was done (the files and the diff carry it), process narrative, anything only the next session needs (that goes in the handoff), anything already written somewhere.

Cap: 3 entries per session, 4 lines each at most. If more candidates pass the bar, keep the 3 with the highest cost of loss.

### Where each entry goes

1. **Knowledge about a project → that project's folder.** The project folder is the folder where this session's work lived, for example `~/proyectos/<project>/`. `~/Downloads` itself is never a project folder.
   - If the project already has a notes or decisions file (`BITACORA.md`, `DECISIONES.md`, `DECISIONS.md`, `NOTAS.md`, `NOTES.md`, `HISTORIAL.md`, or a file the project `CLAUDE.md` points to as its log), append there.
   - If it has none, create `BITACORA.md` in the project root. One file for every kind of entry, never one file per kind: a client quote that forced a decision belongs to both kinds, and the order of events is part of the history. Then add ONE line to the project `CLAUDE.md` pointing to it, creating `CLAUDE.md` with only that line if it does not exist: `- Project log (decisions, quotes, dead ends, external facts, changes of direction): BITACORA.md. Read it before changing direction or retrying an approach.`
   - Never write the entries into `CLAUDE.md` itself. `CLAUDE.md` loads in every session of the project, so every line in it is paid on every turn, forever. A separate file is read only when a session needs it.
   - To find the file you may run one `ls` of the project root and read the project `CLAUDE.md`. That is the only disk exploration this skill allows.
2. **Knowledge about the user or across projects → auto-memory.** Follow the memory rules in the system prompt: one fact per file, update an existing file instead of duplicating, one pointer line in `MEMORY.md`.
3. **A session in `~/Downloads` with no project folder** → auto-memory if it qualifies there, otherwise nothing.

### Entry format in the project file

Append at the end of the file:

`## YYYY-MM-DD · <type> · <topic>` on one line, then 1-3 lines of body.

The type is always one of these five words, whatever the session language, so a later session can search the file by type:
- `decisión` — what was chosen, why, and what was rejected.
- `cita` — the exact words in quotation marks, then who said it (name and role), the channel and the date. Add one line on why it matters only if that is not obvious. If the exact words are not in the conversation, it is a `dato`, never a paraphrased `cita`.
- `descartado` — what was tried, and why it failed.
- `dato` — the external fact and where it came from.
- `rumbo` — the change of direction or status, and who decided it.

Write the body in the session language. Dates are absolute. Hard rule 7 (redaction) applies to every entry, with one exception: in a `cita`, the speaker's name and role stay. The file stays on this machine, and who said it is the point of the entry. Still never write secrets, or health, financial or legal details about the speaker.

### How to report it

Name what you wrote and where in the single line that opens your response (the gate line or the intro line before the block): "Documented 1 decision and 1 quote in `/abs/path/BITACORA.md`, 0 in memory." If you wrote nothing, say nothing about the check. This line is the user's chance to veto before `/clear`.

## Entry gate — is a handoff the right instrument?

The user invokes this skill to close out a session, not necessarily to get a handoff. A handoff is this skill's main output, not its only correct one. Before producing anything, decide which of four instruments fits, and say so in one line when it is not the handoff.

The axis is the same one the triage below runs on — **recoverability** — crossed with whether the next unit of work continues this one.

- **Cold `/clear`** — the next work is unrelated, or the state that matters already lives on disk (files written, git diff, notes). Cheapest by a wide margin.
- **Handoff + `/clear`** — the work continues AND the state that matters exists only in this conversation. This is where a handoff pays. Note it is often a session with no code in it at all: research, evaluation, a judgement built across many turns. A session that shipped files may need it *less*, because the files carry their own state.
- **`/compact`** — do not recommend it by default (unless the user's own rules ask for it): it re-reads the entire context and costs money. If the task is mid-flight and cannot be cut, the answer is "Keep going" or "Handoff + `/clear`".
- **Keep going** — the task is two steps from done. Clearing costs more than finishing.

You can assess three of the four inputs on your own: what happened this session, whether the state landed on disk, and whether anything is live or half-applied. The fourth — **what the user does next** — is theirs. Infer it when it is inferable (a plan file with steps left, a tweaks queue, an obviously unfinished task) and ask one short question only when it is not.

If the user passed an argument, that answers the fourth input: do not ask. Tailor the handoff to it: keep what serves that next focus, and cut the rest to one line or "none".

### How to deliver the gate

- If the handoff is the right instrument, say nothing about the gate. Just produce it.
- If it is not, say so in **one line**, with the reason and the alternative, then stop and wait. If the persistence check wrote anything, report it in that same line. Example: "Nothing here that the files and the git diff don't already carry, and what follows is unrelated — a cold `/clear` is cheaper. Want the handoff anyway?"
- **Recommend, never refuse.** If the user still wants the handoff, produce it without arguing. One line of advice, then it is their call. Never turn the gate into a debate.

## Triage mode — requested tweaks not yet applied

Before summarizing, check whether the user asked for tweaks in the last few turns that you have not executed. This is deliberate on their part: they batch up pending changes at the end so they stop paying for an expensive context, and they expect this skill to sort them. No flag activates this. If there are no pending tweaks, skip this whole section and behave as always.

### The axis of the triage

The axis is not importance. It is recoverability: **can a fresh agent do this correctly reading the handoff alone?** If yes, defer it, however important it is. If no, resolve it here.

There is almost always a third way out, better than either: defer it **with its context payload attached**. Writing three lines with the path, the line number, the decision already made and what was already ruled out costs almost nothing. Executing the change costs a full read-edit-verify cycle on an already-full window. Push items toward deferral by paying those three lines, not by executing them.

One more reason to keep the bar high: the tail end of a loaded session is the worst moment to edit code. It is when things slip past you most easily. When in doubt, defer.

### Execute now — only if the tweak hits one of these five

1. **Live state that dies when the session closes.** A dev server in a particular state, a logged-in browser, a booted simulator, an open worktree. Rebuilding it in the new session costs more than making the change now.
2. **Data that exists only in this conversation.** Something scraped, an output never saved to disk, a value seen on screen that is expensive to fetch again. Careful: here the right move is almost never to make the change. It is to dump the data to a file and defer the change anyway.
3. **Not doing it leaves the state inconsistent.** A half-applied change, two files that contradict each other. A broken state costs the next agent more than the tokens you saved.
4. **Describing it costs more than doing it.** A one-line change where the explaining paragraph is longer than the diff.
5. **It invalidates the handoff itself.** Anything that, done afterwards, would make the summary lie.

This bucket normally ends up at zero or one item. A triage that executes four items was done wrong. Do the triage yourself with this bar; never ask the user item by item.

### Defer — everything else, by default

Defer without hesitation if the tweak needs code exploration, reading files you did not touch this session, a design decision, or **verification through a build, a test or a preview**. The verification loop is the single most expensive thing that exists in a full context.

### Order of operations — do not invert it

1. Triage: sort the tweaks into the two buckets.
2. Execute the "now" bucket.
3. Only then produce the handoff, reflecting what you just executed.

Inverted, the handoff goes stale against your own changes. `## Status`, `## Decisions locked + what shipped` and `## Verification` must include whatever step 2 executed.

### How to word each deferred item

An executable instruction, not a description. "Change the header at `/path/x.html:42` to sticky" works. "Look into the header thing" does not: it forces the next agent to reconstruct a conversation that no longer exists. Each item must be executable reading nothing but its own entry in the queue.

## How to produce the summary

1. **Review the full conversation**, not just the last few turns. Handoffs miss things when they only summarize recent context.
2. **Pull state from these sources (in order):**
   - Plan files referenced this session, at whatever path they were mentioned.
   - TodoWrite / task state — any in-progress or pending tasks.
   - Background processes you started with `run_in_background` — shell IDs are load-bearing for the next agent.
   - Files created or modified this session — you know what you touched; don't grep to re-discover.
   - Memory files written or updated (`~/.claude/projects/<project>/memory/`).
   - **Skills that carried this session's work.** Some skills are `user-invocable-only`, so a fresh agent will not
     discover the right one on its own. Note which ones ran and which the next
     session will need.
   - **Requested tweaks not yet applied** — the batch the user dictated at the end. They go through the triage above, then into "Requested tweaks queue".
   - Unresolved questions — things you asked the user that never got a clear answer, or things the user asked that got deflected.
   - **Dead ends** — approaches you tried that failed, and why. You know these; the next agent does not, and will retry them.
   - **Corrections the user made** — format preferences, approaches they rejected, things they told you to stop doing.
   - **Anything with an expiry** — OAuth tokens, scraped data, temp files, a dev server, a coupon or price you captured. Note when it goes stale.
3. **Do NOT audit the filesystem.** This is synthesis of what happened in THIS session. No `git log`, no broad `Glob` sweeps. If you didn't touch it this session, it doesn't belong here. The one exception is the persistence check's single `ls` of the project root.
4. **Do not restate what another artifact already holds.** If a decision lives in a
   committed diff, a plan file, a spec, a Sheet row or an issue, reference it by
   absolute path or URL and write only the part that is NOT recoverable from it:
   why it was chosen, what it ruled out, what nearly went the other way. The diff
   already says what changed; it never says what was rejected. A handoff that
   paraphrases a diff is paying twice for the same state.
5. **Deliver it as the next section says: chat only, one fenced code block, never a file.** The entries the persistence check wrote are separate from the handoff; list them under "Key files" only if the next session needs them.

## How to deliver the output — READ THIS

The whole point of this format is that the user copies the handoff with the code block's own copy button and gets ONLY the handoff, with none of your surrounding chat text.

- Emit the **entire** handoff inside **one** fenced code block, opened with ```` ``` ```` on its own line and closed with ```` ``` ```` on its own line.
- Put **nothing** the user needs to copy outside that block. At most, one short sentence of intro before it — never handoff content outside the fence.
- **That intro line is where the triage and the persistence check get reported.** If you executed tweaks, say in one line how many you executed, which ones, and how many went to the queue: "Executed 1 (the sticky header), 5 queued. Handoff:". It is the user's only chance to veto you before they `/clear`. Add the persistence report if the check wrote anything: "Executed 1, 5 queued. Documented 1 quote in `/abs/path/BITACORA.md`. Handoff:". With no triage and nothing documented, "Handoff ready, copy the block:" is enough.
- The handoff body uses `#`/`##` markdown headings and inline backticks; that is fine inside the fence — it renders as literal text and copies cleanly. Never open a nested triple-backtick fence inside the handoff; if you must show a command, use inline single backticks.
- Do not add commentary, next-step suggestions, or a closing remark after the closing fence.
- **Sweep the assembled block for secrets and third-party PII before you emit it** (hard rule 7).
  This is the last point where you can catch them; once the user copies the block, it is out.

## Output template — the code block you emit must contain exactly this structure, every time

```
# Session Handoff — <one-line title of what this session was about>

Read this whole block before acting. Do not reopen anything under "Decisions locked" unless the files contradict it. If the files and this handoff disagree, the files win: tell the user before acting.

## Status
<one line: COMPLETE | PARTIAL (what is missing) | BLOCKED (why). Nothing else. Anything pending means PARTIAL: the next agent acts on this line.>

## Where it started
<2-3 sentences: what the user asked for, key framing or constraints that emerged>

## Decisions locked + what shipped
- <decision or change> — <why, and where it lives (absolute path if a file)>
- ...

## Dead ends — do not retry
- <what you tried> — <why it failed, and what rules it out at the root>
- ... — or "none"

## Constraints not visible in the code
- <a preference, correction or rejection the user made this session> — <how to apply it>
- <something that looks like a bug but is deliberate> — <why it is that way, so nobody "fixes" it>
- ... — or "none"

## Key files for next session
- `<absolute path>` — <why the next agent should read this first>
- Plan file: `<path>` (if a plan drove the session)
- Memory files touched: `<paths>` (if any)

## Skills for the next session
- Ran this session: `<skill>` — <what it produced, and any argument or mode it needed>
- Call next: `<skill>` — <for which pending item; note if it is manual-only>
- ... — or "none"

## Running state
- Background processes: <shell IDs + what they are + how to kill> — or "none"
- Dev servers / ports: <url + port> — or "none"
- Open worktrees / branches: <paths> — or "none"
- Expires: <token, scraped data, temp file or price, with the date it stops being usable> — or "none"

## Verification — how to confirm things still work
- `<command>` — <expected outcome>
- ...

## Deferred + open questions
- Deferred: <item> — <why pushed to later>
- Open: <question needing the user's input> — <context>

## Requested tweaks queue
- [1] <executable instruction, not a description>
      Context: <absolute path:line, decision already made, what NOT to try>
      Verify: <how to know it landed correctly>
- [2] ...
Suggested order: <why that order, or "independent">
Executed this session: <item + why it could not be deferred> — or "none"
<Omit this whole section only if the user requested no tweaks. If they did, it goes in full.>

## Pick up here
<1-2 sentences: the single most likely next action for a fresh agent. If there is a tweaks queue, point at the first item in it.>
```

## Hard rules

Each rule below states something the sections above do not already enforce, or is load-bearing enough to repeat.

1. **Never invent state.** If a section has nothing to report, write "none" — do not omit the section. Structure stability is the whole point.
2. **Absolute paths always, absolute dates always.** The next agent may have a different working directory and does not know when this was written.
3. **If a plan file drove the session, name it first** in "Key files" so the next agent reads it before anything else.
4. **Terse and concrete.** No emojis, no hype, no "great job" summaries, no retrospective of what went well or poorly. Paths, commands, shell IDs, decisions. The tone of a seasoned engineer handing off at end-of-shift.
5. **Dead ends are worth more than wins.** A documented failed attempt saves the next agent the entire cycle of discovering it. It goes in even if it left no file behind and even if nothing shipped.
6. **No requested tweak gets lost.** Every item the user mentioned goes either into the executed bucket or into the queue. There is no third destination. If you judged a tweak not worth doing, it still goes in the queue with that objection written down, and the next agent decides it with the user.
7. **Redact sensitive data. This is not optional.** The handoff is a block the user
   copies and pastes into another context, sometimes another machine. Never carry
   across: API keys, tokens, passwords, OAuth values, account or card numbers, and
   personally identifiable information belonging to third parties — client records,
   medical or legal case details, names attached to health, financial or legal
   status. Replace the value with what the next agent actually needs: its location
   and shape. `GOOGLE_KEY=AIza...` becomes "service-account key at
   `~/.config/app/creds.json`". "Nombre Apellido, diagnóstico X, cédula 0-0000-0000" becomes
   "1 patient record (PII) in `datos/pacientes.csv:44`". Applies to every section,
   including the tweaks queue and dead ends.
8. **The handoff is written in the language the session was held in.** The instructions in this file are English; the artifact you emit is not required to be. Match the user. Section headings stay as templated regardless.
9. **Mark what you did not see work.** Anything in Status, Decisions locked or Verification that you changed but never ran, built, previewed or read back gets `(untested)` next to it. The next agent treats unmarked lines as fact.
10. **"Skills for the next session: none" only when true.** On a session where a `user-invocable-only` skill did the work, the next agent cannot guess it exists.
