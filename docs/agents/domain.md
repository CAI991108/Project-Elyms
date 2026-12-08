# Domain Docs

How the engineering skills should consume this repo's domain documentation when exploring the codebase.

## Layout: multi-context

This repo uses the **multi-context** layout: one `GLOSSARY.md` per sub-project, indexed by a single `GLOSSARY-MAP.md` at the repo root. Context-scoped ADRs live next to the code they govern.

Neither `GLOSSARY-MAP.md` nor any per-context `GLOSSARY.md` exists yet. That is expected. The layout is a decision, not a deliverable: the files are created lazily the first time a term is actually written down, starting with the root `GLOSSARY-MAP.md` that points at them.

## Before exploring, read these

- **`GLOSSARY-MAP.md`** at the repo root, if it exists: it points at one `GLOSSARY.md` per context. Read each one relevant to the topic.
- **`GLOSSARY.md`** in the context you are about to work in, if it exists.
- **`docs/adr/`**: read ADRs that touch the area you are about to work in. Also check the relevant `<context>/docs/adr/` for context-scoped decisions.

If any of these files don't exist, **proceed silently**. Don't flag their absence; don't suggest creating them upfront. The `/domain-modeling` skill (reached via `/grill-with-docs` and `/improve-codebase-architecture`) creates them lazily when terms or decisions actually get resolved.

## File structure

```
/
├── GLOSSARY-MAP.md                    ← index: which context has which glossary
├── docs/adr/                          ← repo-wide decisions
├── <context-a>/                       ← a sub-project (tools/, persona/, …)
│   ├── GLOSSARY.md
│   └── docs/adr/                      ← context-specific decisions
└── <context-b>/
    ├── GLOSSARY.md
    └── docs/adr/
```

The contexts are whichever sub-projects actually exist; the names above are placeholders, not commitments.

## Use the glossary's vocabulary

When your output names a domain concept (in an issue title, a refactor proposal, a hypothesis, a test name), use the term as defined in `GLOSSARY.md`. Don't drift to synonyms the glossary explicitly avoids.

If the concept you need isn't in the glossary yet, that's a signal: either you're inventing language the project doesn't use (reconsider) or there's a real gap (note it for `/domain-modeling`).

## Flag ADR conflicts

If your output contradicts an existing ADR, surface it explicitly rather than silently overriding:

> _Contradicts ADR-0003 (engine and instance split), but worth reopening because…_
