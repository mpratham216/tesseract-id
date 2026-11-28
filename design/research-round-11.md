# Round 11 (TES-19): four directions from Tesseract's own world

Files: `verdict-fail-r11-{print,editorial,instrument,wild}.html`, `overview-r11-instrument.html`, `directions-r11.html`. The generator is `_src/r11.py`. It reuses round 10's helpers and synthetic data and does not rewrite any round 10 file. Run it with `python design/_src/r11.py`; the build fails if any text pair is below 4.5:1.

The method: start from what a verdict is (one sign-in traced through five systems, today and after the change), pick one of the four ideas in the brief, then dress it in a mood. The PO's addition (28 Nov) is the test for every element: "Would this make sense only in a security product?" No round 10 device survives: no dial, needle, lamp, stamp, margin note, ruled line or offset shadow.

## Five lines per direction

**Tactile print: the checkpoint plan** (idea: a door that opens for the wrong person)
- Product: a checkpoint plan of one sign-in, as a security team would pin up for a physical site.
- Character: blunt, physical, nothing hidden behind a hover.
- World: access-control floor plans, where each door is a trust check between zones, printed in two inks on paper.
- Moments: the door leaves fade in once; in the after plan, door 2 is drawn swung open and doors 3 and 4 ajar, in red.
- Signature: the door that now stands open is drawn with its swing, and the people who walk through it are counted in the room beyond (1,240 users, 17 privileged, EV-4107).

**Warm editorial: the forked sentence** (idea: the point where two paths split)
- Product: the verdict written as one careful sentence about one sign-in.
- Character: calm, precise, readable under pressure.
- World: book typography and the variant readings of a critical edition, applied to an authentication path.
- Moments: the "after" readings settle once below the "today" readings; the first fork says "the paths split here".
- Signature: the sentence forks exactly at the hops where the paths split. Each fork has its step number and evidence id, and the last fork shows what each path opens.

**Instrument: proof and trust, two traces** (idea: trust handed from hop to hop)
- Product: a bench instrument for trust: what was proven against what was believed, hop by hop.
- Character: exact, quiet; one signal colour, and only where trust exceeds proof.
- World: two-channel measurement with monospace readouts, but the channels are authentication factors, which only a security product measures.
- Moments: the accepted trace draws once, then the hatched gap opens at step 3.
- Signature: the hatched gap where accepted factors rise above proven factors, at the hop where it opens, with a "proven / accepted" readout under every hop. On the Overview it becomes a five-cell strip per change: where proof and trust part, or where the model is not exact.

**Wildcard, custody: the evidence tree** (idea: evidence that can be checked)
- Product: the verdict shown as what it stands on, from the proof upwards.
- Character: archival, numbered, never claims anything without a record.
- World: forensic chain of custody: records, their digests, what each was built from, and back to the tenant read.
- Moments: the tree's levels appear once, in order.
- Signature: the custody tree. Each record names the hop it proves, shows its stored digest, and can be walked back to snapshot SN-0198, with the CLI command to re-check it outside Tesseract.

## Sources of inspiration (mood only; nothing copied)

| Source | What we took, as a mood |
|---|---|
| Risograph and screen prints (general practice) | Two flat inks on uncoated paper, sharp corners, light grain |
| Architectural and access-control floor plans (drafting convention) | A door is a gap in a wall with a swing arc. Our doors are trust checks |
| Critical editions of texts (scholarly typesetting) | Variant readings set one above the other at the point where they differ |
| Book typography | Serif figures, generous measure, one sentence carrying the argument |
| Bench measurement (two-channel traces) | Two traces on one time base, readouts under the plot, one signal colour |
| Forensic chain of custody and archive accession registers | Every item numbered, every item says where it came from, a digest proves it is unchanged |
| Unslop (heydamir/unslop, CC BY 4.0), written method only | The slop list and the five-line framing above. No scripts were run |
| buildwithomar (`research-round-4.md`), method only | Draw from the subject's own discipline, one living element, one main action. None of his layouts or visuals |

## Decisions and why

- **The signature sits inside the verdict block,** between the lead and the numbers, so the strongest object on the screen is the verdict plus its proof. The step-by-step proof table follows directly as the table equivalent of every signature.
- **Every evidence id is attached to the hop it proves:** on the doors (print), on the forks (editorial), under the after readouts (instrument) and as "proves step N" on each record (custody). At 390 px the instrument hides its per-hop ids, because five columns are too narrow; the caption keeps its ids and the proof table right below has the id for every step.
- **The instrument's "factors proven" and "factors accepted" are engine values** that the plan assumes the counterexample record carries (EV-4106 for proof, EV-4103 and EV-4104 for acceptance). The UI only draws them.
- **The digests and the `tesseract evidence verify` command are invented** for this mock-up. Whether the engine stores digests, and whether a CLI exists, is a product and architecture question.
- **The Overview strip states** (same, differs, accepted with no proof, not modelled exactly) are synthetic engine output per verdict record. Each state has its own shape (outline, dot, solid, hatch), so colour is never the only cue.

## Checks

Rendered with headless Edge, with reduced motion: all four verdicts and the Overview at 1440 px in light and dark, and at 390 px inside a 390 px iframe (light). Fixed after rendering: the instrument axis labels covered the row names; at 390 px the hop names broke mid-word and the evidence ids overflowed; "EV-4102" broke at its hyphen. Contrast is checked in code; the lowest is 4.73:1 (instrument, light, PASS on track).

UNVERIFIED: dark theme at 390 px; keyboard and screen-reader pass (structure only: lists, sr text on forks and readouts, `role="img"` labels on strips); the motion itself (only the reduced-motion final state was rendered); Safari and Firefox `light-dark()` support; the round 10 font self-host list still applies.
