import subprocess
import time
import os
import sys

def wait_for_db():
    """Wait for the database to be ready"""
    print("Waiting for database to be ready...")
    max_retries = 30
    retry_interval = 2  # seconds
    
    for i in range(max_retries):
        try:
            # Try to connect to the database
            subprocess.run(
                ["python", "-c", """
import psycopg2
conn = psycopg2.connect(
    dbname='insurance_onboarding',
    user='postgres',
    password='postgres',
    host='db',
    port='5432'
)
conn.close()
                """],
                check=True,
                capture_output=True
            )
            print("Database is ready!")
            return True
        except subprocess.CalledProcessError:
            print(f"Database not ready yet (attempt {i+1}/{max_retries}), waiting...")
            time.sleep(retry_interval)
    
    print("Failed to connect to the database after multiple attempts")
    return False

def setup_database():
    """Setup database schema and initial data"""
    print("Setting up database...")
    
    try:
        # Ensure alembic directory structure exists
        os.makedirs("alembic/versions", exist_ok=True)
        
        # Create script.py.mako if it doesn't exist
        mako_template = """\"\"\"${message}

Revision ID: ${up_revision}
Revises: ${down_revision | comma,n}
Create Date: ${create_date}

\"\"\"
from alembic import op
import sqlalchemy as sa
${imports if imports else ""}

# revision identifiers, used by Alembic.
revision = ${repr(up_revision)}
down_revision = ${repr(down_revision)}
branch_labels = ${repr(branch_labels)}
depends_on = ${repr(depends_on)}


def upgrade():
    ${upgrades if upgrades else "pass"}


def downgrade():
    ${downgrades if downgrades else "pass"}
"""
        
        mako_path = "alembic/script.py.mako"
        if not os.path.exists(mako_path):
            print("Creating Alembic template...")
            with open(mako_path, "w") as f:
                f.write(mako_template)
        
        # Check if any migration files exist
        migration_files = os.listdir("alembic/versions")
        
        # Run migrations
        print("Running database migrations...")
        try:
            if not migration_files:
                # No migrations exist, create initial migration
                print("No existing migrations found. Creating initial migration...")
                subprocess.run(["alembic", "revision", "--autogenerate", "-m", "initial_schema"], check=True)
            
            # Apply migrations
            subprocess.run(["alembic", "upgrade", "head"], check=True)
            print("Migrations completed successfully")
            
        except subprocess.CalledProcessError as e:
            print(f"Error during migration: {str(e)}")
            print("Migration failed. Please check your models and alembic configuration.")
            sys.exit(1)
        
    except subprocess.CalledProcessError as e:
        print(f"Error during database setup: {str(e)}")
        sys.exit(1)
    except Exception as e:
        print(f"Unexpected error during database setup: {str(e)}")
        sys.exit(1)

def init_db():
    """Initialize the database with sample data"""
    print("Initializing database with sample data...")
    subprocess.run(["python", "-m", "app.db.init_db"], check=True)
    print("Database initialized successfully")

def start_application():
    """Start the FastAPI application"""
    print("Starting the application...")
    os.execvp("uvicorn", ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000", "--reload"])

if __name__ == "__main__":
    if wait_for_db():
        setup_database()    # First setup schema
        init_db()          # Then initialize data
        start_application()
    else:
        exit(1) 