# 🎯 Kaggle Submission Setup Guide

## Step 1: Upload to Kaggle

### Option A: Kaggle Notebook (Recommended)

1. Go to https://www.kaggle.com/code
2. Click **"New Notebook"**
3. Click **"File"** → **"Import Notebook"**
4. Upload `kaggle_notebook.ipynb`

### Option B: Upload Files as Dataset

1. Go to https://www.kaggle.com/datasets
2. Click **"New Dataset"**
3. Upload all project files
4. Make it public
5. Link to it from your notebook

---

## Step 2: Configure Google API Key in Kaggle Secrets

**IMPORTANT:** Never hardcode API keys in notebooks!

### Setup Steps:

1. **Get your Google Gemini API Key:**
   - Go to https://aistudio.google.com/apikey
   - Click "Create API Key"
   - Copy the key

2. **Add to Kaggle Secrets:**
   - In your Kaggle notebook, click **"Add-ons"** → **"Secrets"**
   - Or go to: https://www.kaggle.com/settings
   - Click **"Add a new secret"**
   - **Label:** `GOOGLE_API_KEY`
   - **Value:** Paste your API key
   - Click **"Add"**

3. **Enable in Notebook:**
   - In notebook sidebar: **"Add-ons"** → **"Secrets"**
   - Toggle ON for `GOOGLE_API_KEY`

---

## Step 3: Enable Internet Access

The notebook needs internet to install packages:

1. In notebook, go to **Settings** (right sidebar)
2. Find **"Internet"** option
3. Toggle it **ON**

---

## Step 4: Run the Notebook

1. Click **"Run All"** or run cells one by one
2. First cell installs dependencies (~1-2 minutes)
3. Second cell loads API key from secrets
4. Following cells demonstrate the system

---

## Step 5: Submit to Competition

1. Go to competition page:
   https://www.kaggle.com/competitions/agents-intensive-capstone-project

2. Click **"Submit"**

3. Submit your:
   - Kaggle notebook link
   - GitHub repo link (optional but recommended)
   - KAGGLE_WRITEUP.md content

4. **Deadline:** December 1, 2025, 11:59 AM PT

---

## Troubleshooting

### Issue: "Secret not found"
**Solution:** Make sure you:
- Added the secret with exact name: `GOOGLE_API_KEY`
- Enabled it in the notebook's Add-ons → Secrets

### Issue: "ModuleNotFoundError"
**Solution:**
- Make sure internet is enabled
- Re-run the first cell that installs packages

### Issue: "API key invalid"
**Solution:**
- Verify your API key at https://aistudio.google.com/apikey
- Make sure you copied the full key
- Re-add the secret in Kaggle

### Issue: Files not found
**Solution:**
- If using notebook method, make sure all source files are uploaded
- Consider creating a Kaggle dataset with all files

---

## Making Notebook Public

Before submission:

1. **Save notebook:** Ctrl+S or click "Save Version"
2. **Make public:**
   - Click "Share" (top right)
   - Select "Public"
   - Click "OK"

---

## Additional Tips

### For GitHub Submission:

1. Create public GitHub repo
2. Upload all project files
3. **Remove .env file** (contains your API key!)
4. Add README with setup instructions
5. Submit repo URL to Kaggle

### Adding Screenshots:

1. Take screenshots of your UI
2. Upload to notebook or GitHub
3. Include in KAGGLE_WRITEUP.md

### Demo Video (Optional, +10 points):

1. Record screen showing:
   - Running a research query
   - Showing validation/fact-checking
   - Downloading PDF report
2. Upload to YouTube/Loom
3. Add link to submission

---

## Verification Checklist

Before submitting, verify:

- ✅ Notebook runs without errors
- ✅ API key configured in secrets (not hardcoded)
- ✅ All capabilities demonstrated (Memory, Tools, Multi-Agent, Evaluation)
- ✅ KAGGLE_WRITEUP.md included
- ✅ Notebook is public
- ✅ Submitted before December 1, 2025

---

## Example Kaggle Secrets Configuration

```python
# This is automatically handled in the notebook
from kaggle_secrets import UserSecretsClient

user_secrets = UserSecretsClient()
api_key = user_secrets.get_secret("GOOGLE_API_KEY")
```

**Secret Name:** `GOOGLE_API_KEY`
**Secret Value:** Your actual Google Gemini API key

---

## Questions?

- Kaggle Discussion: https://www.kaggle.com/competitions/agents-intensive-capstone-project/discussion
- Google AI Studio: https://aistudio.google.com/
- Project Issues: Check QUICKSTART.md or README.md

Good luck! 🚀
