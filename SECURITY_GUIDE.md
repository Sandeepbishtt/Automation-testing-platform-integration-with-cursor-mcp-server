# 🔒 Security Guide for Cursor MCP Integration

## ⚠️ **CRITICAL: API Key Security**

Your Cursor API key is sensitive information that must be protected. Follow these security practices:

### 🚫 **NEVER DO:**
- ❌ Commit API keys to version control (Git)
- ❌ Share API keys in chat messages or emails
- ❌ Hardcode API keys in source code
- ❌ Post API keys in public forums or documentation
- ❌ Store API keys in plain text files that are tracked by Git

### ✅ **ALWAYS DO:**
- ✅ Store API keys in `.env` files (already in `.gitignore`)
- ✅ Use environment variables for API keys
- ✅ Rotate API keys regularly
- ✅ Use different API keys for development and production
- ✅ Monitor API key usage for suspicious activity

## 🔧 **Current Security Setup**

### 1. **Git Ignore Configuration**
The following files are already protected in `.gitignore`:
```
backend/.env
*.env
.venv/
```

### 2. **Environment File Structure**
```
backend/
├── .env                 # ← Your actual API key (PROTECTED)
├── env.template        # ← Template with placeholders (SAFE TO COMMIT)
└── requirements.txt    # ← Dependencies (SAFE TO COMMIT)
```

### 3. **Safe Template File**
The `env.template` file contains placeholders:
```env
CURSOR_API_KEY=your_cursor_api_key_here
```

## 🛡️ **Security Checklist Before Pushing to Public Repo**

### ✅ **Pre-Push Security Check:**
```bash
# 1. Check what files will be committed
git status

# 2. Verify .env files are ignored
git check-ignore backend/.env

# 3. Check for any hardcoded API keys
grep -r "key_" . --exclude-dir=.git --exclude-dir=.venv

# 4. Verify .gitignore is working
git add . && git status
```

### ✅ **Files Safe to Commit:**
- ✅ `backend/env.template` (contains placeholders only)
- ✅ `backend/requirements.txt` (no sensitive data)
- ✅ `backend/app/` (source code)
- ✅ `backend/config/mcp_config.json` (configuration template)
- ✅ `README.md` (documentation)
- ✅ `.gitignore` (Git ignore rules)

### ❌ **Files NEVER to Commit:**
- ❌ `backend/.env` (contains your actual API key)
- ❌ `*.env` (any environment files)
- ❌ `.venv/` (virtual environment)

## 🔄 **Setting Up API Key for New Users**

### For Contributors:
1. **Clone the repository**
2. **Copy the template:**
   ```bash
   cp backend/env.template backend/.env
   ```
3. **Edit `.env` file:**
   ```bash
   nano backend/.env
   ```
4. **Replace the placeholder:**
   ```env
   CURSOR_API_KEY=your_actual_api_key_here
   ```

### For Production Deployment:
1. **Use environment variables:**
   ```bash
   export CURSOR_API_KEY=your_production_key_here
   ```
2. **Or use a secure secrets management service**
3. **Never use development keys in production**

## 🚨 **If API Key is Accidentally Committed**

### Immediate Actions:
1. **Rotate the API key immediately** in Cursor dashboard
2. **Remove from Git history:**
   ```bash
   git filter-branch --force --index-filter \
   'git rm --cached --ignore-unmatch backend/.env' \
   --prune-empty --tag-name-filter cat -- --all
   ```
3. **Force push to update remote:**
   ```bash
   git push origin --force --all
   ```
4. **Check for any forks or clones that might have the key**

## 🔍 **Monitoring and Detection**

### Check for Exposed Keys:
```bash
# Search for potential API keys in codebase
grep -r "key_" . --exclude-dir=.git --exclude-dir=.venv --exclude="*.md"

# Check for environment variable patterns
grep -r "API_KEY" . --exclude-dir=.git --exclude-dir=.venv
```

### Regular Security Audit:
- Review `.gitignore` regularly
- Check for new sensitive files
- Monitor API key usage
- Rotate keys periodically

## 📋 **Security Best Practices**

### Development:
- Use different API keys for different environments
- Never commit `.env` files
- Use `.env.example` or `.env.template` for documentation
- Regularly audit your commits before pushing

### Production:
- Use secure secrets management (AWS Secrets Manager, Azure Key Vault, etc.)
- Implement API key rotation
- Monitor API usage for anomalies
- Use least-privilege access

## 🆘 **Emergency Response**

If you suspect your API key is compromised:

1. **Immediately rotate the key** in Cursor dashboard
2. **Check API usage logs** for unauthorized access
3. **Update all environments** with the new key
4. **Review access logs** for suspicious activity
5. **Consider additional security measures**

---

## ✅ **Your Current Status**

- ✅ `.env` file is in `.gitignore`
- ✅ API key is stored securely in local `.env` file
- ✅ Template file is safe to commit
- ✅ No hardcoded keys in source code
- ✅ Ready for public repository push

**You're secure! 🔒**
