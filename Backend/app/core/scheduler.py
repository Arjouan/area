"""
Background task scheduler for periodic jobs like Steam polling.
Uses APScheduler to run tasks in the background.
"""
from apscheduler.schedulers.asyncio import AsyncIOScheduler
from apscheduler.triggers.interval import IntervalTrigger
from sqlalchemy.orm import Session
from app.core.database import SessionLocal
from app.services.steam.polling import poll_steam_changes
from app.services.microsoft.outlook.subscription import check_and_renew_expiring_subscriptions


scheduler = AsyncIOScheduler()


async def steam_polling_job():
    """Job that polls Steam for changes."""
    db: Session = SessionLocal()
    try:
        await poll_steam_changes(db)
    except Exception as e:
        print(f"[Scheduler] Error in Steam polling job: {e}")
    finally:
        db.close()


async def outlook_subscription_renewal_job():
    """Job that checks and renews expiring Outlook subscriptions."""
    db: Session = SessionLocal()
    try:
        await check_and_renew_expiring_subscriptions(db)
    except Exception as e:
        print(f"[Scheduler] Error in Outlook subscription renewal job: {e}")
    finally:
        db.close()


def start_scheduler():
    """Start the background scheduler with all jobs."""
    print("[Scheduler] Starting background scheduler...")
    
    # Add Steam polling job - runs every 1 minute
    scheduler.add_job(
        steam_polling_job,
        trigger=IntervalTrigger(minutes=1),
        id="steam_polling",
        name="Poll Steam for changes",
        replace_existing=True
    )
    
    # Add Outlook subscription renewal job - runs every 12 hours
    scheduler.add_job(
        outlook_subscription_renewal_job,
        trigger=IntervalTrigger(hours=12),
        id="outlook_renewal",
        name="Renew expiring Outlook subscriptions",
        replace_existing=True
    )
    
    # You can add more jobs here
    # scheduler.add_job(other_job, trigger=IntervalTrigger(hours=1), ...)
    
    scheduler.start()
    print("[Scheduler] Scheduler started successfully")


def stop_scheduler():
    """Stop the background scheduler."""
    print("[Scheduler] Stopping background scheduler...")
    scheduler.shutdown()
    print("[Scheduler] Scheduler stopped")
