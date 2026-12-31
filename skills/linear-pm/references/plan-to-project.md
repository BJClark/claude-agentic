# From build plan to Linear project

The input is usually `research/pm/build-plan.md`. Any plan with a list of stories works. With no plan and no
list, stop and ask; do not make up tickets.

1. **Read** the plan, the artifacts it names, and accepted decision records. Older plans have no `Depends on`,
   `Done when` or `Out of scope` columns, and newer ones may leave `?`. Both mean the fact is missing.
2. **Check what exists.** A filled `Linear ID` is already created. For empty ones, search Linear by project and
   title, so a rerun creates nothing twice.
3. **Draft every ticket** to [ticket-contract.md](ticket-contract.md).
4. **Size.** A story too big for one pull request becomes several tickets, each a behaviour that can be checked
   on its own. Propose the split; don't apply it unasked. Don't split by layer.
5. **Order.** Ticket B depends on A only when B builds on code or data A creates. Story-map order alone is not a
   dependency. Two tickets that change the same files are ordered too. Check for cycles.
6. **Approve.** Show the plan's states you are overriding with Backlog.
7. **Write**, in this order: initiative if missing, project, milestones, tickets (Backlog, not delegated, with
   project and milestone), then `blocked by` links once every id exists. Put each id in the plan as you go. In
   the descriptions, replace plan row numbers with ticket ids.
8. **Report** the project link, the counts, and the list of tickets that are safe to start. Starting one is a
   separate request and needs its own yes.

The project description is for people. The runner may get only the project's name, so nothing a ticket needs may
live only there.
