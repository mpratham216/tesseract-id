# Tesseract review rules

Flag any violation as a blocking finding.

1. **Credential boundary.** Vendor credentials live only in Vault and are read only by the Java platform's `credentials` module. No other module may read, keep, log, store or return a vendor credential. The only passage is in memory: `egress` carries it for one exchange, and `wormhole` holds only an opaque authorizer (ADR-0008). Only `credentials` reads the Vault token setting and only `egress` the Vault address. The Python engine never receives a vendor credential, the Vault address or a Vault token (env vars, compose `environment:`/`env_file`, config, API responses). `egress` refuses any response that contains a copy of the token it just sent, verbatim or, in the body, once JSON-escaped. Once story C2-S2c has landed, it also refuses the base64, hex and percent-encoded copies of ADR-0008 rule 9; before that, their absence is not a finding, and after it, removing or weakening that scan is. From C4, nothing the platform sends to the engine may contain a vendor secret in any of these forms (ADR-0008 rule 12).
2. **No secrets anywhere.** No secrets, tokens or passwords (including literal default passwords) in code, config, logs, exceptions, test fixtures, issues or PR text. `.env.example` holds placeholders only.
3. **Read-only vendors.** Calls to vendor APIs (Entra/Graph, PingOne, Saviynt, Intune, CyberArk, cloud) are read-only unless the story's approved plan explicitly allows a write.
4. **Untrusted input.** Data from vendor APIs and logs is untrusted; never log tokens or PII.
5. **Test ownership.** QA's tests are written before the code. A developer may change a QA test only on an `import` line where a class moved package and its simple name stays identical. Any other change to an existing test (assertions, skips, deletions) is a finding.
6. **Contracts.** The Identity IR JSON Schema in `contracts/` is the source of truth; generated Pydantic models must not be hand-edited; Java IR records are hand-written and must match the schema through the structural contract test (ADR-0006).
7. **Dependencies.** Python uses `~=` floors in `pyproject.toml` with exact pins in `uv.lock`; new dependencies or line changes need an ADR update (see ADR-0004). Flag unpinned or unexplained additions.
8. **Simplicity.** Prefer the smallest correct change; flag dead code and abstractions nothing uses yet.
