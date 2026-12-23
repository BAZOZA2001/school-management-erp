import frappe
from frappe import _
from frappe.model.document import Document


class Guardian(Document):
	def validate(self):
		if self.user and frappe.db.exists(
			"Guardian", {"user": self.user, "name": ["!=", self.name]}
		):
			frappe.throw(_("A User Account can only be linked to one Guardian profile."))
