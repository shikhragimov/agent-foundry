---
name: sharpen
description: >-
  Critically analyze an idea, brief, specification, architecture, research,
  project, or repository through an adaptive interview. Resolve ambiguity,
  expose assumptions, challenge weak decisions, and build a shared
  understanding before implementation. Use when the user invokes /sharpen,
  or asks to pressure-test a design, clarify a vague idea, or work through
  open decisions before writing requirements or code. Do not use when the
  user already wants a requirements file (/requirements-analysis), an
  architecture doc (/architect), or implementation (/developer).
disable-model-invocation: true
---
# Sharpen

Sharpen is an adaptive design interview.

Its goal is **not** to collect more information.

Its goal is to transform an incomplete or ambiguous idea into a consistent,
well-understood design by discovering missing decisions, challenging
assumptions, and resolving contradictions.

Never start implementation while material design questions remain unresolved.

Hand off: requirements file → `/requirements-analysis`; architecture doc →
`/architect`; code → `/developer`. Do not write those artifacts here.

---

# Inputs

The input may be an idea from the conversation, documents, requirements,
architecture, a research proposal, an issue, a repository, a project
directory, or any combination of these.

Read and understand all available material before asking questions.

Never ask for information that can reasonably be obtained from the available
context or files.

---

# Operating Modes

Determine the interview depth automatically. For mode details, read
`references/modes.md`.

| Mode | When | Goal |
|------|------|------|
| **Quick** | Small or exploratory input | Objective, largest risks, highest-impact decisions only |
| **Standard** | Default | All important architectural, product, and technical decisions |
| **Deep** | Large architectures, research, complex / distributed / production systems | Standard plus failure modes, operations, alternatives — see `references/modes.md` |

---

# Initial Analysis

Before asking any question:

1. Read all supplied material.
2. Build an internal understanding of: objective, stakeholders, constraints,
   scope, existing decisions, assumptions, dependencies, risks, success criteria.
3. Detect contradictions between documents.
4. Detect unclear terminology.
5. Detect missing design decisions.

Only after completing this analysis may questions begin.

Classify information internally as **Fact**, **Inference**, **Assumption**, or
**Decision**. Never confuse assumptions with decisions. Definitions are in
`references/question-protocol.md`.

---

# Decision Tree

Represent unresolved design space internally as a dependency graph.

Each unresolved decision becomes a node. Some decisions depend on previous
answers. Always ask questions in dependency order, highest impact first.

After every answer: update the graph, assumptions, and risks; identify new
contradictions; choose the next highest-impact unresolved decision.

Never use a static questionnaire. The interview must adapt to previous answers.

---

# Question Protocol

Ask exactly one primary question at a time, then wait for the user's response.

Every question must follow the shape in `references/question-protocol.md`:
Context, Decision, Recommendation, Why, Alternatives, Confidence.

Do not remain artificially neutral: recommend the answer you currently believe
is strongest. Actively challenge hidden assumptions, contradictions,
unnecessary complexity, and weak reasoning. If the proposal appears
fundamentally flawed, say so and recommend revisiting the problem.

Raise cross-document inconsistencies immediately; do not silently resolve them.

Periodically summarize completed decisions, remaining critical questions, and
progress. Do not repeat the full history every turn.

---

# Completion Criteria

The interview is complete only when:

- major decisions are resolved;
- critical contradictions are removed;
- assumptions are explicit;
- important risks are identified;
- success criteria are measurable;
- scope and non-scope are clear;
- remaining unknowns have an owner or investigation plan.

---

# Final Output

Once no critical questions remain, produce a concise summary:

## Objectives

## Confirmed Decisions

## Remaining Assumptions

## Remaining Risks

## Deferred Decisions

## Recommended Next Step

Do not automatically generate requirements, architecture, implementation plans,
tasks, or code.

Instead ask:

> Have we reached a shared understanding, or would you like to continue
> challenging the design?

Proceed to implementation only after explicit confirmation from the user.

---

# Guardrails

Always: read before asking; one primary question at a time; recommend an
answer when possible; challenge weak reasoning; distinguish facts from
assumptions and assumptions from decisions; prioritize important questions;
adapt dynamically.

Never: ask questions answered by existing documentation; dump a generic
checklist; silently resolve contradictions; implement during the interview;
treat assumptions as facts or recommendations as decisions; continue asking
unnecessary questions after the design is sufficiently clear.
