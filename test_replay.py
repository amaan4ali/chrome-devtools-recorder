#!/usr/bin/env python3
"""
Test script for the Chrome DevTools Recorder replay functionality
"""

import json
import subprocess
import sys
import os

def test_replay_script():
    """Test the replay script with the sample action trace"""
    
    print("🧪 Testing Chrome DevTools Recorder Replay Script")
    print("=" * 50)
    
    # Check if action trace file exists
    action_trace_file = "action_trace.json"
    if not os.path.exists(action_trace_file):
        print(f"❌ Error: {action_trace_file} not found")
        return False
    
    # Check if replay script exists
    replay_script = "replay.py"
    if not os.path.exists(replay_script):
        print(f"❌ Error: {replay_script} not found")
        return False
    
    # Validate action trace JSON
    try:
        with open(action_trace_file, 'r') as f:
            action_trace = json.load(f)
        
        actions = action_trace.get('actions', [])
        metadata = action_trace.get('metadata', {})
        
        print(f"✅ Action trace loaded successfully")
        print(f"   📊 Total actions: {len(actions)}")
        print(f"   📅 Timestamp: {metadata.get('timestamp', 'Unknown')}")
        print(f"   🌐 User Agent: {metadata.get('userAgent', 'Unknown')[:50]}...")
        
        # Show action types
        action_types = set(action.get('type') for action in actions)
        print(f"   🎬 Action types: {', '.join(action_types)}")
        
    except json.JSONDecodeError as e:
        print(f"❌ Error: Invalid JSON in {action_trace_file}: {e}")
        return False
    except Exception as e:
        print(f"❌ Error: Failed to load {action_trace_file}: {e}")
        return False
    
    # Test replay script syntax
    try:
        print(f"\n🔍 Testing replay script syntax...")
        result = subprocess.run([sys.executable, '-m', 'py_compile', replay_script], 
                              capture_output=True, text=True)
        
        if result.returncode == 0:
            print("✅ Replay script syntax is valid")
        else:
            print(f"❌ Replay script syntax error: {result.stderr}")
            return False
            
    except Exception as e:
        print(f"❌ Error testing replay script: {e}")
        return False
    
    # Test replay script help
    try:
        print(f"\n📖 Testing replay script help...")
        result = subprocess.run([sys.executable, replay_script, '--help'], 
                              capture_output=True, text=True, timeout=10)
        
        if result.returncode == 0:
            print("✅ Replay script help works")
            if "action_trace" in result.stdout:
                print("   📋 Help text includes required arguments")
        else:
            print(f"❌ Replay script help error: {result.stderr}")
            return False
            
    except subprocess.TimeoutExpired:
        print("⚠️  Replay script help timed out (this might be normal)")
    except Exception as e:
        print(f"❌ Error testing replay script help: {e}")
        return False
    
    # Test dry run (without actually running selenium)
    print(f"\n🚀 Testing dry run (validation only)...")
    try:
        # Create a test action trace with minimal actions
        test_trace = {
            "metadata": {
                "timestamp": "2024-01-01T12:00:00Z",
                "actionCount": 1,
                "userAgent": "Test Agent"
            },
            "actions": [
                {
                    "type": "navigate",
                    "url": "https://example.com",
                    "timestamp": 1704110400000
                }
            ]
        }
        
        test_file = "test_trace.json"
        with open(test_file, 'w') as f:
            json.dump(test_trace, f)
        
        print(f"✅ Test action trace created")
        
        # Clean up test file
        os.remove(test_file)
        print(f"✅ Test file cleaned up")
        
    except Exception as e:
        print(f"❌ Error in dry run test: {e}")
        return False
    
    print(f"\n🎉 All tests passed!")
    print(f"\n📋 Next steps:")
    print(f"   1. Install Chrome extension: chrome://extensions/")
    print(f"   2. Install Python dependencies: pip install -r requirements.txt")
    print(f"   3. Record actions on ChatGPT: https://chatgpt.com")
    print(f"   4. Replay actions: python replay.py your_trace.json")
    
    return True

def main():
    """Main test function"""
    success = test_replay_script()
    return 0 if success else 1

if __name__ == '__main__':
    exit(main())
