#!/usr/bin/env python3
"""Tests for undo_double_counts. Run: python3 tools/test_merge_exports.py"""
import os, sys, unittest
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from merge_exports import undo_double_counts

COLS = ("Gross Revenue", "Prepaids", "Services Discount", "Products Discount", "Gift Card Discounts",
        "Package Discounts", "Membership Discounts", "Discounts", "Refunds", "Net Revenue")

def row(date, ticket="T1", loc="Store 1", **kw):
    r = {"Location": loc, "Date": date, "Ticket ID": ticket, **{c: "" for c in COLS}}
    r.update({k.replace("_", " "): v for k, v in kw.items()})
    return r

def net(rows): return sum(float(r["Net Revenue"] or 0) for r in rows)

class T(unittest.TestCase):
    def test_full_refund(self):
        rows = [row("12/1/2026", Gross_Revenue="39.00", Refunds="-39.00"),
                row("12/2/2026", Refunds="-39.00", Net_Revenue="-39.00")]
        fixed, unclear = undo_double_counts(rows)
        self.assertEqual((len(fixed), unclear), (1, []))
        self.assertEqual([r["Net Revenue"] for r in rows], ["39.00", "-39.00"])
        self.assertEqual(undo_double_counts(rows), ([], []))   # running again changes nothing

    def test_part_refund(self):
        rows = [row("12/7/2026", Gross_Revenue="56.00", Refunds="-34.00", Net_Revenue="22.00"),
                row("12/8/2026", Refunds="-34.00", Net_Revenue="-34.00")]
        undo_double_counts(rows)
        self.assertEqual(net(rows), 22)

    def test_late_discount(self):
        rows = [row("12/10/2026", Gross_Revenue="170.00", Services_Discount="-44.00", Discounts="-44.00", Net_Revenue="126.00"),
                row("12/11/2026", Services_Discount="-44.00", Discounts="-44.00", Net_Revenue="-44.00")]
        undo_double_counts(rows)
        self.assertEqual((net(rows), rows[0]["Discounts"]), (126, ""))

    def test_refund_keeps_the_sale_discount(self):
        rows = [row("12/19/2026", Gross_Revenue="82.00", Services_Discount="-20.50", Discounts="-20.50", Refunds="-61.50"),
                row("12/20/2026", Refunds="-61.50", Net_Revenue="-61.50")]
        undo_double_counts(rows)
        self.assertEqual((net(rows), rows[0]["Discounts"]), (0, "-20.50"))

    def test_two_later_refunds(self):
        rows = [row("12/1/2026", Gross_Revenue="60.00", Refunds="-30.00", Net_Revenue="30.00"),
                row("12/2/2026", Refunds="-10.00", Net_Revenue="-10.00"),
                row("12/3/2026", Refunds="-20.00", Net_Revenue="-20.00")]
        undo_double_counts(rows)
        self.assertEqual(net(rows), 30)

    def test_left_alone(self):
        for rows in ([row("12/1/2026", Gross_Revenue="39.00", Net_Revenue="39.00"), row("12/6/2026", Refunds="-39.00", Net_Revenue="-39.00")],
                     [row("12/1/2026", Gross_Revenue="39.00", Refunds="-39.00")],
                     [row("12/1/2026", Gross_Revenue="39.00", Refunds="-39.00"), row("12/2/2026", loc="Store 2", Refunds="-39.00", Net_Revenue="-39.00")]):
            before = net(rows)
            self.assertEqual(undo_double_counts(rows), ([], []))
            self.assertEqual(net(rows), before)

    def test_unclear_is_reported_not_changed(self):
        rows = [row("12/1/2026", Gross_Revenue="90.00", Refunds="-50.00", Net_Revenue="40.00"),
                row("12/2/2026", Refunds="-20.00", Net_Revenue="-20.00")]
        fixed, unclear = undo_double_counts(rows)
        self.assertEqual((fixed, len(unclear), net(rows)), ([], 1, 20))

if __name__ == "__main__":
    unittest.main()
