import frappe
from frappe.utils import now_datetime


def log_change(doc, method=None):
	before = doc.get_doc_before_save() if method != "on_trash" else None
	if method == "on_trash":
		action = "Deleted"
		changed_fields = ""
	elif before:
		action = "Updated"
		changed_fields = [
			field.fieldname
			for field in doc.meta.fields
			if field.fieldtype != "Table" and doc.get(field.fieldname) != before.get(field.fieldname)
		]
		if not changed_fields:
			return
		changed_fields = "\n".join(changed_fields)
	else:
		action = "Created"
		changed_fields = "\n".join(
			field.fieldname for field in doc.meta.fields if field.fieldtype != "Table"
		)

	frappe.get_doc(
		{
			"doctype": "School Audit Log",
			"document_type": doc.doctype,
			"document_name": str(doc.name),
			"action": action,
			"changed_fields": changed_fields,
			"changed_by": frappe.session.user,
			"timestamp": now_datetime(),
		}
	).insert(ignore_permissions=True)
