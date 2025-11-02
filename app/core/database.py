import pymysql
import asyncio
import logging
from contextlib import contextmanager
from app.core.config import settings

logger = logging.getLogger(__name__)

DB_CONFIG = {
    "host": settings.db_host,
    "user": settings.db_user,
    "password": settings.db_password,
    "database": settings.db_name,
    "cursorclass": pymysql.cursors.DictCursor,
    "autocommit": True
}

@contextmanager
def get_db():
    conn = pymysql.connect(**DB_CONFIG)
    try:
        yield conn
    finally:
        conn.close()

# Global connection for async operations
_connection = None

async def init_database():
    """Initialize database connection"""
    global _connection
    try:
        _connection = pymysql.connect(**DB_CONFIG)
        logger.info("✅ Database connection initialized successfully")
    except Exception as e:
        logger.error(f"❌ Failed to initialize database connection: {e}")
        raise

async def close_database():
    """Close database connection"""
    global _connection
    if _connection:
        _connection.close()
        _connection = None
        logger.info("🔌 Database connection closed")

class DatabaseOperations:
    """Database operations class for async operations"""
    
    @staticmethod
    async def execute_query(query: str, fetch: bool = True, params: tuple = None):
        """Execute a SQL query"""
        global _connection
        
        if not _connection:
            await init_database()
        
        try:
            with _connection.cursor() as cursor:
                if params:
                    cursor.execute(query, params)
                else:
                    cursor.execute(query)
                
                if fetch:
                    result = cursor.fetchall()
                    return result
                else:
                    _connection.commit()
                    return cursor.rowcount
                    
        except Exception as e:
            logger.error(f"Database query error: {e}")
            logger.error(f"Query: {query[:100]}...")
            raise
    
    @staticmethod
    async def execute_many(query: str, params_list: list):
        """Execute a SQL query with multiple parameter sets"""
        global _connection
        
        if not _connection:
            await init_database()
        
        try:
            with _connection.cursor() as cursor:
                cursor.executemany(query, params_list)
                _connection.commit()
                return cursor.rowcount
                
        except Exception as e:
            logger.error(f"Database query error: {e}")
            logger.error(f"Query: {query[:100]}...")
            raise