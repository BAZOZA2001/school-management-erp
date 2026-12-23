frappe.ui.form.on("Fee Payment", {
	fee_structure(frm) {
		if (!frm.doc.fee_structure) return;

		frappe.db.get_value("Fee Structure", frm.doc.fee_structure, "currency").then(({ message }) => {
			if (message?.currency) frm.set_value("currency", message.currency);
		});
	},
});

// frappe.ui.form.on("Fee Payment", {
// 	refresh(frm) {

// 	},
// });
