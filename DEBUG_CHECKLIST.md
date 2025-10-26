# Debug Checklist - Web App Not Sending Data

## Step 1: Check if Bot is Running
```bash
python timewave_bot.py
```

Look for this line in the output:
```
Registering Web App Data Handler...
Starting TimeWave Bot...
```

## Step 2: Test the Web App

1. Open Telegram and go to your bot
2. Navigate to: ⏰ Attendance → 📝 Request Modification → ➕ Create New Request
3. Click "📝 Open Request Form"
4. Fill the form and click "Submit Request"

## Step 3: Check Bot Logs

After submitting, you should see in the bot logs:
```
WEB APP DATA HANDLER CALLED!
User ID: ...
Raw Web App Data: ...
```

**If you DON'T see this**, the bot is not receiving data from the web app.

## Step 4: Check Web App Console

Open the web app in a browser (if possible) or check Telegram's debug console:

You should see:
```
SENDING DATA TO BOT
Data object: {date: "...", arrival: "...", ...}
✅ tg.sendData() called successfully!
```

## Common Issues & Solutions

### Issue 1: Bot Not Receiving Data
**Symptoms:** Web app closes but bot shows nothing
**Cause:** Handler not triggered or bot not running
**Solution:**
- Restart the bot
- Check bot token is correct
- Verify `allowed_updates=Update.ALL_TYPES` is set

### Issue 2: Web App Can't Send Data
**Symptoms:** Error in web app console
**Cause:** Telegram Web App API not available
**Solution:**
- Make sure you're opening from Telegram (not browser)
- Check WEBAPP_URL is HTTPS
- Verify URL is accessible

### Issue 3: Data Sent But Not Processed
**Symptoms:** Bot receives data but doesn't create request
**Cause:** API call failing
**Solution:**
- Check bot logs for API error
- Verify user is logged in
- Check user is member of a group

## Quick Test

Run this to test API directly:
```bash
python test_webapp_data.py
```

If this works but web app doesn't, the issue is with data transmission from web app to bot.

## Enable Debug Mode

Add this to see ALL updates:
```python
# In timewave_bot.py, add before application.run_polling():
import logging
logging.basicConfig(level=logging.DEBUG)
```

## Check These Files

1. **Bot running?** → Check terminal
2. **Handler registered?** → Check `timewave_bot.py` line ~275
3. **Web app URL correct?** → Check `.env` file `WEBAPP_URL`
4. **HTTPS?** → Web app must use HTTPS for Telegram
