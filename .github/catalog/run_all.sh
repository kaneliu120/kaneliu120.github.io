#!/bin/sh
set -e
W=/home/debian/work/TASK-132
cd $W
export OD_TODAY=2026-12-12
python3 gen/cat_detail.py data/pack2.json data/manifest3.json repo data
python3 gen/cat_hub.py data/manifest3.json data/models.json repo
python3 gen/cat_wiki.py data/manifest3.json data/models.json repo data/old-manifest.json
python3 gen/cat_home.py repo data/models.json data/manifest3.json
python3 gen/patch_hand.py repo data/manifest3.json data/models.json
python3 gen/cat_llms.py data/manifest3.json data/models.json repo
