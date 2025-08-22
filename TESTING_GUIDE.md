# 🧪 Testing Guide for Cross-Platform Agent

## ✅ **Current Status: READY TO TEST!**

Your environment is now set up with all dependencies installed. Here's how to test the system:

## 🚀 **Phase 1: Test Architecture (No API Key Needed)**

### 1. **Run the Architecture Demo**
```bash
python3 demo.py
```
✅ **Expected**: Full demonstration showing how the system works across Gmail and Outlook

### 2. **Test CLI Commands**
```bash
# List supported providers
python3 agent.py providers

# Show example commands
python3 agent.py examples

# View help
python3 agent.py --help
```

## 🔑 **Phase 2: Get Gemini API Key**

1. **Visit Google AI Studio**: https://aistudio.google.com/
2. **Create API Key**: Click "Get API key" → "Create API key in new project"
3. **Add to environment**:
   ```bash
   # Edit the .env file
   nano .env
   
   # Replace this line:
   GEMINI_API_KEY=your_gemini_api_key_here
   
   # With your actual key:
   GEMINI_API_KEY=AIzaSy...your_actual_key_here
   ```

## 🧪 **Phase 3: Test Instruction Parsing (API Key Required)**

### 1. **Dry Run Tests (Parse Only - Safe)**
```bash
# Test Gmail instruction parsing
python3 agent.py send-email "Send email to john@example.com about the meeting tomorrow" -p gmail --dry-run

# Test Outlook instruction parsing
python3 agent.py send-email "Email Alice saying the project is complete" -p outlook --dry-run

# Test complex instruction
python3 agent.py send-email "Send email to team@company.com with subject Project Update saying Thanks for the hard work" -p gmail --dry-run
```

✅ **Expected Output**:
```
🚀 Starting email automation...
   Instruction: Send email to john@example.com about the meeting tomorrow
   Provider: gmail
   Mode: Dry run

📧 Parsed Email Data:
   Recipient: john@example.com
   Subject: Meeting Update
   Body: The meeting is moved to tomorrow

📋 Generated 7 Steps:
   1. Navigate to Gmail
   2. Wait for Gmail to load
   3. Click compose button
   4. Fill recipient: john@example.com
   5. Fill subject: Meeting Update
   6. Fill message body
   7. Send email
```

## 🌐 **Phase 4: Test Connectivity (API Key Required)**

### 1. **Test Provider Connectivity**
```bash
# Test Gmail connectivity
python3 agent.py test-connectivity -p gmail

# Test Outlook connectivity 
python3 agent.py test-connectivity -p outlook

# Test all providers
python3 agent.py test-connectivity -p all
```

✅ **Expected**: Browser will launch, navigate to email providers, take screenshots

## ⚠️ **Phase 5: Live Email Testing (Requires Authentication)**

**IMPORTANT**: For live email testing, you need to be logged into Gmail/Outlook in your browser first.

### 1. **Test with Browser Visible (Recommended for First Test)**
```bash
# Run with visible browser for debugging
python3 agent.py send-email "Send test email to yourself@example.com saying Hello World" -p gmail --no-headless
```

### 2. **Test with Headless Browser**
```bash
# Run in background (headless mode)
python3 agent.py send-email "Send email to test@example.com saying Test message" -p gmail
```

## 📊 **Phase 6: Check Results & Logs**

### 1. **View Execution Logs**
```bash
# View recent logs
python3 agent.py logs

# View structured logs (JSON format)
python3 agent.py logs --format json
```

### 2. **Check Screenshots**
```bash
# Screenshots are saved in:
ls screenshots/

# Logs are saved in:
ls logs/
```

## 🐛 **Troubleshooting**

### **Common Issues & Solutions**

1. **"GEMINI_API_KEY is required"**
   - ✅ **Solution**: Add your API key to `.env` file

2. **"Failed to navigate" or timeout errors**
   - ✅ **Solution**: Run with `--no-headless` to see what's happening
   - ✅ **Solution**: Make sure you're logged into Gmail/Outlook in your browser

3. **Element not found errors**
   - ✅ **Expected**: The system will try fallback selectors automatically
   - ✅ **Check**: Screenshots in `screenshots/` folder for debugging

4. **Browser automation blocked**
   - ✅ **Solution**: Some email providers may block automation
   - ✅ **Workaround**: Use `--dry-run` mode to test instruction parsing

### **Debug Mode**
```bash
# Enable detailed debug output
python3 agent.py send-email "test instruction" -p gmail --debug --no-headless
```

## 🎯 **Testing Scenarios**

### **Recommended Test Cases**

1. **Basic Email**:
   ```bash
   python3 agent.py send-email "Send email to test@example.com saying Hello" -p gmail --dry-run
   ```

2. **Meeting Email**:
   ```bash
   python3 agent.py send-email "Email john@company.com about the meeting tomorrow at 3pm" -p outlook --dry-run
   ```

3. **Project Update**:
   ```bash
   python3 agent.py send-email "Send email to team@company.com with subject Project Complete saying The project is finished" -p gmail --dry-run
   ```

4. **Complex Instruction**:
   ```bash
   python3 agent.py send-email "Email the client alice@client.com about the delayed deadline explaining we need 2 more days" -p outlook --dry-run
   ```

## 📈 **Expected Results**

- ✅ **Instruction Parsing**: Natural language → structured email data
- ✅ **Provider Adaptation**: Different steps for Gmail (7) vs Outlook (9)
- ✅ **Error Recovery**: Fallback selectors and retry logic
- ✅ **Comprehensive Logging**: Step-by-step execution tracking
- ✅ **Screenshot Capture**: Visual debugging information

## 🎉 **Success Indicators**

1. **Architecture Demo Runs** ✅ (Already working!)
2. **Instruction Parsing Works** (Requires API key)
3. **Browser Launches** (test-connectivity command)
4. **Screenshots Generated** (Visual confirmation)
5. **Logs Show Detailed Steps** (Execution tracking)

---

## 📞 **Next Steps**

1. **Get your Gemini API key** from Google AI Studio
2. **Start with dry-run tests** to verify instruction parsing
3. **Test connectivity** to see browser automation
4. **Try live email sending** (with authentication)
5. **Explore logs and screenshots** for debugging

**Your system is now ready for comprehensive testing!** 🚀
