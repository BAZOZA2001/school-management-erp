# Copyright (c) 2026, ISHIMWE Joel and Contributors
# See license.txt

import frappe
from frappe.utils import today

from frappe.tests.utils import FrappeTestCase


class TestStudent(FrappeTestCase):
	def test_date_of_birth_cannot_be_today(self):
		doc = frappe.get_doc(
			{
				"doctype": "student",
				"first_name": "Test",
				"last_name": "Student",
				"date_of_birth": today(),
				"gender": "Other",
				"mobile_number": "0000000000",
				"student_id": "TEST-STUDENT",
				"admission_date": today(),
				"guardian_name": "Test Guardian",
				"relationship": "Guardian",
				"guardian_phone": "0000000000",
				"studentstatus": "Active",
			}
		)
		with self.assertRaises(frappe.ValidationError):
			doc.validate()
