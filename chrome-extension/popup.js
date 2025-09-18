// Popup script for Chrome DevTools Recorder
document.addEventListener('DOMContentLoaded', async () => {
  const recordBtn = document.getElementById('recordBtn');
  const stopBtn = document.getElementById('stopBtn');
  const downloadBtn = document.getElementById('downloadBtn');
  const status = document.getElementById('status');
  const actionCount = document.getElementById('actionCount');

  // Get current recording state
  const result = await chrome.storage.local.get(['isRecording', 'actionCount']);
  const isRecording = result.isRecording || false;
  const count = result.actionCount || 0;

  updateUI(isRecording, count);

  // Record button click handler
  recordBtn.addEventListener('click', async () => {
    try {
      // Start recording on current tab
      const [tab] = await chrome.tabs.query({ active: true, currentWindow: true });
      
      await chrome.storage.local.set({ 
        isRecording: true, 
        actionCount: 0,
        actions: [],
        startTime: Date.now()
      });

      // Send message to content script to start recording
      await chrome.tabs.sendMessage(tab.id, { action: 'startRecording' });
      
      updateUI(true, 0);
      
      // Close popup after starting recording
      window.close();
    } catch (error) {
      console.error('Error starting recording:', error);
      status.textContent = 'Error starting recording';
    }
  });

  // Stop button click handler
  stopBtn.addEventListener('click', async () => {
    try {
      const [tab] = await chrome.tabs.query({ active: true, currentWindow: true });
      
      await chrome.storage.local.set({ isRecording: false });
      
      // Send message to content script to stop recording
      await chrome.tabs.sendMessage(tab.id, { action: 'stopRecording' });
      
      updateUI(false, count);
    } catch (error) {
      console.error('Error stopping recording:', error);
      status.textContent = 'Error stopping recording';
    }
  });

  // Download button click handler
  downloadBtn.addEventListener('click', async () => {
    try {
      const result = await chrome.storage.local.get(['actions', 'startTime']);
      const actions = result.actions || [];
      const startTime = result.startTime || Date.now();

      if (actions.length === 0) {
        status.textContent = 'No actions to download';
        return;
      }

      // Create action trace object
      const actionTrace = {
        metadata: {
          timestamp: new Date().toISOString(),
          startTime: startTime,
          endTime: Date.now(),
          duration: Date.now() - startTime,
          actionCount: actions.length,
          userAgent: navigator.userAgent,
          version: '1.0.0'
        },
        actions: actions
      };

      // Download as JSON file
      const blob = new Blob([JSON.stringify(actionTrace, null, 2)], { 
        type: 'application/json' 
      });
      const url = URL.createObjectURL(blob);
      
      const filename = `action-trace-${new Date().toISOString().slice(0, 19).replace(/:/g, '-')}.json`;
      
      await chrome.downloads.download({
        url: url,
        filename: filename,
        saveAs: true
      });

      status.textContent = 'Downloaded successfully!';
      
      // Clean up
      setTimeout(() => URL.revokeObjectURL(url), 1000);
    } catch (error) {
      console.error('Error downloading action trace:', error);
      status.textContent = 'Error downloading';
    }
  });

  // Listen for storage changes to update UI
  chrome.storage.onChanged.addListener((changes, namespace) => {
    if (namespace === 'local') {
      if (changes.isRecording) {
        updateUI(changes.isRecording.newValue, count);
      }
      if (changes.actionCount) {
        actionCount.textContent = changes.actionCount.newValue;
      }
    }
  });

  function updateUI(recording, count) {
    if (recording) {
      status.textContent = '🔴 Recording...';
      status.className = 'status recording';
      recordBtn.disabled = true;
      stopBtn.disabled = false;
      downloadBtn.disabled = true;
    } else {
      status.textContent = count > 0 ? 'Ready to record' : 'Ready to record';
      status.className = 'status stopped';
      recordBtn.disabled = false;
      stopBtn.disabled = true;
      downloadBtn.disabled = count === 0;
    }
    actionCount.textContent = count;
  }
});

