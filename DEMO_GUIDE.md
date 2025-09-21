# 🎬 PR Review Tool Demo Guide

## 📋 Pre-Demo Checklist

### 1. **Install Ollama and Mistral Model**
```bash
# Download and install Ollama from https://ollama.ai
# Then pull the Mistral model
ollama pull mistral
```

### 2. **Set Up GitHub Token**
```powershell
# Get a token from GitHub Settings > Developer settings > Personal access tokens
$env:GITHUB_TOKEN="your_github_token_here"
```

### 3. **Install Dependencies**
```bash
pip install -r requirements.txt
```

## 🚀 Step-by-Step Demo Instructions

### **Step 1: Test Your Setup**
```bash
python test_setup.py
```
This will verify:
- ✅ All imports work
- ✅ Ollama is running
- ✅ Mistral model is available
- ✅ GitHub token is set

### **Step 2: Start Ollama (if not running)**
```bash
ollama serve
```
Keep this terminal open - Ollama needs to be running.

### **Step 3: Start the Backend Server**
Open a **new terminal** and run:
```bash
python start_server.py
```
You should see:
```
INFO:     Uvicorn running on http://0.0.0.0:8001 (Press CTRL+C to quit)
INFO:     Application startup complete.
```

### **Step 4: Open the Frontend**
1. **Double-click `frontend.html`** or open it in your browser
2. You should see the beautiful multi-platform interface

### **Step 5: Test the Tool**

#### **Option A: Use the Frontend (Recommended for Demo)**
1. Select **GitHub** from the dropdown
2. Enter:
   - **Owner**: `microsoft`
   - **Repo**: `vscode`
   - **PR Number**: `12345` (or any real PR number)
3. Click **"Review Pull Request"**
4. Watch the magic happen! 🎉

#### **Option B: Use API Directly**
```bash
# Test the API
curl "http://localhost:8001/review_pr?server_type=github&owner=microsoft&repo=vscode&pr_number=12345"
```

### **Step 6: View Results**
The tool will show:
- 📊 **Quality Score** (0-100) with breakdown
- ⚠️ **Issues Found** with severity levels
- 🔍 **Detailed Code Issues** with suggestions
- 🤖 **AI Review** with comprehensive feedback
- 📁 **Files Changed** list

## 🎥 Recording Your Demo

### **Demo Script (5-7 minutes)**

#### **1. Introduction (30 seconds)**
- "I've built a comprehensive multi-platform PR review tool"
- "It supports GitHub, GitLab, and Bitbucket"
- "Uses AI-powered analysis with Ollama Mistral"

#### **2. Show the Features (2 minutes)**
- Open the frontend
- Show the multi-platform dropdown
- Explain the quality scoring system
- Show the beautiful UI

#### **3. Live Demo (3 minutes)**
- Select a real repository (e.g., Microsoft VSCode)
- Enter a real PR number
- Show the loading animation
- Walk through the results:
  - Quality score breakdown
  - Issues found
  - AI feedback
  - Code suggestions

#### **4. Technical Highlights (1 minute)**
- Show the API documentation: `http://localhost:8001/docs`
- Mention CI/CD integration capabilities
- Show configuration options

#### **5. Conclusion (30 seconds)**
- "This tool provides comprehensive code quality analysis"
- "Ready for production use with CI/CD integration"
- "Supports multiple git platforms with advanced features"

### **Recording Tips**
1. **Use OBS Studio** or **Bandicam** for screen recording
2. **Record at 1080p** for good quality
3. **Speak clearly** and explain what you're doing
4. **Show the terminal** where the server is running
5. **Highlight the quality scores** and issue breakdowns
6. **Keep it under 7 minutes** - focus on key features

## 🌐 Live URL Options

### **Option 1: Local Demo (Recommended)**
- Run locally as shown above
- Use `http://localhost:8001` for API
- Use `frontend.html` for the UI

### **Option 2: Deploy to Cloud (Optional)**
If you want a live URL, you can deploy to:
- **Heroku**: Free tier available
- **Railway**: Easy deployment
- **Render**: Free tier available

**Quick Heroku Deployment:**
```bash
# Install Heroku CLI
# Create Procfile
echo "web: uvicorn main:app --host 0.0.0.0 --port \$PORT" > Procfile

# Deploy
git init
git add .
git commit -m "Initial commit"
heroku create your-app-name
git push heroku main
```

## 🔧 Troubleshooting

### **Common Issues:**

1. **"Ollama not found"**
   - Install Ollama from https://ollama.ai
   - Run `ollama serve`

2. **"Mistral model not found"**
   - Run `ollama pull mistral`

3. **"GitHub token not set"**
   - Set `$env:GITHUB_TOKEN="your_token"`

4. **"Import errors"**
   - Run `pip install -r requirements.txt`

5. **"Server won't start"**
   - Check if port 8001 is free
   - Try `python start_server.py`

## 📊 Expected Demo Results

When you run the demo, you should see:

```json
{
  "quality_score": {
    "overall": 85.5,
    "structure": 90.0,
    "readability": 80.0,
    "security": 95.0,
    "performance": 75.0,
    "maintainability": 88.0
  },
  "issues_summary": {
    "total": 3,
    "critical": 0,
    "high": 1,
    "medium": 2,
    "low": 0
  },
  "llm_feedback": "## Comprehensive Code Review..."
}
```

## 🎯 Key Points to Highlight

1. **Multi-Platform Support** - Works with GitHub, GitLab, Bitbucket
2. **AI-Powered Analysis** - Uses Ollama Mistral for intelligent reviews
3. **Comprehensive Scoring** - 5 different quality metrics
4. **Issue Detection** - Automated bug and security vulnerability detection
5. **Beautiful UI** - Modern, responsive frontend
6. **CI/CD Ready** - Integration with popular CI/CD platforms
7. **Production Ready** - Comprehensive error handling and logging

## 🚀 Quick Start Commands

```bash
# 1. Test setup
python test_setup.py

# 2. Start Ollama (in one terminal)
ollama serve

# 3. Start server (in another terminal)
python start_server.py

# 4. Open frontend
# Double-click frontend.html

# 5. Test API
curl "http://localhost:8001/health"
```

**You're all set for an amazing demo! 🎉**
