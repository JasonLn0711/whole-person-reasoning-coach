# Contributing

1. Read `AGENTS.md`, the goal prompt, implementation plan, relevant ADRs, and subtree rules.
2. Work in vertical red→green slices at public seams; domain remains pure and dependencies point inward.
3. Add migrations for every schema change. Never edit an applied migration or auto-migrate production.
4. Preserve stable versioned DTO, JSON, CLI, error, and idempotency contracts.
5. Run every canonical verification command in `README.md` and include observed results in review evidence.
6. Keep commits scoped. Commit, push, issue/PR changes, releases, production operations, and destructive actions require their own explicit authorization.
