# Student Clearance & Exit Management System

A professional clearance tracking system for educational institutions. Students request clearance from multiple departments, and administrators approve or reject requests.

## Features

👨‍🎓 **Student Portal**

- Register with student ID and credentials
- Request clearance from all departments
- Track clearance progress in real-time
- View status for each department
- Generate exit permit when all clearances are approved

👨‍💼 **Admin Portal**

- Department-specific login
- View pending clearance requests
- Approve or reject with remarks
- Track statistics (total, pending, approved, rejected)
- View recent actions history

📋 **Clearance Departments**

- Library
- Finance
- Accommodation
- Academic Registry
- Student Affairs

📄 **Exit Permit**

- Auto-generated when all clearances approved
- Shows all department approvals
- Certificate number
- Printable format
- Professional layout

🎨 **Design**

- Clean, minimal administrative interface
- Professional color scheme (#2c5282 primary)
- Progress-focused layout
- Print-ready exit permit
- Fully responsive

## Quick Start

### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

### 2. Run the Application

```bash
python app.py
```

### 3. Access the System

```
http://127.0.0.1:5000
```

## Initial Setup

### Creating Admin Accounts

Since the registration form only creates student accounts, you need to manually create admin accounts in the database.

**Method 1: Using Python Script**

Create a file `create_admin.py`:

```python
import sqlite3
from werkzeug.security import generate_password_hash

def create_admin(username, password, full_name, department):
    conn = sqlite3.connect('clearance.db')
    cursor = conn.cursor()

    hashed_password = generate_password_hash(password)

    cursor.execute('''INSERT INTO users (username, password, full_name, role, department)
                     VALUES (?, ?, ?, 'admin', ?)''',
                  (username, hashed_password, full_name, department))

    conn.commit()
    conn.close()
    print(f"Admin created: {username} for {department}")

# Create admins for each department
create_admin('library_admin', 'password123', 'Library Admin', 'Library')
create_admin('finance_admin', 'password123', 'Finance Admin', 'Finance')
create_admin('accommodation_admin', 'password123', 'Accommodation Admin', 'Accommodation')
create_admin('registry_admin', 'password123', 'Registry Admin', 'Academic Registry')
create_admin('affairs_admin', 'password123', 'Student Affairs Admin', 'Student Affairs')
```

Run it:

```bash
python create_admin.py
```

**Method 2: Using SQLite Command Line**

```bash
sqlite3 clearance.db

INSERT INTO users (username, password, full_name, role, department) VALUES
('library_admin', 'scrypt:32768:8:1$...', 'Library Admin', 'admin', 'Library');
-- Note: You'll need to generate the password hash first
```

**Method 3: Using Python Interactive Shell**

```bash
python
>>> from werkzeug.security import generate_password_hash
>>> import sqlite3
>>>
>>> conn = sqlite3.connect('clearance.db')
>>> cursor = conn.cursor()
>>>
>>> password = generate_password_hash('your_password')
>>> cursor.execute("INSERT INTO users (username, password, full_name, role, department) VALUES (?, ?, ?, 'admin', ?)",
...                ('library_admin', password, 'Library Admin', 'Library'))
>>> conn.commit()
>>> conn.close()
```

## User Workflows

### Student Workflow

1. **Register**
   - Provide full name, student ID, username, password
   - Account created with "student" role

2. **Login**
   - Access student dashboard

3. **Request Clearance**
   - Click "Request Clearance" button
   - System creates clearance requests for all 5 departments
   - Status: "pending" for all

4. **Track Progress**
   - View clearance status for each department
   - See approval/rejection remarks
   - Monitor overall progress

5. **Generate Exit Permit**
   - Available when all departments approve
   - Contains all clearance details
   - Can print or download

### Admin Workflow

1. **Login**
   - Use department-specific admin credentials
   - Access admin dashboard for assigned department

2. **View Requests**
   - See all pending clearance requests for your department
   - View student name and ID

3. **Process Clearances**
   - Review each request
   - Add remarks (optional)
   - Approve or Reject

4. **Monitor Stats**
   - View total requests
   - Track pending, approved, rejected counts
   - See recent actions

## Database Schema

### users

- id (PRIMARY KEY)
- username (UNIQUE)
- password (hashed)
- full_name
- student_id (for students)
- role (student/admin)
- department (for admins)
- created_at

### clearances

- id (PRIMARY KEY)
- student_id (FOREIGN KEY)
- department
- status (pending/approved/rejected)
- remarks
- approved_by (FOREIGN KEY)
- approved_at

## File Structure

```
clearance-system/
├── app.py                    # Main Flask application
├── requirements.txt          # Dependencies
├── clearance.db             # SQLite database (auto-created)
├── static/
│   └── css/
│       ├── auth.css         # Login/Register styles
│       └── dashboard.css    # Dashboard & permit styles
└── templates/
    ├── login.html           # Login page
    ├── register.html        # Student registration
    ├── student_dashboard.html  # Student portal
    ├── admin_dashboard.html    # Admin portal
    └── exit_permit.html     # Exit permit certificate
```

## Clearance Process Flow

```
Student Registers → Requests Clearance → All Departments Notified
                                              ↓
                    Library Admin ← Pending Request
                    Finance Admin ← Pending Request
                  Accommodation Admin ← Pending Request
                 Academic Registry Admin ← Pending Request
                 Student Affairs Admin ← Pending Request
                                              ↓
                          Each Admin Reviews & Approves/Rejects
                                              ↓
                        All Approved? → Generate Exit Permit
```

## Status Types

- **Pending**: Awaiting department review (Yellow)
- **Approved**: Cleared by department (Green)
- **Rejected**: Not cleared by department (Red)

## Security Features

- Password hashing with Werkzeug
- Session-based authentication
- Role-based access control (student/admin)
- Department isolation for admins
- SQL injection prevention

## Customization

### Add More Departments

Edit the `DEPARTMENTS` list in `app.py`:

```python
DEPARTMENTS = ['Library', 'Finance', 'Accommodation',
               'Academic Registry', 'Student Affairs',
               'Your New Department']
```

### Change Colors

Edit `static/css/dashboard.css`:

```css
/* Primary color */
#2c5282 → Your color

/* Success/Approved */
#16a34a → Your color

/* Warning/Pending */
#f59e0b → Your color

/* Danger/Rejected */
#dc2626 → Your color
```

### Modify Exit Permit

Edit `templates/exit_permit.html` to customize:

- Certificate format
- Header/footer text
- Additional information fields

## Tips for Administrators

✅ **Always add remarks** when rejecting to help students understand why
✅ **Process requests promptly** to avoid delays in student graduation
✅ **Check recent actions** to track your approval patterns
✅ **Use clear, professional language** in remarks

## Tips for Students

✅ **Request clearance early** - don't wait until the last minute
✅ **Check status regularly** for updates
✅ **Read rejection remarks** carefully and address issues
✅ **Keep a copy of your exit permit** for your records

## Common Issues

**Issue**: Can't login as admin
**Solution**: Ensure admin account created with correct department name (case-sensitive)

**Issue**: Exit permit button not showing
**Solution**: All 5 departments must approve clearance first

**Issue**: Database locked error
**Solution**: Close any other connections to the database

## Production Deployment

For production use:

1. **Change secret key** in `app.py`
2. **Use PostgreSQL** instead of SQLite
3. **Add email notifications** for clearance updates
4. **Enable HTTPS**
5. **Add user profile editing**
6. **Implement password reset**
7. **Add audit logging**

## Future Enhancements

- Email notifications
- Document upload capability
- Bulk approval for admins
- Analytics dashboard
- Mobile app
- SMS notifications
- Deadline tracking
- Clearance templates
- Multi-language support

## License

Open source - use freely in your institution!
