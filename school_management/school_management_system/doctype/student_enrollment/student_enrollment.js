frappe.ui.form.on("Student Enrollment", {
	student(frm) {
		if (!frm.doc.student) return;

		frappe.db
			.get_value("student", frm.doc.student, [
				"student_id",
				"guardian_name",
				"guardian_phone",
				"guardian_email",
				"academic_year",
				"school_class",
			])
			.then(({ message }) => {
				if (!message) return;
				frm.set_value("student_id", message.student_id);
				frm.set_value("guardianname", message.guardian_name);
				frm.set_value("guardian_phone", message.guardian_phone);
				frm.set_value("guardian_email", message.guardian_email);
				if (!frm.doc.academic_year && message.academic_year) {
					frm.set_value("academic_year", message.academic_year);
				}
				if (!frm.doc.school_class && message.school_class) {
					frm.set_value("school_class", message.school_class);
				}
			});
	},
});
