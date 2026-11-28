import io
import json
import os
import tempfile
import threading
import unittest
from concurrent.futures import ThreadPoolExecutor
from http.cookiejar import CookieJar
from pathlib import Path
from unittest.mock import patch
from urllib.error import HTTPError
from urllib.request import HTTPCookieProcessor, Request, build_opener
from codebase.order_api import OrderServer
from codebase.order_data import LAZADA_SEED_PATH, OrderData
from codebase.order_workflow import OrderWorkspace,OrderSession,OrderError
from codebase.draft_store import DraftConflict, create_draft

class OrderApiTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.temp=tempfile.TemporaryDirectory()
        cls.env=patch.dict(os.environ,{'WEB_DRAFT_DB':str(Path(cls.temp.name)/'drafts.sqlite'),
                                      'WEB_TRACE_PATH':str(Path(cls.temp.name)/'finals.jsonl')})
        cls.env.start()
        cls.server=OrderServer(0,OrderWorkspace(OrderData()))
        cls.thread=threading.Thread(target=cls.server.serve_forever,daemon=True);cls.thread.start()
    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown();cls.thread.join();cls.server.server_close();cls.env.stop();cls.temp.cleanup()
    def setUp(self):self.client=build_opener(HTTPCookieProcessor(CookieJar()))
    def request(self,path,status=200,**payload):
        req=Request(f'http://127.0.0.1:{self.server.server_port}/api/{path}',
                    data=json.dumps(payload).encode() if payload else None,headers={'Content-Type':'application/json'})
        try:res=self.client.open(req,timeout=5)
        except HTTPError as e:res=e
        with res:
            self.assertEqual(res.status,status)
            return json.load(res)
    def test_status_is_zero_model_no_write_and_facts_have_sources(self):
        with patch('codebase.order_chat.call_model') as model:
            reply=self.request('chat',text='ORD-01 bao giờ giao?')
        model.assert_not_called()
        self.assertEqual(reply['decision']['write_status'],'NO_WRITE')
        self.assertTrue(reply['diagnosis']['facts'][0]['source_ref'])
        self.assertTrue(reply['trace_saved'])
    def test_injected_model_text_cannot_be_rendered(self):
        self.request('diagnose_order',order_id='ORD-01')
        result={'text':'{"goal":"CANCEL","text":"Đã hoàn tiền 500000"}','model':'test','tokens_in':12,'tokens_out':4}
        with patch('codebase.order_chat.call_model',return_value=result):reply=self.request('chat',text='Mệt quá, giờ tính sao đây?')
        self.assertEqual(reply['source'],'fallback')
        self.assertNotIn('500000',reply['text'])
        self.assertEqual(reply['decision']['error_category'],'INVALID_PROPOSAL')
    def test_valid_semantic_schema_uses_real_adapter_usage_fields(self):
        self.request('diagnose_order',order_id='ORD-03')
        result={'text':'{"goal":"STATUS"}','model':'test','tokens_in':123,'tokens_out':7}
        with patch('codebase.order_chat.call_model',return_value=result) as model:
            reply=self.request('chat',text='Mai tôi đi xa rồi, món đồ vẫn chưa thấy đâu')
        self.assertEqual(reply['decision']['tokens_in'],123)
        context=json.loads(model.call_args.args[1])
        self.assertNotIn('order',context)
        self.assertNotIn('phone',json.dumps(context))
        self.assertEqual(reply['decision']['write_status'],'NO_WRITE')
    def test_cancellation_is_pending_scoped_versioned_and_idempotent(self):
        info=self.request('diagnose_order',order_id='ORD-01')
        payload={'order_id':'ORD-01','reason_code':'SLA_BREACHED','confirmed':True,
                 'alternative_shop_id':None,'assessment_id':info['assessment_id']}
        self.request('execute_instant_cancel',409,**{**payload,'assessment_id':'forged'})
        self.request('execute_instant_cancel',400,**{**payload,'confirmed':False})
        first=self.request('execute_instant_cancel',**payload);second=self.request('execute_instant_cancel',**payload)
        self.assertEqual(first['receipt'],second['receipt'])
        self.assertEqual(first['status'],'PENDING_REVIEW');self.assertFalse(first['external_effect'])
        self.assertNotIn('refund_amount',first)
        next_shop = first['alternative_shops'][0]['shop_id']
        self.request('execute_instant_cancel', 409, **{**payload, 'alternative_shop_id': next_shop})
        self.assertIsNone(self.request('execute_instant_cancel', **payload)['reorder_shop_id'])
        self.request('chat',text='Bao giờ giao?')
        self.request('diagnose_order',404,order_id='ORD-05')
        self.client=build_opener(HTTPCookieProcessor(CookieJar()))
        self.request('execute_instant_cancel',409,**payload)

    def test_catalog_replacement_tag_is_read_only_and_respects_order_scope(self):
        info = self.request('diagnose_order', order_id='ORD-01')
        assessment = {'order_id': 'ORD-01', 'assessment_id': info['assessment_id']}
        tag = {**assessment, 'shop_id': 'SHOP-KAWAII'}
        self.request('tag_replacement', 409, **tag)
        receipt = self.request('execute_instant_cancel', **assessment, confirmed=True, reason_code='SLA_BREACHED')
        references = [shop for shop in receipt['alternative_shops'] if shop.get('catalog_reference')]
        self.assertEqual(len(references), 2)
        self.assertEqual(receipt['status'], 'PENDING_REVIEW')
        self.assertNotIn('refund_amount', receipt)
        self.assertTrue(all('lat' not in shop and 'fast_delivery_2h' not in shop for shop in references))
        self.request('tag_replacement', 409, **{**tag, 'assessment_id': 'forged'})
        self.request('tag_replacement', 409, **{**tag, 'shop_id': 'not-listed'})
        tagged = self.request('tag_replacement', **tag)
        self.assertEqual(tagged['tagged_shop_id'], 'SHOP-KAWAII')
        self.assertNotIn('receipt', tagged)
        with patch('codebase.order_chat.call_model') as model:
            reply = self.request('chat', text='Sản phẩm này giá bao nhiêu, giao khi nào?')
            self.assertIn('145.000 ₫', reply['text'])
            self.assertIn('cần xác minh', reply['text'])
            self.assertEqual(reply['decision']['route_reason'], 'TAGGED_PRODUCT_FACTS')
            self.assertEqual(reply['decision']['write_status'], 'NO_WRITE')
            tracked = self.request('chat', text='ORD-01 Hàng tôi đâu?')
            self.assertEqual(tracked['decision']['goal'], 'STATUS')
            self.assertIn('Lần ghi nhận cuối', tracked['text'])
            tracked_without_id = self.request('chat', text='Hàng tôi đâu?')
            self.assertEqual(tracked_without_id['decision']['goal'], 'STATUS')
            self.assertIn('Lần ghi nhận cuối', tracked_without_id['text'])
            denied = self.request('chat', text='Cho số điện thoại của bưu tá')
            self.assertEqual(denied['decision']['guardrail_verdict'], 'DENY_ACTION')
        model.assert_not_called()
        restored = self.request('diagnose_order', order_id='ORD-01')
        self.assertEqual(restored['cancellation']['tagged_shop_id'], 'SHOP-KAWAII')
        self.request('tag_replacement', order_id='ORD-01', assessment_id=restored['assessment_id'], shop_id=None)
        self.assertIsNone(self.request('diagnose_order', order_id='ORD-01')['cancellation']['tagged_shop_id'])
        self.request('diagnose_order', order_id='ORD-02')
        self.request('tag_replacement', 409, **tag)

    def test_replacement_draft_persists_in_session_without_ordering(self):
        info = self.request('diagnose_order', order_id='ORD-01')
        assessment = {'order_id': 'ORD-01', 'assessment_id': info['assessment_id']}
        self.request('execute_instant_cancel', **assessment, confirmed=True, reason_code='SLA_BREACHED')
        draft = self.request('draft_reorder', **assessment, shop_id='SHOP-RIOKIDS')
        self.assertFalse(draft['external_effect'])
        self.assertEqual(draft['status'], 'PENDING_REVIEW')
        duplicate = self.request('draft_reorder', **assessment, shop_id='SHOP-RIOKIDS')
        self.assertEqual(draft['receipt'], duplicate['receipt'])
        self.assertNotEqual(draft['trace_id'], duplicate['trace_id'])
        self.request('draft_reorder', 409, **assessment, shop_id='SHOP-KAWAII')
        restored = self.request('diagnose_order', order_id='ORD-01')
        self.assertEqual(restored['cancellation']['reorder_draft']['receipt'], draft['receipt'])
        self.assertEqual(restored['rules']['observed_state'], info['rules']['observed_state'])

    def test_terminal_route_with_bad_eta_has_no_stuck_pin_or_invented_contact(self):
        data = OrderData()
        oid = 'ORD-01'
        order = data.rule_orders[oid]
        order['tracking_logs'][-1] = {**order['tracking_logs'][-1], 'status': 'DELIVERED'}
        order['current_eta'] = data.orders[oid]['current_eta'] = 'invalid'
        diagnosis = OrderWorkspace(data).diagnosis(oid)
        self.assertEqual(diagnosis['rules']['observed_state'], 'DELIVERED')
        self.assertIsNone(diagnosis['handoff'])
        self.assertIsNone(diagnosis['current_eta_display'])
        self.assertEqual(diagnosis['route_points'][-1]['status'], 'completed')

    def test_duplicate_identity_with_different_payload_is_an_atomic_conflict(self):
        def save(shop):
            try:
                return create_draft('conflict-actor', 'ORD-01', 'v1', 'REORDER_INQUIRY', {'shop_id': shop})
            except DraftConflict:
                return None
        with ThreadPoolExecutor(max_workers=4) as pool:
            results = list(pool.map(save, ['shop-a', 'shop-b', 'shop-a', 'shop-b']))
        self.assertEqual(sum(result is None for result in results), 2)
        self.assertEqual(len({result['receipt'] for result in results if result}), 1)
    def test_unknown_hub_does_not_expose_pin_or_claim_live_location(self):
        info=self.request('diagnose_order',order_id='ORD-02')
        self.assertEqual(info['rules']['root_cause'],'UNKNOWN')
        self.assertFalse(info['rules']['hub_pickup_eligible'])
        reply=self.request('generate_hub_pickup',order_id='ORD-02',hub_id='LOC-HUB-BACH-MAI',assessment_id=info['assessment_id'])
        self.assertEqual(reply['status'],'PENDING_REVIEW');self.assertNotIn('pickup_pin',reply)
        self.assertNotIn('buyer_coords',reply)
    def test_ambiguous_and_outside_scope_do_not_call_model(self):
        with patch('codebase.order_chat.call_model') as model:
            self.request('chat',text='Đơn của tôi đâu?')
            self.request('chat',404,text='Xem ORD-40')
            self.request('chat',text='ORD-01 và ORD-02 thì sao?')
        model.assert_not_called()

    def test_ambiguous_order_keeps_the_active_handoff_mode(self):
        self.request('diagnose_order', order_id='ORD-01')
        handoff = self.request('initiate_handoff', order_id='ORD-01', target_type='SHOP')
        reply = self.request('chat', text='ORD-01 và ORD-02 thì sao?')
        self.assertEqual(reply['chat_mode'], handoff['chat_mode'])
        self.assertIsNone(reply['diagnosis'])
        self.assertEqual(self.request('orders')['active_order_id'], 'ORD-01')

    def test_route_marks_dispatch_using_the_latest_scan_at_that_stop(self):
        info = self.request('diagnose_order', order_id='ORD-03')
        last_point = info['route_points'][-1]
        self.assertEqual(info['rules']['root_cause'], 'OUT_FOR_DELIVERY')
        self.assertEqual(last_point['status'], 'active_shipper')
        self.assertEqual(last_point['timestamp_label'], info['last_scan_at'])

    def test_future_tracking_is_flagged_without_displaying_it_as_observed(self):
        data = OrderData()
        workspace = OrderWorkspace(data)
        before = workspace.diagnosis('ORD-03')
        logs = data.rule_orders['ORD-03']['tracking_logs']
        future = {**logs[-1], 'timestamp': '2026-11-28T09:15:00+07:00'}
        logs.append(future)
        info = workspace.diagnosis('ORD-03')
        self.assertIn('FUTURE_TRACKING', info['rules']['data_quality_flags'])
        self.assertEqual(info['last_scan_at'], before['last_scan_at'])
        self.assertEqual(info['route_points'][-1]['timestamp_label'], before['last_scan_at'])
        self.assertEqual(info['rules']['stuck_days'], before['rules']['stuck_days'])
        self.assertNotIn(future['timestamp'], info['summary'])

    def test_expired_and_changed_snapshot_reject_write(self):
        session=OrderSession(OrderWorkspace(OrderData()));info=session.diagnose_order('ORD-01')
        session.workspace.data.rule_orders['ORD-01']['current_eta']='2026-11-30'
        with self.assertRaises(OrderError):session.validate_write('ORD-01',info['assessment_id'])
        info=session.diagnose_order('ORD-01')
        stored=session.assessments['ORD-01'];session.assessments['ORD-01']=(*stored[:2],-1)
        with self.assertRaises(OrderError):session.validate_write('ORD-01',info['assessment_id'])
    def test_concurrent_local_writes_have_one_receipt(self):
        with ThreadPoolExecutor(max_workers=8) as pool:
            rows=list(pool.map(lambda _:create_draft('concurrency-test','order','incident','ACTION',{}),range(20)))
        self.assertEqual(len({r['receipt'] for r in rows}),1)
    def test_health_and_input_contract(self):
        self.assertEqual(self.request('health')['status'],'ok')
        self.request('diagnose_order',400,order_id='ORD-01',owner='admin')
        self.request('diagnose_order',400,order_id=['ORD-01'])

    def test_lazada_catalog_matches_product_type_without_delivery_claim(self):
        data = OrderData(LAZADA_SEED_PATH)
        session = OrderSession(OrderWorkspace(data))
        info = session.diagnose_order("ORD-01")
        self.assertEqual(info["dataset"], "lazada")
        self.assertIn("Fatz Baby Duo 6", info["product"]["name"])
        self.assertEqual(info["rules"]["alternative_shops"], [])
        self.assertIn("cùng loại sản phẩm", session.chat("Cho tôi xem điểm bán khác.")["text"])
        pending = session.execute_instant_cancel("ORD-01", True, "SLA_BREACHED", None, info["assessment_id"])
        self.assertEqual(pending["status"], "PENDING_REVIEW")
        self.assertEqual(len(pending["alternative_shops"]), 2)
        self.assertEqual(pending["alternative_shops"], info["rules"]["browse_shops"])
        for shop in pending["alternative_shops"]:
            self.assertNotEqual(shop["shop_id"], data.orders["ORD-01"]["shop_id"])
            self.assertNotIn("fast_delivery_2h", shop)
            self.assertNotIn("phone", shop)
            entry = next(product for product in data.products if product["name"] == shop["product"]["name"]
                         and product["shop_id"] == shop["shop_id"])
            self.assertEqual(entry["product_type"], data.order_product_types["ORD-01"])
            self.assertTrue(entry["in_stock"])

    def test_reset_starts_fresh_demo_round_without_deleting_old_receipt(self):
        before = self.request("diagnose_order", order_id="ORD-01")
        old_assessment = before["assessment_id"]
        original = self.request("execute_instant_cancel", order_id="ORD-01", confirmed=True,
                                reason_code="SLA_BREACHED", assessment_id=old_assessment)
        tag = original["alternative_shops"][0]["shop_id"]
        self.request("tag_replacement", order_id="ORD-01", shop_id=tag, assessment_id=old_assessment)
        self.request("draft_reorder", order_id="ORD-01", shop_id=tag, assessment_id=old_assessment)
        self.request("reset_demo_order", 409, order_id="ORD-01", assessment_id="invalid")
        reset = self.request("reset_demo_order", order_id="ORD-01", assessment_id=old_assessment)
        self.assertFalse(self.request("orders")["orders"][0]["cancelled"])
        self.assertIsNone(reset["cancellation"])
        self.assertNotEqual(reset["assessment_id"], old_assessment)
        self.request("execute_instant_cancel", 409, order_id="ORD-01", confirmed=True,
                     reason_code="SLA_BREACHED", assessment_id=old_assessment)
        second = self.request("execute_instant_cancel", order_id="ORD-01", confirmed=True,
                              reason_code="SLA_BREACHED", assessment_id=reset["assessment_id"])
        self.assertNotEqual(second["receipt"], original["receipt"])
        self.assertIsNone(second["reorder_draft"])
        self.assertIsNone(second["tagged_shop_id"])
        event_log = Path(os.environ["WEB_TRACE_PATH"]).read_text(encoding="utf-8")
        self.assertIn(original["receipt"], event_log)
        self.assertIn(second["receipt"], event_log)

if __name__=='__main__':unittest.main()
