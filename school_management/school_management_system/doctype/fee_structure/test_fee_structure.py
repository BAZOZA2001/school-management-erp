# Copyright (c) 2026, ISHIMWE Joel and Contributors
# See license.txt

import frappe
from frappe.tests.utils import FrappeTestCase


class TestFeeStructure(FrappeTestCase):
	def test_negative_fee_component_is_rejected(self):
		doc = frappe.get_doc(
			{
				"doctype": "Fee Structure",
				"fee_structure_name": "Invalid Fees",
				"fee_code": "INVALID-FEES",
				"academic_year": "AY-TEST",
				"school_class": "CLS-TEST",
				"currency": "USD",
				"effective_from": "2025-01-01",
				"tuition_fee": -1,
				"payment_frequency": "Full Payment",
				"status": "Draft",
			}
		)
		with self.assertRaises(frappe.ValidationError):
			doc.validate()
