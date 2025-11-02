"""
Database schema initialization script
This script ensures the database schema is properly created before data initialization
"""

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


async def create_database_if_not_exists():
    """Tạo database nếu chưa tồn tại"""
    logger.info("Creating database if not exists...")
    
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
        logger.info(f"Processing statement {i+1}: {statement[:50]}...")
        try:
            logger.info(f"🔧 About to execute: {statement[:100]}...")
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
    
    logger.info(f"📊 Statement execution summary: {successful_statements} successful, {failed_statements} failed")
    
    if failed_statements > 0:
        logger.warning(f"⚠️ {failed_statements} statements failed. Please check the logs above.")


async def verify_tables():
    """Kiểm tra xem tất cả bảng đã được tạo chưa"""
    logger.info("Verifying tables...")
    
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
    
    logger.info(f"📊 Summary: {len(existing_tables)}/{len(required_tables)} tables exist")
    logger.info(f"Existing tables: {existing_tables}")
    
    if missing_tables:
        logger.error(f"Missing tables: {missing_tables}")
        return False
    
    return True


async def verify_foreign_keys():
    """Kiểm tra foreign key constraints"""
    logger.info("🔗 Verifying foreign key constraints...")
    
    # Expected foreign key relationships
    expected_fks = [
        ("Employee", "PositionID", "Position", "PositionID"),
        ("EmployeeSalary", "EmployeeID", "Employee", "EmployeeID"),
        ("MemberCard", "CustomerID", "Customer", "CustomerID"),
        ("Product", "SupplierID", "Supplier", "SupplierID"),
        ("Product", "CategoryID", "Category", "CategoryID"),
        ("ProductBatch", "ProductID", "Product", "ProductID"),
        ("ProductBatch", "SupplierID", "Supplier", "SupplierID"),
        ("InventoryLot", "WarehouseID", "Warehouse", "WarehouseID"),
        ("InventoryLot", "BatchID", "ProductBatch", "BatchID"),
        ("Counter", "CategoryID", "Category", "CategoryID"),
        ("Display", "CounterID", "Counter", "CounterID"),
        ("Display", "ProductID", "Product", "ProductID"),
        ("Order", "CustomerID", "Customer", "CustomerID"),
        ("Order", "EmployeeID", "Employee", "EmployeeID"),
        ("OrderDetail", "OrderID", "Order", "OrderID"),
        ("OrderDetail", "ProductID", "Product", "ProductID"),
        ("ManageProduct", "EmployeeID", "Employee", "EmployeeID"),
        ("ManageProduct", "ProductID", "Product", "ProductID")
    ]
    
    verified_fks = 0
    missing_fks = 0
    
    for child_table, child_column, parent_table, parent_column in expected_fks:
        try:
            # Check if foreign key constraint exists
            check_query = f"""
            SELECT COUNT(*) as count 
            FROM information_schema.KEY_COLUMN_USAGE 
            WHERE TABLE_SCHEMA = 'supermarket_db' 
            AND TABLE_NAME = '{child_table}' 
            AND COLUMN_NAME = '{child_column}'
            AND REFERENCED_TABLE_NAME = '{parent_table}'
            AND REFERENCED_COLUMN_NAME = '{parent_column}'
            """
            
            result = await DatabaseOperations.execute_query(check_query, fetch=True)
            if result and result[0]['count'] > 0:
                logger.info(f"✅ FK: {child_table}.{child_column} → {parent_table}.{parent_column}")
                verified_fks += 1
            else:
                logger.warning(f"❌ Missing FK: {child_table}.{child_column} → {parent_table}.{parent_column}")
                missing_fks += 1
        except Exception as e:
            logger.error(f"Could not verify FK {child_table}.{child_column}: {e}")
            missing_fks += 1
    
    logger.info(f"📊 FK Summary: {verified_fks} verified, {missing_fks} missing")
    return missing_fks == 0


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


async def main():
    """Hàm chính để khởi tạo schema"""
    try:
        logger.info("🚀 Starting database schema initialization...")
        
        # Khởi tạo database connection
        logger.info("📡 Initializing database connection...")
        await init_database()
        
        # Tạo database và tables
        logger.info("🏗️ Creating database and tables...")
        await create_database_if_not_exists()
        
        # Kiểm tra tables
        logger.info("🔍 Verifying table creation...")
        tables_ok = await verify_tables()
        
        # Kiểm tra foreign keys
        logger.info("🔗 Verifying foreign key constraints...")
        fks_ok = await verify_foreign_keys()
        
        if tables_ok and fks_ok:
            logger.info("🎉 Database schema initialization completed successfully!")
            logger.info("✅ All tables and foreign keys have been created and verified.")
            
            # Hiển thị thống kê tổng quan
            await show_database_summary()
        elif not tables_ok:
            logger.error("❌ Some tables are missing. Please check the SQL file.")
            logger.error("💡 Try running the script again or check for SQL syntax errors.")
            raise Exception("Schema initialization failed - missing tables")
        elif not fks_ok:
            logger.error("❌ Some foreign key constraints are missing.")
            logger.error("💡 Check the SQL file for foreign key definitions.")
            raise Exception("Schema initialization failed - missing foreign keys")
        
    except Exception as e:
        logger.error(f"💥 Error during schema initialization: {e}")
        logger.error("🔧 Please check your database connection and SQL syntax.")
        raise
    finally:
        logger.info("🔌 Closing database connection...")
        await close_database()


if __name__ == "__main__":
    asyncio.run(main())
