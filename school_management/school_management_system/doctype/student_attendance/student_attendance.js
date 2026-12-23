frappe.ui.form.on("Student Attendance", {
	student(frm) {
		if (!frm.doc.student) return;

		frappe.db
			.get_value("student", frm.doc.student, ["academic_year", "school_class"])
			.then(({ message }) => {
				if (!message) return;
				if (!frm.doc.academic_year && message.academic_year) {
					frm.set_value("academic_year", message.academic_year);
				}
				if (!frm.doc.school_class && message.school_class) {
					frm.set_value("school_class", message.school_class);
				}
			});
	},
});
