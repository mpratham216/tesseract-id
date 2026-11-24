# C1 codegen spike (TES-21): throwaway, never merged

Question: which tools turn one JSON Schema 2020-12 into Pydantic v2 and Java records, and do both round-trip one golden file?
Inputs: `schemas/identity.json` + `schemas/common.json` (cross-file `$ref`), `golden.json`. Env: Windows 11, JDK Temurin 25.0.5, uv 0.13.9, Node (npm).
Hard cases in the schema: `oneOf`+`discriminator`, optional vs nullable (`nickname` / `managerId` / `middleName`), open enum (`anyOf[enum, string]`), `additionalProperties:false`, `date-time`, `$ref` across files, constrained string (`Slug`), approximated value (`Approximated`, `approximated: const true`).

## Comparison

| | datamodel-code-generator 0.101.0 | jsonschema2pojo 1.2.2 | quicktype 26.0.0 | openapi-generator 7.14.0 |
|---|---|---|---|---|
| Target | Pydantic v2 | Java + Jackson | Java | Java |
| Licence (UNVERIFIED, from memory) | MIT | Apache-2.0 | Apache-2.0 (npm metadata) | Apache-2.0 |
| 2020-12 | Partial: `$defs`, `const`, `anyOf`, type arrays OK | No (draft-4 era; `$defs`, `oneOf` ignored) | Loose: reads, does not honour the dialect | Not a JSON Schema tool (OpenAPI 3.0/3.1) |
| Records | n/a | No, mutable classes | No, classes | No `record` option in `config-help -g java` |
| Deterministic (2 runs, diff) | Yes (with `--disable-timestamp`) | Yes | not run twice | not generated |
| pyright strict | 0 errors | n/a | n/a | n/a |
| Golden round trip | **PASS** | **FAIL** (`managerId:null` dropped) | not run | not run |

## Per hard case

| Case | datamodel-code-generator | jsonschema2pojo |
|---|---|---|
| oneOf + discriminator | `Annotated[User \| ServiceAccount, Field(discriminator='kind')]`; bad kind rejected. Right | `Object principal`. Wrong. quicktype merges both variants into one `Principal` class |
| optional vs nullable | `managerId: str \| None` (required, correct). **`nickname: str \| None = None` accepts explicit null** (optional conflated with nullable) | One `String` for all three. `@JsonInclude(NON_NULL)` drops required-null `managerId` |
| open enum | `Status \| str`; the `Enum` is dead weight but unknown values pass | `Object status`; known values lost |
| additionalProperties false | `extra='forbid'`, rejects extras | No annotation; Jackson default rejects unknown props only by accident |
| date-time | `AwareDatetime`; naive rejected | `java.util.Date` by default; `OffsetDateTime` only with `-dtt` |
| `$ref` across files | Resolved; `Slug` becomes a `RootModel[str]`, so `.ownerId.root` | Resolved but `Slug` inlined as `String`, constraints dropped (pattern/size need `-303` JSR-303) |
| constrained string | `pattern`, `min_length`, `max_length` kept | Dropped without `-303` |
| approximated marker | `Literal[True]` plus `extra='forbid'`. Right | `boolean`; the `const` is lost |

## Commands and output tails

```
uv run --no-project --with datamodel-code-generator==0.101.0 datamodel-codegen --input ../schemas/identity.json \
  --input-file-type jsonschema --output-model-type pydantic_v2.BaseModel --use-annotated --disable-timestamp \
  --target-python-version 3.13 --output out1.py          (run twice, diff -> DETERMINISTIC)
uv run --no-project --with pyright --with pydantic pyright   (strict on out1.py, pyright 1.1.414)  -> 0 errors, 0 warnings, 0 informations
uv run --no-project --with pydantic rt.py   -> ROUNDTRIP_EQUAL True
uv run --no-project --with pydantic neg.py  -> extra rejected | nickname-null ACCEPTED | missing-managerId rejected
                                               naive-datetime rejected | bad-slug rejected | bad-kind rejected
jsonschema2pojo -s identity.json -t j2p/a -p spike.j2p -a JACKSON2 -T JSONSCHEMA -dtt java.time.OffsetDateTime  (x2) -> DETERMINISTIC
javac ... J2pRt.java; java J2pRt golden.json -> ROUNDTRIP_EQUAL false  (output lacks "managerId":null)
javac hand/.../Identity.java; java spike.hand.Identity golden.json -> ROUNDTRIP_EQUAL true
quicktype -s schema identity.json -l java --datetime-provider java8 -> 5 classes, 0 records, 1 merged Principal
```
Jackson 2.19.2 (databind, jsr310) used for the Java round trips. The Python datamodel-code-generator `FutureWarning` about default formatters is noise; pin `--formatters` in C1.

## Recommendation

1. **Python: use datamodel-code-generator 0.101.0** with pinned flags (`--use-annotated --disable-timestamp --output-model-type pydantic_v2.BaseModel`). Mapped 7 of 8 hard cases right; deterministic; pyright strict clean. Gaps to design around: optional means "omit", never null (add a contract test or a post-step), and `RootModel` wrapper types for refs.
2. **Java: do not generate.** No tool found emits records; jsonschema2pojo fails the golden file and the two hardest cases (discriminated union, required-nullable). **Hand-write sealed records plus Jackson annotations** (about 25 lines for this schema, see `java/hand/`) and guard them with a **contract test**: each golden file must round-trip in Java and Pydantic with tree equality, plus negative fixtures (extra property, bad slug, unknown discriminator, naive date-time, `nickname:null`).
3. Keep the JSON Schema as the source of truth. Before C1 commits to 2020-12 keywords, restrict the IR to the subset above (`$defs`, `const`, `oneOf`+`const` discriminator, `anyOf` open enum, type-array nullable).
4. Open-enum convention: `anyOf[enum, string]` works in Pydantic; in Java use `String` plus a constants class, never a Java enum.

## UNVERIFIED

- Licences are from memory (PyPI metadata field was empty); check each repository before adoption.
- jsonschema2pojo 1.2.2 flags beyond those run (e.g. `-303`, custom annotators, `--use-optional-for-nullable`) might fix constraints, not records or unions. Not tried.
- openapi-generator was only probed for a `record` option (`config-help -g java`); not run on the schema. Other Java tools were not tried: Avro, Jsonix, xjc and any JSON Schema to records tool released after my knowledge cutoff (June 2026).
- Pydantic round trip checked as tree equality (key order not compared). Numeric formatting (`0.7`) and timestamp zone `Z` preserved here; not tested with offsets other than `Z`, fractional seconds, or big integers.
- Hand-written records were checked on one golden file only (`user` principal; the `service` branch, `nickname` present, `middleName` present were not exercised).
- quicktype and openapi-generator determinism was not checked.
