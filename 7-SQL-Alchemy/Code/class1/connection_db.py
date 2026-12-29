from sqlalchemy import create_engine , text


# conda list --export > requirements.txt

# 1. Define your PostgreSQL URL
SQLALCHEMY_DATABASE_URL = "postgresql://postgres:12345678@localhost/sqlalchemy"

# 2. Create the Engine
# We set echo=True so you can see the SQL generated in your FastAPI terminal
engine = create_engine(SQLALCHEMY_DATABASE_URL, echo=True)

def test_connection():
    try:
        # We use a context manager (with) to ensure the connection closes automatically
        with engine.connect() as connection:
            # Run a basic SQL command to check the database version
            result = connection.execute(text("SELECT version();"))
            
            print("\n" + "="*50)
            print("✅ CONNECTION SUCCESSFUL!")
            print(f"Database Version: {result.fetchone()[0]}")
            print("="*50 + "\n")
            
    except Exception as e:
        print("\n" + "="*50)
        print("❌ CONNECTION FAILED!")
        print(f"Error Details: {e}")
        print("="*50 + "\n")

# Run the test
if __name__ == "__main__":
    test_connection()
