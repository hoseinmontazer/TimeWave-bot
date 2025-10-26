# Quick Fix Guide - Web App Attendance Request

## The Problem
The API expects **form data** (like HTML form submission), but we were sending **JSON data**.

## The Solution
Changed the API client to send form data instead of JSON for attendance requests.

## What Changed

### 1. API Client (`utils/api_client.py`)
- Changed from `json=data` to `data=data` 
- Removed Content-Type header when sending form data
- Added detailed logging

### 2. Request Format
**Before (JSON):**
```python
headers = {'Content-Type': 'application/json'}
json={'group': 1, 'reason': '...'}
```

**After (Form Data):**
```python
headers = {} # Let requests handle it
data={'group': '1', 'reason': '...'}
```

## Testing

### Option 1: Test with the bot
```bash
python timewave_bot.py
```

Then use the web app through Telegram.

### Option 2: Test with the script
```bash
python test_webapp_data.py
```

Enter your access token when prompted.

### Option 3: Test with curl
```bash
curl --location 'https://api.timewave.ir/api/attendances/attendance-requests/' \
--header 'Authorization: Bearer YOUR_TOKEN' \
--form 'group="1"' \
--form 'requested_arrival_time="09:00:00"' \
--form 'requested_exit_time="17:00:00"' \
--form 'reason="Test request"' \
--form 'created_at="2025-02-03"'
```

## Expected Logs

When it works, you'll see:
```
📤 API CLIENT - Creating Attendance Request
Endpoint: https://api.timewave.ir/api/attendances/attendance-requests/
Form data: {'group': '1', 'reason': '...', 'created_at': '2025-02-03', ...}
Content-Type: form-data (not JSON)

📨 API CLIENT - Response Received
Success: True
Data: {...}
```

## If It Still Fails

Check the logs for:
1. **Status Code** - What HTTP error code?
2. **Error Message** - What does the API say?
3. **Form Data** - Is it being sent correctly?

Common issues:
- **401 Unauthorized** - Token expired, login again
- **400 Bad Request** - Missing required field or wrong format
- **403 Forbidden** - Not a member of the group
