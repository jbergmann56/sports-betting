# Additional source checks before earlier-season scoring

December 29, 2026 · [Original design](2026-12-29-nhl-gs-earlier-protocol.md) remains fixed. First reproduce stored assignments, retaining the six applicable normalizations. Keep inference conditional on the archived mapping. Do not use these tests to authorize changes.

- V3 computes away as one minus normalized home. At −208/+175 that gives 0.6499999999999999. The exact price fraction is 13/20. Preserve the stored bin on the seven verified regular games across 2022–25, report the IDs and keep the discrepancy open for review. Separately recompute the four single-season comparisons using rational cutoffs in both training and evaluation. No inference for this diagnostic.
- Workbook row 1178 reverses teams and scores. V3 and V13 transpose the prices with the teams. A different archive favors the opposite team. Reproduce the mapping without resolving the quote, then exclude the entire January 22, 2022 evaluation date and that one game from the next training set in a separate diagnostic. No price substitution, no outcomes used to resolve the discrepancy.
- Keep the six-game omission check separate. Report all three diagnostics against the corresponding pooled comparator without further tests or selection. Stop on any other unexplained bin or mapping change. No prospective observations, registry replay or operational changes.
