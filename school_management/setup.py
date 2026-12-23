import frappe
from frappe.utils import get_table_name

SCHOOL_ROLES = {
	"School Administrator": 1,
	"School Registrar": 1,
	"School Teacher": 1,
	"School Accountant": 1,
	"School Guardian": 1,
}

PERMISSIONS = {
	"student": {
		"School Registrar": {"read": 1, "write": 1, "create": 1, "report": 1},
		"School Teacher": {"read": 1, "report": 1},
		"School Accountant": {"read": 1, "report": 1},
		"School Guardian": {"read": 1},
	},
	"Student Enrollment": {
		"School Registrar": {"read": 1, "write": 1, "create": 1, "report": 1},
		"School Teacher": {"read": 1, "report": 1},
		"School Accountant": {"read": 1, "report": 1},
		"School Guardian": {"read": 1},
	},
	"Academic Year": {
		"School Registrar": {"read": 1, "write": 1, "create": 1, "report": 1},
		"School Teacher": {"read": 1, "report": 1},
		"School Accountant": {"read": 1, "report": 1},
		"School Guardian": {"read": 1},
	},
	"School Class": {
		"School Registrar": {"read": 1, "write": 1, "create": 1, "report": 1},
		"School Teacher": {"read": 1, "report": 1},
	},
	"Subject": {
		"School Registrar": {"read": 1, "write": 1, "create": 1, "report": 1},
		"School Teacher": {"read": 1, "report": 1},
	},
	"Teacher": {
		"School Registrar": {"read": 1, "write": 1, "create": 1, "report": 1},
		"School Teacher": {"read": 1},
	},
	"Guardian": {
		"School Registrar": {"read": 1, "write": 1, "create": 1, "report": 1},
		"School Guardian": {"read": 1},
	},
	"School Audit Log": {
		"School Registrar": {"read": 1, "report": 1},
	},
	"Student Attendance": {
		"School Registrar": {"read": 1, "write": 1, "create": 1, "report": 1},
		"School Teacher": {"read": 1, "write": 1, "create": 1, "report": 1},
		"School Guardian": {"read": 1},
	},
	"Teacher Attendance": {
		"School Registrar": {"read": 1, "write": 1, "create": 1, "report": 1},
		"School Teacher": {"read": 1},
	},
	"Fee Structure": {
		"School Registrar": {"read": 1, "report": 1},
		"School Accountant": {"read": 1, "write": 1, "create": 1, "report": 1},
		"School Guardian": {"read": 1},
	},
	"Fee Payment": {
		"School Registrar": {"read": 1, "report": 1},
		"School Accountant": {"read": 1, "write": 1, "create": 1, "report": 1},
		"School Guardian": {"read": 1},
	},
	"School Exam": {
		"School Registrar": {"read": 1, "write": 1, "create": 1, "report": 1},
		"School Teacher": {"read": 1, "write": 1, "create": 1, "report": 1},
		"School Guardian": {"read": 1},
	},
	"Exam Result": {
		"School Registrar": {"read": 1, "write": 1, "create": 1, "report": 1},
		"School Teacher": {"read": 1, "write": 1, "create": 1, "report": 1},
		"School Guardian": {"read": 1},
	},
	"Student Report Card": {
		"School Registrar": {"read": 1, "write": 1, "create": 1, "report": 1},
		"School Teacher": {"read": 1, "report": 1},
		"School Guardian": {"read": 1},
	},
}

FIELD_LEVEL_PERMISSIONS = {
	"student": {
		"School Administrator": {"read": 1, "write": 1, "create": 1, "delete": 1},
		"School Registrar": {"read": 1, "write": 1},
		"School Guardian": {"read": 1},
	},
	"Teacher": {
		"School Administrator": {"read": 1, "write": 1, "create": 1, "delete": 1},
		"School Registrar": {"read": 1, "write": 1},
		"School Teacher": {"read": 1},
	},
	"Guardian": {
		"School Administrator": {"read": 1, "write": 1, "create": 1, "delete": 1},
		"School Registrar": {"read": 1, "write": 1},
		"School Guardian": {"read": 1},
	},
	"Student Enrollment": {
		"School Administrator": {"read": 1, "write": 1, "create": 1, "delete": 1},
		"School Registrar": {"read": 1, "write": 1},
		"School Guardian": {"read": 1},
	},
}


def ensure_roles():
	for role_name, desk_access in SCHOOL_ROLES.items():
		if frappe.db.exists("Role", role_name):
			continue

		frappe.get_doc(
			{
				"doctype": "Role",
				"role_name": role_name,
				"desk_access": desk_access,
				"is_custom": 1,
			}
		).insert(ignore_permissions=True)


def configure_permissions():
	ensure_roles()
	from frappe.permissions import setup_custom_perms

	administrator_permissions = {
		"read": 1,
		"write": 1,
		"create": 1,
		"delete": 1,
		"export": 1,
		"print": 1,
		"report": 1,
		"share": 1,
	}
	for doctype in set(PERMISSIONS) | set(FIELD_LEVEL_PERMISSIONS):
		if not frappe.db.exists("DocType", doctype):
			continue
		setup_custom_perms(doctype)
		doc_type_permissions = PERMISSIONS.get(doctype, {})
		doc_type_permissions.setdefault("School Administrator", administrator_permissions)
		for permlevel, role_rules in (
			(0, doc_type_permissions),
			(1, FIELD_LEVEL_PERMISSIONS.get(doctype, {})),
		):
			for role, flags in role_rules.items():
				if frappe.db.exists(
					"Custom DocPerm",
					{"parent": doctype, "role": role, "permlevel": permlevel, "if_owner": 0},
				):
					continue
				frappe.get_doc(
					{
						"doctype": "Custom DocPerm",
						"parent": doctype,
						"parenttype": "DocType",
						"parentfield": "permissions",
						"role": role,
						"permlevel": permlevel,
						**flags,
					}
				).insert(ignore_permissions=True)


def migrate_renamed_fields():
	for doctype, old_field, new_field in (
		("student", "srudent_id", "student_id"),
		("Teacher", "years_of_experienc", "years_of_experience"),
	):
		if not frappe.db.table_exists(doctype):
			continue
		has_old_column = frappe.db.has_column(doctype, old_field)
		has_new_column = frappe.db.has_column(doctype, new_field)
		if has_old_column and not has_new_column:
			frappe.db.rename_column(doctype, old_field, new_field)
		elif has_old_column and has_new_column:
			table = get_table_name(doctype, wrap_in_backticks=True)
			frappe.db.sql(
				f"""
				UPDATE {table}
				SET `{new_field}` = `{old_field}`
				WHERE (`{new_field}` IS NULL OR `{new_field}` = '')
					AND `{old_field}` IS NOT NULL
					AND `{old_field}` != ''
				"""
			)
