import snowflake.connector      
import pandas as pd    
import os    
from dotenv import load_dotenv
    
# Load environment variables from .env file    
load_dotenv()
    
# Establish connection to Snowflake      
conn = snowflake.connector.connect(      
    user=os.getenv('SNOWFLAKE_USER'),    
    password=os.getenv('SNOWFLAKE_PASSWORD'),    
    account=os.getenv('SNOWFLAKE_ACCOUNT'),    
    warehouse='SALES_VISION_360',      
    database='MYDATABASE',      
    schema='ABSSALESVISION360'      
)
      
# Create a cursor object      
cur = conn.cursor()
    
# Specify the full path to your CSV file  
csv_path = r'C:\Users\6135532\OneDrive - Thomson Reuters Incorporated\Documents\GitHub\ABS\data\sales_transactions.csv'
    
# Verify file exists    
if not os.path.exists(csv_path):    
    print(f"Error: File not found at {csv_path}")    
    print(f"Current directory: {os.getcwd()}")    
    cur.close()    
    conn.close()    
    exit(1)
    
# Read CSV file      
print(f"Reading CSV from: {csv_path}")    
df = pd.read_csv(csv_path)    
print(f"Loaded {len(df)} rows from CSV")
      
# Write the dataframe to Snowflake      
from snowflake.connector.pandas_tools import write_pandas
      
print("Writing data to Snowflake...")    
success, nchunks, nrows, _ = write_pandas(      
    conn=conn,      
    df=df,      
    table_name='SALES_TRANSACTIONS',      
    auto_create_table=True  # Creates table if it doesn't exist      
)
      
print(f"Success: {success}, Chunks: {nchunks}, Rows: {nrows}")
      
# Close connection      
cur.close()      
conn.close()    
print("Connection closed successfully")  