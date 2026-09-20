"""
Database migration utilities for applying schema changes
"""
from sqlalchemy import text
from sqlalchemy.orm import Session
from app.core.database import engine
import logging

logger = logging.getLogger(__name__)


def run_migrations():
    logger.info("Running database migrations...")
    
    with Session(engine) as session:
        try:
            _add_steam_columns(session)
            _add_areas_config_columns(session)
            
            session.commit()
            logger.info("All migrations completed successfully")
        except Exception as e:
            session.rollback()
            logger.error(f"Migration failed: {e}")
            raise


def _add_steam_columns(session: Session):
    try:
        result = session.execute(text("""
            SELECT column_name 
            FROM information_schema.columns 
            WHERE table_name='users' AND column_name='steam_id'
        """))
        
        if result.fetchone() is None:
            logger.info("Adding Steam columns to users table...")
            
            session.execute(text("""
                ALTER TABLE users 
                ADD COLUMN steam_id VARCHAR,
                ADD COLUMN steam_api_key VARCHAR,
                ADD COLUMN steam_user_data JSONB
            """))
            
            logger.info("Steam columns added successfully")
        else:
            logger.info("Steam columns already exist, skipping migration")
            
    except Exception as e:
        logger.error(f"Failed to add Steam columns: {e}")
        raise


def _add_areas_config_columns(session: Session):
    try:
        result = session.execute(text("""
            SELECT column_name 
            FROM information_schema.columns 
            WHERE table_name='areas' AND column_name='action_config'
        """))
        
        if result.fetchone() is None:
            logger.info("Adding config columns to areas table...")
            
            session.execute(text("""
                ALTER TABLE areas 
                ADD COLUMN action_config JSONB NOT NULL DEFAULT '{}'::jsonb,
                ADD COLUMN reaction_config JSONB NOT NULL DEFAULT '{}'::jsonb
            """))
            
            logger.info("Areas config columns added successfully")
        else:
            logger.info("Areas config columns already exist, skipping migration")
            
    except Exception as e:
        logger.error(f"Failed to add areas config columns: {e}")
        raise
