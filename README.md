# School Management System

A Frappe app for student registration and enrollment, academic years and classes, student and teacher attendance, fee collection, exams, report cards, and role-based school reporting.

## Install or upgrade

```bash
cd $PATH_TO_YOUR_BENCH
bench get-app $URL_OF_THIS_REPO
bench --site your-site install-app school_management
bench --site your-site migrate
bench build --app school_management
```

Migration creates the School Administrator, School Registrar, School Teacher, School Accountant, and School Guardian roles and adds the app's default permissions. Assign roles to users in **User**; link teacher accounts on **Teacher** and guardian accounts on **Guardian**.

## Recommended setup and workflow

1. Create an **Academic Year**, set its dates and term dates, then mark the active year.
2. Create **School Class** records for that year, set class capacity, and assign active class/assistant teachers.
3. Add active **Subject** records and assign subject teachers.
4. Create **Guardian** profiles and link their user accounts. Register a **student**, add one or more guardian links, and create a **Student Enrollment** for the year and class. An active enrollment updates the student's current class and year.
5. Record one **Student Attendance** per student per day and one **Teacher Attendance** per teacher per day. Absences and leave require a reason.
6. Create an active **Fee Structure** for the class and year. Record payments against the student's enrollment; paid amounts cannot exceed the outstanding balance. Partial payments must be enabled on the fee structure to accept installments.
7. Create a **School Exam**, configure grade bands, open it, and enter one **Exam Result** per enrolled student. Complete the exam after entering results.
8. Use **Generate Report Card** on the student record for a completed term. Available reports are Student Roster, Student Attendance Summary, Teacher Attendance Summary, and Fee Outstanding.

## Access controls and audit history

- **School Administrator** and **System Manager** manage all school records.
- **School Registrar** manages student, enrollment, academic, attendance, guardian, and exam records.
- **School Teacher** can see students in assigned classes, record their attendance, and manage assigned-class exams and results.
- **School Accountant** manages fee structures and payments and can run financial reports.
- **School Guardian** can read only linked guardian/student, enrollment, attendance, exam-result, report-card, fee, and fee-structure records.
- Student and teacher contact, guardian, and medical fields use a higher permission level. Record changes are tracked on the sensitive and operational DocTypes.
- Student and enrollment changes are written to **School Audit Log** as actor, time, action, and changed field names (never before/after values); access is limited to School Administrators and Registrars. Other operational records use Frappe's change history.

Role-based record restrictions depend on the teacher's User Account, the class assignment, and the guardian's User Account being linked correctly. Do not assign a school role to an unrelated account.

## Tests

Run the app tests on a test-enabled site:

```bash
bench --site your-test-site run-tests --app school_management
```

The site must have Frappe tests enabled before running this command.
