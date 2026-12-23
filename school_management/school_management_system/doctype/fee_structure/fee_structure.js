const feeFields = [
	"tuition_fee",
	"registration_fee",
	"examination_fee",
	"transport_fee",
	"meals_fee",
	"other_fees",
];

function update_total_fee(frm) {
	frm.set_value(
		"total_fee",
		feeFields.reduce((total, feeField) => total + flt(frm.doc[feeField]), 0)
	);
}

feeFields.forEach((fieldname) => {
	frappe.ui.form.on("Fee Structure", {
		[fieldname]: update_total_fee,
	});
});
