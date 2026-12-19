#!/bin/sh
set -eu
cd "$(dirname "$0")"
CV_DIR=$(python3 build.py --print-cv-dir)
export CV_DIR
for repo in "$CV_DIR" .; do
  git -C "$repo" diff --cached --quiet || { echo "Review staged files in $repo first"; exit 1; }
  test "$(git -C "$repo" branch --show-current)" = main
  git -C "$repo" fetch origin main
  git -C "$repo" merge-base --is-ancestor FETCH_HEAD HEAD || {
    echo "Sync remote changes in $repo first"; exit 1;
  }
done
python3 build.py
message="${1:-Update CV and homepage $(date +%F)}"
git -C "$CV_DIR" add main.tex resume.cls
git add index.html CV_Hyungseok.pdf template.html style.css portrait.jpg build.py publish.sh README.md AGENTS.md GUIDELINES.md .nojekyll
for repo in "$CV_DIR" .; do
  git -C "$repo" diff --cached --check
  git -C "$repo" diff --cached --quiet || git -C "$repo" commit -m "$message"
done
git -C "$CV_DIR" push origin main
git push origin main
