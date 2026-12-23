# Copyright (c) 2026, ISHIMWE Joel and contributors
# For license information, please see license.txt

import frappe
from frappe import _
from frappe.model.document import Document
from frappe.utils import getdate, today


class student(Document):
	def before_validate(self):
		if not self.guardians:
			return

		guardian_names = [row.guardian for row in self.guardians]
		if len(guardian_names) != len(set(guardian_names)):
			frappe.throw(_("A Guardian can only be linked once to a Student."))
		if any(frappe.db.get_value("Guardian", name, "status") != "Active" for name in guardian_names):
			frappe.throw(_("All linked Guardian profiles must be Active."))

		primary_guardians = [row for row in self.guardians if row.is_primary]
		if len(primary_guardians) != 1:
			frappe.throw(_("Select exactly one Primary Guardian."))

		primary = primary_guardians[0]
		guardian = frappe.db.get_value(
			"Guardian",
			primary.guardian,
			["full_name", "user", "phone", "email", "address", "status"],
			as_dict=True,
		)
		if not guardian or guardian.status != "Active":
			frappe.throw(_("Select an Active Guardian profile."))
		self.guardian_name = guardian.full_name
		self.guardian_user = None
		self.guardian_phone = guardian.phone
		self.guardian_email = guardian.email
		self.guardian_address = guardian.address
		self.relationship = primary.relationship

	def validate(self):
		date_of_birth = getdate(self.date_of_birth)
		admission_date = getdate(self.admission_date)
		if date_of_birth >= getdate(today()):
			frappe.throw(_("Date of Birth must be in the past."))
		if admission_date < date_of_birth:
			frappe.throw(_("Admission Date cannot be before Date of Birth."))
		if not self.guardians and not (
			self.guardian_name and self.guardian_phone and self.relationship
		):
			frappe.throw(_("Link at least one Guardian profile to the Student."))

		if self.school_class:
			class_data = frappe.db.get_value(
				"School Class", self.school_class, ["academic_year", "class_status"], as_dict=True
			)
			if not class_data or class_data.class_status != "Active":
				frappe.throw(_("Select an Active School Class."))
			if self.academic_year and class_data.academic_year != self.academic_year:
				frappe.throw(_("Student's Class must belong to the selected Academic Year."))

		if self.student_id and frappe.db.exists(
			"student", {"student_id": self.student_id, "name": ["!=", self.name]}
		):
			frappe.throw(_("Student ID {0} is already in use.").format(self.student_id))
