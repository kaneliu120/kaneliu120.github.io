#!/bin/sh
# usage: OD_TODAY=<day links and prices were checked> OD_SAMPLES=<day the shop samples were read> run_all.sh <workdir> <github.io repo>
# <workdir>/data holds pack2.json, manifest3.json, old-manifest.json, shop-samples.json and shop-text/
set -e
G=$(cd "$(dirname "$0")" && pwd); D=$1/data; R=$2
: "${OD_TODAY:?}" "${OD_SAMPLES:?}"
export OD_TODAY OD_SAMPLES PYTHONDONTWRITEBYTECODE=1
python3 "$G/apply_samples.py" "$D/pack2.json" "$D/manifest3.json" "$D/shop-samples.json" "$D/shop-text" "$D/pack4.json" "$D/manifest4.json"
python3 "$G/cat_detail.py" "$D/pack4.json" "$D/manifest4.json" "$R" "$D"
python3 "$G/cat_hub.py" "$D/manifest4.json" "$D/models.json" "$R"
python3 "$G/cat_wiki.py" "$D/manifest4.json" "$D/models.json" "$R" "$D/old-manifest.json"
python3 "$G/cat_home.py" "$R" "$D/models.json" "$D/manifest4.json"
python3 "$G/patch_hand.py" "$R" "$D/manifest4.json" "$D/models.json"
python3 "$G/cat_llms.py" "$D/manifest4.json" "$D/models.json" "$R"
python3 "$G/check_rows.py" "$R" "$D/manifest4.json" "$D/shop-samples.json" "$D/pack4.json"
