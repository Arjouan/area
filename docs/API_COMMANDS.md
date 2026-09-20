# API Commands Cheatsheet

## Table of Contents
- [Authentication](#authentication)
- [User Management](#user-management)
- [GitHub Integration](#github-integration)
- [Microsoft Integration](#microsoft-integration)
  - [Outlook Subscriptions](#outlook-subscriptions)
  - [OneDrive Subscriptions](#onedrive-subscriptions)
  - [Teams Actions](#teams-actions)
- [Steam Integration](#steam-integration)
- [Areas (Action-Reaction)](#areas-action-reaction)
- [About Endpoint](#about-endpoint)
- [Webhook Testing](#webhook-testing)

---

## Authentication

### Create a New User
```bash
curl -X POST http://localhost:8080/users/ \
  -H 'Content-Type: application/json' \
  -d '{
    "email": "testuser@example.com",
    "username": "testuser",
    "password": "testpass123",
    "is_active": true
  }'
```

### Put a user as admin
```bash
docker-compose exec db psql -U area -d area -c \
"UPDATE users SET is_admin = true WHERE email = 'testuser@example.com';"
```

### Login to Get JWT Token
```bash
curl -X POST http://localhost:8080/auth/login \
  -H 'Content-Type: application/json' \
  -d '{
    "email": "testuser@example.com",
    "password": "testpass123"
  }'
```

### Store Token (Manual)
```bash
export TOKEN="your_jwt_token_here"
```

### Login and Store Token (One-Liner)
```bash
export TOKEN=$(curl -s -X POST http://localhost:8080/auth/login \
  -H 'Content-Type: application/json' \
  -d '{"email": "testuser@example.com", "password": "testpass123"}' \
  | jq -r .access_token)
```

### View Current Token
```bash
echo $TOKEN
```

### Get Current User Info
```bash
curl -X GET http://localhost:8080/auth/me \
  -H "Authorization: Bearer $TOKEN"
```

---

## User Management

### List All Users
```bash
curl -X GET http://localhost:8080/users/
```
**Note:** Currently does not require authentication - may need to be restricted to admin only.

### Get User by ID
```bash
curl -X GET http://localhost:8080/users/{user_id} \
  -H "Authorization: Bearer $TOKEN"
```

### Update User
```bash
curl -X PUT http://localhost:8080/users/{user_id} \
  -H "Authorization: Bearer $TOKEN" \
  -H 'Content-Type: application/json' \
  -d '{
    "email": "newemail@example.com",
    "username": "newusername",
    "password": "newpassword123",
    "is_active": true
  }'
```
**Note:** Password field is required even when just updating email/username.

### Delete User
```bash
curl -X DELETE http://localhost:8080/users/{user_id} \
  -H "Authorization: Bearer $TOKEN"
```

---

## GitHub Integration

### Get GitHub Auth URL
```bash
curl -X GET http://localhost:8080/github/auth-url \
  -H "Authorization: Bearer $TOKEN"
```
Returns the GitHub OAuth URL as JSON. Copy the URL and open it in your browser to authorize.

### Connect GitHub Account (Redirect)
```bash
curl -i http://localhost:8080/github/auth \
  -H "Authorization: Bearer $TOKEN"
```
This will redirect you to GitHub OAuth. Better to use the `/github/auth-url` endpoint for API usage.

### Check GitHub Connection Status
```bash
curl -X GET http://localhost:8080/github/status
```
**Note:** Currently checks for a hardcoded user. This endpoint needs authentication updates.

### Disconnect GitHub Account
```bash
curl -X POST http://localhost:8080/github/disconnect
```
**Note:** Currently disconnects a hardcoded user. This endpoint needs authentication updates.

### Create GitHub Webhook
```bash
curl -X POST http://localhost:8080/github/create-webhook \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "repo_owner": "your-github-username",
    "repo_name": "your-repo-name"
  }'
```

Creates a webhook for a specific GitHub repository. You need to provide the repository owner and name.

---

## Microsoft Integration

### Connect Microsoft Account
```bash
curl -i http://localhost:8080/microsoft/auth \
  -H "Authorization: Bearer $TOKEN"
```
**⚠️ WARNING:** Do not connect with the Epitech account - it will not work due to organizational restrictions.

Follow the redirect URL in your browser to authorize Microsoft access.

### Check Microsoft Connection Status
```bash
curl -X GET http://localhost:8080/microsoft/status \
  -H "Authorization: Bearer $TOKEN"
```

### Disconnect Microsoft Account
```bash
curl -X POST http://localhost:8080/microsoft/disconnect \
  -H "Authorization: Bearer $TOKEN"
```

---

## Outlook Subscriptions

**⚠️ IMPORTANT:** 
- The ngrok URL is configured via the `SERVER_EXTERNAL_ADDRESS` environment variable
- Users no longer need to specify `notification_url` when creating subscriptions
- You must be connected to Microsoft before creating subscriptions
- Subscriptions expire after 3 days and need to be renewed

### Create Outlook Subscription (Inbox - Receiving Emails)
```bash
curl -X POST http://localhost:8080/microsoft/outlook/subscribe \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "mailbox_folder": "inbox"
  }'
```

### Create Outlook Subscription (Sent Items - Sending Emails)
```bash
curl -X POST http://localhost:8080/microsoft/outlook/subscribe \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "mailbox_folder": "sentitems"
  }'
```

### List All Outlook Subscriptions
```bash
curl -X GET http://localhost:8080/microsoft/outlook/subscriptions \
  -H "Authorization: Bearer $TOKEN"
```

### Delete Outlook Subscription
```bash
curl -X DELETE http://localhost:8080/microsoft/outlook/subscriptions/{subscription_id} \
  -H "Authorization: Bearer $TOKEN"
```

### Reply to Email
```bash
curl -X POST http://localhost:8080/microsoft/outlook/reply/{message_id}?reply_text=Your%20reply%20here&reply_all=false \
  -H "Authorization: Bearer $TOKEN"
```

**Note:** This endpoint uses query parameters, not JSON body:
- `reply_text` - Your reply message (URL encoded)
- `reply_all` - `true` to reply to all recipients, `false` to reply only to sender

### Send Email
```bash
curl -X POST http://localhost:8080/microsoft/outlook/send-email \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "to_recipients": ["recipient@example.com", "another@example.com"],
    "subject": "Test Email",
    "body": "This is a test email",
    "body_type": "Text"
  }'
```

**Note:** `body_type` can be either `"Text"` (default) or `"HTML"`.

---

## OneDrive Subscriptions

**⚠️ IMPORTANT:** 
- OneDrive subscriptions expire after **1 hour** (not 3 days like Outlook)
- The ngrok URL is configured via the `SERVER_EXTERNAL_ADDRESS` environment variable
- Monitor the root folder or specific folder IDs

### Create OneDrive Subscription (Root Folder)
```bash
curl -X POST http://localhost:8080/microsoft/onedrive/subscribe \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "folder_path": "root"
  }'
```

### Create OneDrive Subscription (Specific Folder)
First, list files to get the folder ID:
```bash
curl -X GET http://localhost:8080/microsoft/onedrive/files \
  -H "Authorization: Bearer $TOKEN"
```

Then use the folder's `id`:
```bash
curl -X POST http://localhost:8080/microsoft/onedrive/subscribe \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "folder_path": "01BYE5RZ6QN3VZQIPQZVAFJJ3LTDKK2O5X"
  }'
```

### List OneDrive Files
```bash
curl -X GET http://localhost:8080/microsoft/onedrive/files \
  -H "Authorization: Bearer $TOKEN"
```

### List OneDrive Files in Specific Folder
```bash
curl -X GET "http://localhost:8080/microsoft/onedrive/files?folder_path={folder_id}" \
  -H "Authorization: Bearer $TOKEN"
```

### List All OneDrive Subscriptions
```bash
curl -X GET http://localhost:8080/microsoft/onedrive/subscriptions \
  -H "Authorization: Bearer $TOKEN"
```

### Delete OneDrive Subscription
```bash
curl -X DELETE http://localhost:8080/microsoft/onedrive/subscriptions/{subscription_id} \
  -H "Authorization: Bearer $TOKEN"
```

### Test OneDrive File Creation Reaction
```bash
curl -X POST "http://localhost:8080/microsoft/onedrive/create-file" \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer $TOKEN" \
  -d '{
    "reaction_config": {
      "file_name": "test-{creator_name}.txt",
      "folder_path": "root",
      "message": "This is a test file created by {creator_name}",
      "content_type": "text/plain"
    },
    "action_payload": {
      "creator_name": "TestUser"
    }
  }'
```

**Note:** This endpoint allows you to test the OneDrive file creation reaction with custom template variables before creating an AREA.

---

## Teams Actions

### Send Message to Teams Channel
```bash
curl -X POST http://localhost:8080/microsoft/teams/send-message \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "webhook_url": "https://epitechfr.webhook.office.com/webhookb2/YOUR_WEBHOOK_URL",
    "message": "Hello from the API!"
  }'
```

### Send Custom Reaction to Teams
```bash
curl -X POST http://localhost:8080/microsoft/teams/send-reaction \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "webhook_url": "https://epitechfr.webhook.office.com/webhookb2/YOUR_WEBHOOK_URL",
    "message": "New event detected!",
    "reaction_type": "success"
  }'
```

---

## Steam Integration

### Connect Steam Account (OpenID)
```bash
curl -i http://localhost:8080/steam/auth \
  -H "Authorization: Bearer $TOKEN"
```
Follow the redirect URL in your browser to sign in with Steam. After authentication, your Steam ID will be saved to your profile.

### Check Steam Connection Status
```bash
curl -X GET http://localhost:8080/steam/status \
  -H "Authorization: Bearer $TOKEN"
```

**Response:**
```json
{
  "connected": true,
  "steam_id": "76561198775446310",
  "profile": {
    "personaname": "YourSteamName",
    "profileurl": "https://steamcommunity.com/id/yourprofile",
    "avatar": "https://avatars.steamstatic.com/...",
    "personastate": 1
  }
}
```

### Get Your Steam Games
```bash
curl -X GET http://localhost:8080/steam/games \
  -H "Authorization: Bearer $TOKEN"
```

**Response:**
```json
{
  "game_count": 150,
  "games": [
    {
      "appid": 730,
      "name": "Counter-Strike 2",
      "playtime_forever": 1234,
      "img_icon_url": "...",
      "playtime_windows_forever": 1234,
      "playtime_mac_forever": 0,
      "playtime_linux_forever": 0
    }
  ]
}
```

### Disconnect Steam Account
```bash
curl -X POST http://localhost:8080/steam/disconnect \
  -H "Authorization: Bearer $TOKEN"
```

Removes your Steam ID and profile data from your account.

### Manual Steam Polling (Testing)
Trigger a manual poll of your Steam data (normally runs automatically every 5 minutes):
```bash
curl -X POST http://localhost:8080/steam/poll/trigger \
  -H "Authorization: Bearer $TOKEN"
```

### Get Steam Polling Status
View your current stored Steam data:
```bash
curl -X GET http://localhost:8080/steam/poll/status \
  -H "Authorization: Bearer $TOKEN"
```

**Note:** 
- The Steam Web API key is configured globally in the backend's `.env` file (`STEAM_API_KEY`)
- Users only need to connect their Steam account via OpenID to provide their Steam ID
- Steam polling runs automatically every 5 minutes for all connected users
- No subscription creation is needed - polling happens automatically

---

## Areas (Action-Reaction)

Any AREA ties an incoming **action** to an outgoing **reaction**:

- `action_config` is used to *match* incoming events. The payload supplied by the service must equal the config you store.
- `action_payload` is built automatically by the service when an event fires. Reactions use this data for template placeholders (for example `{file_name}` or `{sender_email}`). You do **not** set `action_payload` when creating an AREA.

### Action Matching Cheat Sheet

- `email_received` / `email_sent`
  - `action_config` must include the Outlook subscription ID you created: `{"subscription_id": "<guid>"}`
- `onedrive_new_file`
  - `action_config` must include the OneDrive subscription ID: `{"subscription_id": "<guid>"}`
- `steam_new_game`, `steam_started_playing`, `steam_stopped_playing`, `steam_status_changed`
  - `action_config` must include your Steam ID: `{"steam_id": "76561198XXXXXXXXX"}`
  - You can get your Steam ID from `/steam/status` after connecting your account
  - Steam uses automatic polling every 5 minutes for all connected users
- `push` (GitHub push webhook)
  - `action_config` must match the repository owner and name: `{"repo_owner": "octocat", "repo_name": "hello-world"}`

> 💡 Tip: Both Outlook and OneDrive subscription endpoints return the `subscription_id` in their response. Store that value so you can reuse it when creating AREAs.

### Create an AREA (OneDrive → Teams)
```bash
curl -X POST http://localhost:8080/areas/ \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "action": "onedrive_new_file",
    "action_config": {
      "subscription_id": "11111111-2222-3333-4444-555555555555"
    },
    "reaction": "send_teams_message",
    "reaction_config": {
      "webhook_url": "https://epitechfr.webhook.office.com/webhookb2/YOUR_WEBHOOK_URL",
      "message": "📁 New file uploaded: {file_name} by {creator_name}"
    }
  }'
```

### Create an AREA (OneDrive → Outlook Email)
```bash
curl -X POST http://localhost:8080/areas/ \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "action": "onedrive_new_file",
    "action_config": {
      "subscription_id": "11111111-2222-3333-4444-555555555555"
    },
    "reaction": "send_outlook_email",
    "reaction_config": {
      "to_recipients": ["recipient@example.com"],
      "subject": "New file: {file_name}",
      "body": "{creator_name} uploaded {file_name} ({file_size}) to OneDrive.\n\nView: {web_url}",
      "body_type": "Text"
    }
  }'
```

### Available Actions
- `email_received` - Triggers when an email is received in the Outlook inbox
- `email_sent` - Triggers when an email is sent
- `onedrive_new_file` - Triggers when a file is uploaded to a monitored OneDrive folder
- `push` - Triggers when code is pushed to a GitHub repository configured with the webhook
- `steam_new_game` - Triggers when a new game is added to the user's Steam library
- `steam_started_playing` - Triggers when the user starts playing a game
- `steam_stopped_playing` - Triggers when the user stops playing a game
- `steam_status_changed` - Triggers when the user's online status changes

**Note:** Steam actions use automatic polling (every 5 minutes) and don't require subscriptions.

### Available Reactions
- `send_teams_message` - Sends a message to a Teams channel
- `send_outlook_email` - Sends an email via Outlook
- `create_onedrive_file` - Creates a text file in OneDrive with custom content
- `create_github_issue` - Creates a GitHub issue

### Template Variables for OneDrive Actions
- `{file_name}` - Name of the uploaded file
- `{file_size}` - Human-readable size (e.g., "2.5 MB")
- `{file_size_bytes}` - Size in bytes
- `{creator_name}` - Name of the user who uploaded the file
- `{created_at}` - ISO timestamp of file creation
- `{web_url}` - Direct link to the file in OneDrive
- `{folder_path}` - Path where the file was uploaded
- `{parent_id}` - Parent folder ID

### Template Variables for Email Actions
- `{message_id}` - Unique email ID
- `{subject}` - Email subject
- `{sender_email}` - Sender's email address
- `{sender_name}` - Sender's display name
- `{body_preview}` - Preview of email body (first ~255 characters)
- `{received_at}` - ISO timestamp when email was received
- `{is_read}` - Boolean indicating if email has been read
- `{has_attachments}` - Boolean indicating if email has attachments
- `{importance}` - Email importance (low/normal/high)
- `{web_link}` - Link to view email in Outlook web
- `{conversation_id}` - Conversation thread ID

### Template Variables for Steam Actions
**For `steam_new_game`:**
- `{game_name}` - Name of the new game
- `{app_id}` - Steam application ID
- `{playtime_forever}` - Total playtime in minutes
- `{img_icon_url}` - URL to game icon
- `{detected_at}` - ISO timestamp when the game was detected

**For `steam_started_playing` and `steam_stopped_playing`:**
- `{game_name}` - Name of the game
- `{game_id}` - Steam game ID
- `{player_name}` - Steam display name
- `{profile_url}` - Steam profile URL
- `{started_at}` / `{stopped_at}` - ISO timestamp

**For `steam_status_changed`:**
- `{player_name}` - Steam display name
- `{profile_url}` - Steam profile URL
- `{status}` - New status (e.g., "online")
- `{timestamp}` - ISO timestamp

### Create an AREA (Steam → Teams)
```bash
curl -X POST http://localhost:8080/areas/ \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "action": "steam_started_playing",
    "action_config": {
      "steam_id": "76561198775446310"
    },
    "reaction": "send_teams_message",
    "reaction_config": {
      "webhook_url": "https://epitechfr.webhook.office.com/webhookb2/YOUR_WEBHOOK_URL",
      "message": "🎮 {player_name} is now playing {game_name}!"
    }
  }'
```

**Note:** Get your Steam ID from `/steam/status` after connecting via `/steam/auth`.

### List All Areas
```bash
curl -X GET http://localhost:8080/areas/
```
**Note:** Currently returns all areas for all users without authentication. Area creation requires authentication, but listing and getting by ID/update/delete are not yet implemented.

---

## About Endpoint

### Get Service Metadata
```bash
curl -X GET http://localhost:8080/about.json
```

Returns information about available services, actions, and reactions in JSON format. Useful for dynamic service discovery.

**Response:**
```json
{
  "client": {
    "host": "172.18.0.1"
  },
  "server": {
    "current_time": 1730073600,
    "services": [
      {
        "name": "github",
        "actions": [
          {
            "name": "github_new_push",
            "description": "Triggered by a GitHub repository push (configured via webhook)."
          }
        ],
        "reactions": [
          {
            "name": "github_open_issue",
            "description": "Opens (creates) a new issue in the repository."
          }
        ]
      },
      {
        "name": "onedrive",
        "actions": [
          {
            "name": "onedrive_new_file",
            "description": "Triggered when a new file is uploaded to a specified OneDrive folder."
          }
        ]
      },
      {
        "name": "outlook",
        "actions": [
          {
            "name": "email_received",
            "description": "Triggered when a new email is received in the Outlook inbox."
          },
          {
            "name": "email_sent",
            "description": "Triggered when an email is sent from the Outlook account."
          }
        ],
        "reactions": [
          {
            "name": "send_outlook_email",
            "description": "Sends an email via Outlook with customizable recipient, subject, and body."
          }
        ]
      },
      {
        "name": "teams",
        "reactions": [
          {
            "name": "teams_new_message",
            "description": "Triggered when a new message is posted in a Teams channel."
          }
        ]
      }
    ]
  }
}
```

---

## Webhook Testing

### Setup Ngrok for Webhooks
1. Start ngrok: `ngrok http 8080`
2. Copy the HTTPS URL (e.g., `https://abc123.ngrok-free.dev`)
3. Add it to your `.env` file:
   ```env
   SERVER_EXTERNAL_ADDRESS="https://abc123.ngrok-free.dev"
   ```
4. Restart your backend server to apply the change

### Test OneDrive Webhook Locally
1. Ensure ngrok URL is set in `.env`
2. Create OneDrive subscription
3. Upload a file to OneDrive
4. Check backend logs for webhook notifications

### Test Outlook Webhook Locally
1. Ensure ngrok URL is set in `.env`
2. Create Outlook subscription
3. Send or receive an email
4. Check backend logs for webhook notifications

### View Backend Logs
```bash
# If running with Docker
docker logs -f area-backend

# If running locally
# Logs will appear in the terminal where you started the server
```

---

## Common Workflows

### Complete OneDrive → Teams Setup
```bash
# 1. Authenticate
export TOKEN=$(curl -s -X POST http://localhost:8080/auth/login \
  -H 'Content-Type: application/json' \
  -d '{"email": "testuser@example.com", "password": "testpass123"}' \
  | jq -r .access_token)

# 2. Connect Microsoft
curl -i http://localhost:8080/microsoft/auth \
  -H "Authorization: Bearer $TOKEN"
# Follow the URL to authorize

# 3. Ensure SERVER_EXTERNAL_ADDRESS is set in .env
# SERVER_EXTERNAL_ADDRESS="https://your-ngrok-url.ngrok-free.dev"

# 4. Create OneDrive subscription (save subscription ID)
SUBSCRIPTION_ID=$(curl -s -X POST http://localhost:8080/microsoft/onedrive/subscribe \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "folder_path": "root"
  }' | jq -r '.subscription.subscription_id')

echo "OneDrive subscription ID: $SUBSCRIPTION_ID"

# 5. Create AREA (use email + subscription ID for action_config)
curl -X POST http://localhost:8080/areas/ \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "action": "onedrive_new_file",
    "action_config": {
      "subscription_id": "'"${SUBSCRIPTION_ID}"'"
    },
    "reaction": "send_teams_message",
    "reaction_config": {
      "webhook_url": "https://epitechfr.webhook.office.com/webhookb2/YOUR_WEBHOOK_URL",
      "message": "📁 {creator_name} uploaded {file_name} ({file_size})"
    }
  }'

# 6. Test by uploading a file to OneDrive
```

### Complete Email → Teams Setup
```bash
# 1-2. Same authentication steps as above

# 3. Create Outlook subscription (capture subscription ID)
OUTLOOK_SUBSCRIPTION_ID=$(curl -s -X POST http://localhost:8080/microsoft/outlook/subscribe \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "mailbox_folder": "inbox"
  }' | jq -r '.subscription.subscription_id')

echo "Outlook subscription ID: $OUTLOOK_SUBSCRIPTION_ID"

# 4. Create AREA
curl -X POST http://localhost:8080/areas/ \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "action": "email_received",
    "action_config": {
      "subscription_id": "'"${OUTLOOK_SUBSCRIPTION_ID}"'"
    },
    "reaction": "send_teams_message",
    "reaction_config": {
      "webhook_url": "YOUR_WEBHOOK_URL",
      "message": "📧 New email from {sender_name}: {subject}"
    }
  }'

# 5. Test by sending an email to your Microsoft account
```

### Complete OneDrive → Email Setup
```bash
# 1-2. Same authentication steps as above

# 3. Create OneDrive subscription (capture subscription ID)
SUBSCRIPTION_ID=$(curl -s -X POST http://localhost:8080/microsoft/onedrive/subscribe \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "folder_path": "root"
  }' | jq -r '.subscription.subscription_id')

echo "OneDrive subscription ID: $SUBSCRIPTION_ID"

# 4. Create AREA to send email when file is uploaded
curl -X POST http://localhost:8080/areas/ \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "action": "onedrive_new_file",
    "action_config": {
      "subscription_id": "'"${SUBSCRIPTION_ID}"'"
    },
    "reaction": "send_outlook_email",
    "reaction_config": {
      "to_recipients": ["recipient@example.com"],
      "subject": "New file uploaded: {file_name}",
      "body": "Hello,\n\n{creator_name} uploaded a new file called {file_name} ({file_size}).\n\nView it here: {web_url}\n\nBest regards,\nAREA Bot",
      "body_type": "Text"
    }
  }'

# 5. Test by uploading a file to OneDrive
```

**Note:** The `body_type` can be either:
- `"Text"` - Plain text email (default)
- `"HTML"` - HTML formatted email

### Complete Email → OneDrive File Setup
```bash
# 1-2. Same authentication steps as above

# 3. Create Outlook subscription (capture subscription ID)
OUTLOOK_SUBSCRIPTION_ID=$(curl -s -X POST http://localhost:8080/microsoft/outlook/subscribe \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "mailbox_folder": "inbox"
  }' | jq -r '.subscription.subscription_id')

echo "Outlook subscription ID: $OUTLOOK_SUBSCRIPTION_ID"

# 4. Create AREA to save email details to OneDrive
curl -X POST http://localhost:8080/areas/ \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "action": "email_received",
    "action_config": {
      "subscription_id": "'"${OUTLOOK_SUBSCRIPTION_ID}"'",
      "mailbox_folder": "inbox"
    },
    "reaction": "create_onedrive_file",
    "reaction_config": {
      "file_name": "email-{sender_name}-{received_at}.txt",
      "folder_path": "root",
      "message": "Email received from {sender_name} ({sender_email})\n\nSubject: {subject}\nReceived: {received_at}\nImportance: {importance}\nHas attachments: {has_attachments}\n\nPreview:\n{body_preview}\n\nView online: {web_link}",
      "content_type": "text/plain"
    }
  }'

# 5. Test by sending an email to your Microsoft account
# Check OneDrive root folder for the created file
```

**Template Variables Available for OneDrive File Reaction:**
- `{file_name}` - Use in both file_name and message
- `{folder_path}` - Destination folder ("root" or folder ID)
- `{message}` - File content (supports all action payload variables)
- `{content_type}` - MIME type (default: "text/plain", can also be "application/json", "text/html", etc.)

**Common File Naming Patterns:**
- Timestamped: `"email-log-{received_at}.txt"`
- Sender-based: `"email-from-{sender_name}.txt"`
- Subject-based: `"email-{subject}.txt"` (be careful with special characters)
- Unique ID: `"email-{message_id}.txt"`

**Note:** 
- Invalid filename characters (`:`, `/`, `\`, `<`, `>`, `"`, `|`, `?`, `*`) are automatically replaced with underscores
- Template variables work in both `file_name` and `message` fields

---

## Troubleshooting

### Subscriptions Not Working
- Verify `SERVER_EXTERNAL_ADDRESS` is set correctly in `.env`
- Verify ngrok is running: `curl https://your-ngrok-url.ngrok-free.dev/`
- Check subscription expiry: OneDrive expires after 1 hour, Outlook after 3 days
- Ensure Microsoft is connected: `curl http://localhost:8080/microsoft/status -H "Authorization: Bearer $TOKEN"`
- Check backend logs for errors

### No Teams Messages
- Verify webhook URL is correct (test with curl)
- Check that AREA exists: `curl http://localhost:8080/areas/ -H "Authorization: Bearer $TOKEN"`
- Verify template variables are correct (check backend logs)

### Token Expired
```bash
# Re-login and update token
export TOKEN=$(curl -s -X POST http://localhost:8080/auth/login \
  -H 'Content-Type: application/json' \
  -d '{"email": "testuser@example.com", "password": "testpass123"}' \
  | jq -r .access_token)
```

### Microsoft Connection Lost
```bash
# Disconnect and reconnect
curl -X POST http://localhost:8080/microsoft/disconnect \
  -H "Authorization: Bearer $TOKEN"

curl -i http://localhost:8080/microsoft/auth \
  -H "Authorization: Bearer $TOKEN"
# Follow redirect URL
```

---

## Environment Variables

Set these in your `.env` file:

```env
# Microsoft OAuth
MICROSOFT_CLIENT_ID=your-client-id
MICROSOFT_CLIENT_SECRET=your-client-secret

# GitHub OAuth
GITHUB_CLIENT_ID=your-github-client-id
GITHUB_CLIENT_SECRET=your-github-client-secret

# Steam Web API (get from https://steamcommunity.com/dev/apikey)
STEAM_API_KEY=your-steam-api-key

# Ngrok URL for webhooks (REQUIRED for OneDrive/Outlook subscriptions)
SERVER_EXTERNAL_ADDRESS="https://your-ngrok-url.ngrok-free.dev"
```

**Important Notes:**
- `SERVER_EXTERNAL_ADDRESS` is **required** for webhook subscriptions to work
- `STEAM_API_KEY` is **required** for Steam integration to work
- Do not include a trailing slash in the URL
- The URL must be HTTPS (ngrok provides this automatically)
- You need to restart the backend server after changing these values

---

## Quick Reference

| Service | Auth Endpoint | Subscription Endpoint | Webhook Endpoint |
|---------|--------------|----------------------|------------------|
| Outlook | `/microsoft/auth` | `/microsoft/outlook/subscribe` | `/microsoft/outlook/webhook` |
| OneDrive | `/microsoft/auth` | `/microsoft/onedrive/subscribe` | `/microsoft/onedrive/webhook` |
| GitHub | `/github/auth` | N/A (webhook configured on GitHub) | `/github/webhook` |
| Steam | `/steam/auth` | N/A (automatic polling every 5 min) | N/A |

| Action | Reaction | Use Case |
|--------|----------|----------|
| `email_received` | `send_teams_message` | Notify team of important emails |
| `email_received` | `create_onedrive_file` | Archive email details to OneDrive |
| `onedrive_new_file` | `send_teams_message` | Alert when files are uploaded |
| `onedrive_new_file` | `send_outlook_email` | Email notification for new files |
| `email_sent` | `create_github_issue` | Track sent proposals as issues |
| `github_push` | `send_teams_message` | Notify team of code changes |
| `steam_started_playing` | `send_teams_message` | Notify friends when you start gaming |
| `steam_new_game` | `send_outlook_email` | Email notification for new games in library |

---

**Last Updated:** November 3, 2025
