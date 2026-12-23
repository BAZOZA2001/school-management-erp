# Copyright (c) 2026, ISHIMWE Joel and Contributors
# See license.txt

from unittest.mock import patch

import frappe
from frappe.tests.utils import FrappeTestCase


class TestTeacherAttendance(FrappeTestCase):
	def test_absent_attendance_requires_reason(self):
		doc = frappe.get_doc(
			{
				"doctype": "Teacher Attendance",
				"teacher": "TCH-1",
				"academic_year": "AY-1",
				"attendance_date": "2026-01-10",
				"status": "Absent",
				"absence_reason": "",
			}
		)
		with patch(
			"school_management.school_management_system.doctype.teacher_attendance.teacher_attendance.frappe.db.get_value",
			side_effect=[
				"Active",
				frappe._dict(start_date="2026-01-01", end_date="2026-12-31"),
			],
		):
			with self.assertRaises(frappe.ValidationError):
				doc.validate()
