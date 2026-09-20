import asyncio
import httpx

# Paste your Microsoft access token here (get it from the database or /microsoft/status endpoint)
ACCESS_TOKEN = "YOUR_TOKEN_HERE"

GRAPH_BASE_URL = "https://graph.microsoft.com/v1.0"


async def list_all_subscriptions(access_token: str):
    """List all Microsoft Graph subscriptions."""
    async with httpx.AsyncClient() as client:
        response = await client.get(
            f"{GRAPH_BASE_URL}/subscriptions",
            headers={
                "Authorization": f"Bearer {access_token}",
                "Accept": "application/json",
            },
            timeout=10.0,
        )
        response.raise_for_status()
        data = response.json()
        return data.get("value", [])


async def delete_subscription(access_token: str, subscription_id: str):
    """Delete a specific subscription."""
    async with httpx.AsyncClient() as client:
        response = await client.delete(
            f"{GRAPH_BASE_URL}/subscriptions/{subscription_id}",
            headers={
                "Authorization": f"Bearer {access_token}",
            },
            timeout=10.0,
        )
        if response.status_code in (202, 204):
            return True
        elif response.status_code == 404:
            print(f"  ⚠️  Subscription {subscription_id} not found (already deleted?)")
            return False
        else:
            print(f"  ❌ Failed to delete {subscription_id}: {response.status_code} - {response.text}")
            return False


async def cleanup_all_subscriptions():
    """Main cleanup function."""
    print("🔍 Fetching all Microsoft Graph subscriptions...\n")
    
    try:
        subscriptions = await list_all_subscriptions(ACCESS_TOKEN)
        
        if not subscriptions:
            print("✅ No subscriptions found!")
            return
        
        print(f"Found {len(subscriptions)} subscription(s):\n")
        
        for i, sub in enumerate(subscriptions, 1):
            sub_id = sub.get("id")
            resource = sub.get("resource")
            expires = sub.get("expirationDateTime")
            notification_url = sub.get("notificationUrl")
            
            print(f"{i}. Subscription ID: {sub_id}")
            print(f"   Resource: {resource}")
            print(f"   Expires: {expires}")
            print(f"   Webhook: {notification_url}")
            print()
        
        # Ask for confirmation
        print("\n⚠️  Do you want to DELETE ALL these subscriptions? (yes/no)")
        choice = input("> ").strip().lower()
        
        if choice != "yes":
            print("❌ Cancelled. No subscriptions deleted.")
            return
        
        print("\n🗑️  Deleting all subscriptions...\n")
        
        deleted_count = 0
        for sub in subscriptions:
            sub_id = sub.get("id")
            print(f"Deleting {sub_id}...", end=" ")
            
            if await delete_subscription(ACCESS_TOKEN, sub_id):
                print("✅ Deleted")
                deleted_count += 1
            else:
                print("❌ Failed")
        
        print(f"\n✅ Cleanup complete! Deleted {deleted_count}/{len(subscriptions)} subscriptions.")
        
    except httpx.HTTPStatusError as e:
        print(f"❌ HTTP Error: {e}")
        print(f"Response: {e.response.text}")
    except Exception as e:
        print(f"❌ Error: {e}")


if __name__ == "__main__":
    if ACCESS_TOKEN == "YOUR_TOKEN_HERE":
        print("❌ Error: Please set your ACCESS_TOKEN in the script first!")
        print("\nTo get your token:")
        print("1. Run: curl -X GET http://localhost:8080/microsoft/status -H 'Authorization: Bearer $TOKEN'")
        print("2. Or query the database: SELECT microsoft_user_token FROM users WHERE email='your@email.com';")
        exit(1)
    
    asyncio.run(cleanup_all_subscriptions())
