"""
Default Passwords for Ghana School SaaS

When creating user accounts through the system, default passwords are automatically assigned based on user role.

DEFAULT PASSWORDS:
------------------
- Students:      student123
- Accountants:   account123
- Parents:        parent123
- Teachers:       teacher123
- School Admins:  admin123

USAGE:
------
These passwords are used when:
1. Creating students in the Student Portal
2. Creating staff members (including accountants) in the Staff section
3. Parent accounts are auto-created when adding students with parent_email

SECURITY NOTE:
--------------
These are default passwords for initial login only. Users should be instructed to:
1. Login with the default password
2. Change their password immediately after first login
3. Use a strong, unique password

Implement a "Change Password" feature in the user profile section.

LOCATION:
---------
The default passwords are defined in: apps/accounts/utils.py
Function: get_default_password(user_type)
