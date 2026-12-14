# Mutation testing (optional)

Coverage tells you whether the code **was executed**. Mutation testing tells you whether the tests **would notice if it were wrong**: the tool makes small changes to the code (swaps `>` for `>=`, `+` for `-`, removes a call) and runs the tests. If no test fails, the "mutant survived" — an assertion is missing.

It is slow (it runs the suite many times). Use it only on critical modules and restrict the scope to the target files.

| Stack | Tool | Typical command (restricted scope) |
|---|---|---|
| JS/TS | StrykerJS | `npx stryker run --mutate "src/billing/**/*.ts"` (requires `@stryker-mutator/core` + the project's runner) |
| Python | mutmut | `mutmut run --paths-to-mutate src/billing/` and `mutmut results` |
| Python | cosmic-ray | alternative to mutmut for larger projects |
| Java/Kotlin | PIT (pitest) | `mvn org.pitest:pitest-maven:mutationCoverage -DtargetClasses=com.app.billing.*` |
| Go | go-mutesting / gremlins | `gremlins unleash ./billing/...` |
| C# | Stryker.NET | `dotnet stryker --mutate "**/Billing/*.cs"` |
| Rust | cargo-mutants | `cargo mutants --file src/billing.rs` |
| Ruby | mutant | `bundle exec mutant run -- 'Billing*'` |
| PHP | Infection | `vendor/bin/infection --filter=src/Billing` |

## Using the results

1. For each surviving mutant, read the mutation's diff.
2. Ask: "would a user notice this difference?" If so, a test is missing — write it using the checklist (it's usually an edge case or a missing assertion).
3. If the mutation is equivalent (doesn't change behavior), ignore it.
4. In the report, give the before/after mutation score for the tested modules.

Don't install a mutation tool without the user's agreement — it is a new dependency and a long run.
