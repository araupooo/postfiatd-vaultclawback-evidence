#!/usr/bin/env bash
# Anchors-only disclaimer: this script fresh-fetches the pinned upstream
# commit and greps for the source anchors cited in REPORT.md / INDEX.md.
# It verifies that the cited symbols exist at the pin; it does not build
# or execute upstream code and does not prove the analysis by itself.
set -euo pipefail

PIN="0085a1ff885d6a446369cf73a4430f75af22be55"
WORK="$(mktemp -d)"
trap 'rm -rf "$WORK"' EXIT

cd "$WORK"
git init -q
git remote add origin https://github.com/postfiatorg/postfiatd.git
git fetch -q --depth 1 origin "$PIN"
git checkout -q FETCH_HEAD

HEAD_SHA="$(git rev-parse HEAD)"
if [ "$HEAD_SHA" != "$PIN" ]; then
  echo "HEAD $HEAD_SHA != PIN $PIN"
  exit 1
fi
echo "PIN VERIFIED: $HEAD_SHA"

CPP="src/xrpld/app/tx/detail/VaultClawback.cpp"
grep -n "VaultClawback::preflight" "$CPP"
grep -n "VaultClawback::preclaim" "$CPP"
grep -n "VaultClawback::doApply" "$CPP"
grep -n "VaultClawback::assetsToClawback" "$CPP"
grep -n "clawbackAmount" "$CPP"
grep -n "ttVAULT_CLAWBACK" include/xrpl/protocol/detail/transactions.macro
grep -n "featureSingleAssetVault" include/xrpl/protocol/detail/transactions.macro | head -1
grep -n "lsfMPTCanClawback" "$CPP"
grep -n "lsfAllowTrustLineClawback" "$CPP"
grep -n "lsfNoFreeze" "$CPP"
grep -n "tecPRECISION_LOSS" "$CPP"
grep -n "tecWRONG_ASSET" "$CPP"
grep -n "tecLIMIT_EXCEEDED" "$CPP"
grep -n "tecPATH_DRY" "$CPP"

echo "UPSTREAM PIN CHECK PASS"
