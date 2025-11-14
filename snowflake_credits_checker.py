import snowflake.connector        
import os    
from dotenv import load_dotenv
  
# Load environment variables  
load_dotenv()
    
# Establish connection to Snowflake (without specifying warehouse/database)  
conn = snowflake.connector.connect(  
    user=os.getenv('SNOWFLAKE_USER'),      
    password=os.getenv('SNOWFLAKE_PASSWORD'),      
    account=os.getenv('SNOWFLAKE_ACCOUNT')  
)
        
# Create a cursor object        
cur = conn.cursor()
  
print("=" * 60)  
print("CHECKING AVAILABLE SNOWFLAKE RESOURCES")  
print("=" * 60)
  
# Check available warehouses  
print("\n✓ Available WAREHOUSES:")  
try:  
    cur.execute("SHOW WAREHOUSES")  
    warehouses = cur.fetchall()  
    if warehouses:  
        for wh in warehouses:  
            print(f"  - {wh[0]}")  
    else:  
        print("  (No warehouses found)")  
except Exception as e:  
    print(f"  Error: {e}")
  
# Check available databases  
print("\n✓ Available DATABASES:")  
try:  
    cur.execute("SHOW DATABASES")  
    databases = cur.fetchall()  
    if databases:  
        for db in databases:  
            print(f"  - {db[1]}")  
    else:  
        print("  (No databases found)")  
except Exception as e:  
    print(f"  Error: {e}")
  
print("\n" + "=" * 60)  
print("Copy the correct names from above and update your script!")  
print("=" * 60)
  
# Close connection  
cur.close()  
conn.close()  