"""Tester for Streamlit-appen med Streamlits AppTest.

Kjør:  .venv/bin/python -m unittest discover -s tests -v
"""
from __future__ import annotations

import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from streamlit.testing.v1 import AppTest  # noqa: E402

from finance import InputsLite, build_model  # noqa: E402

NNBSP = "\u202f"


def nb(v: float, dec: int = 0) -> str:
    if dec:
        s = f"{abs(v):,.{dec}f}".replace(",", NNBSP).replace(".", ",")
    else:
        s = f"{abs(round(v)):,}".replace(",", NNBSP)
    return ("−" if v < 0 else "") + s


def md_text(at: AppTest) -> str:
    return "\n".join(m.value for m in at.markdown)


def make_inputs(**overrides) -> InputsLite:
    base = dict(
        purchase_price=5_000_000,
        down_value=0.20,
        down_is_percent=True,
        annual_rate=0.06,
        years=25,
        ppy=12,
        felleskost=1500,
        kommunale=600,
        eiendomsskatt=0,
        vedlikehold=800,
        forsikring=400,
        annet=0,
        monthly_rent=30_000,
        annual_rent_inflation=0.025,
        annual_cost_inflation=0.02,
        annual_value_growth=0.03,
        loan_type="annuity",
    )
    base.update(overrides)
    return InputsLite(**base)


class AppTestSuite(unittest.TestCase):
    def setUp(self):
        self.at = AppTest.from_file(str(ROOT / "app.py"), default_timeout=30).run()
        self.assertFalse(self.at.exception, msg=str(self.at.exception))

    def test_default_result_matches_finance_model(self):
        out = build_model(make_inputs())
        cf = out["metrics"]["month1_cash_flow"]
        text = md_text(self.at)
        self.assertIn("+" + nb(abs(cf)) + "<small>kr</small>", text)
        self.assertIn(nb(out["metrics"]["dscr_y1"], 2), text)
        self.assertIn(nb(out["metrics"]["cap_rate_y1"] * 100, 1) + " %", text)
        self.assertIn("Live sammendrag", text)
        self.assertIn("Hva tallene betyr", text)

    def test_rent_change_updates_summary_and_hero(self):
        self.at.button(key="nav_2").click().run()
        self.at.number_input(key="w_rent").set_value(35_000).run()
        self.assertFalse(self.at.exception, msg=str(self.at.exception))
        out = build_model(make_inputs(monthly_rent=35_000))
        cf = out["metrics"]["month1_cash_flow"]
        text = md_text(self.at)
        self.assertIn("+" + nb(abs(cf)) + " kr", text)
        self.assertEqual(self.at.session_state.data["rent"], 35_000)
        self.at.button(key="nav_3").click().run()
        self.assertIn("+" + nb(abs(cf)) + "<small>kr</small>", md_text(self.at))

    def test_loan_settings_change(self):
        self.at.button(key="nav_1").click().run()
        self.at.radio(key="w_loan_type").set_value("Serielån").run()
        self.at.slider(key="w_rate").set_value(7.0).run()
        self.at.number_input(key="w_years").set_value(20).run()
        self.assertFalse(self.at.exception, msg=str(self.at.exception))
        out = build_model(make_inputs(loan_type="serial", annual_rate=0.07, years=20))
        cf = out["metrics"]["month1_cash_flow"]
        self.at.button(key="nav_3").click().run()
        text = md_text(self.at)
        sign = "+" if cf >= 0 else "−"
        self.assertIn(sign + nb(abs(cf)) + "<small>kr</small>", text)
        self.assertEqual(self.at.session_state.data["loan_type"], "Serielån")

    def test_airbnb_toggle_and_reset(self):
        self.at.button(key="nav_2").click().run()
        self.at.toggle(key="w_airbnb_on").set_value(True).run()
        self.assertFalse(self.at.exception, msg=str(self.at.exception))
        keys = [n.key for n in self.at.number_input]
        self.assertIn("w_airbnb_months", keys)
        out = build_model(make_inputs(
            airbnb_enabled=True, airbnb_months_per_year=2, airbnb_nightly_price=2500,
            airbnb_occupancy=0.75, airbnb_apply_rent_inflation=False,
        ))
        cf = out["metrics"]["month1_cash_flow"]
        self.assertIn("+" + nb(abs(cf)) + " kr", md_text(self.at))

        self.at.button(key="reset_btn").click().run()
        self.assertFalse(self.at.exception, msg=str(self.at.exception))
        self.assertEqual(self.at.session_state.data["rent"], 30_000)
        self.assertFalse(self.at.session_state.data["airbnb_on"])
        self.assertEqual(self.at.session_state.step, 3)
        self.assertIn("+928<small>kr</small>", md_text(self.at))

    def test_negative_cashflow_warning(self):
        self.at.button(key="nav_2").click().run()
        self.at.number_input(key="w_rent").set_value(10_000).run()
        text = md_text(self.at)
        self.assertIn("Dekker ikke lånet", text)
        self.assertIn("19" + NNBSP + "072 kr", text)

    def test_rules_sources_for_both_roles(self):
        self.at.button(key="nav_4").click().run()
        text = md_text(self.at)
        self.assertIn("Kilder for utleiere", text)
        self.assertEqual(text.count('class="res-row"'), 13)
        self.assertEqual(text.count('class="rule-row"'), 7)
        self.at.radio(key="w_role").set_value("For leietaker").run()
        self.assertFalse(self.at.exception, msg=str(self.at.exception))
        text = md_text(self.at)
        self.assertIn("Kilder for leietakere", text)
        self.assertIn("Rettigheter for leieboere", text)
        self.assertIn("Husleietvistutvalget", text)
        self.assertEqual(text.count('class="res-row"'), 13)

    def test_step_navigation_buttons(self):
        self.at.button(key="nav_1").click().run()
        self.assertEqual(self.at.session_state.step, 1)
        self.at.button(key="next_1").click().run()
        self.assertEqual(self.at.session_state.step, 2)
        self.at.button(key="next_2").click().run()
        self.assertEqual(self.at.session_state.step, 3)
        self.at.button(key="sum_next").click().run()
        self.assertEqual(self.at.session_state.step, 4)
        self.assertIn("Regler og kilder", md_text(self.at))


if __name__ == "__main__":
    unittest.main(verbosity=2)
