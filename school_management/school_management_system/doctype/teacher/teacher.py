# Copyright (c) 2026, ISHIMWE Joel and contributors
# For license information, please see license.txt

import frappe
from frappe import _
from frappe.model.document import Document


class Teacher(Document):
	def validate(self):
		if self.years_of_experience is not None and self.years_of_experience < 0:
			frappe.throw(_("Years of Experience cannot be negative."))
		if self.user and frappe.db.exists(
			"Teacher", {"user": self.user, "name": ["!=", self.name]}
		):
			frappe.throw(_("A Teacher can only be linked to one User Account."))
		if self.teacher_id and frappe.db.exists(
			"Teacher", {"teacher_id": self.teacher_id, "name": ["!=", self.name]}
		):
			frappe.throw(_("Teacher ID {0} is already in use.").format(self.teacher_id))
