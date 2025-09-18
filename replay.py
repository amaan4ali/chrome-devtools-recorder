#!/usr/bin/env python3
"""
Chrome DevTools Recorder Replay Script
Replays recorded actions using Selenium WebDriver
"""

import json
import time
import argparse
import logging
from datetime import datetime
from typing import Dict, List, Any, Optional

from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.common.action_chains import ActionChains
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.chrome.service import Service
from selenium.common.exceptions import (
    NoSuchElementException, 
    TimeoutException, 
    WebDriverException,
    ElementNotInteractableException
)

class ActionReplayer:
    """Replays recorded browser actions using Selenium"""
    
    def __init__(self, headless: bool = False, slow_mode: bool = False):
        self.driver = None
        self.headless = headless
        self.slow_mode = slow_mode
        self.action_delay = 0.5 if slow_mode else 0.1
        self.setup_logging()
        
    def setup_logging(self):
        """Setup logging configuration"""
        logging.basicConfig(
            level=logging.INFO,
            format='%(asctime)s - %(levelname)s - %(message)s',
            handlers=[
                logging.FileHandler('replay.log'),
                logging.StreamHandler()
            ]
        )
        self.logger = logging.getLogger(__name__)
        
    def setup_driver(self):
        """Initialize Chrome WebDriver with optimal settings"""
        chrome_options = Options()
        
        if self.headless:
            chrome_options.add_argument('--headless')
            
        # Performance and stability options
        chrome_options.add_argument('--no-sandbox')
        chrome_options.add_argument('--disable-dev-shm-usage')
        chrome_options.add_argument('--disable-gpu')
        chrome_options.add_argument('--disable-extensions')
        chrome_options.add_argument('--disable-plugins')
        chrome_options.add_argument('--disable-images')
        chrome_options.add_argument('--disable-javascript')
        chrome_options.add_argument('--disable-web-security')
        chrome_options.add_argument('--allow-running-insecure-content')
        
        # Window size
        chrome_options.add_argument('--window-size=1920,1080')
        
        try:
            self.driver = webdriver.Chrome(options=chrome_options)
            self.driver.implicitly_wait(10)
            self.logger.info("Chrome WebDriver initialized successfully")
        except Exception as e:
            self.logger.error(f"Failed to initialize WebDriver: {e}")
            raise
            
    def teardown_driver(self):
        """Clean up WebDriver resources"""
        if self.driver:
            try:
                self.driver.quit()
                self.logger.info("WebDriver closed successfully")
            except Exception as e:
                self.logger.warning(f"Error closing WebDriver: {e}")
                
    def find_element_by_selector(self, selector: str, timeout: int = 10):
        """Find element using various selector strategies"""
        if not selector:
            return None
            
        strategies = [
            # ID selector
            lambda: self.driver.find_element(By.ID, selector[1:]) if selector.startswith('#') else None,
            # Class selector
            lambda: self.driver.find_element(By.CLASS_NAME, selector[1:]) if selector.startswith('.') else None,
            # CSS selector
            lambda: self.driver.find_element(By.CSS_SELECTOR, selector),
            # XPath selector
            lambda: self.driver.find_element(By.XPATH, f"//*[@id='{selector[1:]}']") if selector.startswith('#') else None,
            # Text-based selector
            lambda: self.driver.find_element(By.XPATH, f"//*[contains(text(), '{selector}')]") if selector.startswith('text=') else None,
            # Attribute selector
            lambda: self.driver.find_element(By.CSS_SELECTOR, selector) if selector.startswith('[') else None
        ]
        
        for strategy in strategies:
            try:
                element = strategy()
                if element:
                    return element
            except NoSuchElementException:
                continue
            except Exception as e:
                self.logger.warning(f"Selector strategy failed: {e}")
                continue
                
        return None
        
    def execute_action(self, action: Dict[str, Any]) -> bool:
        """Execute a single recorded action"""
        action_type = action.get('type')
        timestamp = action.get('timestamp', 0)
        
        self.logger.info(f"Executing action: {action_type} at {datetime.fromtimestamp(timestamp/1000)}")
        
        try:
            if action_type == 'navigate':
                return self.handle_navigate(action)
            elif action_type == 'click':
                return self.handle_click(action)
            elif action_type == 'doubleClick':
                return self.handle_double_click(action)
            elif action_type == 'rightClick':
                return self.handle_right_click(action)
            elif action_type == 'drag':
                return self.handle_drag(action)
            elif action_type == 'keyDown':
                return self.handle_key_down(action)
            elif action_type == 'keyUp':
                return self.handle_key_up(action)
            elif action_type == 'input':
                return self.handle_input(action)
            elif action_type == 'scroll':
                return self.handle_scroll(action)
            elif action_type == 'wait':
                return self.handle_wait(action)
            else:
                self.logger.warning(f"Unknown action type: {action_type}")
                return False
                
        except Exception as e:
            self.logger.error(f"Error executing action {action_type}: {e}")
            return False
            
    def handle_navigate(self, action: Dict[str, Any]) -> bool:
        """Handle navigation actions"""
        url = action.get('url')
        if not url:
            return False
            
        try:
            self.driver.get(url)
            time.sleep(self.action_delay)
            self.logger.info(f"Navigated to: {url}")
            return True
        except Exception as e:
            self.logger.error(f"Navigation failed: {e}")
            return False
            
    def handle_click(self, action: Dict[str, Any]) -> bool:
        """Handle click actions"""
        selector = action.get('selector')
        coordinates = action.get('coordinates')
        
        try:
            if selector:
                element = self.find_element_by_selector(selector)
                if element:
                    # Scroll element into view
                    self.driver.execute_script("arguments[0].scrollIntoView(true);", element)
                    time.sleep(0.2)
                    
                    # Try to click the element
                    try:
                        element.click()
                    except ElementNotInteractableException:
                        # Fallback to JavaScript click
                        self.driver.execute_script("arguments[0].click();", element)
                        
                    time.sleep(self.action_delay)
                    self.logger.info(f"Clicked element: {selector}")
                    return True
                    
            elif coordinates:
                # Click by coordinates
                actions = ActionChains(self.driver)
                actions.move_by_offset(coordinates['x'], coordinates['y'])
                actions.click()
                actions.perform()
                time.sleep(self.action_delay)
                self.logger.info(f"Clicked at coordinates: {coordinates}")
                return True
                
        except Exception as e:
            self.logger.error(f"Click failed: {e}")
            return False
            
        return False
        
    def handle_double_click(self, action: Dict[str, Any]) -> bool:
        """Handle double-click actions"""
        selector = action.get('selector')
        
        try:
            if selector:
                element = self.find_element_by_selector(selector)
                if element:
                    actions = ActionChains(self.driver)
                    actions.double_click(element)
                    actions.perform()
                    time.sleep(self.action_delay)
                    self.logger.info(f"Double-clicked element: {selector}")
                    return True
                    
        except Exception as e:
            self.logger.error(f"Double-click failed: {e}")
            return False
            
        return False
        
    def handle_right_click(self, action: Dict[str, Any]) -> bool:
        """Handle right-click actions"""
        selector = action.get('selector')
        
        try:
            if selector:
                element = self.find_element_by_selector(selector)
                if element:
                    actions = ActionChains(self.driver)
                    actions.context_click(element)
                    actions.perform()
                    time.sleep(self.action_delay)
                    self.logger.info(f"Right-clicked element: {selector}")
                    return True
                    
        except Exception as e:
            self.logger.error(f"Right-click failed: {e}")
            return False
            
        return False
        
    def handle_drag(self, action: Dict[str, Any]) -> bool:
        """Handle drag and drop actions"""
        selector = action.get('selector')
        start_coords = action.get('startCoordinates')
        end_coords = action.get('endCoordinates')
        
        try:
            if selector and start_coords and end_coords:
                element = self.find_element_by_selector(selector)
                if element:
                    actions = ActionChains(self.driver)
                    actions.drag_and_drop_by_offset(element, 
                                                  end_coords['x'] - start_coords['x'],
                                                  end_coords['y'] - start_coords['y'])
                    actions.perform()
                    time.sleep(self.action_delay)
                    self.logger.info(f"Dragged element: {selector}")
                    return True
                    
        except Exception as e:
            self.logger.error(f"Drag failed: {e}")
            return False
            
        return False
        
    def handle_key_down(self, action: Dict[str, Any]) -> bool:
        """Handle key down actions"""
        key = action.get('key')
        modifiers = action.get('modifiers', {})
        
        try:
            if key:
                # Handle special keys
                special_keys = {
                    'Enter': Keys.ENTER,
                    'Tab': Keys.TAB,
                    'Escape': Keys.ESCAPE,
                    'Backspace': Keys.BACKSPACE,
                    'Delete': Keys.DELETE,
                    'ArrowUp': Keys.ARROW_UP,
                    'ArrowDown': Keys.ARROW_DOWN,
                    'ArrowLeft': Keys.ARROW_LEFT,
                    'ArrowRight': Keys.ARROW_RIGHT,
                    'Control': Keys.CONTROL,
                    'Shift': Keys.SHIFT,
                    'Alt': Keys.ALT,
                    'Meta': Keys.META
                }
                
                key_to_send = special_keys.get(key, key)
                
                # Apply modifiers
                if modifiers.get('ctrl'):
                    key_to_send = Keys.CONTROL + key_to_send
                if modifiers.get('shift'):
                    key_to_send = Keys.SHIFT + key_to_send
                if modifiers.get('alt'):
                    key_to_send = Keys.ALT + key_to_send
                if modifiers.get('meta'):
                    key_to_send = Keys.META + key_to_send
                    
                # Send key to active element
                active_element = self.driver.switch_to.active_element
                active_element.send_keys(key_to_send)
                
                time.sleep(self.action_delay)
                self.logger.info(f"Key down: {key}")
                return True
                
        except Exception as e:
            self.logger.error(f"Key down failed: {e}")
            return False
            
        return False
        
    def handle_key_up(self, action: Dict[str, Any]) -> bool:
        """Handle key up actions (usually not needed for replay)"""
        # Key up events are typically not needed for replay
        # as key down events handle the key press
        time.sleep(self.action_delay)
        return True
        
    def handle_input(self, action: Dict[str, Any]) -> bool:
        """Handle input actions"""
        selector = action.get('selector')
        value = action.get('value', '')
        
        try:
            if selector:
                element = self.find_element_by_selector(selector)
                if element:
                    # Clear existing content
                    element.clear()
                    
                    # Type the new value
                    element.send_keys(value)
                    
                    time.sleep(self.action_delay)
                    self.logger.info(f"Input '{value}' into element: {selector}")
                    return True
                    
        except Exception as e:
            self.logger.error(f"Input failed: {e}")
            return False
            
        return False
        
    def handle_scroll(self, action: Dict[str, Any]) -> bool:
        """Handle scroll actions"""
        scroll_x = action.get('scrollX', 0)
        scroll_y = action.get('scrollY', 0)
        
        try:
            self.driver.execute_script(f"window.scrollTo({scroll_x}, {scroll_y});")
            time.sleep(self.action_delay)
            self.logger.info(f"Scrolled to ({scroll_x}, {scroll_y})")
            return True
        except Exception as e:
            self.logger.error(f"Scroll failed: {e}")
            return False
            
    def handle_wait(self, action: Dict[str, Any]) -> bool:
        """Handle wait actions"""
        duration = action.get('duration', 1000) / 1000  # Convert to seconds
        time.sleep(duration)
        self.logger.info(f"Waited for {duration} seconds")
        return True
        
    def replay_actions(self, actions: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Replay a list of actions"""
        results = {
            'total_actions': len(actions),
            'successful_actions': 0,
            'failed_actions': 0,
            'start_time': time.time(),
            'end_time': None,
            'errors': []
        }
        
        self.logger.info(f"Starting replay of {len(actions)} actions")
        
        for i, action in enumerate(actions):
            try:
                success = self.execute_action(action)
                if success:
                    results['successful_actions'] += 1
                else:
                    results['failed_actions'] += 1
                    results['errors'].append(f"Action {i}: {action.get('type', 'unknown')}")
                    
            except Exception as e:
                results['failed_actions'] += 1
                results['errors'].append(f"Action {i}: {str(e)}")
                self.logger.error(f"Action {i} failed: {e}")
                
        results['end_time'] = time.time()
        results['duration'] = results['end_time'] - results['start_time']
        
        self.logger.info(f"Replay completed: {results['successful_actions']}/{results['total_actions']} successful")
        
        return results

def load_action_trace(file_path: str) -> Dict[str, Any]:
    """Load action trace from JSON file"""
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            return json.load(f)
    except Exception as e:
        raise Exception(f"Failed to load action trace: {e}")

def main():
    """Main function"""
    parser = argparse.ArgumentParser(description='Replay recorded browser actions')
    parser.add_argument('action_trace', help='Path to action trace JSON file')
    parser.add_argument('--headless', action='store_true', help='Run in headless mode')
    parser.add_argument('--slow', action='store_true', help='Run in slow mode (longer delays)')
    parser.add_argument('--output', help='Output file for replay results')
    
    args = parser.parse_args()
    
    try:
        # Load action trace
        action_trace = load_action_trace(args.action_trace)
        actions = action_trace.get('actions', [])
        
        if not actions:
            print("No actions found in trace file")
            return
            
        print(f"Loaded {len(actions)} actions from {args.action_trace}")
        
        # Initialize replayer
        replayer = ActionReplayer(headless=args.headless, slow_mode=args.slow)
        
        try:
            # Setup WebDriver
            replayer.setup_driver()
            
            # Replay actions
            results = replayer.replay_actions(actions)
            
            # Print results
            print(f"\nReplay Results:")
            print(f"Total actions: {results['total_actions']}")
            print(f"Successful: {results['successful_actions']}")
            print(f"Failed: {results['failed_actions']}")
            print(f"Duration: {results['duration']:.2f} seconds")
            
            if results['errors']:
                print(f"\nErrors:")
                for error in results['errors'][:10]:  # Show first 10 errors
                    print(f"  - {error}")
                    
            # Save results if output file specified
            if args.output:
                with open(args.output, 'w') as f:
                    json.dump(results, f, indent=2)
                print(f"\nResults saved to {args.output}")
                
        finally:
            replayer.teardown_driver()
            
    except Exception as e:
        print(f"Error: {e}")
        return 1
        
    return 0

if __name__ == '__main__':
    exit(main())
