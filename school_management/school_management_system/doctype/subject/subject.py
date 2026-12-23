# Copyright (c) 2026, ISHIMWE Joel and contributors
# For license information, please see license.txt

import frappe
from frappe import _
from frappe.model.document import Document


class Subject(Document):
	def validate(self):
		for fieldname in ("weekly_lessons", "total_teaching_hours", "credits"):
			if self.get(fieldname) is not None and self.get(fieldname) < 0:
				frappe.throw(_("{0} cannot be negative.").format(self.meta.get_label(fieldname)))

		if self.subject_code and frappe.db.exists(
			"Subject", {"subject_code": self.subject_code, "name": ["!=", self.name]}
		):
			frappe.throw(_("Subject Code {0} is already in use.").format(self.subject_code))
