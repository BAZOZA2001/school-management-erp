# Copyright (c) 2026, ISHIMWE Joel and contributors
# For license information, please see license.txt

import frappe
from erpnext.accounts.utils import get_currency_precision
from frappe import _
from frappe.model.document import Document
from frappe.utils import flt, getdate


class FeeStructure(Document):
	def validate(self):
		fee_fields = (
			"tuition_fee",
			"registration_fee",
			"examination_fee",
			"transport_fee",
			"meals_fee",
			"other_fees",
		)
		for fieldname in fee_fields:
			if flt(self.get(fieldname)) < 0:
				frappe.throw(_("{0} cannot be negative.").format(self.meta.get_label(fieldname)))

		self.total_fee = flt(
			sum(flt(self.get(fieldname)) for fieldname in fee_fields),
			get_currency_precision(),
		)
		if self.effective_to and getdate(self.effective_to) < getdate(self.effective_from):
			frappe.throw(_("Effective To cannot be before Effective From."))
		academic_year = frappe.db.get_value(
			"Academic Year", self.academic_year, ["start_date", "end_date"], as_dict=True
		)
		if not academic_year:
			frappe.throw(_("Select a valid Academic Year."))
		if frappe.db.get_value("School Class", self.school_class, "academic_year") != self.academic_year:
			frappe.throw(_("The Fee Structure Class must belong to the selected Academic Year."))
		self.effective_to = self.effective_to or academic_year.end_date
		if getdate(self.effective_from) < getdate(academic_year.start_date) or (
			self.effective_to and getdate(self.effective_to) > getdate(academic_year.end_date)
		):
			frappe.throw(_("Fee Structure dates must fall within the Academic Year."))
		if self.number_of_installments and self.number_of_installments < 1:
			frappe.throw(_("Number of Installments must be greater than zero."))
		if self.payment_frequency == "Installments" and not self.number_of_installments:
			frappe.throw(_("Number of Installments is required for installment payments."))

		if self.status == "Active":
			existing_structures = frappe.get_all(
				"Fee Structure",
				filters={
					"academic_year": self.academic_year,
					"school_class": self.school_class,
					"status": "Active",
					"name": ["!=", self.name],
				},
				fields=["name", "effective_from", "effective_to"],
			)
			for structure in existing_structures:
				new_start = getdate(self.effective_from)
				new_end = getdate(self.effective_to) if self.effective_to else None
				old_start = getdate(structure.effective_from)
				old_end = getdate(structure.effective_to) if structure.effective_to else None
				if (not old_end or new_start <= old_end) and (not new_end or old_start <= new_end):
					frappe.throw(
						_("Active Fee Structure dates overlap with {0}.").format(structure.name)
					)
