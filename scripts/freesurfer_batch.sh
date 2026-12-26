#!/usr/bin/env bash
# Build one block model per subject from a BIDS dataset (e.g. an OpenNeuro download).
# Requires FreeSurfer (https://surfer.nmr.mgh.harvard.edu, free license) and `pip install -e .`
# recon-all takes several hours per subject; run on a cluster with one subject per job.
# NOT executed in the development sandbox (no FreeSurfer / no dataset access there): test on one subject first.
#
# usage: scripts/freesurfer_batch.sh /path/to/bids_dataset /path/to/output
set -euo pipefail
BIDS="$1"; OUT="$2"
export SUBJECTS_DIR="$OUT/freesurfer"
mkdir -p "$SUBJECTS_DIR" "$OUT/blocks"
find "$BIDS" -path '*/anat/*_T1w.nii*' | sort | while read -r t1; do
  sub=$(basename "$t1" | sed 's/_.*//')            # sub-XXXX
  [ -f "$SUBJECTS_DIR/$sub/mri/aparc+aseg.mgz" ] || recon-all -s "$sub" -i "$t1" -all
  mcb build "$SUBJECTS_DIR/$sub/mri/aparc+aseg.mgz" --lut "$FREESURFER_HOME/FreeSurferColorLUT.txt" \
      --out "$OUT/blocks/$sub" --npz "$OUT/blocks/$sub.npz"
done
