# Cross-Platform Action Agent

A universal web action agent that can execute goal-oriented tasks across multiple web UIs using LLM-powered instruction interpretation and browser automation.

## 🚀 Features

- **Natural Language Instructions**: Send commands in plain English
- **Cross-Platform Support**: Works with Gmail and Outlook web interfaces
- **LLM-Powered**: Uses Google's Gemini API for instruction interpretation
- **Browser Automation**: Playwright-based automation with fallback strategies
- **Error Recovery**: Intelligent error handling and retry mechanisms
- **Comprehensive Logging**: Structured logging for debugging and analysis
- **CLI Interface**: Easy-to-use command-line interface

## 🏗️ Architecture

### Core Components

1. **EmailAgent**: Main orchestrator that coordinates all components
2. **GeminiInstructionInterpreter**: Parses natural language using Gemini API
3. **PlaywrightAutomator**: Handles browser automation and UI interactions
4. **Provider Classes**: Gmail and Outlook-specific implementations
5. **Error Recovery**: Automatic fallback strategies and retry logic

### Design Patterns

- **Abstract Base Classes**: Extensible architecture for adding new providers
- **Strategy Pattern**: Different UI interaction strategies per provider
- **Factory Pattern**: Dynamic provider selection based on user input
- **Observer Pattern**: Comprehensive logging and monitoring

## 📦 Installation

1. **Clone the repository:**
   ```bash
   git clone <repository-url>
   cd cross-platform-agent
   ```

2. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

3. **Install Playwright browsers:**
   ```bash
   playwright install chromium
   ```

4. **Set up authentication:**

   a. **Cookie Files**: You need cookie files for authentication with Gmail and Outlook:
      - For Gmail: Create `mail.google.com.cookies.json`
      - For Outlook: Create `outlook.live.com.cookies.json`
      
      > To obtain cookie files:
      > 1. Log in to your email account in Chrome/Edge
      > 2. Use a cookie export extension (eg Expot cookies json file for puppeter) to save cookies for the domain
      > 3. Save the cookies in JSON format with the specified filenames
      > 4. Place the cookie files in the project root directory

5. **Set up environment variables:**
```
   ```bash
   cp .env.example .env
   # Edit .env and add your GEMINI_API_KEY
   ```

## 🔧 Configuration

Create a `.env` file with your configuration:

```bash
GEMINI_API_KEY=your_gemini_api_key_here
HEADLESS_MODE=true
BROWSER_TYPE=chromium
MAX_RETRIES=3
```

## 📖 Usage

### Basic Email Sending

```bash
# Send email via Gmail (requires mail.google.com.cookies.json)
python agent.py send-email "Send email to john@example.com about the meeting tomorrow" -p gmail

# Send email via Outlook (requires outlook.live.com.cookies.json)
python agent.py send-email "Email Alice saying the project is complete" -p outlook

# You can specify a custom cookie file location
python agent.py send-email "Send email to john@example.com" -p gmail --cookie-file /path/to/cookies.json

# Dry run (parse only, don't execute)
python agent.py send-email "Send email to team@company.com saying Thanks for the hard work" -p gmail --dry-run
```

### Test Connectivity

```bash
# Test specific provider
python agent.py test-connectivity -p gmail

# Test all providers
python agent.py test-connectivity -p all
```

### Other Commands

```bash
# List supported providers
python agent.py providers

# View recent logs
python agent.py logs

# Show example commands
python agent.py examples
```

## 🤖 How It Works

1. **Instruction Parsing**: The Gemini LLM extracts structured data (recipient, subject, body) from natural language
2. **Provider Selection**: The system selects the appropriate email provider (Gmail/Outlook)
3. **Action Generation**: Provider-specific UI steps are generated based on the parsed instruction
4. **Browser Automation**: Playwright executes the steps with error recovery and fallback selectors
5. **Result Reporting**: Success/failure status with detailed execution logs

## 🔍 Example Workflow

```
Input: "Send email to alice@company.com saying the meeting is moved to 3pm"

1. LLM Parsing:
   - recipient: "alice@company.com"
   - subject: "Meeting Update"  (inferred)
   - body: "The meeting is moved to 3pm"

2. Gmail Steps Generated:
   - Navigate to Gmail
   - Click compose button
   - Fill recipient field
   - Fill subject field  
   - Fill body field
   - Click send button

3. Browser Execution:
   - Load authentication cookies from file
   - Launch Playwright browser
   - Execute each step with fallback selectors
   - Handle errors with retry logic

## 🔐 Authentication

The agent uses cookie-based authentication to access email services. This is more secure and reliable than password-based login.

### Cookie File Requirements

1. **Gmail**: 
   - File name: `mail.google.com.cookies.json`
   - Must contain valid Gmail session cookies
   - Export after logging into Gmail in Chrome/Edge

2. **Outlook**:
   - File name: `outlook.live.com.cookies.json`
   - Must contain valid Outlook Web session cookies
   - Export after logging into Outlook in Chrome/Edge

### Obtaining Cookie Files

1. Install a cookie export extension in Chrome/Edge (e.g., "Export cookies JSON")
2. Log in to your email account (Gmail/Outlook)
3. Use the extension to export cookies for the specific domain
4. Save the file with the correct name in the project root
5. Cookie files contain sensitive data - keep them secure and don't share
   - Take screenshots for debugging

4. Result:
   - Success/failure status
   - Execution summary
   - Log files and screenshots
```

## 🛠️ Provider Architecture

Each email provider implements the `UIProvider` interface:

```python
class UIProvider(ABC):
    async def authenticate(self, credentials: Dict[str, str]) -> bool
    async def generate_action_steps(self, instruction_data: Dict[str, Any]) -> List[ActionStep]
    async def get_dom_selectors(self) -> Dict[str, str]
```

### Adding New Providers

1. Create a new provider class inheriting from `UIProvider`
2. Implement the required methods with provider-specific DOM selectors
3. Add fallback selectors for UI variations
4. Register the provider in `EmailAgent`

## 🚨 Error Handling

The system includes multiple levels of error recovery:

- **Fallback Selectors**: Alternative DOM selectors for UI changes
- **Retry Logic**: Automatic retries with exponential backoff
- **Error Classification**: Different recovery strategies per error type
- **Screenshot Capture**: Visual debugging for failed steps
- **Graceful Degradation**: Continue execution when non-critical steps fail

## 📊 Logging and Monitoring

- **Structured Logs**: JSON format for analysis
- **Multiple Log Levels**: Debug, Info, Warning, Error
- **Execution Tracking**: Step-by-step execution logs
- **Performance Metrics**: Success rates and timing data
- **Screenshot Archives**: Visual record of automation runs

## 🧪 Testing

```bash
# Test instruction parsing
python agent.py send-email "test instruction" -p gmail --dry-run

# Test provider connectivity
python agent.py test-connectivity -p all

# Run with debug output
python agent.py send-email "test" -p gmail --debug
```

## 🔒 Security Considerations

- **No Credential Storage**: Authentication relies on browser sessions
- **Sandboxed Execution**: Browser runs in isolated environment
- **API Key Protection**: Gemini API key stored in environment variables
- **Local-Only**: All automation runs locally on user's machine

## 🚧 Limitations

- **Authentication**: Requires manual login to email providers
- **UI Changes**: May need selector updates when providers update their UI
- **Rate Limiting**: Subject to provider rate limits
- **Browser Dependencies**: Requires Playwright browser installation

## 🛣️ Future Enhancements

- **Vision-Based UI Understanding**: Screenshot analysis for dynamic UI adaptation
- **Additional Providers**: Support for more email services
- **Advanced Actions**: Meeting scheduling, document uploads
- **Web API Integration**: Direct API calls where available
- **Mobile Interface Support**: Cross-platform mobile automation

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Implement your changes with tests
4. Update documentation
5. Submit a pull request

## 📄 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 🙋 Support

For issues and questions:
- Check the logs: `python agent.py logs`
- Run connectivity tests: `python agent.py test-connectivity`
- Enable debug mode: `--debug` flag
- Review example commands: `python agent.py examples`

---

**Note**: This is a prototype implementation designed for educational and research purposes. Use responsibly and in accordance with email provider terms of service.
