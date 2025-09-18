// Content script for capturing user actions
class ActionRecorder {
  constructor() {
    this.isRecording = false;
    this.actions = [];
    this.startTime = null;
    this.lastActionTime = 0;
    this.minActionInterval = 50; // Minimum 50ms between actions
    
    this.init();
  }

  init() {
    // Listen for messages from popup
    chrome.runtime.onMessage.addListener((request, sender, sendResponse) => {
      if (request.action === 'startRecording') {
        this.startRecording();
        sendResponse({ success: true });
      } else if (request.action === 'stopRecording') {
        this.stopRecording();
        sendResponse({ success: true });
      }
    });

    // Check if recording should be active
    chrome.storage.local.get(['isRecording'], (result) => {
      if (result.isRecording) {
        this.startRecording();
      }
    });
  }

  startRecording() {
    if (this.isRecording) return;
    
    this.isRecording = true;
    this.actions = [];
    this.startTime = Date.now();
    
    // Add initial navigation action
    this.addAction({
      type: 'navigate',
      url: window.location.href,
      timestamp: this.startTime
    });

    // Add event listeners
    this.addEventListeners();
    
    console.log('🎬 Action recording started');
  }

  stopRecording() {
    if (!this.isRecording) return;
    
    this.isRecording = false;
    this.removeEventListeners();
    
    // Save actions to storage
    chrome.storage.local.set({
      actions: this.actions,
      actionCount: this.actions.length,
      isRecording: false
    });
    
    console.log('⏹️ Action recording stopped. Total actions:', this.actions.length);
  }

  addEventListeners() {
    // Mouse events
    document.addEventListener('click', this.handleClick.bind(this), true);
    document.addEventListener('dblclick', this.handleDoubleClick.bind(this), true);
    document.addEventListener('contextmenu', this.handleRightClick.bind(this), true);
    document.addEventListener('mousedown', this.handleMouseDown.bind(this), true);
    document.addEventListener('mouseup', this.handleMouseUp.bind(this), true);
    
    // Keyboard events
    document.addEventListener('keydown', this.handleKeyDown.bind(this), true);
    document.addEventListener('keyup', this.handleKeyUp.bind(this), true);
    document.addEventListener('input', this.handleInput.bind(this), true);
    
    // Scroll events
    window.addEventListener('scroll', this.handleScroll.bind(this), true);
    
    // Navigation events
    window.addEventListener('beforeunload', this.handleBeforeUnload.bind(this));
    window.addEventListener('popstate', this.handlePopState.bind(this));
  }

  removeEventListeners() {
    document.removeEventListener('click', this.handleClick.bind(this), true);
    document.removeEventListener('dblclick', this.handleDoubleClick.bind(this), true);
    document.removeEventListener('contextmenu', this.handleRightClick.bind(this), true);
    document.removeEventListener('mousedown', this.handleMouseDown.bind(this), true);
    document.removeEventListener('mouseup', this.handleMouseUp.bind(this), true);
    
    document.removeEventListener('keydown', this.handleKeyDown.bind(this), true);
    document.removeEventListener('keyup', this.handleKeyUp.bind(this), true);
    document.removeEventListener('input', this.handleInput.bind(this), true);
    
    window.removeEventListener('scroll', this.handleScroll.bind(this), true);
    window.removeEventListener('beforeunload', this.handleBeforeUnload.bind(this));
    window.removeEventListener('popstate', this.handlePopState.bind(this));
  }

  addAction(actionData) {
    const now = Date.now();
    
    // Throttle actions to avoid too many rapid events
    if (now - this.lastActionTime < this.minActionInterval) {
      return;
    }
    
    const action = {
      ...actionData,
      timestamp: now,
      url: window.location.href,
      viewport: {
        width: window.innerWidth,
        height: window.innerHeight
      }
    };
    
    this.actions.push(action);
    this.lastActionTime = now;
    
    // Update storage with current action count
    chrome.storage.local.set({ actionCount: this.actions.length });
  }

  generateSelector(element) {
    if (!element || element === document) return null;
    
    // Try different selector strategies
    const strategies = [
      () => this.getIdSelector(element),
      () => this.getClassSelector(element),
      () => this.getAttributeSelector(element),
      () => this.getTextSelector(element),
      () => this.getPositionSelector(element),
      () => this.getPathSelector(element)
    ];
    
    for (const strategy of strategies) {
      const selector = strategy();
      if (selector && this.isUniqueSelector(selector)) {
        return selector;
      }
    }
    
    return this.getPathSelector(element); // Fallback to full path
  }

  getIdSelector(element) {
    if (element.id) {
      return `#${element.id}`;
    }
    return null;
  }

  getClassSelector(element) {
    if (element.className && typeof element.className === 'string') {
      const classes = element.className.trim().split(/\s+/);
      if (classes.length > 0) {
        return `.${classes.join('.')}`;
      }
    }
    return null;
  }

  getAttributeSelector(element) {
    const attributes = ['data-testid', 'data-test', 'name', 'type', 'role'];
    
    for (const attr of attributes) {
      const value = element.getAttribute(attr);
      if (value) {
        return `[${attr}="${value}"]`;
      }
    }
    return null;
  }

  getTextSelector(element) {
    const text = element.textContent?.trim();
    if (text && text.length > 0 && text.length < 50) {
      return `text="${text}"`;
    }
    return null;
  }

  getPositionSelector(element) {
    const rect = element.getBoundingClientRect();
    return {
      x: Math.round(rect.left + rect.width / 2),
      y: Math.round(rect.top + rect.height / 2)
    };
  }

  getPathSelector(element) {
    const path = [];
    let current = element;
    
    while (current && current !== document.body) {
      let selector = current.tagName.toLowerCase();
      
      if (current.id) {
        selector += `#${current.id}`;
        path.unshift(selector);
        break;
      } else {
        let sibling = current;
        let nth = 1;
        while (sibling = sibling.previousElementSibling) {
          if (sibling.tagName === current.tagName) nth++;
        }
        if (nth !== 1) selector += `:nth-of-type(${nth})`;
      }
      
      path.unshift(selector);
      current = current.parentElement;
    }
    
    return path.join(' > ');
  }

  isUniqueSelector(selector) {
    try {
      const elements = document.querySelectorAll(selector);
      return elements.length === 1;
    } catch (e) {
      return false;
    }
  }

  // Event handlers
  handleClick(event) {
    if (!this.isRecording) return;
    
    const selector = this.generateSelector(event.target);
    const coordinates = this.getPositionSelector(event.target);
    
    this.addAction({
      type: 'click',
      selector: selector,
      coordinates: coordinates,
      button: event.button,
      element: {
        tagName: event.target.tagName,
        textContent: event.target.textContent?.slice(0, 100)
      }
    });
  }

  handleDoubleClick(event) {
    if (!this.isRecording) return;
    
    const selector = this.generateSelector(event.target);
    const coordinates = this.getPositionSelector(event.target);
    
    this.addAction({
      type: 'doubleClick',
      selector: selector,
      coordinates: coordinates,
      element: {
        tagName: event.target.tagName,
        textContent: event.target.textContent?.slice(0, 100)
      }
    });
  }

  handleRightClick(event) {
    if (!this.isRecording) return;
    
    const selector = this.generateSelector(event.target);
    const coordinates = this.getPositionSelector(event.target);
    
    this.addAction({
      type: 'rightClick',
      selector: selector,
      coordinates: coordinates,
      element: {
        tagName: event.target.tagName,
        textContent: event.target.textContent?.slice(0, 100)
      }
    });
  }

  handleMouseDown(event) {
    if (!this.isRecording) return;
    
    // Track potential drag operations
    this.dragStart = {
      element: event.target,
      coordinates: { x: event.clientX, y: event.clientY },
      timestamp: Date.now()
    };
  }

  handleMouseUp(event) {
    if (!this.isRecording || !this.dragStart) return;
    
    const dragDistance = Math.sqrt(
      Math.pow(event.clientX - this.dragStart.coordinates.x, 2) +
      Math.pow(event.clientY - this.dragStart.coordinates.y, 2)
    );
    
    // If mouse moved more than 5 pixels, it's a drag
    if (dragDistance > 5) {
      const selector = this.generateSelector(this.dragStart.element);
      
      this.addAction({
        type: 'drag',
        selector: selector,
        startCoordinates: this.dragStart.coordinates,
        endCoordinates: { x: event.clientX, y: event.clientY },
        distance: dragDistance,
        element: {
          tagName: this.dragStart.element.tagName,
          textContent: this.dragStart.element.textContent?.slice(0, 100)
        }
      });
    }
    
    this.dragStart = null;
  }

  handleKeyDown(event) {
    if (!this.isRecording) return;
    
    // Skip if it's a modifier key
    if (['Shift', 'Control', 'Alt', 'Meta'].includes(event.key)) {
      return;
    }
    
    this.addAction({
      type: 'keyDown',
      key: event.key,
      code: event.code,
      modifiers: {
        shift: event.shiftKey,
        ctrl: event.ctrlKey,
        alt: event.altKey,
        meta: event.metaKey
      },
      element: {
        tagName: event.target.tagName,
        type: event.target.type
      }
    });
  }

  handleKeyUp(event) {
    if (!this.isRecording) return;
    
    // Skip if it's a modifier key
    if (['Shift', 'Control', 'Alt', 'Meta'].includes(event.key)) {
      return;
    }
    
    this.addAction({
      type: 'keyUp',
      key: event.key,
      code: event.code,
      modifiers: {
        shift: event.shiftKey,
        ctrl: event.ctrlKey,
        alt: event.altKey,
        meta: event.metaKey
      },
      element: {
        tagName: event.target.tagName,
        type: event.target.type
      }
    });
  }

  handleInput(event) {
    if (!this.isRecording) return;
    
    const selector = this.generateSelector(event.target);
    
    this.addAction({
      type: 'input',
      selector: selector,
      value: event.target.value,
      inputType: event.inputType,
      element: {
        tagName: event.target.tagName,
        type: event.target.type,
        placeholder: event.target.placeholder
      }
    });
  }

  handleScroll(event) {
    if (!this.isRecording) return;
    
    // Throttle scroll events
    if (this.scrollTimeout) {
      clearTimeout(this.scrollTimeout);
    }
    
    this.scrollTimeout = setTimeout(() => {
      this.addAction({
        type: 'scroll',
        scrollX: window.scrollX,
        scrollY: window.scrollY,
        scrollDirection: this.getScrollDirection()
      });
    }, 100);
  }

  getScrollDirection() {
    if (!this.lastScrollY) {
      this.lastScrollY = window.scrollY;
      return 'unknown';
    }
    
    const direction = window.scrollY > this.lastScrollY ? 'down' : 'up';
    this.lastScrollY = window.scrollY;
    return direction;
  }

  handleBeforeUnload(event) {
    if (!this.isRecording) return;
    
    this.addAction({
      type: 'beforeUnload',
      url: window.location.href
    });
  }

  handlePopState(event) {
    if (!this.isRecording) return;
    
    this.addAction({
      type: 'navigate',
      url: window.location.href,
      navigationType: 'popstate'
    });
  }
}

// Initialize the action recorder
const actionRecorder = new ActionRecorder();

