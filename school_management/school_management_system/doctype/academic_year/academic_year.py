# Copyright (c) 2026, ISHIMWE Joel and contributors
# For license information, please see license.txt

import frappe
from frappe import _
from frappe.model.document import Document
from frappe.utils import getdate


class AcademicYear(Document):
	def validate(self):
		start_date = getdate(self.start_date)
		end_date = getdate(self.end_date)
		if end_date < start_date:
			frappe.throw(_("End Date cannot be before Start Date."))
		if self.year_code and frappe.db.exists(
			"Academic Year", {"year_code": self.year_code, "name": ["!=", self.name]}
		):
			frappe.throw(_("Year Code {0} is already in use.").format(self.year_code))

		number_of_terms = int(self.number_of_terms or 0)
		if number_of_terms not in (1, 2, 3):
			frappe.throw(_("Number of Terms must be between 1 and 3."))

		previous_term_end = None
		for term_number in range(1, number_of_terms + 1):
			term_start = self.get(f"term_{term_number}_start_date")
			term_end = self.get(f"term_{term_number}_end_date")
			if not term_start or not term_end:
				frappe.throw(_("Start and End Dates are required for Term {0}.").format(term_number))

			term_start = getdate(term_start)
			term_end = getdate(term_end)
			if term_end < term_start:
				frappe.throw(_("Term {0} End Date cannot be before its Start Date.").format(term_number))
			if term_start < start_date or term_end > end_date:
				frappe.throw(_("Term {0} must fall within the Academic Year dates.").format(term_number))
			if previous_term_end and term_start <= previous_term_end:
				frappe.throw(_("Academic terms cannot overlap or be out of order."))
			previous_term_end = term_end

		if self.is_current_year:
			if self.status != "Active":
				frappe.throw(_("Only an Active Academic Year can be marked as current."))
			another_current_year = frappe.db.exists(
				"Academic Year",
				{"is_current_year": 1, "name": ["!=", self.name]},
			)
			if another_current_year:
				frappe.throw(_("Only one Academic Year can be marked as current."))

		overlapping_year = frappe.db.sql(
			"""
			SELECT name
			FROM `tabAcademic Year`
			WHERE name != %s
				AND status != 'Cancelled'
				AND start_date <= %s
				AND end_date >= %s
			LIMIT 1
			""",
			(self.name or "", end_date, start_date),
			as_dict=True,
		)
		if overlapping_year:
			frappe.throw(
				_("Academic Year dates cannot overlap with {0}.").format(overlapping_year[0].name)
			)
