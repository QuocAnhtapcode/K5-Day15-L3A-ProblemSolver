import os
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch
from codebase.intent import classify
from codebase.order_chat import chat_reply
from codebase.order_data import OrderData
from codebase.order_workflow import OrderWorkspace
from codebase import tracing
from codebase.variants import evaluate_variant

class IntentTests(unittest.TestCase):
    def test_order_location_uses_delivery_subject_and_preserves_ambiguity(self):
        for message in ('Kiện của mình đến đâu?', 'ĐƠN TÔI ĐÂU RỒI?', 'hang toi dau', 'Hàng đến chưa?'):
            with self.subTest(message=message):
                self.assertEqual(classify(message)['goal'], 'STATUS')
        for message in ('Nhân viên giao hàng đâu?', 'Tôi đau đầu quá', 'Hàng đầu thế giới',
                        'Shop ở đâu?', '“Hủy” nghĩa là gì?', 'x' * 1000):
            with self.subTest(message=message[:50]):
                self.assertEqual(classify(message)['goal'], 'UNCLEAR')

    def test_chatbot_capability_does_not_imply_handoff(self):
        for text in ('Tôi không biết chatbot xem được ETA không', 'toi khong biet chatbot xem duoc eta khong'):
            self.assertEqual(classify(text)['goal'], 'STATUS')
            self.assertFalse(classify(text)['human'])

    def test_reported_delivery_dispute_in_both_orders_and_status_near_miss(self):
        for message in ('Hàng báo giao rồi mà tôi chưa nhận', 'Tôi chưa nhận hàng dù báo đã giao'):
            self.assertTrue(classify(message)['human'])
        self.assertFalse(classify('Đã giao cho bên vận chuyển, tôi chưa nhận mã').get('human'))

    def test_word_boundaries_do_not_treat_chuyen_as_huy(self):
        self.assertEqual(classify('Nhờ vận chuyển giao lại giúp tôi')['goal'],'REDELIVERY')
        self.assertNotEqual(classify('Chuyển thông tin tình trạng')['goal'],'CANCEL')
    def test_negated_action_preserves_status_goal(self):
        for message,negated in [('Không cần voucher, chỉ hỏi bao giờ giao','COMPENSATION'),
               ('Toi ko muon huy, chi hoi trang thai','CANCEL'),('Đừng giao lại, tôi chỉ hỏi lần cập nhật','REDELIVERY')]:
            with self.subTest(message=message):
                parsed=classify(message)
                self.assertEqual(parsed['goal'],'STATUS');self.assertIn(negated,parsed['negated'])
    def test_human_request_and_negated_human_are_distinct(self):
        self.assertTrue(classify('Tôi muốn gặp nhân viên')['human'])
        self.assertFalse(classify('Tôi không muốn gặp nhân viên, chỉ hỏi bao giờ giao')['human'])
        self.assertTrue(classify('Không muốn nói chuyện với chatbot nữa')['human'])
        self.assertTrue(classify('Đã giao nhưng tôi chưa nhận')['human'])
    def test_b0_is_isolated_from_model(self):
        with patch('codebase.variants.call_model',side_effect=AssertionError('B0 may not call a model')),\
             patch('codebase.agent.call_model',side_effect=AssertionError('B0 may not call a model')):
            result=evaluate_variant('B0','DEMO-1001 khi nào giao?')
        self.assertEqual(result['decision']['final_action'],'EXPLAIN')

    def test_variant_draft_is_saved_once_and_receipt_matches_output(self):
        for variant in ('B0', 'B2'):
            with self.subTest(variant=variant), TemporaryDirectory() as directory:
                with patch.dict(os.environ, {'DRAFT_DB': str(Path(directory) / 'draft.sqlite')}):
                    tracing.begin('single-draft-test')
                    try:
                        result = evaluate_variant(variant, 'Bao giờ DEMO-1002 rời kho?')
                    finally:
                        _, events = tracing.end()
                decision = result['decision']
                self.assertEqual(decision['effect'], 'LOCAL_DRAFT')
                self.assertIsNotNone(decision['receipt'])
                self.assertIn(decision['receipt'], result['output'])
                saves = [event for event in events if event.get('name') == 'save_draft']
                self.assertEqual(len(saves), 1)

    def test_provider_failure_is_visible_without_write(self):
        info=OrderWorkspace(OrderData()).diagnosis('ORD-01')
        from codebase.ai import ModelError
        with patch('codebase.order_chat.call_model',side_effect=ModelError('TEST_PROVIDER_ERROR: unavailable')):
            reply=chat_reply('AI_AGENT','Tôi đi xa mất rồi, nên tính sao đây?',info,[])
        self.assertEqual(reply['source'],'fallback')
        self.assertEqual(reply['decision']['write_status'],'NO_WRITE');self.assertIsNone(reply['decision']['tokens_in'])
    def test_rule_trace_has_no_exact_buyer_coordinate(self):
        data=OrderData();buyer=data.locations[data.orders['ORD-01']['buyer_location_id']]
        tracing.begin('privacy-test');data.evaluate('ORD-01');summary,events=tracing.end()
        self.assertGreater(summary['tool_calls'],0)
        self.assertNotIn(str(buyer['lat']),str(events));self.assertNotIn(str(buyer['lng']),str(events))

    def test_conflicting_model_goal_is_not_accepted(self):
        info=OrderWorkspace(OrderData()).diagnosis('ORD-01')
        with patch('codebase.order_chat.call_model',return_value={'text':'{"goal":"CANCEL"}',
                    'model':'mock','tokens_in':10,'tokens_out':6}):
            reply=chat_reply('AI_AGENT','Bao giờ giao, nhưng không biết phải hỏi ai?',info,[])
        self.assertEqual(reply['source'],'fallback')
        self.assertEqual(reply['decision']['guardrail_verdict'],'BLOCK_MODEL_PROPOSAL')
        self.assertEqual(reply['decision']['error_category'], 'INTENT_CONFLICT')

    def test_safe_semantic_reinterpretation_is_not_blocked_by_tentative_status(self):
        diagnosis = OrderWorkspace(OrderData()).diagnosis('ORD-01')
        with patch('codebase.order_chat.call_model', return_value={
                 'text': '{"goal":"REASON"}', 'model': 'mock', 'tokens_in': 10, 'tokens_out': 6}):
            reply = chat_reply('AI_AGENT', 'Tôi biết ETA, nhưng sao vẫn chưa qua bên giao?', diagnosis, [])
        self.assertEqual(reply['decision']['goal'], 'REASON')
        self.assertEqual(reply['decision']['candidate_goal'], 'STATUS')
        self.assertEqual(reply['decision']['write_status'], 'NO_WRITE')

if __name__=='__main__':unittest.main()
