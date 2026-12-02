# Catalog

Flag when there is no strong project-specific reason.

## Surplus artifacts (don't commit)

Agents pad the tree. Delete if unasked-for, already true in code, or
stale the next time the code moves:

- Extra markdown: READMEs, changelogs, guides, architecture essays that
  restate the file tree, session notes, “what I did”
- Generated data dumps, sample outputs, plots, caches left in the repo
- Local one-offs: scratch scripts, personal helpers, experiment leftovers
- Scaffold: empty packages, stubs, placeholder pages, demo as production
- Duplicate helper/util/manager layers that only forward calls
- Mega dumps that invent a surface nobody requested

## Verbose prose

Default generated voice is a lecture. Cut until it is dry and short.

- A paragraph that repeats the last paragraph or the code beside it
- Narrating comments (`# increment counter`); docstrings that restate
  the signature
- Chat residue: “Let’s…”, “I’ll now…”, “Here we…”, “Note that…”,
  “In conclusion…”, “It is important to note…”
- Inflated names: `Enhanced`, `Advanced`, `Improved`, `Ultimate`, `Helper2`
- Emoji headers, horizontal rules, bold-everything
- Marketing words with no contract: “seamless”, “robust”, “comprehensive”,
  “enterprise-grade”, “leverage”, “utilize”

## Fawning & unprofessional

Tone that belongs in a chatbot, not a repo:

- Sycophancy: “Great question”, “You’re absolutely right”, “Happy to help”,
  “I hope this helps”, “Feel free to…”
- Hedging and apology as filler; performative warmth; “as an AI…”
- Over-polite or salesy README; emoji/exclamation where a dry sentence
  would do
- Agent scratch left in files: status recaps, “what I did”, TODO-as-diary

## Theater (looks finished, isn’t)

- Catch-all try/except that swallows or only logs
- Tests that assert mocks/constants, not behavior; snapshot theater
- Types/factories/DI for a single impl
- Copy-pasted retry/logging; one-function microfiles; service/repository
  layers on a script
- Handwavy auth/crypto/parsing; “security” comments instead of controls

## What not to flag

- Dense domain logic that is ugly but intentional
- Brief comments that explain *why*
- Docs a human maintains as the contract (API, ops runbook) — not a restatement
- Existing project voice and patterns
- Marked generated paths; mechanical vendor/lockfile/codegen diffs

If unsure: **Keep** + note the doubt. Do not rewrite for style alone.
