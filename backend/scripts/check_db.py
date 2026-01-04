from sqlalchemy import inspect
from app.db.session import engine

def check_database():
    """Check database tables and their columns"""
    inspector = inspect(engine)
    
    print("\nDatabase Tables:")
    print("================")
    
    for table_name in inspector.get_table_names():
        print(f"\nTable: {table_name}")
        print("Columns:")
        for column in inspector.get_columns(table_name):
            print(f"  - {column['name']}: {column['type']}")
        
        print("Foreign Keys:")
        for fk in inspector.get_foreign_keys(table_name):
            print(f"  - {fk['constrained_columns']} -> {fk['referred_table']}.{fk['referred_columns']}")

if __name__ == "__main__":
    check_database() 