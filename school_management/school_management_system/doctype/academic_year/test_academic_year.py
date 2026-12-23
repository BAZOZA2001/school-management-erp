# Copyright (c) 2026, ISHIMWE Joel and Contributors
# See license.txt

import frappe

from frappe.tests.utils import FrappeTestCase


class TestAcademicYear(FrappeTestCase):
	def test_end_date_cannot_precede_start_date(self):
		doc = frappe.get_doc(
			{
				"doctype": "Academic Year",
				"year_name": "Invalid Year",
				"year_code": "INVALID",
				"start_date": "2025-01-01",
				"end_date": "2024-12-31",
				"number_of_terms": 1,
				"term_1_start_date": "2025-01-01",
				"term_1_end_date": "2025-12-31",
				"status": "Planning",
			}
		)
		with self.assertRaises(frappe.ValidationError):
			doc.validate()

	def test_terms_must_be_contained_and_ordered(self):
		doc = frappe.get_doc(
			{
				"doctype": "Academic Year",
				"year_name": "Invalid Terms",
				"year_code": "INVALID-TERMS",
				"start_date": "2025-01-01",
				"end_date": "2025-12-31",
				"number_of_terms": 2,
				"term_1_start_date": "2025-01-01",
				"term_1_end_date": "2025-08-31",
				"term_2_start_date": "2025-08-31",
				"term_2_end_date": "2025-12-31",
				"status": "Planning",
			}
		)
		with self.assertRaises(frappe.ValidationError):
			doc.validate()
