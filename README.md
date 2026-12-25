# VaultClawback evidence pack

Branch-level analysis of the `VaultClawback` transaction (ttVAULT_CLAWBACK, type 70) at pinned upstream commit `0085a1ff885d6a446369cf73a4430f75af22be55`, covering its format and `featureSingleAssetVault` gate, universal-only flags, preflight amount rules (zero means "all", negative and XRP amounts rejected), preclaim authority split between owner share-burn against an empty vault and issuer asset recovery under MPT/IOU clawback flags, the ambiguous issuer-is-owner case, amount computation with clamping to available assets and overflow handling, and the fixed effect order in apply (vault totals, share transfer, empty-holding removal, asset transfer, associateAsset), including negative and boundary cases in source order.

Evidence lives in `evidence/2026-12-26-vaultclawback/`: `REPORT.md` (cited analysis), `INDEX.md` (claim-to-case map), `harness/model.py` (synthetic stdlib-only branch model; it does not execute postfiatd), `logs/` (unedited harness output), `scripts/verify-upstream-pin.sh` (fresh-fetch anchor check against the pinned upstream commit), `clean-clone-transcript.txt`, and `MANIFEST.sha256`.

CI (`.github/workflows/ci.yml`, workflow name `evidence`) runs on push and manual dispatch: it reruns the harness and asserts the overall pass with the full digest, runs the upstream pin script, verifies the manifest checksums, confirms that a one-byte tamper of `REPORT.md` is detected, and repeats the harness plus manifest check from a clean clone at the pushed commit. A separate manually dispatched `tamper-abort` workflow demonstrates the checksum failure on a tampered copy.

`ci-evidence.md` records the local verification performed before publication and the hosted verification details once they exist.
