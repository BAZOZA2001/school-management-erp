# Copyright (c) 2026, ISHIMWE Joel and Contributors
# See license.txt

from unittest.mock import patch

import frappe
from frappe.tests.utils import FrappeTestCase


class TestStudentEnrollment(FrappeTestCase):
	def test_transfer_requires_future_transfer_date(self):
		doc = frappe.get_doc(
			{
				"doctype": "Student Enrollment",
				"student": "STU-1",
				"academic_year": "AY-1",
				"school_class": "CLS-1",
				"enrollment_date": "2026-09-01",
				"status": "Transferred",
				"transfer_date": "2026-08-01",
			}
		)
		with (
			patch(
				"school_management.school_management_system.doctype.student_enrollment.student_enrollment.frappe.db.get_value",
				side_effect=[
					frappe._dict(student_id="STU-1", guardian_name="G", guardian_phone="1", guardian_email="g@example.com"),
					frappe._dict(start_date="2026-09-01", end_date="2027-06-30"),
					"AY-1",
					("Active", 30),
				],
			),
			patch(
				"school_management.school_management_system.doctype.student_enrollment.student_enrollment.frappe.db.exists",
				return_value=None,
			),
		):
			with self.assertRaises(frappe.ValidationError):
				doc.validate()
