# 🎬 Chrome DevTools Recorder Extension

A comprehensive Chrome extension that captures user actions and replays them using Python + Selenium, mimicking the functionality of Chrome DevTools Recorder.

## ✨ Features

### Chrome Extension
- **🎯 Action Capture**: Records clicks, typing, scrolling, navigation, and drag operations
- **🎨 Beautiful UI**: Modern popup interface with recording status and controls
- **📱 Responsive Design**: Works across different screen sizes and websites
- **💾 Download Support**: Export action traces as JSON files
- **🔍 Smart Selectors**: Generates robust CSS selectors for reliable replay

### Python Replay Script
- **🚀 Selenium Integration**: Uses Chrome WebDriver for accurate replay
- **🛡️ Error Handling**: Comprehensive error handling and retry logic
- **📊 Detailed Logging**: Complete action execution logs and results
- **⚡ Performance Options**: Headless mode and configurable delays
- **🎛️ Multiple Strategies**: Fallback selector strategies for robustness

## 🏗️ Architecture

```
┌─────────────────┐    ┌──────────────────┐    ┌─────────────────┐
│   Chrome        │    │   Action         │    │   Python        │
│   Extension     │───▶│   Trace          │───▶│   Replay        │
│                 │    │   (JSON)         │    │   Script        │
└─────────────────┘    └──────────────────┘    └─────────────────┘
```

### Components

1. **Chrome Extension** (`chrome-extension/`)
   - `manifest.json` - Extension configuration
   - `popup.html/js` - User interface
   - `content.js` - Action capture logic
   - `background.js` - Extension state management

2. **Python Replay Script** (`replay.py`)
   - Action parsing and execution
   - Selenium WebDriver integration
   - Error handling and logging
   - Multiple selector strategies

3. **Action Trace Format** (`action_trace.json`)
   - JSON-based action storage
   - Metadata and timing information
   - Element context and coordinates

## 🚀 Quick Start

### Installation

1. **Install Chrome Extension**:
   ```bash
   # Load the extension in Chrome
   # Go to chrome://extensions/
   # Enable Developer mode
   # Click "Load unpacked" and select chrome-extension folder
   ```

2. **Install Python Dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

### Usage

1. **Record Actions**:
   - Click the extension icon
   - Click "🔴 Record"
   - Perform actions on any website
   - Click "⏹️ Stop" and download the trace

2. **Replay Actions**:
   ```bash
   # Basic replay
   python replay.py action_trace.json
   
   # Headless mode
   python replay.py action_trace.json --headless
   
   # Slow mode with detailed logging
   python replay.py action_trace.json --slow --output results.json
   ```

## 📋 Supported Actions

| Action Type | Description | Selector Strategy |
|-------------|-------------|-------------------|
| `click` | Left mouse click | ID, class, CSS, XPath, text |
| `doubleClick` | Double click | Element-based |
| `rightClick` | Right click | Element-based |
| `drag` | Drag and drop | Coordinate-based |
| `input` | Text input | Form element selectors |
| `keyDown/Up` | Keyboard events | Active element |
| `scroll` | Page scrolling | Coordinate-based |
| `navigate` | URL navigation | Direct URL |

## 🎯 ChatGPT Recording Example

The included `action_trace.json` demonstrates a ChatGPT interaction:

1. Navigate to https://chatgpt.com
2. Click login button
3. Enter email address
4. Submit login form
5. Type a message in the chat

## 🔧 Technical Implementation

### Selector Generation Strategy

The extension uses a multi-strategy approach for robust element identification:

1. **ID Selectors**: `#elementId`
2. **Class Selectors**: `.className`
3. **Attribute Selectors**: `[data-testid="value"]`
4. **Text Selectors**: `text="Button Text"`
5. **CSS Path**: `div > button:nth-of-type(2)`
6. **Coordinate Fallback**: `{x: 100, y: 200}`

### Action Capture

```javascript
// Example action capture
{
  "type": "click",
  "selector": "button[data-testid='submit']",
  "coordinates": {"x": 960, "y": 540},
  "timestamp": 1704110400000,
  "url": "https://example.com",
  "element": {
    "tagName": "BUTTON",
    "textContent": "Submit"
  }
}
```

### Replay Execution

```python
# Example replay execution
def handle_click(self, action):
    selector = action.get('selector')
    element = self.find_element_by_selector(selector)
    if element:
        element.click()
        return True
    return False
```

## 🛠️ Development

### Extension Development
- Modify files in `chrome-extension/`
- Reload extension in `chrome://extensions/`
- Check browser console for debugging

### Replay Script Development
- Add new action types in `execute_action()`
- Implement new selector strategies
- Test with various websites

## 📊 Performance & Reliability

### Robustness Features
- **Multiple Selector Strategies**: Fallback mechanisms for element finding
- **Error Handling**: Comprehensive exception handling and logging
- **Retry Logic**: Automatic retries for failed actions
- **Throttling**: Prevents excessive rapid-fire events

### Performance Optimizations
- **Action Throttling**: Minimum 50ms between actions
- **Efficient Selectors**: Prioritizes unique, stable selectors
- **Headless Mode**: Faster execution without UI rendering
- **Chrome Optimizations**: Disabled unnecessary features for speed

## 🔍 Tradeoffs & Design Decisions

### Robustness vs Generalizability

**Robust Approach (Chosen)**:
- ✅ Uses multiple selector strategies
- ✅ Includes coordinate fallbacks
- ✅ Captures element context
- ❌ More complex implementation
- ❌ Larger action trace files

**Simple Approach**:
- ✅ Easy to implement
- ✅ Small file sizes
- ❌ Fragile to DOM changes
- ❌ Limited cross-site compatibility

### Selector Strategy Priority

1. **ID selectors** - Most reliable, unique identifiers
2. **Data attributes** - Test-friendly, stable selectors
3. **Class selectors** - Common but may change
4. **Text content** - Human-readable but fragile
5. **CSS path** - Comprehensive but complex
6. **Coordinates** - Last resort, viewport-dependent

## 📁 Project Structure

```
take-home/
├── chrome-extension/          # Chrome extension files
│   ├── manifest.json         # Extension configuration
│   ├── popup.html           # Extension popup UI
│   ├── popup.js             # Popup functionality
│   ├── content.js           # Action capture logic
│   ├── background.js        # Background service worker
│   └── icons/               # Extension icons
├── documentation/            # Project documentation
│   ├── prd/                 # Product requirements
│   └── tasks/               # Task tracking
├── action_trace.json        # Sample ChatGPT interaction
├── replay.py                # Python replay script
├── requirements.txt         # Python dependencies
├── INSTALLATION.md          # Setup instructions
└── README.md               # This file
```

## 🎉 Next Steps

To complete the interview requirements:

1. **Install the extension** following `INSTALLATION.md`
2. **Record a ChatGPT interaction**:
   - Navigate to https://chatgpt.com
   - Perform a multi-round conversation
   - Use Search mode for at least one query
3. **Test the replay** using the generated action trace

## 🤝 Contributing

This project demonstrates modern web automation techniques using:
- Chrome Extension APIs (Manifest V3)
- Selenium WebDriver
- JavaScript event handling
- Python automation scripting

Feel free to extend the functionality with additional action types or improved selector strategies! 
