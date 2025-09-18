// Background script for Chrome DevTools Recorder
chrome.runtime.onInstalled.addListener(() => {
  console.log('Chrome DevTools Recorder extension installed');
  
  // Initialize storage
  chrome.storage.local.set({
    isRecording: false,
    actionCount: 0,
    actions: []
  });
});

// Handle tab updates (navigation)
chrome.tabs.onUpdated.addListener((tabId, changeInfo, tab) => {
  if (changeInfo.status === 'complete' && tab.url) {
    // Check if recording is active
    chrome.storage.local.get(['isRecording'], (result) => {
      if (result.isRecording) {
        // Send navigation event to content script
        chrome.tabs.sendMessage(tabId, {
          action: 'navigate',
          url: tab.url
        }).catch(() => {
          // Ignore errors if content script isn't ready
        });
      }
    });
  }
});

// Handle tab activation
chrome.tabs.onActivated.addListener((activeInfo) => {
  chrome.storage.local.get(['isRecording'], (result) => {
    if (result.isRecording) {
      // Update recording state for new active tab
      chrome.tabs.sendMessage(activeInfo.tabId, {
        action: 'updateRecordingState',
        isRecording: true
      }).catch(() => {
        // Ignore errors if content script isn't ready
      });
    }
  });
});

// Handle extension icon click
chrome.action.onClicked.addListener((tab) => {
  // This will open the popup, handled by manifest action
});

// Listen for messages from content scripts
chrome.runtime.onMessage.addListener((request, sender, sendResponse) => {
  if (request.action === 'updateActionCount') {
    chrome.storage.local.set({ actionCount: request.count });
  } else if (request.action === 'addAction') {
    chrome.storage.local.get(['actions'], (result) => {
      const actions = result.actions || [];
      actions.push(request.actionData);
      chrome.storage.local.set({ actions: actions });
    });
  }
});

// Handle storage changes
chrome.storage.onChanged.addListener((changes, namespace) => {
  if (namespace === 'local') {
    if (changes.isRecording) {
      // Update badge text
      const badgeText = changes.isRecording.newValue ? 'REC' : '';
      chrome.action.setBadgeText({ text: badgeText });
      chrome.action.setBadgeBackgroundColor({ color: '#ff3b30' });
    }
  }
});

