# Delivery Criteria

These criteria apply to Jira stories and implementation tasks for the Commerce Analytics Platform. Add task-specific acceptance criteria when a shared criterion does not fully describe the expected result.

## Definition of Ready

A task is ready to enter a sprint when:

- Its business or technical outcome is clear, with a Jira key and a concise title.
- Acceptance criteria describe observable results and how they will be checked.
- Scope, affected repository areas, and dependencies are identified.
- Required business definitions and architecture decisions are available, or unresolved decisions are explicitly listed with an owner and a next step.
- The task is small enough to review as one focused change; larger work is split into independently reviewable tasks.
- Any required data is synthetic, and required credentials or services can be supplied without committing secrets.

## Definition of Done

A task is done when:

- All acceptance criteria are met and the result is reviewed in the relevant repository context.
- Documentation, diagrams, and Jira status reflect the delivered behavior and any remaining limitations.
- Relevant tests or validation steps have been run and their outcomes are recorded. If validation is unavailable, the reason and follow-up are documented.
- Data models state their grain and business logic; applicable data quality checks are included.
- No credentials, private keys, tokens, or real customer data are added.
- The change is committed separately for the task and is ready to be included in the branch's final pull request.

## Applying the Criteria

For documentation-only work, validation can include checking links, terminology, and consistency with approved decisions; executable tests are not required when no code changes. Do not mark a task done while a material business or architecture decision is silently assumed.
