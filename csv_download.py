import snowflake.connector    
import pandas as pd    
import os  
from dotenv import load_dotenv
  
# Load environment variables from .env file  
load_dotenv()
  
# Specify your desired file path    
output_path = r'C:\Users\6135532\OneDrive - Thomson Reuters Incorporated\Documents\GitHub\ABS\modeling\SALES_TRANS.csv'   
# Or for Linux/Mac: output_path = "/home/username/documents/snowflake_data.csv"
    
# Create directory if it doesn't exist    
os.makedirs(os.path.dirname(output_path), exist_ok=True)
  
try:  
    # Connect to Snowflake  
    conn = snowflake.connector.connect(        
        user=os.getenv('SNOWFLAKE_USER'),      
        password=os.getenv('SNOWFLAKE_PASSWORD'),      
        account=os.getenv('SNOWFLAKE_ACCOUNT'),      
        warehouse='SALES_VISION_360',        
        database='MYDATABASE',        
        schema='ABSSALESVISION360'        
    )
      
    print("Connected to Snowflake successfully!")
      
    cursor = conn.cursor()
      
    # Update with your actual table name  
    query = "SELECT * FROM MYDATABASE.ABSSALESVISION360.SALES_TRANS"  
      
    print("Executing query...")  
    cursor.execute(query)
      
    print("Fetching data...")  
    # Fetch results and save to specified path    
    df = cursor.fetch_pandas_all()
      
    print(f"Writing {len(df)} rows to CSV...")  
    df.to_csv(output_path, index=False)
      
    print(f"✓ CSV file downloaded successfully to: {output_path}")  
    print(f"  - Total rows: {len(df)}")  
    print(f"  - Total columns: {len(df.columns)}")
      
except snowflake.connector.errors.ProgrammingError as e:  
    print(f"✗ Snowflake query error: {e}")  
except snowflake.connector.errors.DatabaseError as e:  
    print(f"✗ Snowflake connection error: {e}")  
except Exception as e:  
    print(f"✗ Error: {e}")  
finally:  
    # Close connections  
    if 'cursor' in locals():  
        cursor.close()  
    if 'conn' in locals():  
        conn.close()  
    print("Connection closed.")  