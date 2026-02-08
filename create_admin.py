import sqlite3
from werkzeug.security import generate_password_hash

def create_admin(username, password, full_name, department):
    """Create an admin account for a specific department"""
    conn = sqlite3.connect('clearance.db')
    cursor = conn.cursor()
    
    # Check if username exists
    cursor.execute('SELECT username FROM users WHERE username = ?', (username,))
    if cursor.fetchone():
        print(f"Error: Username '{username}' already exists!")
        conn.close()
        return False
    
    hashed_password = generate_password_hash(password)
    
    cursor.execute('''INSERT INTO users (username, password, full_name, role, department)
                     VALUES (?, ?, ?, 'admin', ?)''',
                  (username, hashed_password, full_name, department))
    
    conn.commit()
    conn.close()
    print(f"✓ Admin created: {username} for {department} department")
    return True

def create_all_admins():
    """Create admin accounts for all departments with default password"""
    departments = {
        'Student Affairs': ('affairs_admin', 'Student Affairs Administrator'),
        'Computer Science': ('computer_admin', 'Computer Science Administrator')
    }
    
    default_password = 'admin123'  # Change this!
    
    print("Creating admin accounts for all departments...")
    print(f"Default password: {default_password}")
    print("=" * 60)
    
    for dept, (username, full_name) in departments.items():
        create_admin(username, default_password, full_name, dept)
    
    print("=" * 60)
    print("✓ All admin accounts created!")
    print(f"\n⚠️  IMPORTANT: Change the default password '{default_password}' after first login!")

if __name__ == '__main__':
    import sys
    
    if len(sys.argv) == 1:
        # Create all default admins
        create_all_admins()
    elif len(sys.argv) == 5:
        # Create custom admin
        username = sys.argv[1]
        password = sys.argv[2]
        full_name = sys.argv[3]
        department = sys.argv[4]
        create_admin(username, password, full_name, department)
    else:
        print("Usage:")
        print("  python create_admin.py                              # Create all default admins")
        print("  python create_admin.py <user> <pass> <name> <dept>  # Create custom admin")
        print("\nAvailable departments:")
        print("  - Student Affairs")
        print("  - Computer Science")