#!/bin/bash
# FingguWebSense — GitHub Push Script
# Run this from the project directory after setting your token:
#   export GITHUB_TOKEN=ghp_yourtoken
#   bash scripts/finggu_push_github.sh

FINGGU_REPO_NAME="finggu-websense"
FINGGU_GITHUB_USER="sudarshanpjadhav"
FINGGU_DESCRIPTION="Give your AI agent a brain that reads the entire internet — free, open, unstoppable."

if [ -z "$GITHUB_TOKEN" ]; then
    echo "❌ GITHUB_TOKEN not set. Run: export GITHUB_TOKEN=ghp_yourtoken"
    exit 1
fi

echo "🔧 Creating GitHub repo: ${FINGGU_GITHUB_USER}/${FINGGU_REPO_NAME}..."

# Create the repo via API
curl -s -X POST https://api.github.com/user/repos \
  -H "Authorization: token ${GITHUB_TOKEN}" \
  -H "Content-Type: application/json" \
  -d "{
    \"name\": \"${FINGGU_REPO_NAME}\",
    \"description\": \"${FINGGU_DESCRIPTION}\",
    \"private\": false,
    \"has_issues\": true,
    \"has_projects\": false,
    \"has_wiki\": false,
    \"auto_init\": false
  }"

echo ""
echo "⏳ Waiting 2 seconds for repo to be ready..."
sleep 2

# Add remote and push
git remote remove origin 2>/dev/null
git remote add origin "https://${GITHUB_TOKEN}@github.com/${FINGGU_GITHUB_USER}/${FINGGU_REPO_NAME}.git"

echo "🚀 Pushing to GitHub..."
git push -u origin main

if [ $? -eq 0 ]; then
    echo ""
    echo "✅ FingguWebSense is live!"
    echo "🌐 https://github.com/${FINGGU_GITHUB_USER}/${FINGGU_REPO_NAME}"
else
    echo "❌ Push failed. Check your token permissions (needs repo scope)."
fi
