# Best practices behind this skill

**Practitioners agree on one pattern: start narrow and reversible, keep decisions and verification out of the agent's hands, and widen autonomy only on a track record.** Most sources are practitioner and vendor writing rather than peer-reviewed research, so treat specific thresholds as starting points; the principles are consistent across them. Researched December 2026.

## 1. Choose what to automate by blast radius and reversibility

- Automate work that is frequent, deterministic, low blast radius and easy to validate; escalate the rest.
- Autonomy is a spectrum: suggestions, one-click execution, guarded automation, closed loop for narrow cases with strong evidence.
- High blast radius does not forbid automation; it requires supervision.

## 2. Separate decisions from execution

- An AI component should not decide its own permissions, whether its evidence is sufficient, whether the blast radius is acceptable, or whether approval is required. A classification error then cannot become an unrestricted change.

## 3. Least privilege and sandboxing

- Permission prompts are not isolation. Scope agents to a project directory, block writes outside the workspace, and do not let them inherit the user's full rights.
- Agents have been manipulated through content they read (issue titles, pages). A repair agent reads logs and pages all day, so that content is untrusted input.

## 4. Evidence is the bottleneck

- Production debugging tools split root-cause analysis (grounded in telemetry) from the coding agent that writes the fix. The hard part is production context, not code generation.

## 5. Silent failures are the dangerous ones

- Scrapers can break without errors and keep returning plausible values that are no longer the right ones. Validate meaning (reconciliation, counts, schema), not only shape.
- Keep deterministic selectors on the fast path; let AI propose repairs only after checks show drift; version and log every accepted repair.

## 6. Verify intermittent fixes statistically

- The number of reruns needed to reveal a flaky failure at a given confidence can be computed; the rule of three (3/λ clean trials for ~95% confidence) is the simple form.
- Canary analysis compares a change against a control and returns a verdict; sequential tests allow stopping early without inflating false alarms.

## 7. Measure the automation itself

- Track time to remediation and the share of automated runs that still need manual follow-up; a high share signals brittle automation.

## 8. No standard codebase to adopt

- Open-source CI auto-fix agents exist but are small projects that stop at a pull request; a useful pattern from one is a hard cap of 3 files and 3 attempts and never editing tests to force a pass.
- Event-driven remediation schedulers target Kubernetes; workflow engines such as Temporal are building blocks, heavy for a personal scheduled job.

## Sources

- [Designing auto-remediation playbooks that really work](https://dev.to/beefedai/designing-auto-remediation-playbooks-that-really-work-3feh)
- [What SREs should automate and never automate with AI](https://hackernoon.com/what-sres-should-automate-and-never-automate-with-ai)
- [The human-in-the-loop SRE: automation escalation policies](https://dev.to/npayyappilly/the-human-in-the-loop-sre-designing-automation-escalation-policies-for-ai-assisted-operations-2c7f)
- [Beyond auto-healing: a safe closed-loop cloud operations control plane on AWS](https://builder.aws.com/content/3LBOl3P5XRRvgDjKnrBiGGfu2sM/beyond-auto-healing-building-a-safe-closed-loop-cloud-operations-control-plane-on-aws)
- [How to teach SRE AI agents to fail safely](https://www.infoworld.com/article/4195114/how-to-teach-sre-ai-agents-to-fail-safely-and-earn-your-teams-trust.html)
- [Auto-remediation module (KubeDojo)](https://kube-dojo.github.io/platform/disciplines/data-ai/aiops/module-6.6-auto-remediation/)
- [How Sentry's Seer works, from root cause to autofix](https://theaiengineer.substack.com/p/how-sentry-built-seer)
- [Sentry: automated debugging](https://sentry.io/resources/automated-debugging/)
- [A survey of LLM-based automated program repair](https://arxiv.org/pdf/2506.23749)
- [Introducing Kayenta (Google and Netflix)](https://cloud.google.com/blog/products/gcp/introducing-kayenta-an-open-automated-canary-analysis-tool-from-google-and-netflix)
- [Sequential canary testing with confidence sequences](https://arxiv.org/pdf/2205.14762v1)
- [An empirical study of flaky tests in Python](https://arxiv.org/pdf/2101.09077)
- [Self-healing web scrapers: a safe AI selector repair workflow](https://geekchamp.com/self-healing-web-scrapers-a-safe-ai-selector-repair-workflow)
- [How to build a self-healing scraper without letting AI ship bad data](https://macmyths.com/how-to-build-a-self-healing-scraper-without-letting-ai-ship-bad-data/)
- [CSA research note: agentic AI sandbox and least privilege (2026-05)](https://labs.cloudsecurityalliance.org/wp-content/uploads/2026/05/CSA_research_note_agentic_ai_sandbox_least_privilege_mcp_20260530-csa-styled.pdf)
- [NVIDIA: practical security guidance for sandboxing agentic workflows](https://developer.nvidia.com/blog/practical-security-guidance-for-sandboxing-agentic-workflows-and-managing-execution-risk)
- [Docker: coding agent horror stories](https://www.docker.com/blog/coding-agent-horror-stories-the-security-crisis-threatening-developer-infrastructure/)
- [CI Medic](https://github.com/Diqzhk/ci-medic)
- [Agentic self-healing for data and AI pipelines](https://arxiv.org/pdf/2608.01955)
- [Cloudflare: improving platform resilience](https://blog.cloudflare.com/improving-platform-resilience-at-cloudflare)
