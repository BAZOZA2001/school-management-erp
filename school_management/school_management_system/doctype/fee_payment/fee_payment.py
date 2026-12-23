# Copyright (c) 2026, ISHIMWE Joel and contributors
# For license information, please see license.txt

import frappe
from erpnext.accounts.utils import get_currency_precision
from frappe import _
from frappe.model.document import Document
from frappe.utils import flt, getdate


class FeePayment(Document):
	def validate(self):
		enrollment = frappe.db.get_value(
			"Student Enrollment",
			self.student_enrollment,
			["student", "academic_year", "school_class", "status"],
			as_dict=True,
		)
		if not enrollment or enrollment.student != self.student:
			frappe.throw(_("Student Enrollment must belong to the selected Student."))
		if enrollment.academic_year != self.academic_year:
			frappe.throw(_("Payment Academic Year must match the Student Enrollment."))

		fee_structure = frappe.db.get_value(
			"Fee Structure",
			self.fee_structure,
			[
				"academic_year",
				"school_class",
				"total_fee",
				"currency",
				"effective_from",
				"effective_to",
				"allow_partial_payments",
			],
			as_dict=True,
		)
		if not fee_structure:
			frappe.throw(_("Select a valid Fee Structure."))
		self.currency = fee_structure.currency
		self.receipt_number = self.receipt_number or self.name
		if fee_structure.academic_year != self.academic_year or fee_structure.school_class != enrollment.school_class:
			frappe.throw(_("Fee Structure must match the Student's Class and Academic Year."))
		payment_date = getdate(self.payment_date)
		if payment_date < getdate(fee_structure.effective_from):
			frappe.throw(_("Payment Date cannot be before the Fee Structure's effective date."))
		if fee_structure.effective_to and payment_date > getdate(fee_structure.effective_to):
			frappe.throw(_("Payment Date cannot be after the Fee Structure's effective date."))
		precision = get_currency_precision()
		self.amount_paid = flt(self.amount_paid, precision)
		if self.amount_paid <= 0:
			frappe.throw(_("Amount Paid must be greater than zero."))
		if self.receipt_number and frappe.db.exists(
			"Fee Payment",
			{"receipt_number": self.receipt_number, "name": ["!=", self.name]},
		):
			frappe.throw(_("Receipt Number {0} is already in use.").format(self.receipt_number))

		paid_before_this_payment = frappe.db.sql(
			"""
			SELECT COALESCE(SUM(amount_paid), 0)
			FROM `tabFee Payment`
			WHERE student = %s
				AND fee_structure = %s
				AND payment_status = 'Paid'
				AND name != %s
			""",
			(self.student, self.fee_structure, self.name or ""),
		)[0][0]
		remaining_balance = flt(
			flt(fee_structure.total_fee, precision) - flt(paid_before_this_payment, precision),
			precision,
		)
		if self.payment_status == "Paid" and self.amount_paid > remaining_balance:
			frappe.throw(_("Payment exceeds the outstanding balance of {0}.").format(remaining_balance))
		if (
			self.payment_status == "Paid"
			and not fee_structure.allow_partial_payments
			and self.amount_paid != remaining_balance
		):
			frappe.throw(_("This Fee Structure requires payment of the full outstanding balance."))

		self.received_by = self.received_by or frappe.session.user
