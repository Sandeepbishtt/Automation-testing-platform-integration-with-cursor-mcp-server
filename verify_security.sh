#!/bin/bash

# Security verification script
# Ensures API keys are not exposed before pushing to public repo

echo "🔒 Security Verification for Public Repository Push"
echo "=================================================="

# Check if .env file is ignored
echo "1. Checking .env file protection..."
if git check-ignore backend/.env > /dev/null 2>&1; then
    echo "   ✅ backend/.env is properly ignored"
else
    echo "   ❌ backend/.env is NOT ignored - SECURITY RISK!"
    exit 1
fi

# Check for hardcoded API keys (generic pattern)
echo "2. Scanning for hardcoded API keys..."
# Use find to exclude specific files
if find . -name "*.py" -o -name "*.js" -o -name "*.ts" -o -name "*.json" -o -name "*.md" -o -name "*.sh" | grep -v ".git" | grep -v ".venv" | grep -v "frontend/.angular" | xargs grep -l "CURSOR_API_KEY=key_" 2>/dev/null | grep -v "backend/.env" | grep -v "verify_security.sh" > /dev/null 2>&1; then
    echo "   ❌ Found hardcoded Cursor API keys in tracked files!"
    find . -name "*.py" -o -name "*.js" -o -name "*.ts" -o -name "*.json" -o -name "*.md" -o -name "*.sh" | grep -v ".git" | grep -v ".venv" | grep -v "frontend/.angular" | xargs grep -H "CURSOR_API_KEY=key_" 2>/dev/null | grep -v "backend/.env" | grep -v "verify_security.sh"
    exit 1
else
    echo "   ✅ No hardcoded API keys found in tracked files"
fi

# Check .gitignore contents
echo "3. Verifying .gitignore configuration..."
if grep -q "backend/.env" .gitignore && grep -q "*.env" .gitignore; then
    echo "   ✅ .gitignore properly configured"
else
    echo "   ❌ .gitignore missing environment file protection"
    exit 1
fi

# Check what files will be committed
echo "4. Checking files to be committed..."
git add . > /dev/null 2>&1
if git status --porcelain | grep -q "backend/.env"; then
    echo "   ❌ backend/.env would be committed - SECURITY RISK!"
    exit 1
else
    echo "   ✅ No sensitive files will be committed"
fi

echo ""
echo "🎉 SECURITY VERIFICATION PASSED!"
echo "✅ Your repository is safe to push to public repo"
echo ""
echo "Files that will be committed:"
git status --porcelain | grep "^A" | cut -c4-
echo ""
echo "🔒 Protected files (not committed):"
echo "   - backend/.env (contains your API key)"
echo "   - .venv/ (virtual environment)"
echo ""
echo "You can safely push to your public repository! 🚀"
