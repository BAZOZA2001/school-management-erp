# Copyright (c) 2026, ISHIMWE Joel and Contributors
# See license.txt

from unittest.mock import patch

import frappe
from frappe.tests.utils import FrappeTestCase


class TestStudentAttendance(FrappeTestCase):
	def test_duplicate_attendance_is_rejected(self):
		doc = frappe.get_doc(
			{
				"doctype": "Student Attendance",
				"student": "STU-1",
				"school_class": "CLS-1",
				"academic_year": "AY-1",
				"attendance_date": "2026-01-10",
				"status": "Present",
			}
		)
		with (
			patch(
				"school_management.school_management_system.doctype.student_attendance.student_attendance.frappe.db.get_value",
				side_effect=[
					frappe._dict(name="ENR-1", enrollment_date="2026-01-01"),
					frappe._dict(start_date="2026-01-01", end_date="2026-12-31"),
				],
			),
			patch(
				"school_management.school_management_system.doctype.student_attendance.student_attendance.frappe.db.exists",
				return_value="ATT-OLD",
			),
			patch(
				"school_management.school_management_system.doctype.student_attendance.student_attendance.frappe.get_roles",
				return_value=[],
			),
		):
			with self.assertRaises(frappe.ValidationError):
				doc.validate()
