# Tests

The suite covers the offline surface only:

- unit tests for the parsers and summary scripts;
- CLI tests that every script answers `--help`;
- documentation tests that the entry point references resolve.

It does not run a browser, a live target, or a network request. A passing suite proves the scripts run
and the repository is structurally consistent; it does not prove a route works on a site.
