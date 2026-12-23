# Copyright (c) 2026, ISHIMWE Joel and Contributors
# See license.txt

from unittest.mock import patch

import frappe
from frappe.tests.utils import FrappeTestCase


class TestFeePayment(FrappeTestCase):
	def test_paid_payment_cannot_exceed_outstanding_balance(self):
		doc = frappe.get_doc(
			{
				"doctype": "Fee Payment",
				"student": "STU-1",
				"student_enrollment": "ENR-1",
				"fee_structure": "FEE-1",
				"academic_year": "AY-1",
				"payment_date": "2026-09-10",
				"amount_paid": 150,
				"payment_method": "Cash",
				"payment_status": "Paid",
			}
		)
		with (
			patch(
				"school_management.school_management_system.doctype.fee_payment.fee_payment.frappe.db.get_value",
				side_effect=[
					frappe._dict(student="STU-1", academic_year="AY-1", school_class="CLS-1", status="Active"),
					frappe._dict(
						academic_year="AY-1",
						school_class="CLS-1",
						total_fee=100,
						currency="USD",
						effective_from="2026-09-01",
						effective_to="2027-06-30",
						allow_partial_payments=1,
					),
				],
			),
			patch(
				"school_management.school_management_system.doctype.fee_payment.fee_payment.frappe.db.sql",
				return_value=((40,),),
			),
			patch(
				"school_management.school_management_system.doctype.fee_payment.fee_payment.frappe.db.exists",
				return_value=None,
			),
			patch(
				"school_management.school_management_system.doctype.fee_payment.fee_payment.get_currency_precision",
				return_value=2,
			),
		):
			with self.assertRaises(frappe.ValidationError):
				doc.validate()
