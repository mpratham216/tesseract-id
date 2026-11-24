# C2 spike: Vault client and vendor HTTP (throwaway, branch chore/spike-c2-vault)
Standalone build `spike/`, run with the repo wrapper: `./platform/gradlew.bat -p spike test` (JDK 25.0.5 Temurin). Result: **exit 0, 10 tests PASSED** (Docker was up).

## Versions that actually resolved
Spring Boot plugin 4.2.0, Modulith BOM 2.2.0 (modulith-core 2.2.0), **spring-vault-core 4.0.0** (pinned by me; whether the Boot BOM manages it is UNVERIFIED), Testcontainers 2.0.5, Jackson 3.1.8 (`tools.jackson`), ArchUnit 1.5.1, Vault image `hashicorp/vault:1.20.4@sha256:268bb...` (the digest from deploy/local/docker-compose.yml, dev mode, KV v2 at `secret/`).

## Answers
1. **Vault client.** Both work on Boot 4.2 / Framework 7.1, KV v2 write and read proven against the pinned image.
   - spring-vault 4.0.0: `VaultTemplate` + `TokenAuthentication` + `opsForVersionedKeyValue("secret")` put/get.
   - Plain `RestClient` against `/v1/secret/data/<path>`: about 6 lines, header `X-Vault-Token`, body `{"data":{...}}`, response `data.data`.
   - Recommendation: **plain RestClient**. It is one fewer dependency and no extra transitive tree. We need only KV v2 read/write and token or AppRole login. Take spring-vault only if C2 needs lease renewal or other auth backends. Both are small.
2. **Leaks.** Default records leak: `Plain[user=svc, secret=synthetic-value-123]` in `toString`, `String.format` and exception messages (asserted). A `Secret` holder (private `char[]`, `toString` = `Secret[REDACTED]`, `reveal()`) stays clean in all three. Jackson 3 serialises it as `{}` (no getters), so no leak and no value either.
   - `Versioned.toString()` in spring-vault prints only an identity hash, but `getData()` is a plain `Map`, so `map.toString()` leaks. Convert to `Secret` immediately at the broker boundary.
   - Not tested: an HTTP error body echoing a value into `RestClientResponseException.getMessage()` (known Spring behaviour). The broker must catch and rethrow without the body.
3. **Vendor HTTP.** **RestClient on `JdkClientHttpRequestFactory`** (JDK `HttpClient`, no extra dependency) works.
   - Paging: `@odata.nextLink` loop returned ids 1,2,3. The link is checked to stay on the vendor host (SSRF guard).
   - 429 with `Retry-After: 1` was waited out and retried (page 2 hit twice).
   - Timeouts: connect 500 ms on the `HttpClient`, read timeout 300 ms on the factory. A slow endpoint raised `ResourceAccessException` ("Request cancelled").
   - Redirects: `NEVER`.
   - Non-GET blocked: a `ClientHttpRequestInterceptor` throws for POST, PUT, PATCH and DELETE, and the stub saw none. An interceptor can be bypassed by anything that skips the RestClient. A hard guarantee also needs a read-only vendor scope.
4. **Modulith + ArchUnit.** Modulith cannot say "only X may call me" on the callee side. `allowedDependencies` is declared on the caller. In the bad tree only `rogue`, which declared `allowedDependencies = "connectors"`, was flagged. A module with no declaration passes silently. **ArchUnit proves it**: `classes in ..credentials.. should onlyBeAccessed byClassesThat in credentials|connectors` passes on the good tree and fails on the bad tree, naming `Rogue.run()`. The platform should use that ArchUnit rule (plus the Vault-access rule from CLAUDE.md) and keep `ApplicationModules.verify()`.

## Surprises
- `ApplicationModules.of(...)` ignores test classes ("No classes found"), so the sample modules live in `src/main`.
- Paging test took about 3 s for a 1 s Retry-After. Not investigated; likely JDK HttpClient warm-up plus the first sleep (UNVERIFIED).
- A heredoc with many files failed to parse in this shell. Unrelated to the code.

## Commands
- `./platform/gradlew.bat -p spike test` -> `BUILD SUCCESSFUL in 44s`, exit 0
- Output tail: `VaultTest > springVaultKv2ReadWrite() PASSED`, `ArchTest > badTreeCaughtByArchUnit() PASSED`, `MODULITH bad: ... Module 'rogue' depends on module 'credentials' ... Allowed targets: connectors.`

## UNVERIFIED
- Item 4 of the brief text was cut off after "callable by one other module"; I read it as the question above.
- The Boot BOM managing spring-vault; AppRole/Kubernetes auth; Vault restart/token-expiry behaviour; HTTP/2 or proxy behaviour; real vendor throttling headers (Graph also sends `RateLimit-*`).
- Spotless and the platform's own gates were not run: `platform/` is untouched.
