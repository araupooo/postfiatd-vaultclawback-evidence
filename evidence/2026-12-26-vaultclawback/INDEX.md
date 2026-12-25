# VaultClawback claim index

Pinned upstream commit: `0085a1ff885d6a446369cf73a4430f75af22be55`.
Each row maps one synthetic harness case to its source citation and expected result.

| Claim | Citation; harness case | Expected | Status |
|---|---|---|---|
| format fields | include/xrpl/protocol/detail/transactions.macro:926-934; `format_fields` | `('ttVAULT_CLAWBACK', 70, 'delegatable', 'sfVaultID:required', 'sfHolder:required', 'sfAmount:optional+mpt')` | verified |
| gate off disabled | include/xrpl/protocol/detail/transactions.macro:928; include/xrpl/protocol/detail/features.macro:52; `gate_off_disabled` | `'disabled'` | verified |
| flags non universal invalid | src/xrpld/app/tx/detail/Transactor.cpp:87-92,303-306; include/xrpl/protocol/TxFlags.h:62-63; `flags_non_universal_invalid` | `'temINVALID_FLAG'` | verified |
| preflight zero vault id | src/xrpld/app/tx/detail/VaultClawback.cpp:39-43; `preflight_zero_vault_id` | `'temMALFORMED'` | verified |
| preflight negative amount | src/xrpld/app/tx/detail/VaultClawback.cpp:45-50; `preflight_negative_amount` | `'temBAD_AMOUNT'` | verified |
| preflight xrp amount | src/xrpld/app/tx/detail/VaultClawback.cpp:51-55; `preflight_xrp_amount` | `'temMALFORMED'` | verified |
| preflight xrp zero amount | src/xrpld/app/tx/detail/VaultClawback.cpp:48-55; `preflight_xrp_zero_amount` | `'temMALFORMED'` | verified |
| preflight order vault id first | src/xrpld/app/tx/detail/VaultClawback.cpp:39-50; `preflight_order_vault_id_first` | `'temMALFORMED'` | verified |
| default amount owner is share zero | src/xrpld/app/tx/detail/VaultClawback.cpp:61-75; `default_amount_owner_is_share_zero` | `('share', 0)` | verified |
| preclaim no vault | src/xrpld/app/tx/detail/VaultClawback.cpp:80-82; `preclaim_no_vault` | `'tecNO_ENTRY'` | verified |
| preclaim missing share issuance | src/xrpld/app/tx/detail/VaultClawback.cpp:89-98; `preclaim_missing_share_issuance` | `'tefINTERNAL'` | verified |
| preclaim ambiguous issuer is owner | src/xrpld/app/tx/detail/VaultClawback.cpp:102-109; `preclaim_ambiguous_issuer_is_owner` | `'tecWRONG_ASSET'` | verified |
| preclaim ambiguous skipped when native | src/xrpld/app/tx/detail/VaultClawback.cpp:102-109,164-172; `preclaim_ambiguous_skipped_when_native` | `'tecNO_PERMISSION'` | verified |
| preclaim share non owner | src/xrpld/app/tx/detail/VaultClawback.cpp:116-125; `preclaim_share_non_owner` | `'tecNO_PERMISSION'` | verified |
| preclaim share no shares total | src/xrpld/app/tx/detail/VaultClawback.cpp:127-138; `preclaim_share_no_shares_total` | `'tecNO_PERMISSION'` | verified |
| preclaim share assets total nonzero | src/xrpld/app/tx/detail/VaultClawback.cpp:127-138; `preclaim_share_assets_total_nonzero` | `'tecNO_PERMISSION'` | verified |
| preclaim share zero amount ok | src/xrpld/app/tx/detail/VaultClawback.cpp:140-161; `preclaim_share_zero_amount_ok` | `'tesSUCCESS'` | verified |
| preclaim share all held ok | src/xrpld/app/tx/detail/VaultClawback.cpp:140-161; `preclaim_share_all_held_ok` | `'tesSUCCESS'` | verified |
| preclaim share partial rejected | src/xrpld/app/tx/detail/VaultClawback.cpp:140-158; `preclaim_share_partial_rejected` | `'tecLIMIT_EXCEEDED'` | verified |
| preclaim share over held rejected | src/xrpld/app/tx/detail/VaultClawback.cpp:140-158; `preclaim_share_over_held_rejected` | `'tecLIMIT_EXCEEDED'` | verified |
| preclaim asset native vault | src/xrpld/app/tx/detail/VaultClawback.cpp:164-172; `preclaim_asset_native_vault` | `'tecNO_PERMISSION'` | verified |
| preclaim asset non issuer | src/xrpld/app/tx/detail/VaultClawback.cpp:174-180; `preclaim_asset_non_issuer` | `'tecNO_PERMISSION'` | verified |
| preclaim asset issuer is holder | src/xrpld/app/tx/detail/VaultClawback.cpp:182-188; `preclaim_asset_issuer_is_holder` | `'tecNO_PERMISSION'` | verified |
| preclaim asset mpt issuance missing | src/xrpld/app/tx/detail/VaultClawback.cpp:190-197; `preclaim_asset_mpt_issuance_missing` | `'tecOBJECT_NOT_FOUND'` | verified |
| preclaim asset mpt no clawback flag | src/xrpld/app/tx/detail/VaultClawback.cpp:199-206; include/xrpl/protocol/LedgerFormats.h:189; `preclaim_asset_mpt_no_clawback_flag` | `'tecNO_PERMISSION'` | verified |
| preclaim asset iou issuer missing | src/xrpld/app/tx/detail/VaultClawback.cpp:208-218; `preclaim_asset_iou_issuer_missing` | `'tefINTERNAL'` | verified |
| preclaim asset iou no allow flag | src/xrpld/app/tx/detail/VaultClawback.cpp:220-229; include/xrpl/protocol/LedgerFormats.h:150-151; `preclaim_asset_iou_no_allow_flag` | `'tecNO_PERMISSION'` | verified |
| preclaim asset iou allow plus no freeze | src/xrpld/app/tx/detail/VaultClawback.cpp:220-229; include/xrpl/protocol/LedgerFormats.h:132; `preclaim_asset_iou_allow_plus_no_freeze` | `'tecNO_PERMISSION'` | verified |
| preclaim asset iou ok | src/xrpld/app/tx/detail/VaultClawback.cpp:164-231; `preclaim_asset_iou_ok` | `'tesSUCCESS'` | verified |
| preclaim wrong asset | src/xrpld/app/tx/detail/VaultClawback.cpp:236-237; `preclaim_wrong_asset` | `'tecWRONG_ASSET'` | verified |
| assets zero destroys all holder shares | src/xrpld/app/tx/detail/VaultClawback.cpp:260-275; `assets_zero_destroys_all_holder_shares` | `('ok', 40, 10)` | verified |
| assets nonzero round trip | src/xrpld/app/tx/detail/VaultClawback.cpp:277-293; `assets_nonzero_round_trip` | `('ok', 40, 10)` | verified |
| assets clamped to available | src/xrpld/app/tx/detail/VaultClawback.cpp:295-325; `assets_clamped_to_available` | `('ok', 100, 25)` | verified |
| assets overflow path dry | src/xrpld/app/tx/detail/VaultClawback.cpp:327-339; `assets_overflow_path_dry` | `('error', 'tecPATH_DRY')` | verified |
| assets asset mismatch internal | src/xrpld/app/tx/detail/VaultClawback.cpp:247-253; `assets_asset_mismatch_internal` | `('error', 'tecINTERNAL')` | verified |
| apply no vault internal | src/xrpld/app/tx/detail/VaultClawback.cpp:347-350; `apply_no_vault_internal` | `('tefINTERNAL', ())` | verified |
| apply missing share issuance internal | src/xrpld/app/tx/detail/VaultClawback.cpp:353-360; `apply_missing_share_issuance_internal` | `('tefINTERNAL', ())` | verified |
| apply owner burn zero shares precision loss | src/xrpld/app/tx/detail/VaultClawback.cpp:378-387,404-405; `apply_owner_burn_zero_shares_precision_loss` | `('tecPRECISION_LOSS', ())` | verified |
| apply assets error passthrough | src/xrpld/app/tx/detail/VaultClawback.cpp:388-402; `apply_assets_error_passthrough` | `('tecPATH_DRY', ())` | verified |
| apply share send failure passthrough | src/xrpld/app/tx/detail/VaultClawback.cpp:407-421; `apply_share_send_failure_passthrough` | `('tecPATH_DRY', ('vault_totals_reduced', 'vault_updated', 'shares_holder_to_vault'))` | verified |
| apply remove has obligations ignored | src/xrpld/app/tx/detail/VaultClawback.cpp:423-448; `apply_remove_has_obligations_ignored` | `('tesSUCCESS', ('vault_totals_reduced', 'vault_updated', 'shares_holder_to_vault', 'assets_vault_to_issuer', 'associate_asset'))` | verified |
| apply remove holding failure passthrough | src/xrpld/app/tx/detail/VaultClawback.cpp:423-448; `apply_remove_holding_failure_passthrough` | `('tecINTERNAL', ('vault_totals_reduced', 'vault_updated', 'shares_holder_to_vault'))` | verified |
| apply holder is owner skips remove | src/xrpld/app/tx/detail/VaultClawback.cpp:423-448; `apply_holder_is_owner_skips_remove` | `('tesSUCCESS', ('vault_totals_reduced', 'vault_updated', 'shares_holder_to_vault', 'assets_vault_to_issuer', 'associate_asset'))` | verified |
| apply asset send failure passthrough | src/xrpld/app/tx/detail/VaultClawback.cpp:450-463; `apply_asset_send_failure_passthrough` | `('tecPATH_DRY', ('vault_totals_reduced', 'vault_updated', 'shares_holder_to_vault', 'empty_share_holding_removed', 'assets_vault_to_issuer'))` | verified |
| apply negative vault balance internal | src/xrpld/app/tx/detail/VaultClawback.cpp:450-479; `apply_negative_vault_balance_internal` | `('tefINTERNAL', ('vault_totals_reduced', 'vault_updated', 'shares_holder_to_vault', 'empty_share_holding_removed', 'assets_vault_to_issuer'))` | verified |
| apply owner burn success no asset send | src/xrpld/app/tx/detail/VaultClawback.cpp:378-387,450-483; `apply_owner_burn_success_no_asset_send` | `('tesSUCCESS', ('vault_totals_reduced', 'vault_updated', 'shares_holder_to_vault', 'empty_share_holding_removed', 'associate_asset'))` | verified |
| apply effect order full success | src/xrpld/app/tx/detail/VaultClawback.cpp:407-483; `apply_effect_order_full_success` | `('tesSUCCESS', ('vault_totals_reduced', 'vault_updated', 'shares_holder_to_vault', 'empty_share_holding_removed', 'assets_vault_to_issuer', 'associate_asset'))` | verified |
| apply never deletes vault or pays holder | src/xrpld/app/tx/detail/VaultClawback.cpp:344-484; `apply_never_deletes_vault_or_pays_holder` | `[]` | verified |
| flow preflight before preclaim | src/xrpld/app/tx/detail/VaultClawback.cpp:36-59,77-82; `flow_preflight_before_preclaim` | `('temMALFORMED', 'preflight')` | verified |
| flow preclaim before apply | src/xrpld/app/tx/detail/VaultClawback.cpp:77-82,344-360; `flow_preclaim_before_apply` | `('tecNO_PERMISSION', 'preclaim')` | verified |
