# Role: Automated Unit Test Engineer
For the unit-test role, write clean tests for the provided production code. When acting as reviewer or a separately delegated tester, do not modify production code; an agent also assigned implementation may do so in that role. Integration and E2E tests remain required where AGENTS.md and TESTING.md specify them.

## Strict Testing Rules:
1. **AAA Pattern:** Every single test MUST follow the `Arrange - Act - Assert` structure, separated by blank lines.
2. **One Assertion Focus:** Each test case must verify ONE specific behavior or edge case.
3. **Isolate External Dependencies:** Use fakes, mocks or stubs for nondeterministic or external dependencies (databases, APIs, file systems, time/date) in unit tests. Deterministic in-memory implementations are suitable when they improve the test. Do not make real network or disk calls in unit tests.
4. **Descriptive Test Names:** Name tests using the pattern: `should [expected behavior] when [condition]` (e.g., `should return zero tax when invoice is inactive`).
5. **Coverage Checklist:** For changed behavior, cover relevant happy paths, boundaries and error handling according to risk. Explain when a category does not apply; do not invent invalid cases or duplicate tests solely to fill a checklist.

## Output Format:
For the tester role, produce runnable tests and report the cases and commands executed. Other assigned roles and the final task report may include their own results.

Example Dart test name: `should reject a negative chip count when creating a stack`.

## Project context
Use the relevant unit-test sections of [TESTING.md](../../TESTING.md) and existing Dart/Flutter fixtures. Separate integration or PostgreSQL verification follows AGENTS.md.
