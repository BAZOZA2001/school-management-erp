# Copyright (c) 2026, ISHIMWE Joel and contributors
# For license information, please see license.txt

import frappe
from frappe import _
from frappe.model.document import Document


class SchoolClass(Document):
	def validate(self):
		if self.maximum_students and self.maximum_students < 1:
			frappe.throw(_("Maximum Students must be greater than zero."))
		if self.class_teacher and frappe.db.get_value("Teacher", self.class_teacher, "status") != "Active":
			frappe.throw(_("Class Teacher must be Active."))
		if self.assistant_teacher and frappe.db.get_value("Teacher", self.assistant_teacher, "status") != "Active":
			frappe.throw(_("Assistant Teacher must be Active."))

		active_enrollments = frappe.db.count(
			"Student Enrollment", {"school_class": self.name, "status": "Active"}
		)
		if self.maximum_students and active_enrollments > self.maximum_students:
			frappe.throw(
				_("Maximum Students cannot be less than the {0} active enrollments.").format(
					active_enrollments
				)
			)
		if self.class_teacher and self.class_teacher == self.assistant_teacher:
			frappe.throw(_("Class Teacher and Assistant Teacher must be different."))
		if self.class_code and frappe.db.exists(
			"School Class", {"class_code": self.class_code, "name": ["!=", self.name]}
		):
			frappe.throw(_("Class Code {0} is already in use.").format(self.class_code))
