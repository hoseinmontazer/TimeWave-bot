#!/usr/bin/env python3
"""
Test script to simulate web app data and test the API call
"""

import json
import os
from dotenv import load_dotenv
from utils.api_client import APIClient

load_dotenv()

def test_attendance_request():
    """Test creating an attendance request"""
    
    # You need to replace this with a valid access token
    # Get it by logging in through the bot first
    access_token = input("Enter your access token (from login): ").strip()
    
    if not access_token:
        print("❌ Access token is required!")
        return
    
    # Create API client
    client = APIClient(access_token)
    
    # Get user's groups
    print("\n📋 Fetching groups...")
    groups_result = client.get_groups()
    print(f"Groups result: {json.dumps(groups_result, indent=2)}")
    
    if not groups_result['success'] or not groups_result['data']:
        print("❌ No groups found or error occurred")
        return
    
    group_id = groups_result['data'][0]['id']
    print(f"\n✅ Using group ID: {group_id}")
    
    # Simulate web app data
    web_app_data = {
        "date": "2025-02-03",
        "arrival": "09:00:00",
        "exit": "17:00:00",
        "reason": "Test request from script"
    }
    
    print(f"\n📤 Simulating web app data:")
    print(json.dumps(web_app_data, indent=2))
    
    # Prepare request data (same as bot does)
    request_data = {
        'group_id': group_id,
        'attendance_id': None,
        'arrival_time': web_app_data.get('arrival'),
        'exit_time': web_app_data.get('exit'),
        'reason': web_app_data['reason'],
        'date': web_app_data['date']
    }
    
    print(f"\n📦 Request data to API (will be sent as form data):")
    print(json.dumps(request_data, indent=2))
    
    # Make the API call
    print(f"\n🚀 Calling API...")
    result = client.create_attendance_request(**request_data)
    
    print(f"\n📨 API Response:")
    print(json.dumps(result, indent=2))
    
    if result['success']:
        print("\n✅ SUCCESS! Request created successfully!")
    else:
        print(f"\n❌ FAILED! Error: {result.get('error')}")
        print(f"Status Code: {result.get('status_code', 'N/A')}")


if __name__ == '__main__':
    print("=" * 60)
    print("Web App Data Test Script")
    print("=" * 60)
    test_attendance_request()
