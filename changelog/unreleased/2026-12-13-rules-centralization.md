# Centralize repo rules into the global ruleset

- **Status:** Pending
- **Type:** Change
- **Branch:** `chore/rules-centralization`

## What changed
Repo-level agent rules were centralized: AGENTS.md was replaced by a pointer to the global ruleset and .devin/rules/REPOSITORY_RULES.md was removed.
Behavioral rules now come from the global ruleset
(morgan-wilkinson-skills plugin); repo-specific operational context
moved to `rules/repos/` there.

## Why
Rule files across repos duplicated the global ruleset and had drifted
from it (e.g. requiring approval for `dev` merges, which the global
pipeline now automates). One managed location ends the drift.
