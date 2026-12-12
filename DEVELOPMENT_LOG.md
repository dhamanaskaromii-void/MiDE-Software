# MiDE AURA – Development Log

## Day 1 – Custom User Model Design

**Status:** Completed

### Work completed
- Studied Django AbstractUser.
- Understood model fields and role choices.
- Planned Student, Counsellor and Admin roles.

### Pending work
- Custom User model implementation.

---

## Day 2 – Custom User Model Implementation

**Status:** Completed

### Work completed
- Created custom User model.
- Added Student, Counsellor and Admin roles.
- Configured AUTH_USER_MODEL.
- Reviewed INSTALLED_APPS.
- Performed Django system checks.

### Pending work
- Authentication URLs and views.
- Login and logout functionality.
- Role-based access testing.

---

## Day 3 – Initial Migrations

**Status:** Previously completed; verify migration evidence.

### Work completed
- Database migrations performed.
- User records created in Django Admin.

---

## Day 4 – Admin User and Role Testing

**Status:** Account setup verified.

### Work completed
- Checked Django Admin.
- Verified four user records.
- Confirmed Student, Counsellor and Admin role values.
- Reviewed staff status.

### Pending work
- Complete authentication testing.

---

## Next Development Task

Day 5 – Authentication URLs and Views.

**Note:** Only mark tasks completed after implementation and testing.


## Day 7 – Homepage and Frontend Integration

### Work completed
- Created the MiDE AURA homepage.
- Connected homepage view with Django URLs.
- Configured global templates directory.
- Connected CSS and JavaScript static files.
- Implemented responsive homepage styling.
- Tested homepage navigation and login link.
- Verified Admin, Student and Counsellor dashboards.
- Tested frontend and backend integration.

### Status
Day 7 completed successfully.

### Next task
Day 8 – Student Management Module.

# MiDE AURA – Day 9 Progress Report

## Topic: Student Registration, Account Creation & Profile Management

### 1. Objectives
- Implement student registration functionality.
- Integrate student records with Django authentication.
- Automatically create student login accounts.
- Connect Student records with User accounts.
- Implement student profile access.
- Test role-based permissions.

### 2. Tasks Completed

- Updated StudentForm with username and password fields.
- Implemented duplicate username validation.
- Integrated Django User account creation.
- Used `create_user()` for secure password hashing.
- Automatically assigned the STUDENT role.
- Connected User accounts with Student records using OneToOneField.
- Used database transactions with `transaction.atomic()`.
- Implemented student profile retrieval.
- Verified student registration through Django Admin.
- Tested student login successfully.
- Verified student profile displays the correct information.
- Tested role-based access restrictions.

### 3. Files Modified

- `students/forms.py`
- `students/views.py`
- `accounts/urls.py`

### 4. Concepts Learned

- Django ModelForms
- Custom form fields
- Username validation
- Django User model
- `get_user_model()`
- `create_user()`
- Password hashing
- OneToOneField relationships
- `form.save(commit=False)`
- Database transactions
- Role-based access control
- Django authentication and authorization

### 5. Testing Results

| Test | Result |
|---|---|
| Student registration | Passed |
| User account creation | Passed |
| Student role assignment | Passed |
| Student-User linking | Passed |
| Student login | Passed |
| Student profile access | Passed |
| Role-based security | Passed |

### 6. Day 9 Outcome

Successfully implemented the student registration and authentication workflow for MiDE AURA.

Students can now have individual login accounts connected to their admission records and access their personal profiles.

### 7. Next Day

Day 10 – Student Dashboard Development and Profile Integration.

**Status: COMPLETED**
