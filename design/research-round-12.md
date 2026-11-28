# Round 12 research: why the Moved cell mark felt sloppy (TES-19)
1. **Geometry:** the four cuts ran to one point inside the cell (9.3, 4.7), not to the cell's corners, so each join met the cell at a different, arbitrary place.
2. **Pixel grid:** the cell sat on fractional coordinates (5.95 to 10.99 of 14), so at 16 and 32 px every edge rendered as a grey blur.
3. **Joins and weights:** the cuts were masked strokes; they left notches at the outer corners and looked thinner on the diagonals than on the square edges.
4. **Timing:** a 6 s loop that breathed for ever on a symmetric ease read as playful, never as settling on a value.
Fix: whole-unit grid (24 for the mark, 16 redrawn for the favicon), joins corner to corner, one stroke weight, one 1.4 s ease-out play that rests. See `logo-r12.html`.
