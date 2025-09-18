# Chrome DevTools Recorder Extension

## Overview
A Chrome extension that captures user actions (clicks, typing, scrolling, navigation) and allows replaying them through a Python script. This mimics the functionality of Chrome DevTools Recorder.

## Requirements

### Core Features
- Capture user interactions on web pages
- Store action traces in JSON format
- Download action traces for replay
- Replay actions using Python + Selenium
- Support for complex actions (click, type, scroll, navigate, drag)

### Technical Requirements
- Chrome Extension with Manifest V3
- Content script for action capture
- Popup UI for control and download
- Python replay script with Selenium WebDriver
- JSON-based action trace format

### Supported Actions
- Click (left, right, double-click)
- Type (text input, special keys)
- Scroll (vertical, horizontal)
- Navigate (URL changes)
- Drag and drop
- Hover
- Wait/delay

## Dependencies

### Chrome Extension
- Manifest V3
- Content Scripts API
- Storage API
- Downloads API

### Python Replay Script
- selenium
- json
- time
- argparse

## Technical Details

### Action Trace Format
```json
{
  "metadata": {
    "timestamp": "2024-01-01T00:00:00Z",
    "url": "https://example.com",
    "userAgent": "Chrome/...",
    "viewport": {"width": 1920, "height": 1080}
  },
  "actions": [
    {
      "type": "navigate",
      "url": "https://example.com",
      "timestamp": 1234567890
    },
    {
      "type": "click",
      "selector": "button#submit",
      "coordinates": {"x": 100, "y": 200},
      "timestamp": 1234567891
    }
  ]
}
```

### Architecture
- **Chrome Extension**: Captures DOM events and stores them
- **Content Script**: Injected into web pages to monitor interactions
- **Background Script**: Manages extension state and downloads
- **Python Script**: Replays actions using Selenium WebDriver

## Status
- [x] Project Setup
- [ ] Chrome Extension Development
- [ ] Action Capture Implementation
- [ ] Replay Script Development
- [ ] Testing and Validation

## Last Updated
Date: 2024-01-01
Updated By: Assistant
Changes: Initial project setup and documentation

