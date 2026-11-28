import io,json,os,unittest
import time
from unittest.mock import patch
from urllib.error import HTTPError
from codebase import ai

class GeminiAdapterTests(unittest.TestCase):
    def setUp(self):
        self.env=patch.dict(os.environ,{'GEMINI_API_KEY':'test-secret-do-not-log','MODEL_MIN_INTERVAL_SECONDS':'0','GEMINI_FREE_TIER_ONLY':'true'})
        self.env.start();self.addCleanup(self.env.stop)
        self.model=patch.object(ai,'MODEL_NAME','gemini-3.5-flash-lite');self.model.start();self.addCleanup(self.model.stop)
        ai._next_call=0
    def response(self,**updates):
        result={'candidates':[{'finishReason':'STOP','content':{'parts':[{'text':'1'},{'text':'hidden','thought':True}]}}],
                'modelVersion':'gemini-3.5-flash-lite','usageMetadata':{'promptTokenCount':19,'candidatesTokenCount':1,'thoughtsTokenCount':7}}
        result.update(updates)
        return io.BytesIO(json.dumps(result).encode())
    def test_header_only_key_and_real_usage_includes_thinking(self):
        with patch.object(ai,'urlopen',return_value=self.response()) as transport:
            result=ai.call_gemini('system','user',True,{'type':'object'})
        req=transport.call_args.args[0]
        self.assertNotIn('test-secret',req.full_url);self.assertNotIn('test-secret',req.data.decode())
        self.assertEqual(req.get_header('X-goog-api-key'),'test-secret-do-not-log')
        self.assertEqual((result['tokens_in'],result['tokens_out'],result['text']),(19,8,'1'))
        self.assertEqual(json.loads(req.data)['generationConfig']['responseJsonSchema'],{'type':'object'})
    def test_missing_usage_and_truncation_are_not_success(self):
        for updates in ({'usageMetadata':{}},{'candidates':[{'finishReason':'MAX_TOKENS'}]}):
            with self.subTest(updates=updates),patch.object(ai,'urlopen',return_value=self.response(**updates)),self.assertRaises(ai.ModelError):
                ai.call_gemini('s','u',False)
    def test_http_error_does_not_expose_body_or_secret(self):
        error=HTTPError('https://example.invalid',429,'key=test-secret-do-not-log',{},io.BytesIO(b'private response'))
        with patch.object(ai,'urlopen',side_effect=error),self.assertRaises(ai.ModelError) as caught:
            ai.call_gemini('s','u',False)
        self.assertNotIn('test-secret',str(caught.exception));self.assertNotIn('private',str(caught.exception))
        with patch.object(ai,'urlopen') as transport,self.assertRaises(ai.ModelError):ai.call_gemini('s','u',False)
        transport.assert_not_called()
    def test_no_unapproved_model_or_paid_fallback(self):
        with patch.object(ai,'MODEL_NAME','other-model'),patch.object(ai,'urlopen') as transport,self.assertRaises(ai.ModelError):
            ai.call_gemini('s','u',False)
        transport.assert_not_called()

    def test_web_budget_returns_immediately_when_slot_is_too_far(self):
        ai._next_call = time.monotonic() + 10
        with patch.object(ai.time, 'sleep') as sleep, patch.object(ai, 'urlopen') as transport:
            with self.assertRaisesRegex(ai.ModelError, 'MODEL_COOLDOWN'):
                ai.call_gemini('s','u',False,max_queue_seconds=0.75)
        sleep.assert_not_called()
        transport.assert_not_called()

    def test_turn_budget_counts_failed_dispatch_and_blocks_second_attempt(self):
        budget = ai.TurnBudget()
        with patch.object(ai, 'urlopen', side_effect=TimeoutError()) as transport:
            with self.assertRaisesRegex(ai.ModelError, 'GEMINI_CONNECTION'):
                ai.call_gemini('s', 'u', False, turn_budget=budget)
            with self.assertRaisesRegex(ai.ModelError, 'ONE_ATTEMPT_LIMIT'):
                ai.call_gemini('s', 'u', False, turn_budget=budget)
        self.assertEqual(transport.call_count, 1)
        self.assertEqual(budget.attempts, 1)
        self.assertEqual(budget.failure_kind, 'TIMEOUT')

    def test_web_timeout_uses_smaller_cap_than_batch(self):
        with patch.object(ai, 'urlopen', return_value=self.response()) as transport:
            result = ai.call_gemini('s','u',False,request_timeout_seconds=8)
        self.assertLessEqual(transport.call_args.kwargs['timeout'], 8)
        self.assertGreaterEqual(result['quota_wait_ms'], 0)
        self.assertGreaterEqual(result['provider_latency_ms'], 0)

if __name__=='__main__':unittest.main()
