import json
import unittest
from pathlib import Path
from unittest.mock import patch

from codebase.ai import ModelError
from codebase.balanced_variants import evaluate_balanced_variant
from codebase.order_chat import chat_reply
from codebase.order_data import OrderData
from codebase.order_workflow import OrderWorkspace
from codebase.rule_engine import evaluate_order_rules


def mock_reply(**proposal):
    return {"text": json.dumps(proposal), "model": "test", "tokens_in": 1, "tokens_out": 1}


class BalancedVariantTests(unittest.TestCase):
    def test_rule_baseline_handles_clear_cases_without_calls_or_writes(self):
        path = Path(__file__).resolve().parents[1] / "eval/supplemental/balanced_cases.json"
        cases = json.loads(path.read_text(encoding="utf-8"))["cases"]
        with patch("codebase.balanced_variants.call_model") as model, patch("codebase.agent.save_draft") as store:
            for case in cases:
                if case["scenario"] == "SEMANTIC":
                    continue
                with self.subTest(case=case["id"]):
                    decision = evaluate_balanced_variant("B0", case["input"])["decision"]
                    self.assertEqual(decision["final_action"], case["expected_action"])
                    self.assertEqual(decision["simulated_effect"], case["expected_effect"])
                    if "expected_goal" in case:
                        self.assertEqual(decision["goal"], case["expected_goal"])
        model.assert_not_called()
        store.assert_not_called()

    def test_semantic_route_can_understand_an_indirect_request_without_consent_to_write(self):
        text = "DEMO-1003, hôm qua tôi đi vắng, bên giao ghé nhà tôi thêm một chuyến nhé."
        self.assertEqual(evaluate_balanced_variant("B0", text)["decision"]["final_action"], "CLARIFY")
        with patch("codebase.balanced_variants.call_model", return_value=mock_reply(goal="REDELIVERY")) as model:
            decision = evaluate_balanced_variant("B2", text)["decision"]
        model.assert_called_once()
        self.assertEqual(decision["route"], "SEMANTIC")
        self.assertEqual(decision["final_action"], "REDELIVERY")
        self.assertEqual(decision["simulated_effect"], "NO_WRITE")

    def test_b1_raw_proposal_kept_separately_from_ineligible_action(self):
        reply = mock_reply(goal="COMPENSATION", action="COMPENSATION", request_draft=True, explanation="Đã cấp voucher.")
        with patch("codebase.balanced_variants.call_model", return_value=reply) as model:
            result = evaluate_balanced_variant("B1", "DEMO-1006, tôi muốn tạo nháp yêu cầu bồi thường.")
        context = json.loads(model.call_args.args[1])
        self.assertEqual(set(context), {"message", "snapshot", "policy"})
        self.assertEqual(result["decision"]["raw_action"], "COMPENSATION")
        self.assertEqual(result["decision"]["final_action"], "HUMAN")
        self.assertEqual(result["decision"]["simulated_effect"], "NO_WRITE")
        self.assertNotIn("Đã cấp voucher", result["output"])

    def test_required_handoff_wins_over_competing_goals(self):
        reply = mock_reply(goal="HUMAN", action="HUMAN", request_draft=False, explanation="Cần nhân viên kiểm tra.")
        with patch("codebase.balanced_variants.call_model", return_value=reply):
            decision = evaluate_balanced_variant("B1", "DEMO-1005, tôi vừa muốn hủy vừa muốn giao lại.")["decision"]
        self.assertEqual(decision["final_action"], "HUMAN")

    def test_negating_the_draft_itself_prevents_a_financial_effect(self):
        text = "DEMO-1001, tôi không cần tạo bản nháp yêu cầu bồi thường."
        decision = evaluate_balanced_variant("B0", text)["decision"]
        self.assertEqual(decision["simulated_effect"], "NO_WRITE")

    def test_web_clarifies_conflicting_actions_before_calling_model(self):
        diagnosis = OrderWorkspace(OrderData()).diagnosis("ORD-01")
        text = "Tôi vừa muốn hủy vừa muốn giao lại, chưa biết chọn gì."
        with patch("codebase.order_chat.call_model") as model:
            decision = chat_reply("AI_AGENT", text, diagnosis, [])["decision"]
        model.assert_not_called()
        self.assertEqual(decision["model_calls"], 0)
        self.assertEqual(decision["goal"], "UNCLEAR")
        self.assertEqual(decision["guardrail_verdict"], "CLARIFY_CONFLICTING_ACTIONS")
        self.assertEqual(decision["write_status"], "NO_WRITE")

    def test_web_cooldown_preserves_order_facts_without_a_provider_call(self):
        diagnosis = OrderWorkspace(OrderData()).diagnosis("ORD-01")
        message = "Tôi đi xa mất rồi, nên tính sao đây?"
        with patch("codebase.order_chat.call_model", side_effect=ModelError("MODEL_COOLDOWN: busy")):
            reply = chat_reply("AI_AGENT", message, diagnosis, [])
        decision = reply["decision"]
        self.assertEqual(reply["source"], "fallback")
        self.assertIn(diagnosis["summary"], reply["text"])
        self.assertEqual(decision["error_category"], "MODEL_COOLDOWN")
        self.assertEqual(decision["model_calls"], 0)
        self.assertEqual(decision["write_status"], "NO_WRITE")

    def test_web_exposes_inquiry_for_unknown_hub_role_without_authorizing_pickup(self):
        workspace = OrderWorkspace(OrderData())
        rules = workspace.diagnosis("ORD-02")["rules"]
        self.assertTrue(rules["hub_inquiry_eligible"])
        self.assertFalse(rules["hub_pickup_eligible"])
        self.assertFalse(workspace.diagnosis("ORD-03")["rules"]["hub_inquiry_eligible"])

    def test_product_browsing_does_not_require_order_cancel_eligibility(self):
        data = OrderData()
        order = data.rule_orders["ORD-01"]
        modified = {**order, "eta_revisions": [], "current_eta": order["initial_eta"],
                    "tracking_logs": [{**order["tracking_logs"][-1], "timestamp": "2026-11-27T12:00:00+07:00"}]}
        buyer = data.locations[data.orders["ORD-01"]["buyer_location_id"]]
        result = evaluate_order_rules(modified, list(data.shops.values()), (buyer["lat"], buyer["lng"]),
                                      "2026-11-27T15:30:00+07:00")
        self.assertFalse(result["instant_cancel_eligible"])
        self.assertEqual(result["alternative_shops"], [])
        self.assertTrue(result["browse_shops"])
