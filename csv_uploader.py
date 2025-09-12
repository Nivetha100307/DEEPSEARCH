#!/usr/bin/env python3
"""
CSV to Database Upload Tool
Supports both MongoDB and PostgreSQL
"""

import pandas as pd
import numpy as np
import json
from typing import Optional, Dict, Any, List
import logging
from datetime import datetime

# Database connection libraries
try:
    import pymongo
    from pymongo import MongoClient
    MONGODB_AVAILABLE = True
except ImportError:
    MONGODB_AVAILABLE = False
    print("MongoDB support not available. Install: pip install pymongo")

try:
    import psycopg2
    import psycopg2.extras
    from sqlalchemy import create_engine, text
    import sqlalchemy as sa
    POSTGRESQL_AVAILABLE = True
except ImportError:
    POSTGRESQL_AVAILABLE = False
    print("PostgreSQL support not available. Install: pip install psycopg2-binary sqlalchemy pandas")

# Setup logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

class CSVToDBUploader:
    """Main class for uploading CSV data to databases"""
    
    def __init__(self):
        self.df = None
        self.mongo_client = None
        self.postgres_engine = None
    
    def load_csv(self, file_path: str, **kwargs) -> pd.DataFrame:
        """
        Load CSV file with robust parsing
        
        Args:
            file_path: Path to CSV file
            **kwargs: Additional pandas read_csv arguments
        """
        default_kwargs = {
            'encoding': 'utf-8',
            'low_memory': False,
            'na_values': ['', 'NA', 'N/A', 'null', 'NULL', 'None'],
            'keep_default_na': True,
            'skip_blank_lines': True
        }
        default_kwargs.update(kwargs)
        
        try:
            logger.info(f"Loading CSV file: {file_path}")
            self.df = pd.read_csv(file_path, **default_kwargs)
            
            # Clean column names
            self.df.columns = self.df.columns.str.strip()
            
            logger.info(f"Successfully loaded {len(self.df)} rows and {len(self.df.columns)} columns")
            logger.info(f"Columns: {list(self.df.columns)}")
            
            return self.df
            
        except Exception as e:
            logger.error(f"Error loading CSV: {str(e)}")
            raise
    
    def preview_data(self, n_rows: int = 5) -> Dict[str, Any]:
        """Preview the loaded data"""
        if self.df is None:
            return {"error": "No data loaded"}
        
        return {
            "shape": self.df.shape,
            "columns": list(self.df.columns),
            "dtypes": self.df.dtypes.to_dict(),
            "head": self.df.head(n_rows).to_dict(),
            "null_counts": self.df.isnull().sum().to_dict(),
            "memory_usage": f"{self.df.memory_usage(deep=True).sum() / 1024 / 1024:.2f} MB"
        }
    
    def clean_data_for_mongo(self) -> pd.DataFrame:
        """Clean and prepare data for MongoDB"""
        if self.df is None:
            raise ValueError("No data loaded")
        
        df_clean = self.df.copy()
        
        # Replace NaN values with None for MongoDB
        df_clean = df_clean.replace({np.nan: None})
        
        # Convert datetime columns
        for col in df_clean.columns:
            if df_clean[col].dtype == 'datetime64[ns]':
                df_clean[col] = df_clean[col].dt.to_pydatetime()
        
        return df_clean
    
    def upload_to_mongodb(self, 
                         connection_string: str,
                         database_name: str,
                         collection_name: str,
                         batch_size: int = 1000) -> Dict[str, Any]:
        """
        Upload data to MongoDB
        
        Args:
            connection_string: MongoDB connection string
            database_name: Database name
            collection_name: Collection name
            batch_size: Number of documents to insert per batch
        """
        if not MONGODB_AVAILABLE:
            return {"error": "MongoDB libraries not available"}
        
        if self.df is None:
            return {"error": "No data loaded"}
        
        try:
            # Connect to MongoDB
            logger.info("Connecting to MongoDB...")
            self.mongo_client = MongoClient(connection_string)
            db = self.mongo_client[database_name]
            collection = db[collection_name]
            
            # Clean data for MongoDB
            df_clean = self.clean_data_for_mongo()
            
            # Convert to list of dictionaries
            records = df_clean.to_dict('records')
            
            # Insert in batches
            logger.info(f"Inserting {len(records)} documents in batches of {batch_size}...")
            inserted_count = 0
            
            for i in range(0, len(records), batch_size):
                batch = records[i:i + batch_size]
                result = collection.insert_many(batch)
                inserted_count += len(result.inserted_ids)
                logger.info(f"Inserted batch {i//batch_size + 1}: {len(result.inserted_ids)} documents")
            
            # Create indexes for better query performance
            logger.info("Creating indexes...")
            
            # Create text index on string columns for search
            text_columns = df_clean.select_dtypes(include=['object']).columns
            if len(text_columns) > 0:
                index_fields = [(col, "text") for col in text_columns[:5]]  # Limit to 5 fields
                try:
                    collection.create_index(index_fields)
                    logger.info("Created text index")
                except Exception as e:
                    logger.warning(f"Could not create text index: {e}")
            
            return {
                "success": True,
                "database": database_name,
                "collection": collection_name,
                "inserted_count": inserted_count,
                "total_documents": collection.count_documents({}),
                "indexes": list(collection.list_indexes())
            }
            
        except Exception as e:
            logger.error(f"Error uploading to MongoDB: {str(e)}")
            return {"error": str(e)}
        
        finally:
            if self.mongo_client:
                self.mongo_client.close()
    
    def upload_to_postgresql(self,
                           connection_string: str,
                           table_name: str,
                           schema: str = 'public',
                           if_exists: str = 'replace') -> Dict[str, Any]:
        """
        Upload data to PostgreSQL
        
        Args:
            connection_string: PostgreSQL connection string
            table_name: Table name
            schema: Database schema
            if_exists: What to do if table exists ('fail', 'replace', 'append')
        """
        if not POSTGRESQL_AVAILABLE:
            return {"error": "PostgreSQL libraries not available"}
        
        if self.df is None:
            return {"error": "No data loaded"}
        
        try:
            # Connect to PostgreSQL
            logger.info("Connecting to PostgreSQL...")
            self.postgres_engine = create_engine(connection_string)
            
            # Clean column names for PostgreSQL
            df_clean = self.df.copy()
            df_clean.columns = [col.lower().replace(' ', '_').replace('-', '_') 
                               for col in df_clean.columns]
            
            # Upload data
            logger.info(f"Uploading {len(df_clean)} rows to table '{schema}.{table_name}'...")
            
            df_clean.to_sql(
                name=table_name,
                con=self.postgres_engine,
                schema=schema,
                if_exists=if_exists,
                index=False,
                chunksize=1000,
                method='multi'
            )
            
            # Get table info
            with self.postgres_engine.connect() as conn:
                # Get row count
                count_query = text(f"SELECT COUNT(*) FROM {schema}.{table_name}")
                row_count = conn.execute(count_query).scalar()
                
                # Get table structure
                info_query = text("""
                    SELECT column_name, data_type, is_nullable
                    FROM information_schema.columns
                    WHERE table_schema = :schema AND table_name = :table_name
                    ORDER BY ordinal_position
                """)
                columns_info = conn.execute(info_query, {
                    'schema': schema, 
                    'table_name': table_name
                }).fetchall()
            
            return {
                "success": True,
                "schema": schema,
                "table": table_name,
                "row_count": row_count,
                "columns": [{"name": col[0], "type": col[1], "nullable": col[2]} 
                           for col in columns_info],
                "action": if_exists
            }
            
        except Exception as e:
            logger.error(f"Error uploading to PostgreSQL: {str(e)}")
            return {"error": str(e)}
        
        finally:
            if self.postgres_engine:
                self.postgres_engine.dispose()

def main():
    """Example usage"""
    uploader = CSVToDBUploader()
    
    # Load CSV file
    csv_file = input("Enter path to CSV file: ").strip()
    try:
        uploader.load_csv(csv_file)
    except Exception as e:
        print(f"Error loading CSV: {e}")
        return
    
    # Preview data
    print("\n" + "="*50)
    print("DATA PREVIEW")
    print("="*50)
    preview = uploader.preview_data()
    print(f"Shape: {preview['shape']}")
    print(f"Columns: {preview['columns']}")
    print(f"Memory usage: {preview['memory_usage']}")
    print(f"Null counts: {preview['null_counts']}")
    
    # Choose database
    print("\n" + "="*50)
    print("CHOOSE DATABASE")
    print("="*50)
    print("1. MongoDB")
    print("2. PostgreSQL")
    
    choice = input("\nEnter choice (1 or 2): ").strip()
    
    if choice == "1":
        if not MONGODB_AVAILABLE:
            print("MongoDB libraries not installed!")
            return
        
        print("\nMONGODB UPLOAD")
        print("-" * 30)
        
        # Default connection string for local MongoDB
        default_conn = "mongodb://localhost:27017/"
        conn_string = input(f"Connection string [{default_conn}]: ").strip() or default_conn
        
        db_name = input("Database name [test_db]: ").strip() or "test_db"
        collection_name = input("Collection name [csv_data]: ").strip() or "csv_data"
        
        result = uploader.upload_to_mongodb(conn_string, db_name, collection_name)
        
        if result.get("success"):
            print(f"\n✅ Successfully uploaded to MongoDB!")
            print(f"Database: {result['database']}")
            print(f"Collection: {result['collection']}")
            print(f"Inserted: {result['inserted_count']} documents")
        else:
            print(f"\n❌ Error: {result.get('error')}")
    
    elif choice == "2":
        if not POSTGRESQL_AVAILABLE:
            print("PostgreSQL libraries not installed!")
            return
        
        print("\nPOSTGRESQL UPLOAD")
        print("-" * 30)
        
        # Default connection string for local PostgreSQL
        default_conn = "postgresql://username:password@localhost:5432/database_name"
        print(f"Example: {default_conn}")
        conn_string = input("Connection string: ").strip()
        
        if not conn_string:
            print("Connection string is required for PostgreSQL!")
            return
        
        table_name = input("Table name [csv_data]: ").strip() or "csv_data"
        schema = input("Schema [public]: ").strip() or "public"
        
        print("\nWhat to do if table exists?")
        print("1. Replace (drop and recreate)")
        print("2. Append (add to existing)")
        print("3. Fail (stop if exists)")
        
        action_choice = input("Choice [1]: ").strip() or "1"
        action_map = {"1": "replace", "2": "append", "3": "fail"}
        if_exists = action_map.get(action_choice, "replace")
        
        result = uploader.upload_to_postgresql(conn_string, table_name, schema, if_exists)
        
        if result.get("success"):
            print(f"\n✅ Successfully uploaded to PostgreSQL!")
            print(f"Schema: {result['schema']}")
            print(f"Table: {result['table']}")
            print(f"Rows: {result['row_count']}")
            print(f"Columns: {len(result['columns'])}")
        else:
            print(f"\n❌ Error: {result.get('error')}")
    
    else:
        print("Invalid choice!")

if __name__ == "__main__":
    main()