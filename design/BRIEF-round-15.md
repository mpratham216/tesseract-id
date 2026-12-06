# Round 15: the first real screen (VS-A1 echo)

The console now has a working page, built without a design: `web/src/features/verify-echo/EchoPage.tsx` on branch `tes-65-vs-a1-echo` (read it with `git show tes-65-vs-a1-echo:web/src/features/verify-echo/EchoPage.tsx`). It is the first time a real file goes browser -> platform -> engine and comes back.

**What the user does:** picks an Identity IR snapshot file (JSON) and sends it. The engine replies with what it read: `irVersion` and a count per entity type, in the engine's order (see `contracts/api/platform.yaml`, the echo response, and the golden `engine/tests/golden/echo-full.json` on that branch). It can also fail: the file is too big (over 4 MiB), the file is not a valid snapshot (400), or the engine is unreachable (5xx).

**The problem to design:** the moment of handing Tesseract a tenant's state and seeing that it understood it. It should feel like the first step of a verification, not like a file-upload form. No verdict exists yet: never show PASS/FAIL/RISK or anything that reads like one.

**Hard rules:** the round-14b look the PO chose (round tower mark, Inside out played once, quiet neutral greys, one warm accent, plain near-white / near-black background); light and dark; the console only displays what came back (no sums, no derived numbers); synthetic data; static HTML in `design/` only; keyboard and screen-reader states (idle, file chosen, sending, result, each error).

**Deliver:** `design/verify-echo-r15.html` (all states reachable with `?state=`), PNGs in `design/png/`, one line in `design/index.html`. Commit on `tes-19-console-designs` with `design(tes-19): round 15, first real screen (VS-A1 echo)` and push. Then list for ui-dev, in under 10 lines, what in `EchoPage.tsx` would change to match (components from `web/src/components/ui/` only: Button, Panel, Badge). End with `[r15-done]`.
