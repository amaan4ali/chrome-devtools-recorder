# Chrome DevTools Recorder - Installation Guide

## Prerequisites

- Chrome browser (version 88+)
- Python 3.8+
- ChromeDriver (for replay functionality)

## Installation Steps

### 1. Install Chrome Extension

1. Open Chrome and navigate to `chrome://extensions/`
2. Enable "Developer mode" in the top right corner
3. Click "Load unpacked" and select the `chrome-extension` folder
4. The extension should now appear in your extensions list

### 2. Install Python Dependencies

```bash
pip install -r requirements.txt
```

### 3. Install ChromeDriver

#### Option A: Automatic (Recommended)
The replay script will automatically download ChromeDriver using webdriver-manager.

#### Option B: Manual
1. Download ChromeDriver from https://chromedriver.chromium.org/
2. Make sure the version matches your Chrome browser version
3. Add ChromeDriver to your PATH

## Usage

### Recording Actions

1. Click the extension icon in your Chrome toolbar
2. Click "🔴 Record" to start recording
3. Perform your actions on the webpage
4. Click "⏹️ Stop" to stop recording
5. Click "📥 Download Action Trace" to save the recorded actions

### Replaying Actions

```bash
# Basic replay
python replay.py action_trace.json

# Headless mode (no browser window)
python replay.py action_trace.json --headless

# Slow mode (longer delays between actions)
python replay.py action_trace.json --slow

# Save results to file
python replay.py action_trace.json --output results.json
```

## Troubleshooting

### Extension Issues
- Make sure the extension is enabled in `chrome://extensions/`
- Refresh the page if actions aren't being captured
- Check the browser console for any errors

### Replay Issues
- Ensure ChromeDriver is compatible with your Chrome version
- Try running in non-headless mode first to see what's happening
- Check the `replay.log` file for detailed error information

### Common Problems
- **Element not found**: The page structure may have changed
- **Permission denied**: Make sure the extension has necessary permissions
- **ChromeDriver issues**: Update ChromeDriver to match your Chrome version

## Supported Actions

- ✅ Click (left, right, double-click)
- ✅ Type/Input text
- ✅ Scroll (vertical, horizontal)
- ✅ Navigate to URLs
- ✅ Drag and drop
- ✅ Keyboard shortcuts
- ✅ Wait/delay

## Action Trace Format

The extension saves actions in JSON format with the following structure:

```json
{
  "metadata": {
    "timestamp": "2024-01-01T12:00:00Z",
    "actionCount": 5,
    "userAgent": "...",
    "version": "1.0.0"
  },
  "actions": [
    {
      "type": "click",
      "selector": "button#submit",
      "coordinates": {"x": 100, "y": 200},
      "timestamp": 1704110400000,
      "url": "https://example.com"
    }
  ]
}
```

## Development

### Extension Development
- Modify files in the `chrome-extension` folder
- Reload the extension in `chrome://extensions/` after changes
- Check the browser console for debugging information

### Replay Script Development
- Modify `replay.py` for additional action types
- Add new selector strategies in `find_element_by_selector()`
- Test with various websites and action sequences
