#!/usr/bin/env python3
"""
Test script for the Healthcare Multi-Agent Workflow API
"""

import requests
import json
import time
import sys
from typing import Dict, Any

# Configuration
BASE_URL = "http://localhost:8000"
TEST_PATIENT_ID = "patient_123"


def test_health_check() -> bool:
    """Test the health check endpoint"""
    try:
        response = requests.get(f"{BASE_URL}/")
        if response.status_code == 200:
            print("✅ Health check passed")
            return True
        else:
            print(f"❌ Health check failed: {response.status_code}")
            return False
    except Exception as e:
        print(f"❌ Health check error: {e}")
        return False


def test_workflow_execution() -> bool:
    """Test workflow execution"""
    try:
        # Start workflow
        payload = {"patient_id": TEST_PATIENT_ID}
        response = requests.post(f"{BASE_URL}/workflow/execute", json=payload)

        if response.status_code != 200:
            print(f"❌ Workflow execution failed: {response.status_code}")
            return False

        result = response.json()
        session_id = result["session_id"]
        print(f"✅ Workflow started with session ID: {session_id}")

        # Monitor workflow progress
        max_attempts = 30
        for attempt in range(max_attempts):
            time.sleep(2)
            status_response = requests.get(f"{BASE_URL}/workflow/status/{session_id}")

            if status_response.status_code != 200:
                print(f"❌ Status check failed: {status_response.status_code}")
                return False

            status_data = status_response.json()
            print(
                f"📊 Progress: {status_data['progress']:.1%} - Status: {status_data['status']}"
            )

            if status_data["status"] == "completed":
                print("✅ Workflow completed successfully")
                print(f"📄 Result preview: {status_data['result'][:200]}...")
                return True
            elif status_data["status"] == "failed":
                print(
                    f"❌ Workflow failed: {status_data.get('error', 'Unknown error')}"
                )
                return False

        print("❌ Workflow timed out")
        return False

    except Exception as e:
        print(f"❌ Workflow execution error: {e}")
        return False


def test_session_management() -> bool:
    """Test session management endpoints"""
    try:
        # List sessions
        response = requests.get(f"{BASE_URL}/workflow/sessions")
        if response.status_code == 200:
            sessions = response.json()
            print(
                f"✅ Session listing passed: {len(sessions['sessions'])} sessions found"
            )
            return True
        else:
            print(f"❌ Session listing failed: {response.status_code}")
            return False
    except Exception as e:
        print(f"❌ Session management error: {e}")
        return False


def run_all_tests() -> bool:
    """Run all tests"""
    print("🧪 Starting API tests...\n")

    tests = [
        ("Health Check", test_health_check),
        ("Workflow Execution", test_workflow_execution),
        ("Session Management", test_session_management),
    ]

    passed = 0
    total = len(tests)

    for test_name, test_func in tests:
        print(f"\n🔍 Running {test_name}...")
        if test_func():
            passed += 1
        print("-" * 50)

    print(f"\n📊 Test Results: {passed}/{total} tests passed")

    if passed == total:
        print("🎉 All tests passed!")
        return True
    else:
        print("❌ Some tests failed!")
        return False


if __name__ == "__main__":
    success = run_all_tests()
    sys.exit(0 if success else 1)
