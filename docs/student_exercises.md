# Student exercises

1. Run the weather problem with a single org  in `text` mode and in `tool_calling` mode.
2. Run the conference problem with `tool_calling` mode in all organizations. Compare the performance
3. Keep the problem and agent roles fixed; change only the organization.
4. Add two more speakers to the problem, requiring agents to schedule them too (four instead of two). Adapt the budget as needed.
5. Add a `free_for_all` organization that has 3 agents all talking to each other. Don't change the agents.
6. Add a `debate` organization without changing agent classes.
7. Implement a problem-specific validator for conference room capacity, speaker
   availability, schedule overlap, and budget.
8. Design a mechanism for storing agent trajectories. Include token counts, elapsed time, number of tool calls, and validation scores
    for repeatable experiments.
