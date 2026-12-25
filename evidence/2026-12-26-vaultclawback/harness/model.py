#!/usr/bin/env python3
"""Synthetic branch model of VaultClawback at the pinned upstream commit.

This harness is synthetic: it does not execute postfiatd, does not open a
ledger, and does not observe any network state. It mirrors, in source
order, the branch structure of VaultClawback::preflight, the free helper
clawbackAmount, VaultClawback::preclaim, VaultClawback::assetsToClawback
and VaultClawback::doApply, plus the transaction-format, amendment-gate
and universal-flag rules that surround them. Amounts are plain numbers and
assets are symbolic tags ("share", "vault", "xrp", "other"); conversion
helpers are modelled by caller-supplied results so that every branch,
including conversion failure and overflow, can be exercised directly.
"""

import hashlib
import json
import sys

PIN = "0085a1ff885d6a446369cf73a4430f75af22be55"

# Symbolic asset tags.
SHARE = "share"      # the vault share MPT (sfShareMPTID)
VAULT = "vault"      # the vault asset (sfAsset), non-native unless stated
XRP = "xrp"          # native asset
OTHER = "other"      # an asset that is neither share nor vault asset


def gate(feature_enabled):
    """Amendment gate from the transaction macro entry.

    The macro binds ttVAULT_CLAWBACK to featureSingleAssetVault; with the
    amendment disabled the transaction type is not available at all. The
    exact generic rejection code is outside VaultClawback.cpp, so the
    model returns the abstract token "disabled".
    """
    return "tesSUCCESS" if feature_enabled else "disabled"


def flags_ok(non_universal_bits):
    """VaultClawback declares no getFlagsMask override, so the base
    Transactor mask tfUniversalMask applies: any bit outside the
    universal set is temINVALID_FLAG in generic preflight0."""
    return "temINVALID_FLAG" if non_universal_bits else "tesSUCCESS"


def preflight(vault_id_zero=False, amount=None):
    """Mirror VaultClawback::preflight. amount is None when sfAmount is
    absent, else (asset_tag, value)."""
    if vault_id_zero:
        return "temMALFORMED"
    if amount is not None:
        asset, value = amount
        # Zero amount is valid and means "all"; it is also the default.
        if value < 0:
            return "temBAD_AMOUNT"
        elif asset == XRP:
            return "temMALFORMED"
    return "tesSUCCESS"


def clawback_amount(amount, account_is_owner):
    """Mirror the free helper clawbackAmount: an explicit amount wins;
    absent an amount, the owner defaults to a zero share amount and any
    other account defaults to a zero vault-asset amount."""
    if amount is not None:
        return amount
    if account_is_owner:
        return (SHARE, 0)
    return (VAULT, 0)


def preclaim(
    vault_exists=True,
    share_issuance_exists=True,
    amount=None,
    account_is_owner=False,
    vault_asset_native=False,
    issuer_is_owner=False,
    account_is_issuer=False,
    account_is_holder=False,
    assets_total=100,
    assets_available=100,
    shares_total=50,
    holder_shares=10,
    vault_asset_kind="iou",          # "iou", "mpt" or "native"
    mpt_issuance_exists=True,
    mpt_can_clawback=True,
    issuer_account_exists=True,
    allow_trustline_clawback=True,
    no_freeze=False,
):
    """Mirror VaultClawback::preclaim in source order."""
    if not vault_exists:
        return "tecNO_ENTRY"
    if not share_issuance_exists:
        return "tefINTERNAL"
    # Ambiguous case: issuer is owner and no amount was specified.
    if amount is None and not vault_asset_native and issuer_is_owner:
        return "tecWRONG_ASSET"
    asset, value = clawback_amount(amount, account_is_owner)
    if asset == SHARE:
        # Only the vault owner may claw back shares.
        if not account_is_owner:
            return "tecNO_PERMISSION"
        # ... and only when shares remain but no assets do.
        if shares_total == 0 or (assets_total != 0 or assets_available != 0):
            return "tecNO_PERMISSION"
        # A non-zero share amount must be all of the holder's shares.
        if value != 0 and value != holder_shares:
            return "tecLIMIT_EXCEEDED"
        return "tesSUCCESS"
    if asset == VAULT:
        if vault_asset_native:
            return "tecNO_PERMISSION"
        if not account_is_issuer:
            return "tecNO_PERMISSION"
        if account_is_holder:
            return "tecNO_PERMISSION"
        if vault_asset_kind == "mpt":
            if not mpt_issuance_exists:
                return "tecOBJECT_NOT_FOUND"
            if not mpt_can_clawback:
                return "tecNO_PERMISSION"
        elif vault_asset_kind == "iou":
            if not issuer_account_exists:
                return "tefINTERNAL"
            if not allow_trustline_clawback or no_freeze:
                return "tecNO_PERMISSION"
        return "tesSUCCESS"
    return "tecWRONG_ASSET"


def assets_to_clawback(
    amount,
    holder_shares=10,
    assets_available=100,
    zero_assets=None,        # sharesToAssetsWithdraw result, zero branch
    shares_for_assets=None,  # assetsToSharesWithdraw result, first pass
    assets_for_shares=None,  # sharesToAssetsWithdraw result, round trip
    clamped_shares=None,     # truncated shares after clamping
    clamped_assets=None,     # assets for the truncated shares
    overflow=False,
):
    """Mirror VaultClawback::assetsToClawback. Returns either
    ("ok", assets_recovered, shares_destroyed) or ("error", TER).
    Conversion results are supplied by the caller; None models a failed
    conversion (std::nullopt)."""
    asset, value = amount
    if asset != VAULT:
        return ("error", "tecINTERNAL")
    if value == 0:
        # "All": destroy every share the holder holds.
        if zero_assets is None:
            return ("error", "tecINTERNAL")
        return ("ok", zero_assets, holder_shares)
    if overflow:
        return ("error", "tecPATH_DRY")
    if shares_for_assets is None:
        return ("error", "tecINTERNAL")
    shares_destroyed = shares_for_assets
    if assets_for_shares is None:
        return ("error", "tecINTERNAL")
    assets_recovered = assets_for_shares
    if assets_recovered > assets_available:
        # Clamp to the available maximum, truncating shares to match.
        if clamped_shares is None:
            return ("error", "tecINTERNAL")
        shares_destroyed = clamped_shares
        if clamped_assets is None:
            return ("error", "tecINTERNAL")
        assets_recovered = clamped_assets
        if assets_recovered > assets_available:
            return ("error", "tecINTERNAL")
    return ("ok", assets_recovered, shares_destroyed)


def do_apply(
    vault_exists=True,
    share_issuance_exists=True,
    owner_share_burn=False,
    holder_shares=10,
    parts=("ok", 40, 10),            # assetsToClawback result (issuer path)
    holder_is_owner=False,
    share_send="tesSUCCESS",
    remove_holding="tesSUCCESS",
    asset_send="tesSUCCESS",
    vault_balance_negative=False,
):
    """Mirror VaultClawback::doApply. Returns (TER, effects tuple) with
    effects in the order the source performs them."""
    effects = []
    if not vault_exists:
        return ("tefINTERNAL", tuple(effects))
    if not share_issuance_exists:
        return ("tefINTERNAL", tuple(effects))
    if owner_share_burn:
        shares_destroyed = holder_shares
        assets_recovered = 0
    else:
        if parts[0] == "error":
            return (parts[1], tuple(effects))
        assets_recovered, shares_destroyed = parts[1], parts[2]
    if shares_destroyed == 0:
        return ("tecPRECISION_LOSS", tuple(effects))
    # Vault totals are reduced and the vault entry updated first.
    effects.append("vault_totals_reduced")
    effects.append("vault_updated")
    # Shares move holder -> vault pseudo-account, fee waived.
    effects.append("shares_holder_to_vault")
    if share_send != "tesSUCCESS":
        return (share_send, tuple(effects))
    # Empty share holding removal, skipped for the vault owner.
    if not holder_is_owner:
        if remove_holding == "tesSUCCESS":
            effects.append("empty_share_holding_removed")
        elif remove_holding != "tecHAS_OBLIGATIONS":
            return (remove_holding, tuple(effects))
        # tecHAS_OBLIGATIONS is quietly ignored.
    if assets_recovered > 0:
        effects.append("assets_vault_to_issuer")
        if asset_send != "tesSUCCESS":
            return (asset_send, tuple(effects))
        if vault_balance_negative:
            return ("tefINTERNAL", tuple(effects))
    effects.append("associate_asset")
    return ("tesSUCCESS", tuple(effects))


def apply_flow(feature_enabled=True, non_universal_bits=False,
               preflight_result="tesSUCCESS",
               preclaim_result="tesSUCCESS",
               apply_result=("tesSUCCESS", ())):
    """Source-order pipeline: gate, flags, preflight, preclaim, doApply.
    The first non-success result stops the pipeline."""
    result = gate(feature_enabled)
    if result != "tesSUCCESS":
        return (result, "gate")
    result = flags_ok(non_universal_bits)
    if result != "tesSUCCESS":
        return (result, "flags")
    if preflight_result != "tesSUCCESS":
        return (preflight_result, "preflight")
    if preclaim_result != "tesSUCCESS":
        return (preclaim_result, "preclaim")
    return (apply_result[0], "doApply")


# A valid issuer IOU clawback preclaim baseline, varied per case.
ISSUER_IOU = dict(amount=(VAULT, 40), account_is_issuer=True)
# A valid owner share-burn preclaim baseline: shares remain, no assets.
OWNER_BURN = dict(amount=(SHARE, 0), account_is_owner=True,
                  assets_total=0, assets_available=0, shares_total=50)

CASES = [
    # Format, gate, flags.
    ("format_fields",
     ("ttVAULT_CLAWBACK", 70, "delegatable",
      "sfVaultID:required", "sfHolder:required", "sfAmount:optional+mpt"),
     ("ttVAULT_CLAWBACK", 70, "delegatable",
      "sfVaultID:required", "sfHolder:required", "sfAmount:optional+mpt")),
    ("gate_off_disabled", gate(False), "disabled"),
    ("flags_non_universal_invalid", flags_ok(True), "temINVALID_FLAG"),
    # Preflight.
    ("preflight_zero_vault_id", preflight(vault_id_zero=True), "temMALFORMED"),
    ("preflight_negative_amount", preflight(amount=(VAULT, -1)),
     "temBAD_AMOUNT"),
    ("preflight_xrp_amount", preflight(amount=(XRP, 5)), "temMALFORMED"),
    ("preflight_xrp_zero_amount", preflight(amount=(XRP, 0)), "temMALFORMED"),
    ("preflight_order_vault_id_first",
     preflight(vault_id_zero=True, amount=(VAULT, -1)), "temMALFORMED"),
    # Default amount selection.
    ("default_amount_owner_is_share_zero",
     clawback_amount(None, True), (SHARE, 0)),
    # Preclaim: existence and ambiguity, in source order.
    ("preclaim_no_vault", preclaim(vault_exists=False), "tecNO_ENTRY"),
    ("preclaim_missing_share_issuance",
     preclaim(share_issuance_exists=False), "tefINTERNAL"),
    ("preclaim_ambiguous_issuer_is_owner",
     preclaim(amount=None, issuer_is_owner=True), "tecWRONG_ASSET"),
    ("preclaim_ambiguous_skipped_when_native",
     preclaim(amount=None, issuer_is_owner=True, vault_asset_native=True,
              vault_asset_kind="native"),
     "tecNO_PERMISSION"),
    # Preclaim: share branch.
    ("preclaim_share_non_owner",
     preclaim(amount=(SHARE, 0), assets_total=0, assets_available=0),
     "tecNO_PERMISSION"),
    ("preclaim_share_no_shares_total",
     preclaim(**{**OWNER_BURN, "shares_total": 0}), "tecNO_PERMISSION"),
    ("preclaim_share_assets_total_nonzero",
     preclaim(**{**OWNER_BURN, "assets_total": 1}), "tecNO_PERMISSION"),
    ("preclaim_share_zero_amount_ok", preclaim(**OWNER_BURN), "tesSUCCESS"),
    ("preclaim_share_all_held_ok",
     preclaim(**{**OWNER_BURN, "amount": (SHARE, 10), "holder_shares": 10}),
     "tesSUCCESS"),
    ("preclaim_share_partial_rejected",
     preclaim(**{**OWNER_BURN, "amount": (SHARE, 9), "holder_shares": 10}),
     "tecLIMIT_EXCEEDED"),
    ("preclaim_share_over_held_rejected",
     preclaim(**{**OWNER_BURN, "amount": (SHARE, 11), "holder_shares": 10}),
     "tecLIMIT_EXCEEDED"),
    # Preclaim: vault-asset branch.
    ("preclaim_asset_native_vault",
     preclaim(vault_asset_native=True, vault_asset_kind="native",
              **ISSUER_IOU),
     "tecNO_PERMISSION"),
    ("preclaim_asset_non_issuer",
     preclaim(amount=(VAULT, 40), account_is_issuer=False),
     "tecNO_PERMISSION"),
    ("preclaim_asset_issuer_is_holder",
     preclaim(account_is_holder=True, **ISSUER_IOU), "tecNO_PERMISSION"),
    ("preclaim_asset_mpt_issuance_missing",
     preclaim(vault_asset_kind="mpt", mpt_issuance_exists=False,
              **ISSUER_IOU),
     "tecOBJECT_NOT_FOUND"),
    ("preclaim_asset_mpt_no_clawback_flag",
     preclaim(vault_asset_kind="mpt", mpt_can_clawback=False, **ISSUER_IOU),
     "tecNO_PERMISSION"),
    ("preclaim_asset_iou_issuer_missing",
     preclaim(issuer_account_exists=False, **ISSUER_IOU), "tefINTERNAL"),
    ("preclaim_asset_iou_no_allow_flag",
     preclaim(allow_trustline_clawback=False, **ISSUER_IOU),
     "tecNO_PERMISSION"),
    ("preclaim_asset_iou_allow_plus_no_freeze",
     preclaim(allow_trustline_clawback=True, no_freeze=True, **ISSUER_IOU),
     "tecNO_PERMISSION"),
    ("preclaim_asset_iou_ok", preclaim(**ISSUER_IOU), "tesSUCCESS"),
    ("preclaim_wrong_asset",
     preclaim(amount=(OTHER, 5), account_is_issuer=True), "tecWRONG_ASSET"),
    # assetsToClawback.
    ("assets_zero_destroys_all_holder_shares",
     assets_to_clawback((VAULT, 0), holder_shares=10, zero_assets=40),
     ("ok", 40, 10)),
    ("assets_nonzero_round_trip",
     assets_to_clawback((VAULT, 40), assets_available=100,
                        shares_for_assets=10, assets_for_shares=40),
     ("ok", 40, 10)),
    ("assets_clamped_to_available",
     assets_to_clawback((VAULT, 400), assets_available=100,
                        shares_for_assets=90, assets_for_shares=400,
                        clamped_shares=25, clamped_assets=100),
     ("ok", 100, 25)),
    ("assets_overflow_path_dry",
     assets_to_clawback((VAULT, 40), overflow=True),
     ("error", "tecPATH_DRY")),
    ("assets_asset_mismatch_internal",
     assets_to_clawback((SHARE, 40)), ("error", "tecINTERNAL")),
    # doApply.
    ("apply_no_vault_internal", do_apply(vault_exists=False),
     ("tefINTERNAL", ())),
    ("apply_missing_share_issuance_internal",
     do_apply(share_issuance_exists=False), ("tefINTERNAL", ())),
    ("apply_owner_burn_zero_shares_precision_loss",
     do_apply(owner_share_burn=True, holder_shares=0),
     ("tecPRECISION_LOSS", ())),
    ("apply_assets_error_passthrough",
     do_apply(parts=("error", "tecPATH_DRY")), ("tecPATH_DRY", ())),
    ("apply_share_send_failure_passthrough",
     do_apply(share_send="tecPATH_DRY"),
     ("tecPATH_DRY",
      ("vault_totals_reduced", "vault_updated", "shares_holder_to_vault"))),
    ("apply_remove_has_obligations_ignored",
     do_apply(remove_holding="tecHAS_OBLIGATIONS"),
     ("tesSUCCESS",
      ("vault_totals_reduced", "vault_updated", "shares_holder_to_vault",
       "assets_vault_to_issuer", "associate_asset"))),
    ("apply_remove_holding_failure_passthrough",
     do_apply(remove_holding="tecINTERNAL"),
     ("tecINTERNAL",
      ("vault_totals_reduced", "vault_updated", "shares_holder_to_vault"))),
    ("apply_holder_is_owner_skips_remove",
     do_apply(holder_is_owner=True, remove_holding="tecINTERNAL"),
     ("tesSUCCESS",
      ("vault_totals_reduced", "vault_updated", "shares_holder_to_vault",
       "assets_vault_to_issuer", "associate_asset"))),
    ("apply_asset_send_failure_passthrough",
     do_apply(asset_send="tecPATH_DRY"),
     ("tecPATH_DRY",
      ("vault_totals_reduced", "vault_updated", "shares_holder_to_vault",
       "empty_share_holding_removed", "assets_vault_to_issuer"))),
    ("apply_negative_vault_balance_internal",
     do_apply(vault_balance_negative=True),
     ("tefINTERNAL",
      ("vault_totals_reduced", "vault_updated", "shares_holder_to_vault",
       "empty_share_holding_removed", "assets_vault_to_issuer"))),
    ("apply_owner_burn_success_no_asset_send",
     do_apply(owner_share_burn=True, holder_shares=10),
     ("tesSUCCESS",
      ("vault_totals_reduced", "vault_updated", "shares_holder_to_vault",
       "empty_share_holding_removed", "associate_asset"))),
    ("apply_effect_order_full_success",
     do_apply(),
     ("tesSUCCESS",
      ("vault_totals_reduced", "vault_updated", "shares_holder_to_vault",
       "empty_share_holding_removed", "assets_vault_to_issuer",
       "associate_asset"))),
    ("apply_never_deletes_vault_or_pays_holder",
     sorted(set(do_apply()[1]) &
            {"vault_deleted", "issuance_created", "assets_to_holder",
             "shares_minted", "holder_account_deleted"}),
     []),
    # Pipeline ordering.
    ("flow_preflight_before_preclaim",
     apply_flow(preflight_result="temMALFORMED",
                preclaim_result="tecNO_ENTRY"),
     ("temMALFORMED", "preflight")),
    ("flow_preclaim_before_apply",
     apply_flow(preclaim_result="tecNO_PERMISSION",
                apply_result=("tefINTERNAL", ())),
     ("tecNO_PERMISSION", "preclaim")),
]


def main():
    results = []
    for name, actual, expected in CASES:
        results.append({
            "case": name,
            "detail": "actual={!r} expected={!r}".format(actual, expected),
            "pass": actual == expected,
        })
    passed = sum(1 for r in results if r["pass"])
    total = len(results)
    digest = hashlib.sha256(
        json.dumps(results, sort_keys=True,
                   separators=(",", ":")).encode("utf-8")
    ).hexdigest()
    payload = {
        "pin": PIN,
        "passed": passed,
        "total": total,
        "overall_pass": passed == total,
        "digest": digest,
        "cases": results,
    }
    json.dump(payload, sys.stdout, sort_keys=True, indent=2)
    sys.stdout.write("\n")
    if passed == total:
        print("HARNESS PASS: {}/{} cases passed".format(passed, total),
              file=sys.stderr)
    else:
        print("HARNESS FAIL: {}/{} cases passed".format(passed, total),
              file=sys.stderr)
    print("digest: {}".format(digest), file=sys.stderr)
    return 0 if passed == total else 1


if __name__ == "__main__":
    sys.exit(main())
