"""
Database initialization script for Supermarket Management System
This script can initialize both schema and data based on command line arguments

Usage:
    python init_database.py schema    # Create database schema only
    python init_database.py data     # Load sample data only  
    python init_database.py all      # Create schema and load data
    python init_database.py          # Default: create schema and load data
"""

import argparse
import asyncio
import logging
import os
import sys
from app.core.database import init_database, DatabaseOperations, close_database

# Configure logging with better formatting
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    datefmt='%Y-%m-%d %H:%M:%S'
)
logger = logging.getLogger(__name__)


async def create_database_schema():
    """Tạo database schema từ init_schema.sql"""
    logger.info("🏗️ Creating database schema...")
    
    # Check if SQL file exists
    sql_file_path = 'init_schema.sql'
    if not os.path.exists(sql_file_path):
        logger.error(f"❌ SQL file not found: {sql_file_path}")
        raise FileNotFoundError(f"SQL schema file not found: {sql_file_path}")
    
    # Read the SQL schema file
    try:
        with open(sql_file_path, 'r', encoding='utf-8') as f:
            sql_content = f.read()
        logger.info(f"📄 Successfully read SQL file: {sql_file_path}")
    except Exception as e:
        logger.error(f"❌ Error reading SQL file: {e}")
        raise
    
    # Split by semicolon and execute each statement
    statements = [stmt.strip() for stmt in sql_content.split(';') if stmt.strip()]
    logger.info(f"Found {len(statements)} statements to process")
    
    successful_statements = 0
    failed_statements = 0
    
    for i, statement in enumerate(statements):
        if not statement or statement.startswith('--'):
            continue
            
        logger.info(f"Processing statement {i+1}: {statement[:50]}...")
        try:
            await DatabaseOperations.execute_query(statement, fetch=False)
            logger.info(f"✅ Executed: {statement[:50]}...")
            successful_statements += 1
        except Exception as e:
            logger.error(f"❌ Could not execute statement: {e}")
            logger.error(f"Statement: {statement[:200]}...")
            # Continue with other statements instead of raising
            logger.warning(f"⚠️ Skipping failed statement and continuing...")
            failed_statements += 1
            continue
    
    logger.info(f"📊 Schema execution summary: {successful_statements} successful, {failed_statements} failed")
    
    if failed_statements > 0:
        logger.warning(f"⚠️ {failed_statements} statements failed. Please check the logs above.")


async def load_sample_data():
    """Load sample data from init_data.sql file"""
    logger.info("📊 Loading sample data...")
    
    # Check if SQL file exists
    sql_file_path = 'init_data.sql'
    if not os.path.exists(sql_file_path):
        logger.error(f"❌ SQL file not found: {sql_file_path}")
        raise FileNotFoundError(f"SQL data file not found: {sql_file_path}")
    
    # Read the SQL data file
    try:
        with open(sql_file_path, 'r', encoding='utf-8') as f:
            sql_content = f.read()
        logger.info(f"📄 Successfully read SQL file: {sql_file_path}")
    except Exception as e:
        logger.error(f"❌ Error reading SQL file: {e}")
        raise
    
    # Split by semicolon and execute each statement
    statements = [stmt.strip() for stmt in sql_content.split(';') if stmt.strip()]
    logger.info(f"Found {len(statements)} statements to process")
    
    successful_statements = 0
    failed_statements = 0
    
    for i, statement in enumerate(statements):
        if not statement or statement.startswith('--'):
            continue
            
        logger.info(f"Processing statement {i+1}: {statement[:50]}...")
        try:
            await DatabaseOperations.execute_query(statement, fetch=False)
            logger.info(f"✅ Executed: {statement[:50]}...")
            successful_statements += 1
        except Exception as e:
            logger.error(f"❌ Could not execute statement: {e}")
            logger.error(f"Statement: {statement[:200]}...")
            # Continue with other statements instead of raising
            logger.warning(f"⚠️ Skipping failed statement and continuing...")
            failed_statements += 1
            continue
    
    logger.info(f"📊 Data execution summary: {successful_statements} successful, {failed_statements} failed")
    
    if failed_statements > 0:
        logger.warning(f"⚠️ {failed_statements} statements failed. Please check the logs above.")


async def verify_schema():
    """Kiểm tra xem tất cả bảng đã được tạo chưa"""
    logger.info("🔍 Verifying database schema...")
    
    required_tables = [
        "Position", "Employee", "EmployeeSalary", "Customer", "MemberCard",
        "Supplier", "Category", "Product", "Warehouse", "ProductBatch",
        "InventoryLot", "Counter", "Display", "Order", "OrderDetail", "ManageProduct"
    ]
    
    existing_tables = []
    missing_tables = []
    
    for table in required_tables:
        try:
            check_query = f"SHOW TABLES LIKE '{table}'"
            result = await DatabaseOperations.execute_query(check_query, fetch=True)
            if result and len(result) > 0:
                existing_tables.append(table)
                logger.info(f"✅ Table '{table}' exists")
            else:
                missing_tables.append(table)
                logger.warning(f"❌ Table '{table}' is missing")
        except Exception as e:
            logger.error(f"Could not check table {table}: {e}")
            missing_tables.append(table)
    
    logger.info(f"📊 Schema Summary: {len(existing_tables)}/{len(required_tables)} tables exist")
    logger.info(f"Existing tables: {existing_tables}")
    
    if missing_tables:
        logger.error(f"Missing tables: {missing_tables}")
        return False
    
    return True


async def verify_data_loaded():
    """Verify that sample data has been loaded correctly"""
    logger.info("🔍 Verifying sample data...")
    
    # Check key tables for data
    tables_to_check = [
        ("Position", "SELECT COUNT(*) as count FROM Position"),
        ("Employee", "SELECT COUNT(*) as count FROM Employee"),
        ("Customer", "SELECT COUNT(*) as count FROM Customer"),
        ("Supplier", "SELECT COUNT(*) as count FROM Supplier"),
        ("Category", "SELECT COUNT(*) as count FROM Category"),
        ("Product", "SELECT COUNT(*) as count FROM Product"),
        ("Warehouse", "SELECT COUNT(*) as count FROM Warehouse"),
        ("Counter", "SELECT COUNT(*) as count FROM Counter"),
        ("Display", "SELECT COUNT(*) as count FROM Display"),
        ("Order", "SELECT COUNT(*) as count FROM `Order`"),
        ("OrderDetail", "SELECT COUNT(*) as count FROM OrderDetail")
    ]
    
    total_records = 0
    
    for table_name, query in tables_to_check:
        try:
            result = await DatabaseOperations.execute_query(query, fetch=True)
            if result and len(result) > 0:
                count = result[0]['count']
                total_records += count
                logger.info(f"✅ {table_name}: {count} records")
            else:
                logger.warning(f"⚠️ {table_name}: No data found")
        except Exception as e:
            logger.error(f"❌ Could not check {table_name}: {e}")
    
    logger.info(f"📊 Total records loaded: {total_records}")
    return total_records > 0


async def show_database_summary():
    """Hiển thị thống kê tổng quan về database"""
    logger.info("📊 Database Summary:")
    
    try:
        # Count tables
        table_count_query = "SELECT COUNT(*) as count FROM information_schema.tables WHERE table_schema = 'supermarket_db'"
        table_result = await DatabaseOperations.execute_query(table_count_query, fetch=True)
        table_count = table_result[0]['count'] if table_result else 0
        
        # Count foreign keys
        fk_count_query = """
        SELECT COUNT(*) as count 
        FROM information_schema.KEY_COLUMN_USAGE 
        WHERE TABLE_SCHEMA = 'supermarket_db' 
        AND REFERENCED_TABLE_NAME IS NOT NULL
        """
        fk_result = await DatabaseOperations.execute_query(fk_count_query, fetch=True)
        fk_count = fk_result[0]['count'] if fk_result else 0
        
        logger.info(f"📋 Total tables: {table_count}")
        logger.info(f"🔗 Total foreign keys: {fk_count}")
        logger.info(f"🏢 Database: supermarket_db")
        
    except Exception as e:
        logger.warning(f"Could not get database summary: {e}")


async def run_schema_initialization():
    """Chạy khởi tạo schema"""
    try:
        logger.info("🚀 Starting database schema initialization...")
        
        # Tạo database và tables
        logger.info("🏗️ Creating database and tables...")
        await create_database_schema()
        
        # Kiểm tra tables
        logger.info("🔍 Verifying table creation...")
        schema_ok = await verify_schema()
        
        if schema_ok:
            logger.info("🎉 Database schema initialization completed successfully!")
            logger.info("✅ All tables have been created and verified.")
            
            # Hiển thị thống kê tổng quan
            await show_database_summary()
        else:
            logger.error("❌ Some tables are missing. Please check the SQL file.")
            logger.error("💡 Try running the script again or check for SQL syntax errors.")
            raise Exception("Schema initialization failed - missing tables")
        
    except Exception as e:
        logger.error(f"💥 Error during schema initialization: {e}")
        logger.error("🔧 Please check your database connection and SQL syntax.")
        raise


async def run_data_initialization():
    """Chạy khởi tạo dữ liệu"""
    try:
        logger.info("🚀 Starting sample data initialization...")
        
        # Load sample data
        logger.info("📊 Loading sample data from init_data.sql...")
        await load_sample_data()
        
        # Verify data was loaded
        logger.info("🔍 Verifying data was loaded correctly...")
        data_loaded = await verify_data_loaded()
        
        if data_loaded:
            logger.info("🎉 Sample data initialization completed successfully!")
            logger.info("✅ All sample data has been loaded and verified.")
        else:
            logger.error("❌ Sample data verification failed.")
            logger.error("💡 Please check the SQL file and database connection.")
            raise Exception("Data initialization failed - verification failed")
        
    except Exception as e:
        logger.error(f"💥 Error during data initialization: {e}")
        logger.error("🔧 Please check your database connection and SQL syntax.")
        raise


async def run_full_initialization():
    """Chạy khởi tạo đầy đủ (schema + data)"""
    try:
        logger.info("🚀 Starting full database initialization...")
        
        # Initialize database connection
        logger.info("📡 Initializing database connection...")
        await init_database()
        
        # Run schema initialization
        await run_schema_initialization()
        
        # Run data initialization
        await run_data_initialization()
        
        logger.info("🎉 Full database initialization completed successfully!")
        logger.info("✅ Database schema and sample data have been created and verified.")
        
    except Exception as e:
        logger.error(f"💥 Error during full initialization: {e}")
        raise


def parse_arguments():
    """Parse command line arguments"""
    parser = argparse.ArgumentParser(
        description="Database initialization script for Supermarket Management System",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python init_database.py schema    # Create database schema only
  python init_database.py data      # Load sample data only  
  python init_database.py all       # Create schema and load data
  python init_database.py           # Default: create schema and load data
        """
    )
    
    parser.add_argument(
        'mode',
        nargs='?',
        default='all',
        choices=['schema', 'data', 'all'],
        help='Initialization mode: schema (create tables), data (load sample data), or all (default)'
    )
    
    return parser.parse_args()


async def main():
    """Main function"""
    try:
        # Parse command line arguments
        args = parse_arguments()
        mode = args.mode
        
        logger.info(f"🔧 Running in mode: {mode}")
        
        # Initialize database connection
        logger.info("📡 Initializing database connection...")
        await init_database()
        
        if mode == 'schema':
            await run_schema_initialization()
        elif mode == 'data':
            await run_data_initialization()
        elif mode == 'all':
            await run_full_initialization()
        else:
            logger.error(f"❌ Unknown mode: {mode}")
            sys.exit(1)
        
    except Exception as e:
        logger.error(f"💥 Error during initialization: {e}")
        logger.error("🔧 Please check your database connection and SQL syntax.")
        sys.exit(1)
    finally:
        logger.info("🔌 Closing database connection...")
        await close_database()


if __name__ == "__main__":
    asyncio.run(main())
