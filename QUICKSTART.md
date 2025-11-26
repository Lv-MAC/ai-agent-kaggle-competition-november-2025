# 🚀 Quick Start Guide - Enterprise Research Assistant

## For Kaggle Judges / New Users

Follow these simple steps to run the project:

---

## ⚡ Quick Start (5 Minutes)

### Step 1: Prerequisites

Make sure you have:
- **Python 3.8+** installed ([Download here](https://www.python.org/downloads/))
- **Git** (optional, for cloning)
- **Google API Key** (get free at [Google AI Studio](https://makersuite.google.com/app/apikey))

---

### Step 2: Download the Project

**Option A - From GitHub:**
```bash
git clone https://github.com/YOUR_USERNAME/enterprise-research-assistant.git
cd enterprise-research-assistant
```

**Option B - From Downloaded ZIP:**
```bash
# Extract the ZIP file
cd kaggle-google-competition
```

**Option C - From Kaggle Dataset:**
```bash
# Download from Kaggle, then:
cd path/to/downloaded/folder
```

---

### Step 3: Install Dependencies

```bash
pip install -r requirements.txt
```

**This installs:**
- google-generativeai (Gemini API)
- streamlit (Web UI)
- pandas, numpy (Data analysis)
- reportlab (PDF generation)
- And other required packages

**Expected time:** 1-2 minutes

---

### Step 4: Configure API Key

Create a `.env` file in the project root:

```bash
# Copy the example file
cp .env.example .env
```

Then edit `.env` and add your Google API key:

```
GOOGLE_API_KEY=your_actual_api_key_here
```

**Get a free API key:**
1. Go to https://makersuite.google.com/app/apikey
2. Click "Create API Key"
3. Copy and paste into `.env` file

---

### Step 5: Run the Application

**Option A - Web UI (Recommended):**
```bash
streamlit run app.py
```

This will:
- Start the web server
- Automatically open your browser at http://localhost:8501
- Show the professional interface

**Option B - Command Line:**
```bash
python -m src.main
```

This will:
- Start interactive CLI mode
- Prompt you for queries
- Display results in terminal

---

## 📱 Using the Web UI

Once the app opens in your browser:

### 1. Enter a Research Query
Type your question in the text box, or click an example:
- "What are the key principles of quantum computing?"
- "What are the latest trends in AI agents?"

### 2. Choose Research Mode
In the sidebar, select:
- **Standard** - Fast LLM knowledge (recommended for testing)
- **Hybrid** - Adds confidence tags to claims
- **Advanced** - Full fact-checking validation

### 3. Click "Start Research"
Wait 10-30 seconds for processing

### 4. View Results
Click through the tabs:
- **📄 Summary** - Executive summary
- **🔬 Full Research** - Comprehensive findings
- **✅ Validation** - Confidence scores (if Advanced mode)
- **📥 Download** - PDF, JSON, Markdown exports

### 5. Download Reports
Go to Download tab and click:
- 📥 **Download PDF Report** (recommended)
- 📥 Download JSON Data
- 📥 Download Markdown

---

## 🧪 Quick Test

Run this to verify everything works:

### Test 1: Simple Query (30 seconds)
```
1. Open http://localhost:8501
2. Click "Quantum Computing Principles" example
3. Click "Start Research"
4. Wait for results
5. View Summary tab
6. Download PDF
```

**Expected result:** Comprehensive research report about quantum computing

### Test 2: Data Analysis (20 seconds)
```
1. Enter query: "Analyze this data: [45, 52, 67, 89, 34, 78, 91]"
2. Click "Start Research"
3. View results with statistics
```

**Expected result:** Mean, median, std deviation, analysis

### Test 3: Validation Mode (40 seconds)
```
1. Select "Advanced (With Validation)" mode
2. Enter any research query
3. Check Validation tab after results
4. See confidence score 0-100
```

**Expected result:** Confidence score and fact-checking report

---

## 🎯 All Features Demonstrated

After running the tests above, you've seen:

✅ **Multi-Agent System** - Coordinator delegating to Researcher, Analyzer, Summarizer
✅ **Tool Calling** - Gemini API, data analysis tools
✅ **Memory Management** - History sidebar shows past queries
✅ **Evaluation & Logging** - Metrics displayed, logs saved
✅ **Fact-Checking** - Validation tab shows confidence scoring
✅ **PDF Export** - Professional reports generated

---

## 📂 Project Structure

```
kaggle-google-competition/
├── app.py              ← Main entry point (Web UI)
├── src/
│   ├── agents/         ← 6 specialized agents
│   ├── tools/          ← Data analysis, code execution
│   └── utils/          ← Memory, evaluation, logging
├── requirements.txt    ← Dependencies
├── .env               ← Your API key (create this)
└── README.md          ← Full documentation
```

---

## 🛠️ Troubleshooting

### Issue: "Module not found"
**Solution:**
```bash
pip install -r requirements.txt
```

### Issue: "API key not valid"
**Solution:**
- Check `.env` file exists
- Verify API key is correct (no quotes needed)
- Get new key from https://makersuite.google.com/app/apikey

### Issue: "Port 8501 already in use"
**Solution:**
```bash
# Use different port
streamlit run app.py --server.port 8502
```

### Issue: Streamlit won't start
**Solution:**
```bash
# Uninstall and reinstall
pip uninstall streamlit
pip install streamlit
```

### Issue: Import errors
**Solution:**
```bash
# Install specific packages
pip install google-generativeai streamlit pandas numpy reportlab
```

---

## 💻 System Requirements

**Minimum:**
- Python 3.8+
- 2GB RAM
- Internet connection (for Gemini API)

**Recommended:**
- Python 3.10+
- 4GB RAM
- Modern browser (Chrome, Firefox, Edge)

---

## 📊 Performance Expectations

- **Startup time:** 5-10 seconds
- **Research query:** 10-30 seconds
- **Data analysis:** 5-15 seconds
- **PDF generation:** 2-5 seconds

---

## 🎥 For Video Demo

**30-Second Demo Script:**
1. Open app → "Professional interface loads"
2. Click example query → "Enter research topic"
3. Click Start Research → "Multi-agent system processes"
4. Show Summary tab → "Executive summary generated"
5. Show Validation tab → "85/100 confidence score"
6. Download PDF → "One-click export"

**Total demo time:** 30 seconds to 2 minutes

---

## 📞 Support

**Having issues?**
1. Check TROUBLESHOOTING section above
2. Review README.md for detailed docs
3. Check logs/ directory for error messages

**For Kaggle judges:**
- All features work out of the box
- No deployment needed (runs locally)
- Complete in under 5 minutes

---

## ✅ Verification Checklist

After setup, verify:
- [ ] Web UI opens at http://localhost:8501
- [ ] Example queries work
- [ ] Results appear in tabs
- [ ] PDF downloads successfully
- [ ] All 4 tabs are accessible
- [ ] Sidebar controls work

**If all checked ✓ - You're ready!**

---

## 🏆 For Kaggle Submission

**This project demonstrates:**
1. ✅ **Multi-Agent System** (6 agents with coordination)
2. ✅ **Tool Calling & APIs** (Gemini, data analysis)
3. ✅ **Sessions & Memory** (persistent storage)
4. ✅ **Observability** (logging, metrics, evaluation)
5. ✅ **Bonus:** Fact-checking, validation, professional UI

**Ready to impress judges!** 🎉

---

**Estimated setup time: 5 minutes**
**First research query: 30 seconds**
**Total time to test all features: 10 minutes**
