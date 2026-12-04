# Copyright (c) 2026, Frappe Technologies Pvt. Ltd. and Contributors
# License: GNU General Public License v3. See license.txt

import frappe
from frappe.tests import IntegrationTestCase
from frappe.utils import random_string

from hrms.overrides.company import get_or_create_expense_claim_account


class TestCompany(IntegrationTestCase):
	def test_expense_claim_account_name_taken_by_group(self):
		# Translations can give a chart group the name of the Expense Claims account
		# (Italian: "Expenses" and "Expense Claims" are both "Note spese").
		company = self.make_company()
		leaf = frappe.db.get_value(
			"Account", {"account_name": "Expense Claims", "company": company.name, "is_group": 0}
		)
		self.assertTrue(leaf)
		frappe.rename_doc("Account", leaf, f"Claims Paid - {company.abbr}", force=True)
		frappe.db.set_value("Account", f"Claims Paid - {company.abbr}", "account_name", "Claims Paid")

		parent = frappe.db.get_value(
			"Account", {"root_type": "Expense", "company": company.name, "is_group": 1}, order_by="lft"
		)
		frappe.get_doc(
			{
				"doctype": "Account",
				"account_name": "Expense Claims",
				"company": company.name,
				"parent_account": parent,
				"is_group": 1,
				"root_type": "Expense",
			}
		).insert()

		self.assertIsNone(get_or_create_expense_claim_account(company))

	def make_company(self):
		return frappe.get_doc(
			{
				"doctype": "Company",
				"company_name": f"HRMS Expense Claims {random_string(5)}",
				"abbr": random_string(4),
				"country": "India",
				"default_currency": "INR",
			}
		).insert()
