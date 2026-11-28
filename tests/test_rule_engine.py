"""Regression tests for ord-readonly-v2; official benchmark remains immutable."""
import copy
import json
import math
import tempfile
import unittest
from datetime import datetime, timedelta, timezone
from pathlib import Path
from codebase.order_data import OrderData, SEED_PATH
from codebase.rule_engine import evaluate_order_rules

class RuleEngineTests(unittest.TestCase):
    buyer = (21.0, 105.85)
    now = datetime(2026, 11, 28, 10, tzinfo=timezone(timedelta(hours=7)))

    def order(self, status='PACKING', location='SHOP', age=96, etas=1):
        return {'order_id':'TEST', 'shop_id':'original', 'category':'demo', 'shipper_id':None,
                'current_eta':(self.now + timedelta(days=1)).isoformat(),
                'eta_history':[(self.now + timedelta(days=i)).date().isoformat() for i in range(etas)],
                'tracking_logs':[{'timestamp':(self.now-timedelta(hours=age)).isoformat(),
                                  'status':status, 'location_type':location, 'lat':21.009, 'lng':105.85,
                                  'pickup_supported':True}]}

    def evaluate(self, order):
        return evaluate_order_rules(order, [], self.buyer, self.now.isoformat())

    def test_boundaries_preserve_candidate_thresholds_and_lock(self):
        for age, cancel in [(71.999,False),(72,True),(96,True)]:
            with self.subTest(age=age):
                self.assertEqual(self.evaluate(self.order(age=age))['instant_cancel_eligible'],cancel)
        for age,cancel in [(119.999,False),(120,True)]:
            self.assertEqual(self.evaluate(self.order('ARRIVED_HUB','SORTING_HUB',age))['instant_cancel_eligible'],cancel)
        for age in (24,144):
            self.assertFalse(self.evaluate(self.order('ARRIVED_HUB','DELIVERY_HUB',age))['instant_cancel_eligible'])

    def test_status_precedes_historical_hub_location(self):
        order=self.order('OUT_FOR_DELIVERY','SORTING_HUB',144)
        order['shipper_id']='demo'
        result=self.evaluate(order)
        self.assertEqual(result['root_cause'],'OUT_FOR_DELIVERY')
        self.assertFalse(result['instant_cancel_eligible'])
        self.assertFalse(result['show_phone'])

    def test_unknown_is_not_on_track(self):
        for status in ('DRIVER_ASSIGNED','NOT_SUPPORTED'):
            with self.subTest(status=status):
                result=self.evaluate(self.order(status,'UNKNOWN',1))
                self.assertEqual(result['root_cause'],'UNKNOWN')
                self.assertFalse(result['instant_cancel_eligible'])
        self.assertEqual(self.evaluate(self.order('PICKED_UP','SHOP',2))['root_cause'],'ON_TRACK')
        order=self.order('PICKED_UP','SHOP',2);order.pop('current_eta')
        self.assertEqual(self.evaluate(order)['root_cause'],'UNKNOWN')

    def test_future_conflict_and_terminal_block_writes(self):
        order=self.order(age=-1)
        self.assertIn('FUTURE_TRACKING',self.evaluate(order)['data_quality_flags'])
        self.assertFalse(self.evaluate(order)['instant_cancel_eligible'])
        order=self.order();order['tracking_logs'].append({**order['tracking_logs'][0],'status':'OUT_FOR_DELIVERY'})
        self.assertIn('CONFLICTING_LATEST_EVENTS',self.evaluate(order)['data_quality_flags'])
        self.assertFalse(self.evaluate(order)['instant_cancel_eligible'])
        for status in ('DELIVERED','CANCELLED'):
            self.assertEqual(self.evaluate(self.order(status))['root_cause'],'TERMINAL')

    def test_eta_earlier_and_duplicate_do_not_count(self):
        order=self.order();order['eta_history']=['2026-11-20','2026-11-21','2026-11-21','2026-11-19','2026-11-22']
        self.assertEqual(self.evaluate(order)['delay_count'],2)
        order.update(initial_eta='2026-11-20',current_eta='2026-11-21',eta_revisions=[
            {'id':1,'old_eta':'2026-11-20','new_eta':'2026-11-21','updated_at':'2026-11-22T10:00:00+07:00'}]*2)
        self.assertEqual(self.evaluate(order)['delay_count'],1)
        order['eta_revisions'][0]={**order['eta_revisions'][0],'old_eta':'2026-11-19'}
        self.assertEqual(self.evaluate(order)['root_cause'],'UNKNOWN')

    def test_distance_uses_full_precision(self):
        order=self.order('ARRIVED_HUB','DELIVERY_HUB',24)
        order['tracking_logs'][0]['lat']=21+math.degrees(2.999/6371)
        result=self.evaluate(order)
        self.assertEqual(result['hub_distance_km'],3.0)
        self.assertTrue(result['hub_pickup_eligible'])
        order['tracking_logs'][0]['lat']=21+math.degrees(3.001/6371)
        self.assertFalse(self.evaluate(order)['hub_pickup_eligible'])

    def test_eta_timeline_uses_actual_time_across_offsets(self):
        seed = json.loads(SEED_PATH.read_text(encoding="utf-8-sig"))
        revisions = [row for row in seed["eta_history"] if row["order_id"] == "ORD-01"]
        revisions[1]["updated_at"] = "2026-11-21T04:30:00+00:00"  # 11:30 UTC+7, after the first update.
        seed["eta_history"].append({
            **revisions[0], "id": "ETA-ORD-01-DUPLICATE", "updated_at": "2026-11-21T03:00:00+00:00",
        })
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "mixed-offsets.json"
            path.write_text(json.dumps(seed), encoding="utf-8")
            data = OrderData(path)

        result = data.evaluate("ORD-01")
        self.assertEqual(result["data_quality_flags"], [])
        self.assertEqual(result["delay_count"], 4)
        self.assertTrue(result["instant_cancel_eligible"])
        self.assertEqual(data.rule_orders["ORD-01"]["eta_history"], [
            "2026-11-21", "2026-11-22", "2026-11-23", "2026-11-25", "2026-11-27",
        ])

    def test_missing_or_invalid_tracking_preserves_known_eta(self):
        order=self.order();order['tracking_logs']=[]
        for logs in ([], [{"timestamp": "invalid", "status": "DELIVERED"}]):
            order['tracking_logs'] = logs
            result = self.evaluate(order)
            self.assertIsNone(result['stuck_days'])
            self.assertIn('TRACKING_MISSING', result['data_quality_flags'])
            self.assertEqual(result['observed_state'], 'UNKNOWN')
            self.assertFalse(result['instant_cancel_eligible'])

    def test_missing_shipper_and_stale_carrier_exception_do_not_change_observed_state(self):
        outgoing = self.evaluate(self.order('OUT_FOR_DELIVERY', 'SORTING_HUB', 144))
        self.assertEqual(outgoing['observed_state'], 'OUT_FOR_DELIVERY')
        self.assertEqual(outgoing['routing_target'], 'NONE')
        exception = self.evaluate(self.order('CARRIER_EXCEPTION', 'SORTING_HUB', 144))
        self.assertEqual(exception['verified_exception'], 'CARRIER_EXCEPTION_RECORDED')
        self.assertIn('STALE_SCAN', exception['signals'])
        self.assertFalse(exception['instant_cancel_eligible'])

    def test_terminal_tracking_is_preserved_when_eta_is_invalid(self):
        order = self.order('DELIVERED')
        order['current_eta'] = 'invalid'
        result = self.evaluate(order)
        self.assertEqual(result['root_cause'], 'TERMINAL')
        self.assertEqual(result['observed_state'], 'DELIVERED')
        self.assertEqual(result['sla_state'], 'NOT_APPLICABLE')
        self.assertIsNone(result['delay_count'])
        self.assertIn('ETA_INVALID', result['data_quality_flags'])

    def test_all_raw_records_accounted_for_and_labels_cannot_change_rules(self):
        data=OrderData()
        self.assertEqual((len(data.orders),data.migration_report['tracking_logs'],data.migration_report['eta_revisions']),(40,180,75))
        raw=json.loads(SEED_PATH.read_text(encoding='utf-8-sig'))
        for order in raw['orders']:
            order.update(diagnosis={'root_cause':'ON_TRACK'},routing_actions={'hub_pickup_info':{'pickup_pin':'1234'}},
                         route_points=[],map_pins=[],delay_count=999,sla_breached=True)
        with tempfile.TemporaryDirectory() as temp:
            path=Path(temp)/'mutated.json';path.write_text(json.dumps(raw),encoding='utf-8')
            changed=OrderData(path)
        for oid in data.orders:
            self.assertEqual(data.evaluate(oid),changed.evaluate(oid))
        projected=json.dumps([data.orders,data.rule_orders,data.shippers])
        for field in ('diagnosis','internal_note','pickup_pin','plate','phone'):
            self.assertNotIn('"'+field+'"',projected)

if __name__=='__main__': unittest.main()
