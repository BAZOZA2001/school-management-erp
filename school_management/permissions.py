import frappe

ADMIN_ROLES = {"System Manager", "School Administrator"}
REGISTRAR_ROLES = {"School Registrar"}
ACCOUNTANT_ROLES = {"School Accountant"}
TEACHER_ROLES = {"School Teacher"}
GUARDIAN_ROLES = {"School Guardian"}


def _roles(user):
	return set(frappe.get_roles(user))


def _escape(value):
	return frappe.db.escape(value or "")


def _student_access_condition(student_expression, user, roles):
	user_value = _escape(user)
	conditions = []
	if roles & GUARDIAN_ROLES:
		conditions.append(f"""
			EXISTS (
					SELECT 1
				FROM `tabstudent` AS access_student
				WHERE access_student.name = {student_expression}
					AND access_student.guardian_user = {user_value}
			)
			OR EXISTS (
				SELECT 1
				FROM `tabStudent Guardian` AS access_student_guardian
				INNER JOIN `tabGuardian` AS access_guardian
					ON access_guardian.name = access_student_guardian.guardian
				WHERE access_student_guardian.parent = {student_expression}
					AND access_student_guardian.parenttype = 'student'
					AND access_guardian.user = {user_value}
					AND access_guardian.status = 'Active'
			)
		""")
	if roles & TEACHER_ROLES:
		conditions.append(f"""
			EXISTS (
			SELECT 1
				FROM `tabStudent Enrollment` AS access_enrollment
				INNER JOIN `tabSchool Class` AS access_class
					ON access_class.name = access_enrollment.school_class
				INNER JOIN `tabTeacher` AS access_teacher
					ON access_teacher.name IN (access_class.class_teacher, access_class.assistant_teacher)
				WHERE access_enrollment.student = {student_expression}
					AND access_enrollment.status = 'Active'
					AND access_teacher.user = {user_value}
					AND access_teacher.status = 'Active'
			)
			OR EXISTS (
				SELECT 1
				FROM `tabStudent Enrollment` AS access_enrollment
				INNER JOIN `tabSchool Exam` AS access_exam
					ON access_exam.school_class = access_enrollment.school_class
					AND access_exam.academic_year = access_enrollment.academic_year
				INNER JOIN `tabTeacher` AS access_exam_teacher
					ON access_exam_teacher.name = access_exam.teacher
				WHERE access_enrollment.student = {student_expression}
					AND access_enrollment.status = 'Active'
					AND access_exam.status IN ('Open', 'Completed')
					AND access_exam_teacher.user = {user_value}
					AND access_exam_teacher.status = 'Active'
			)
		""")
	return f"({' OR '.join(conditions)})" if conditions else "1 = 0"


def _student_name_for_doc(doc):
	if doc.doctype == "student":
		return doc.name
	if doc.doctype == "Student Enrollment":
		return doc.student
	if doc.doctype == "Student Attendance":
		return doc.student
	if doc.doctype in ("Fee Payment", "Exam Result", "Student Report Card"):
		return doc.student
	return None


def _has_assigned_student_access(student, user, roles):
	if not student or not roles & (TEACHER_ROLES | GUARDIAN_ROLES):
		return False
	conditions = []
	parameters = [student]
	if roles & GUARDIAN_ROLES:
		conditions.append("""
			access_student.guardian_user = %s
			OR EXISTS (
				SELECT 1
				FROM `tabStudent Guardian` AS access_student_guardian
				INNER JOIN `tabGuardian` AS access_guardian
					ON access_guardian.name = access_student_guardian.guardian
				WHERE access_student_guardian.parent = access_student.name
					AND access_student_guardian.parenttype = 'student'
					AND access_guardian.user = %s
					AND access_guardian.status = 'Active'
			)
		""")
		parameters.extend((user, user))
	if roles & TEACHER_ROLES:
		conditions.append("""
			EXISTS (
				SELECT 1
				FROM `tabStudent Enrollment` AS access_enrollment
				INNER JOIN `tabSchool Class` AS access_class
					ON access_class.name = access_enrollment.school_class
				INNER JOIN `tabTeacher` AS access_teacher
					ON access_teacher.name IN (
						access_class.class_teacher,
						access_class.assistant_teacher
					)
				WHERE access_enrollment.student = access_student.name
					AND access_enrollment.status = 'Active'
					AND access_teacher.user = %s
					AND access_teacher.status = 'Active'
			)
			OR EXISTS (
				SELECT 1
				FROM `tabStudent Enrollment` AS access_enrollment
				INNER JOIN `tabSchool Exam` AS access_exam
					ON access_exam.school_class = access_enrollment.school_class
					AND access_exam.academic_year = access_enrollment.academic_year
				INNER JOIN `tabTeacher` AS access_exam_teacher
					ON access_exam_teacher.name = access_exam.teacher
				WHERE access_enrollment.student = access_student.name
					AND access_enrollment.status = 'Active'
					AND access_exam.status IN ('Open', 'Completed')
					AND access_exam_teacher.user = %s
					AND access_exam_teacher.status = 'Active'
			)
		""")
		parameters.extend((user, user))
	return bool(
		frappe.db.sql(
			f"""
			SELECT 1 FROM `tabstudent` AS access_student
			WHERE access_student.name = %s
				AND ({' OR '.join(conditions)})
			LIMIT 1
			""",
			parameters,
		)
	)


def student_query(user=None):
	user = user or frappe.session.user
	roles = _roles(user)
	if roles & (ADMIN_ROLES | REGISTRAR_ROLES | ACCOUNTANT_ROLES):
		return ""
	if roles & (TEACHER_ROLES | GUARDIAN_ROLES):
		return f"({_student_access_condition('`tabstudent`.`name`', user, roles)})"
	return "1 = 0"


def enrollment_query(user=None):
	user = user or frappe.session.user
	roles = _roles(user)
	if roles & (ADMIN_ROLES | REGISTRAR_ROLES | ACCOUNTANT_ROLES):
		return ""
	if roles & (TEACHER_ROLES | GUARDIAN_ROLES):
		return f"({_student_access_condition('`tabStudent Enrollment`.`student`', user, roles)})"
	return "1 = 0"


def student_attendance_query(user=None):
	user = user or frappe.session.user
	roles = _roles(user)
	if roles & (ADMIN_ROLES | REGISTRAR_ROLES):
		return ""
	if roles & (TEACHER_ROLES | GUARDIAN_ROLES):
		return f"({_student_access_condition('`tabStudent Attendance`.`student`', user, roles)})"
	return "1 = 0"


def teacher_attendance_query(user=None):
	user = user or frappe.session.user
	if _roles(user) & (ADMIN_ROLES | REGISTRAR_ROLES):
		return ""
	if _roles(user) & TEACHER_ROLES:
		return f"""
			EXISTS (
				SELECT 1 FROM `tabTeacher` AS access_teacher
				WHERE access_teacher.name = `tabTeacher Attendance`.`teacher`
					AND access_teacher.user = {_escape(user)}
			)
		"""
	return "1 = 0"


def teacher_query(user=None):
	user = user or frappe.session.user
	roles = _roles(user)
	if roles & (ADMIN_ROLES | REGISTRAR_ROLES):
		return ""
	if roles & TEACHER_ROLES:
		return f"`tabTeacher`.`user` = {_escape(user)}"
	return "1 = 0"


def guardian_query(user=None):
	user = user or frappe.session.user
	roles = _roles(user)
	if roles & (ADMIN_ROLES | REGISTRAR_ROLES):
		return ""
	if roles & GUARDIAN_ROLES:
		return f"`tabGuardian`.`user` = {_escape(user)}"
	return "1 = 0"


def fee_payment_query(user=None):
	user = user or frappe.session.user
	roles = _roles(user)
	if roles & (ADMIN_ROLES | REGISTRAR_ROLES | ACCOUNTANT_ROLES):
		return ""
	if roles & GUARDIAN_ROLES:
		return f"({_student_access_condition('`tabFee Payment`.`student`', user, roles)})"
	return "1 = 0"


def fee_structure_query(user=None):
	user = user or frappe.session.user
	roles = _roles(user)
	if roles & (ADMIN_ROLES | REGISTRAR_ROLES | ACCOUNTANT_ROLES):
		return ""
	if roles & GUARDIAN_ROLES:
		return f"""
			`tabFee Structure`.`status` = 'Active'
			AND EXISTS (
				SELECT 1
				FROM `tabStudent Enrollment` AS access_enrollment
				INNER JOIN `tabstudent` AS access_student
					ON access_student.name = access_enrollment.student
				WHERE access_enrollment.school_class = `tabFee Structure`.`school_class`
					AND access_enrollment.academic_year = `tabFee Structure`.`academic_year`
					AND access_enrollment.status = 'Active'
					AND (
						access_student.guardian_user = {_escape(user)}
						OR EXISTS (
							SELECT 1
							FROM `tabStudent Guardian` AS access_student_guardian
							INNER JOIN `tabGuardian` AS access_guardian
								ON access_guardian.name = access_student_guardian.guardian
							WHERE access_student_guardian.parent = access_student.name
								AND access_student_guardian.parenttype = 'student'
								AND access_guardian.user = {_escape(user)}
								AND access_guardian.status = 'Active'
						)
					)
			)
		"""
	return "1 = 0"


def school_exam_query(user=None):
	user = user or frappe.session.user
	roles = _roles(user)
	if roles & (ADMIN_ROLES | REGISTRAR_ROLES):
		return ""
	conditions = []
	if roles & TEACHER_ROLES:
		conditions.append(f"""
			(
				EXISTS (
					SELECT 1
					FROM `tabSchool Class` AS access_class
					INNER JOIN `tabTeacher` AS access_teacher
						ON access_teacher.name IN (
							access_class.class_teacher,
							access_class.assistant_teacher
						)
					WHERE access_class.name = `tabSchool Exam`.`school_class`
						AND access_teacher.user = {_escape(user)}
						AND access_teacher.status = 'Active'
				)
				OR EXISTS (
					SELECT 1 FROM `tabTeacher` AS access_teacher
					WHERE access_teacher.name = `tabSchool Exam`.`teacher`
						AND access_teacher.user = {_escape(user)}
						AND access_teacher.status = 'Active'
				)
			)
		""")
	if roles & GUARDIAN_ROLES:
		conditions.append(f"""
			EXISTS (
				SELECT 1
				FROM `tabStudent Enrollment` AS access_enrollment
				INNER JOIN `tabstudent` AS access_student
					ON access_student.name = access_enrollment.student
				WHERE access_enrollment.school_class = `tabSchool Exam`.`school_class`
					AND access_enrollment.academic_year = `tabSchool Exam`.`academic_year`
					AND access_enrollment.status = 'Active'
					AND (
						access_student.guardian_user = {_escape(user)}
						OR EXISTS (
							SELECT 1
							FROM `tabStudent Guardian` AS access_student_guardian
							INNER JOIN `tabGuardian` AS access_guardian
								ON access_guardian.name = access_student_guardian.guardian
							WHERE access_student_guardian.parent = access_student.name
								AND access_student_guardian.parenttype = 'student'
								AND access_guardian.user = {_escape(user)}
								AND access_guardian.status = 'Active'
						)
					)
			)
		""")
	return f"({' OR '.join(conditions)})" if conditions else "1 = 0"


def exam_result_query(user=None):
	user = user or frappe.session.user
	roles = _roles(user)
	if roles & (ADMIN_ROLES | REGISTRAR_ROLES | ACCOUNTANT_ROLES):
		return ""
	if roles & (TEACHER_ROLES | GUARDIAN_ROLES):
		return f"({_student_access_condition('`tabExam Result`.`student`', user, roles)})"
	return "1 = 0"


def student_report_card_query(user=None):
	user = user or frappe.session.user
	roles = _roles(user)
	if roles & (ADMIN_ROLES | REGISTRAR_ROLES | ACCOUNTANT_ROLES):
		return ""
	if roles & (TEACHER_ROLES | GUARDIAN_ROLES):
		return f"({_student_access_condition('`tabStudent Report Card`.`student`', user, roles)})"
	return "1 = 0"


def _is_teacher_for_class(school_class, user):
	teacher = frappe.db.get_value("Teacher", {"user": user, "status": "Active"}, "name")
	if not teacher:
		return False
	return bool(
		frappe.db.exists(
			"School Class",
			{
				"name": school_class,
				"class_teacher": teacher,
			},
		)
		or frappe.db.exists(
			"School Class",
			{
				"name": school_class,
				"assistant_teacher": teacher,
			},
		)
	)


def _guardian_has_class_access(school_class, academic_year, user):
	return bool(
		frappe.db.sql(
			"""
			SELECT 1
			FROM `tabStudent Enrollment` AS access_enrollment
			INNER JOIN `tabstudent` AS access_student
				ON access_student.name = access_enrollment.student
			WHERE access_enrollment.school_class = %s
				AND access_enrollment.academic_year = %s
				AND access_enrollment.status = 'Active'
				AND (
					access_student.guardian_user = %s
					OR EXISTS (
						SELECT 1
						FROM `tabStudent Guardian` AS access_student_guardian
						INNER JOIN `tabGuardian` AS access_guardian
							ON access_guardian.name = access_student_guardian.guardian
						WHERE access_student_guardian.parent = access_student.name
							AND access_student_guardian.parenttype = 'student'
							AND access_guardian.user = %s
							AND access_guardian.status = 'Active'
					)
				)
			LIMIT 1
			""",
			(school_class, academic_year, user, user),
		)
	)


def has_permission(doc, ptype=None, user=None):
	user = user or frappe.session.user
	roles = _roles(user)
	if roles & ADMIN_ROLES:
		return True
	if roles & REGISTRAR_ROLES:
		return None
	if roles & ACCOUNTANT_ROLES and doc.doctype in {
		"student",
		"Student Enrollment",
		"Fee Structure",
		"Fee Payment",
	}:
		return None

	if doc.doctype in (
		"student",
		"Student Enrollment",
		"Student Attendance",
		"Fee Payment",
		"Student Report Card",
	):
		student = _student_name_for_doc(doc)
		if roles & (TEACHER_ROLES | GUARDIAN_ROLES):
			allowed = _has_assigned_student_access(student, user, roles)
			if ptype == "read":
				return allowed
			if doc.doctype == "Student Attendance" and roles & TEACHER_ROLES:
				if ptype in ("create", "write"):
					return allowed and _is_teacher_for_class(doc.school_class, user)
			if roles & GUARDIAN_ROLES and not roles & TEACHER_ROLES:
				return False
			if doc.doctype == "Student Report Card" or doc.doctype == "Fee Payment":
				return False
			if doc.doctype in ("student", "Student Enrollment"):
				return False

	if doc.doctype == "Exam Result" and roles & (TEACHER_ROLES | GUARDIAN_ROLES):
		allowed = _has_assigned_student_access(doc.student, user, roles)
		if ptype == "read":
			return allowed
		if not roles & TEACHER_ROLES:
			return False
		if ptype in ("create", "write"):
			exam = frappe.db.get_value(
				"School Exam", doc.exam, ["school_class", "teacher"], as_dict=True
			)
			teacher = frappe.db.get_value("Teacher", {"user": user, "status": "Active"}, "name")
			return bool(
				allowed
				and exam
				and (
					_is_teacher_for_class(exam.school_class, user)
					or exam.teacher == teacher
				)
			)
		return False

	if doc.doctype == "Teacher Attendance" and roles & TEACHER_ROLES:
		if ptype == "read":
			return bool(frappe.db.exists("Teacher", {"name": doc.teacher, "user": user}))
		return False

	if doc.doctype == "Teacher" and roles & TEACHER_ROLES:
		if ptype == "read":
			return doc.user == user
		return False

	if doc.doctype == "Fee Structure" and roles & GUARDIAN_ROLES:
		return ptype == "read" and doc.status == "Active" and _guardian_has_class_access(
			doc.school_class, doc.academic_year, user
		)

	if doc.doctype == "School Exam" and roles & TEACHER_ROLES:
		teacher = frappe.db.get_value("Teacher", {"user": user, "status": "Active"}, "name")
		assigned_exam = bool(
			doc.name
			and frappe.db.exists("School Exam", {"name": doc.name, "teacher": teacher})
		)
		if ptype == "read":
			return _is_teacher_for_class(doc.school_class, user) or assigned_exam or bool(
				roles & GUARDIAN_ROLES
				and _guardian_has_class_access(doc.school_class, doc.academic_year, user)
			)
		if ptype in ("create", "write"):
			return _is_teacher_for_class(doc.school_class, user)
		return False

	if doc.doctype == "School Exam" and roles & GUARDIAN_ROLES:
		return ptype == "read" and _guardian_has_class_access(
			doc.school_class, doc.academic_year, user
		)

	if doc.doctype == "Guardian" and roles & GUARDIAN_ROLES:
		if ptype == "read":
			return doc.user == user
		return False

	return None


def has_exam_result_permission(doc, ptype=None, user=None):
	return has_permission(doc, ptype=ptype, user=user)
