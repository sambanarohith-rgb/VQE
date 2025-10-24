#!/usr/bin/env bash
set -e
GITHUB_USER="sambanarohith-rgb"
REPO="VQE-quantum"
REMOTE_NAME="origin"
BRANCH="main"

if [ ! -d .git ]; then
  git init
  git checkout -b ${BRANCH} || git checkout --orphan ${BRANCH}
fi

cat > .gitignore <<'EOF'
__pycache__/
*.pyc
*.pyo
*.pyd
.env
.venv
venv/
*.egg-info/
dist/
build/
*.zip
*.docx
.idea/
.vscode/
.ipynb_checkpoints/
results/*.png
EOF

git add .
git commit -m "Initial commit: VQE project + CI" || echo "No changes to commit"

if command -v gh >/dev/null 2>&1; then
  gh repo create ${GITHUB_USER}/${REPO} --public --source=. --remote=${REMOTE_NAME} --push --confirm || true
else
  git remote add ${REMOTE_NAME} https://github.com/${GITHUB_USER}/${REPO}.git || git remote set-url ${REMOTE_NAME} https://github.com/${GITHUB_USER}/${REPO}.git
  git push -u ${REMOTE_NAME} ${BRANCH}
fi

echo "Done. Visit: https://github.com/${GITHUB_USER}/${REPO}"
