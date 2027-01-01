#!/bin/sh
set -eu
cd "$(dirname "$0")"
git diff --cached --quiet || { echo "Review staged files first" >&2; exit 1; }
test "$(git branch --show-current)" = main || { echo "Switch to main first" >&2; exit 1; }
git fetch origin main
git merge-base --is-ancestor FETCH_HEAD HEAD || {
    echo "Sync remote changes before publishing" >&2
    exit 1
}
export TZ=Asia/Seoul
python3 build.py
message="${1:-Update CV and homepage $(date +%F)}"
git add -- cv/main.tex cv/resume.cls index.html CV_Hyungseok.pdf template.html style.css check_headings.py portrait.jpg build.py publish.sh README.md AGENTS.md GUIDELINES.md .nojekyll .gitignore sitemap.xml robots.txt
git diff --cached --check
git diff --cached --quiet || git commit -m "$message"
git push origin main
