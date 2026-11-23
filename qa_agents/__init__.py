"""qa_agents: the AI side of agentic-qa-demo (Python, standard library only).

    agents/        the four agents (generator, triage, healer, reporter) with their prompts
    orchestrator/  the pipeline: generate -> run -> classify -> heal -> report  (python -m qa_agents.orchestrator)
    llm/           the Claude client (mock or the real model, config/settings.json -> llm.mode)
    evals/         measuring the agents against golden sets                     (python -m qa_agents.evals)
    core/          shared models, failure rules, settings, quality gates
    tools/         what the agents work with: runners, bug tracker, workspace, evidence
    cli/           helper commands: precheck, metrics, scenarios, legacy clean-up (python -m qa_agents.cli.<name>)
    tests/         unit tests of this package                                     (npm run test:framework)

The Playwright tests live in ui-tests/ (TypeScript), the test design in test-design/, settings in config/.
"""
