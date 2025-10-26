# Simple Form Instructions

## I've created a much simpler version of the form

**File:** `webapp/request_form_simple.html`

## Features

✅ **Minimal design** - No fancy animations or complex styling
✅ **Clear debugging** - Shows exactly what's happening in a debug box
✅ **Console logging** - Detailed logs at every step
✅ **Simple validation** - Basic checks only
✅ **Visual feedback** - Shows all data before sending

## How to Use

### Option 1: Replace the current form

1. **Backup the old form:**
   ```bash
   mv webapp/request_form.html webapp/request_form_old.html
   ```

2. **Use the simple form:**
   ```bash
   mv webapp/request_form_simple.html webapp/request_form.html
   ```

3. **Upload to your server** (calendar.shirpala.ir)

### Option 2: Test with a different URL

1. **Upload the simple form** to your server as `request_form_simple.html`

2. **Update .env temporarily:**
   ```
   WEBAPP_URL=https://calendar.shirpala.ir/request_form_simple
   ```

3. **Restart the bot:**
   ```bash
   python timewave_bot.py
   ```

## What You'll See

When you submit the form, you'll see a debug box showing:

```
============================================================
FORM SUBMISSION STARTED
============================================================

RAW VALUES:
Date: "2025-02-03"
Arrival: "09:00"
Exit: "17:00"
Reason: "Test reason"

✅ Validation passed

PREPARED DATA:
{
  "date": "2025-02-03",
  "arrival": "09:00:00",
  "exit": "17:00:00",
  "reason": "Test reason"
}

JSON STRING:
{"date":"2025-02-03","arrival":"09:00:00","exit":"17:00:00","reason":"Test reason"}
Length: 85 chars

TELEGRAM API CHECK:
WebApp available: true
sendData available: true

CALLING tg.sendData()...
✅ tg.sendData() CALLED SUCCESSFULLY!
Data sent to bot
============================================================
```

## Debugging

If it still doesn't work, the debug box will show you exactly where it fails:

- ❌ If validation fails → Shows which field
- ❌ If Telegram API not available → Shows "WebApp available: false"
- ❌ If sendData fails → Shows the error message

## Next Steps

1. Upload the simple form to your server
2. Update WEBAPP_URL in .env (if using different filename)
3. Restart the bot
4. Try submitting the form
5. Check the debug box in the web app
6. Check the bot terminal for "WEB APP DATA HANDLER CALLED!"

The simple form removes all the complex animations and styling, making it easier to debug.
