# Contributing

Issues and pull requests are welcome.

- Run the tests before opening a PR: `python -m unittest discover -s tests -v`
- Keep the tool dependency-free (Python 3.11+ standard library only).
- Template changes should keep the three isolations intact: session,
  permission (tester/reviewer cannot edit source), and evidence
  (reviewer judges the test report, not the worker's claims).
- One change per PR; describe the behaviour change and how you verified it.
