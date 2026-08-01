# Smell Catalog (reference)

Vocabulary for [13-smell-audit](../prompts/13-smell-audit.md) — names for what investigation finds. **Not a checklist**: an audit that demonstrates coverage against this list has failed its false-positive controls. Most codebases legitimately exhibit dozens of these at harmless scale; the audit exists to find the ones that are expensive *here*.

## Duplication & change amplification
Exact/near-duplicate code · duplicated business rules · duplicated validation/serialization/error handling · copy-paste that has drifted · parallel implementations of one concept · shotgun surgery (one change, many files) · divergent change (one module, many reasons) · scattered configuration or policy · parallel type hierarchies · repeated conditionals encoding one domain concept

## Functions & control flow
Long/cognitively complex functions · deep nesting · excessive branching · boolean blindness and flag arguments · long parameter lists · mixed abstraction levels · hidden side effects · command/query violations · exit paths that obscure cleanup · exception-driven normal flow · temporal coupling (undocumented call order) · complex negative conditions · repeated guards encoding a missing abstraction · callback pyramids / tangled async · names that understate behavior

## Data & domain modeling
Magic strings/numbers · primitive obsession · stringly typed states, IDs, commands · data clumps · booleans holding multi-state concepts · constructible invalid states · anemic domain models · domain logic in controllers/UI · shared mutable data · inconsistent representations of one concept · map-access where a type would state the contract · ambiguous null semantics · sentinel values (-1, "", "unknown") · multiple sources of truth · stored derived values synced by hand · unit/timezone/currency/encoding ambiguity · persistence models leaking everywhere

## Classes, modules & abstractions
God classes/modules/"managers" · low cohesion · feature envy · inappropriate intimacy · knowledge of another component's internals · message chains / train wrecks · Law of Demeter violations · middle-man abstractions · pass-through wrappers with no policy · speculative generality · premature abstraction · one-artificial-implementation interfaces · leaky abstractions · wrong abstraction (unrelated behavior forced together) · refused bequest / inheritance-for-reuse · inheritance hiding composition · interface explosion · util modules accumulating unrelated behavior · circular dependencies · unclear ownership · boundary code smeared through the app

## Dependencies & coupling
Hidden dependencies · service locators / global registries · direct construction preventing substitution · dependency cycles · layer violations · infrastructure in domain logic · framework objects deep in core · concrete deps where a boundary is needed · stable modules depending on unstable ones · overbroad imports · import-time behavior · optional deps treated as mandatory · scattered version workarounds · external API assumptions duplicated across consumers · coupling to filesystem/env/deploy topology

## State & side effects
Global mutable state · hidden caches · nonlocal mutation · side effects in constructors/imports · reads that mutate · unclear transaction boundaries · partial updates without rollback · inconsistent state transitions · divergable cache-vs-persistence state · implicit singleton lifecycles · env vars read everywhere · cleanup that needs the happy path · non-idempotent operations that look idempotent

## Error handling & resilience
Swallowed exceptions · broad catches · log-and-continue · rethrow that destroys context · inconsistent error types · errors as strings · success responses hiding failure · missing timeout/retry/cancellation · retrying non-idempotent ops · retry storms · missing cleanup · unreported partial failure · silent fallbacks · defaults concealing corrupt data · messages without operational context · late validation · assertions as runtime validation · inconsistent boundary validation

## APIs & contracts
Inconsistent conventions · ambiguous return types · unrelated return shapes · behavior hidden behind optional params · weak module boundaries · wire formats leaking to callers · serialization duplicated across layers · compat branches with no retirement plan · internals exposed as contracts · unversioned schemas · inconsistent pagination/filtering/errors · unvalidated contract assumptions · undocumented ordering guarantees

## Configuration & constants
Repeated magic values · env-specific values in code · config read in many places · inconsistent defaults · flags checked across unrelated layers · stale/permanent "temporary" flags · secrets handled as normal config · unvalidated keys · undocumented precedence (CLI/env/file/default) · behavior driven by loosely related booleans · constants dumping grounds

## Naming & readability
Misleading names · data/info/manager/helper/util · one term, many concepts · many terms, one concept · names encoding obsolete implementations · comments compensating for confusion · comments disagreeing with code · brevity-optimized density · inconsistent idioms for one operation · unexplained acronyms · double-negative booleans · units/formats missing from names

## Tests & testability
Untested important behavior · implementation-coupled tests · brittle/excessive mocking · tests duplicating the implementation · slow tests from poor boundaries · flaky timing tests · order dependence · shared mutable fixtures · assertions too weak to catch regressions · snapshot tests hiding change · branching/looping tests · intent-concealing fixtures · missing failure/concurrency/recovery tests · unexercisable prod-only branches · untestable globals · tests passing while errors are swallowed · duplicated coverage across layers

## Concurrency & async
Races · check-then-act · unsynchronized shared state · locks across I/O · inconsistent lock ordering · fire-and-forget tasks · lost task exceptions · missing cancellation propagation · blocking in async paths · unbounded task creation · non-thread-safe caches/clients · transactions spanning async ops · timing-based coordination · pool/session/worker lifecycle mismatches

## Performance & resources (suspected until profiled)
N+1 queries · repeated parse/serialize/compute · unbounded reads/collections · accidental quadratic behavior · repeated work in loops · missing batching · blocking I/O on hot paths · resource leaks · unbounded caches/queues · excessive allocation · loading where streaming fits · clarity-destroying optimizations · caches without invalidation or observability · expensive work behind innocent names

## Dead code & residue
Unreachable code · unused symbols/params/config · commented-out code · obsolete compat layers · ownerless TODOs · permanent temporary workarounds · deprecated APIs used internally · duplicate old+new architectures · completed rollout flags · abandoned abstractions · dependencies serving only dead paths · migrations that can no longer run
