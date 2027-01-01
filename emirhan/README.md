# Emirhan's folder (ARTEX / Security & Risk Assessment)

My part of the group is **ARTEX (AI security topic)** and the team's shared **Technical and Ethical Risk Assessment** (Package A).

We do **not** install or run ARTEX (an offensive AI platform). Instead, we use the threats it highlights to run a manual and scripted security check against our own HavaSor application on our local machines and feed the results into the risk assessment.

Start with [plan.md](plan.md). Details are in:

- [research/artex-fit.md](research/artex-fit.md): what ARTEX is, why we do not install it, and how security testing fits HavaSor
- [research/security-check.md](research/security-check.md): static code review and 26 executed adversarial/boundary test cases against the current demos, plus the post-integration Gemini test checklist
- [risk-assessment.md](risk-assessment.md): Package A — Technical and Ethical Risk Assessment
- [run_security_tests.py](run_security_tests.py): reproducible Python script that executes the 26 local security checks

Labels used in these notes: **Tested** (actually executed on this machine), **Read** (inspected in code or from a linked source), **Idea** (proposal for the team).
