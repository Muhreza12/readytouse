"""
Setup Railway PostgreSQL Tables
Run this FIRST before using admin dashboard!
"""
import psycopg2
from configparser import ConfigParser

def read_config():
    """Read Railway config"""
    config = ConfigParser()
    config.read('railway_config.ini')
    return {
        'host': config.get('railway', 'host'),
        'port': config.getint('railway', 'port'),
        'database': config.get('railway', 'database'),
        'user': config.get('railway', 'user'),
        'password': config.get('railway', 'password')
    }

def create_all_tables():
    """Create all necessary tables"""
    db_config = read_config()
    
    # Connect
    conn = psycopg2.connect(
        host=db_config['host'],
        port=db_config['port'],
        database=db_config['database'],
        user=db_config['user'],
        password=db_config['password'],
        sslmode='require'
    )
    cursor = conn.cursor()
    
    print("🔌 Connected to Railway PostgreSQL!")
    print(f"📊 Database: {db_config['database']}")
    print(f"🌐 Host: {db_config['host']}")
    print()
    
    # 1. Users table (main users)
    print("Creating users table...")
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id SERIAL PRIMARY KEY,
            username VARCHAR(100) UNIQUE NOT NULL,
            password VARCHAR(255) NOT NULL,
            role VARCHAR(50) DEFAULT 'user',
            is_banned BOOLEAN DEFAULT FALSE,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        );
    """)
    print("✅ users table created")
    
    # 2. User sessions (tracking login/logout)
    print("Creating user_sessions table...")
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS user_sessions (
            session_id SERIAL PRIMARY KEY,
            user_id INTEGER NOT NULL,
            username VARCHAR(100),
            user_role VARCHAR(50),
            login_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            logout_time TIMESTAMP,
            is_online BOOLEAN DEFAULT TRUE,
            ip_address VARCHAR(45),
            device_info TEXT
        );
    """)
    print("✅ user_sessions table created")
    
    # 3. User activities (tracking actions)
    print("Creating user_activities table...")
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS user_activities (
            activity_id SERIAL PRIMARY KEY,
            user_id INTEGER NOT NULL,
            username VARCHAR(100),
            activity_type VARCHAR(100),
            activity_details TEXT,
            timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            ip_address VARCHAR(45)
        );
    """)
    print("✅ user_activities table created")
    
    # 4. Query logs (admin SQL queries)
    print("Creating query_logs table...")
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS query_logs (
            log_id SERIAL PRIMARY KEY,
            admin_id INTEGER NOT NULL,
            admin_username VARCHAR(100),
            query_text TEXT NOT NULL,
            query_type VARCHAR(50),
            success BOOLEAN,
            error_message TEXT,
            execution_time FLOAT,
            timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        );
    """)
    print("✅ query_logs table created")
    
    # 5. Articles (if you have content system)
    print("Creating articles table...")
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS articles (
            id SERIAL PRIMARY KEY,
            title VARCHAR(255) NOT NULL,
            content TEXT,
            author_id INTEGER,
            author_username VARCHAR(100),
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            views INTEGER DEFAULT 0,
            category VARCHAR(100)
        );
    """)
    print("✅ articles table created")
    
    # Commit changes
    conn.commit()
    
    # Show existing tables
    print("\n📋 Existing tables in database:")
    cursor.execute("""
        SELECT table_name 
        FROM information_schema.tables 
        WHERE table_schema = 'public'
        ORDER BY table_name;
    """)
    tables = cursor.fetchall()
    for table in tables:
        print(f"  ✓ {table[0]}")
    
    # Insert default admin if not exists
    print("\n👤 Checking admin user...")
    cursor.execute("SELECT COUNT(*) FROM users WHERE username = 'admin'")
    if cursor.fetchone()[0] == 0:
        cursor.execute("""
            INSERT INTO users (username, password, role)
            VALUES ('admin', 'admin123', 'admin')
        """)
        conn.commit()
        print("✅ Default admin user created (username: admin, password: admin123)")
    else:
        print("ℹ️  Admin user already exists")
    
    cursor.close()
    conn.close()
    
    print("\n🎉 All tables created successfully!")
    print("🚀 You can now run: python admin_railway_dashboard.py")

if __name__ == "__main__":
    try:
        create_all_tables()
    except Exception as e:
        print(f"❌ Error: {e}")
        print("\n💡 Tips:")
        print("1. Check railway_config.ini credentials")
        print("2. Make sure Railway PostgreSQL service is running")
        print("3. Check internet connection")
