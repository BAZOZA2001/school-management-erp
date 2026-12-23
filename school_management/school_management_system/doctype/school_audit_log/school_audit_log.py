import frappe
from frappe import _
from frappe.model.document import Document


class SchoolAuditLog(Document):
	def validate(self):
		if not self.is_new():
			frappe.throw(_("Audit Log entries cannot be edited."))

	def on_trash(self):
		frappe.throw(_("Audit Log entries cannot be deleted."))
