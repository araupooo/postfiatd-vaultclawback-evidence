# VaultClawback: branch-level source analysis

Pinned upstream commit: `0085a1ff885d6a446369cf73a4430f75af22be55`. All line citations below were taken by
reading that pinned local checkout (`grep -n` / direct file reads); no other revision was consulted.

[FAKTA] This report describes the source as pinned. [ANALISIS] marks a modelled inference drawn from that
source. [ESTIMASI] marks a numeric example chosen to exercise a branch; such numbers are illustrative, not
measured. The companion harness (`harness/model.py`) is a synthetic, stdlib-only branch model: it does not
execute postfiatd, does not open a ledger, and no ledger state was observed. Conversion helpers are modelled
by caller-supplied results so failure branches can be reached directly.

## A1. Format, feature gate, flags

[FAKTA] The transaction is registered as `ttVAULT_CLAWBACK`, type value 70, handled by class `VaultClawback`,
marked `Delegation::delegatable`, gated on `featureSingleAssetVault`, with invariant privileges `mayDeleteMPT
| mustModifyVault` (`include/xrpl/protocol/detail/transactions.macro:926-929`). [FAKTA] Its fields are
`sfVaultID` (required), `sfHolder` (required) and `sfAmount` (optional, `soeMPTSupported`)
(`include/xrpl/protocol/detail/transactions.macro:930-934`). [FAKTA] `featureSingleAssetVault` is declared
`Supported::yes` with `VoteBehavior::DefaultNo` (`include/xrpl/protocol/detail/features.macro:52`), so the
type exists only when that amendment is enabled. [ANALISIS] With the amendment disabled the transaction type
is unavailable before any VaultClawback code runs; the generic rejection code for that gate lives outside
`VaultClawback.cpp`, so the harness models it with the abstract token `disabled` rather than naming a TER
code. [FAKTA] The class derives from `Transactor`, uses the `Normal` consequences factory, and declares
`preflight`, `preclaim` and `doApply`, plus a private `assetsToClawback` helper
(`src/xrpld/app/tx/detail/VaultClawback.h:27-51`). [FAKTA] There is no VaultClawback-specific transaction flag
and no `getFlagsMask` override in the header or implementation
(`src/xrpld/app/tx/detail/VaultClawback.h:27-52`), so the base `Transactor::getFlagsMask` returning
`tfUniversalMask` applies (`src/xrpld/app/tx/detail/Transactor.cpp:303-306`), where the universal set is
`tfFullyCanonicalSig | tfInnerBatchTxn` and the mask is its complement
(`include/xrpl/protocol/TxFlags.h:62-63`). [FAKTA] Generic `preflight0` returns `temINVALID_FLAG` when
transaction flags intersect the supplied mask (`src/xrpld/app/tx/detail/Transactor.cpp:87-92`); consequently
any non-universal flag bit on a VaultClawback is invalid. [FAKTA] The vault ledger entry is `ltVAULT` (0x0084)
and carries, among others, `sfOwner`, `sfAccount`, `sfAsset`, `sfAssetsTotal`, `sfAssetsAvailable`,
`sfLossUnrealized` and `sfShareMPTID` (`include/xrpl/protocol/detail/ledger_entries.macro:494-507`); share
supply is not stored on the vault but read from the share issuance's `sfOutstandingAmount`
(`include/xrpl/protocol/detail/ledger_entries.macro:510-511`).

## A2. Preflight

[FAKTA] `VaultClawback::preflight` runs three checks in order and returns `tesSUCCESS` otherwise
(`src/xrpld/app/tx/detail/VaultClawback.cpp:36-59`). First, a zero `sfVaultID` returns `temMALFORMED`
(`src/xrpld/app/tx/detail/VaultClawback.cpp:39-43`). Second, when `sfAmount` is present and negative, it
returns `temBAD_AMOUNT` (`src/xrpld/app/tx/detail/VaultClawback.cpp:45-50`). Third, when a present amount's
asset is XRP, it returns `temMALFORMED` (`src/xrpld/app/tx/detail/VaultClawback.cpp:51-55`). [FAKTA] A zero
amount is explicitly valid and means "all"; it is also the default when the field is absent
(`src/xrpld/app/tx/detail/VaultClawback.cpp:48-49`). [ANALISIS] Because the negative test precedes the XRP
test, a negative XRP amount yields `temBAD_AMOUNT`, while a zero XRP amount still yields `temMALFORMED`: the
XRP rejection is about the asset, not the magnitude. [ANALISIS] Preflight checks nothing about the holder, the
vault's existence, or the submitter's authority; all of that is deferred to preclaim, so a well-formed but
unauthorised clawback passes preflight.

## A3. Preclaim

[FAKTA] The free helper `clawbackAmount` resolves the effective amount: an explicit `sfAmount` wins; absent an
amount, the vault owner defaults to a zero share amount and any other account defaults to a zero vault-asset
amount (`src/xrpld/app/tx/detail/VaultClawback.cpp:61-75`). [FAKTA] `preclaim` first reads the vault by
`sfVaultID`; a missing vault returns `tecNO_ENTRY` (`src/xrpld/app/tx/detail/VaultClawback.cpp:80-82`). It
then reads the share issuance named by `sfShareMPTID`; a missing issuance returns `tefINTERNAL`
(`src/xrpld/app/tx/detail/VaultClawback.cpp:89-98`). Only after both existence checks does it test ambiguity:
no amount, a non-native vault asset, and the asset issuer equal to the vault owner returns `tecWRONG_ASSET`,
because the submitter must say which asset is meant (`src/xrpld/app/tx/detail/VaultClawback.cpp:102-109`).
[ANALISIS] Ordering matters: a missing vault or missing share issuance is reported even for a transaction that
would also be ambiguous, and giving an explicit amount, or clawing back from a native-asset vault, skips the
ambiguity rejection entirely.

[FAKTA] If the effective amount is denominated in shares, only the vault owner may proceed; anyone else gets
`tecNO_PERMISSION` (`src/xrpld/app/tx/detail/VaultClawback.cpp:116-125`). The owner may claw back shares only
when shares remain outstanding while both `sfAssetsTotal` and `sfAssetsAvailable` are zero; `sharesTotal ==
0`, or either asset figure non-zero, returns `tecNO_PERMISSION`
(`src/xrpld/app/tx/detail/VaultClawback.cpp:127-138`). A non-zero share amount must equal the holder's entire
share balance (read ignoring freeze and authorisation); less or more returns `tecLIMIT_EXCEEDED`, while a zero
amount or an exact-all amount returns `tesSUCCESS` (`src/xrpld/app/tx/detail/VaultClawback.cpp:140-161`).
[ESTIMASI] With a holder balance of 10 shares, amounts 9 and 11 are both rejected with `tecLIMIT_EXCEEDED` and
10 is accepted; there is no partial share burn by explicit amount, only zero ("all") or exact-all.

[FAKTA] If the effective amount is denominated in the vault asset, a native (XRP) vault asset returns
`tecNO_PERMISSION` (`src/xrpld/app/tx/detail/VaultClawback.cpp:164-172`), a submitter who is not the asset
issuer returns `tecNO_PERMISSION` (`src/xrpld/app/tx/detail/VaultClawback.cpp:174-180`), and an issuer clawing
back from itself as holder also returns `tecNO_PERMISSION`
(`src/xrpld/app/tx/detail/VaultClawback.cpp:182-188`), in that order. [FAKTA] For an MPT vault asset, a
missing asset issuance returns `tecOBJECT_NOT_FOUND` and an issuance without `lsfMPTCanClawback` (0x00000040,
`include/xrpl/protocol/LedgerFormats.h:189`) returns `tecNO_PERMISSION`
(`src/xrpld/app/tx/detail/VaultClawback.cpp:190-206`). For an IOU vault asset, a missing issuer account
returns `tefINTERNAL`, and an issuer without `lsfAllowTrustLineClawback` (0x80000000,
`include/xrpl/protocol/LedgerFormats.h:150-151`) or with `lsfNoFreeze` (0x00200000,
`include/xrpl/protocol/LedgerFormats.h:132`) returns `tecNO_PERMISSION`
(`src/xrpld/app/tx/detail/VaultClawback.cpp:208-229`). [FAKTA] An effective amount in any other asset falls
through both branches to `tecWRONG_ASSET` (`src/xrpld/app/tx/detail/VaultClawback.cpp:236-237`). [ANALISIS]
The two authority models are disjoint: shares are the owner's to burn only against an empty vault, while vault
assets are the issuer's to recover only under the asset's own clawback flags; neither role can use the other's
branch.

## A4. Apply: computing what is clawed back

[FAKTA] `assetsToClawback` first rejects an amount whose asset is not the vault asset with `tecINTERNAL`, on
the stated basis that preclaim should already have blocked it
(`src/xrpld/app/tx/detail/VaultClawback.cpp:247-253`). [FAKTA] A zero amount means "all": it destroys the
holder's whole share balance and recovers the assets those shares convert to, with a failed conversion
returning `tecINTERNAL` (`src/xrpld/app/tx/detail/VaultClawback.cpp:260-275`). [FAKTA] A non-zero amount
converts assets to shares, converts back to assets (absorbing rounding), and, if the result exceeds
`sfAssetsAvailable`, clamps to the available maximum and recomputes the share count with truncation before
converting once more; any failed conversion, or a still-over-available result after clamping, returns
`tecINTERNAL` (`src/xrpld/app/tx/detail/VaultClawback.cpp:277-325`). [FAKTA] An `std::overflow_error` from the
number arithmetic is caught and returned as `tecPATH_DRY`
(`src/xrpld/app/tx/detail/VaultClawback.cpp:327-339`). [ESTIMASI] If 400 units are requested against 100
available, the model recovers exactly the clamped 100 and destroys only the truncated share count that
converts to at most 100; the excess request is not an error. [ANALISIS] Clamping makes the recovered amount
bounded by availability rather than by the request, so an over-large issuer clawback succeeds partially
instead of failing, provided shares actually convert.

## A5. Apply: effects and their order

[FAKTA] `doApply` re-reads the vault and share issuance; either missing at this stage returns `tefINTERNAL`
(`src/xrpld/app/tx/detail/VaultClawback.cpp:347-360`). It resolves the effective amount with the same
`clawbackAmount` helper (`src/xrpld/app/tx/detail/VaultClawback.cpp:363-364`) and asserts `sfLossUnrealized <=
sfAssetsTotal - sfAssetsAvailable` (`src/xrpld/app/tx/detail/VaultClawback.cpp:366-372`). [FAKTA] On the owner
share-burn path (submitter is owner and amount is in shares) the destroyed shares are the holder's whole
balance and no assets are recovered (`src/xrpld/app/tx/detail/VaultClawback.cpp:378-387`); on the issuer path
the pair comes from `assetsToClawback`, whose error is returned unchanged
(`src/xrpld/app/tx/detail/VaultClawback.cpp:388-402`). [FAKTA] Zero destroyed shares returns
`tecPRECISION_LOSS` before any ledger effect (`src/xrpld/app/tx/detail/VaultClawback.cpp:404-405`). [FAKTA]
Effects then occur in a fixed order: `sfAssetsTotal` and `sfAssetsAvailable` are reduced by the recovered
assets and the vault entry is updated (`src/xrpld/app/tx/detail/VaultClawback.cpp:407-410`); shares are sent
from holder to the vault pseudo-account with the transfer fee waived, a failure returning that TER
(`src/xrpld/app/tx/detail/VaultClawback.cpp:412-421`); unless the holder is the vault owner, an emptied share
holding is removed, where `tecHAS_OBLIGATIONS` is quietly ignored and any other failure is returned
(`src/xrpld/app/tx/detail/VaultClawback.cpp:423-448`); if recovered assets are positive they are sent from the
vault to the issuer, again fee-waived, with failure returned and a negative resulting vault balance treated as
`tefINTERNAL` (`src/xrpld/app/tx/detail/VaultClawback.cpp:450-479`); finally `associateAsset` runs and
`tesSUCCESS` is returned (`src/xrpld/app/tx/detail/VaultClawback.cpp:481-483`). [ANALISIS] Because the vault
totals are written before the share transfer is attempted, the source order is totals-first; the harness
records that order in its effects tuple even on passthrough failures. Whether a failed apply rolls those
writes back is a property of the surrounding apply machinery, not of this file, and is not modelled.
[ANALISIS] Negative space: this transactor never deletes the vault, never creates or destroys the share
issuance, never mints shares, and never pays assets to the holder; value moves only holder-to-vault (shares)
and vault-to-issuer (assets).

## A6. Result codes and negative cases

[FAKTA] Codes reachable from this file are `temMALFORMED` (-299, `include/xrpl/protocol/TER.h:87`) and
`temBAD_AMOUNT` (`include/xrpl/protocol/TER.h:89`) from preflight; `tecNO_ENTRY` (140), `tecNO_PERMISSION`
(139), `tecWRONG_ASSET` (194), `tecLIMIT_EXCEEDED` (195) and `tecOBJECT_NOT_FOUND` (160) from preclaim
(`include/xrpl/protocol/TER.h:305-363`); `tecINTERNAL` (144) and `tecPATH_DRY` (128) from the amount
computation (`include/xrpl/protocol/TER.h:294-310`); and `tecPRECISION_LOSS` (197), `tefINTERNAL` and
passthrough TERs from apply (`include/xrpl/protocol/TER.h:173-363`), with `tesSUCCESS` = 0
(`include/xrpl/protocol/TER.h:244`). [ANALISIS] The negative cases cluster into four kinds: malformed input
(zero vault ID, negative or XRP amount), missing objects (vault, share issuance, MPT asset issuance, issuer
account), authority failures (wrong role, issuer-as-holder, missing clawback flags, non-empty vault on the
share path), and arithmetic failures (partial share burn, conversion failure, overflow, zero-share precision
loss). Each is decided at the earliest stage that can see it, which the harness ordering cases pin down.

## A7. Limitations

[ANALISIS] This pack is a branch model, not an execution: it does not run postfiatd, build a ledger, sign
anything, or observe balances, fees, reserves, freeze/auth interactions beyond the flags named above, or
invariant checks. Share/asset conversion mathematics (scale, rounding modes inside the withdraw helpers) is
represented by supplied results, so only the branch structure around conversion is evidenced, not the
arithmetic itself. The amendment-gate rejection code and the rollback behaviour of a failed apply belong to
generic machinery outside `VaultClawback.cpp` and are modelled abstractly or not at all. Delegation
(`Delegation::delegatable`) is recorded from the macro but delegate permission checking is generic and out of
scope here.
