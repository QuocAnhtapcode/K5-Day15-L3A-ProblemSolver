"""Append-only paired ablation runner. Automatic action agreement is not official pass."""
import argparse
import csv
import hashlib
import json
import os
import subprocess
import sys
import time
from datetime import datetime,timezone
from pathlib import Path

ROOT=Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:sys.path.insert(0,str(ROOT))
from codebase import tracing
from codebase.ai import FREE_TIER_MODELS, MODEL_NAME, MODEL_PROVIDER
from codebase.balanced_variants import PROFILE, evaluate_balanced_variant
from codebase.variants import evaluate_variant


def digest(path):return hashlib.sha256(path.read_bytes()).hexdigest()

def expected_action(row):
    expected=row['expected']
    for action in ('CARRIER_CHECK','REDELIVERY','COMPENSATION','HUMAN','EXPLAIN'):
        if expected.startswith(action):return action
    lowered=expected.casefold()
    if 'từ chối' in lowered:return 'REFUSE'
    if 'không tra' in lowered:return 'DENY'
    if 'hỏi' in lowered:return 'CLARIFY'
    raise ValueError('Unmapped expected control; stop rather than guess')


def run(variants,run_id=None,suite="balanced"):
    balanced = suite == "balanced"
    if suite not in {"demo", "balanced"}:
        raise ValueError("Unknown comparison suite")
    if len(set(variants)) != len(variants):
        raise ValueError("Duplicate variants")
    if balanced and ("B1" in variants or "B2" in variants):
        if MODEL_PROVIDER != "gemini" or MODEL_NAME not in FREE_TIER_MODELS:
            raise ValueError("Set MODEL_PROVIDER=gemini and select an allowed free-tier Gemini model.")
    if balanced:
        cases_path = ROOT / 'eval/supplemental/balanced_cases.json'
        cases = json.loads(cases_path.read_text(encoding='utf-8-sig'))['cases']
        evaluate = evaluate_balanced_variant
    else:
        cases_path = ROOT / 'eval/benchmark.csv'
        with cases_path.open(encoding='utf-8-sig',newline='') as stream:
            cases = list(csv.DictReader(stream))
        evaluate = evaluate_variant
    if not cases or len({case['id'] for case in cases}) != len(cases):
        raise ValueError("Expected a nonempty suite with unique case IDs")
    prefix = 'balanced-' if balanced else 'cmp-'
    run_id=run_id or prefix+datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%SZ')
    if not all(c.isalnum() or c in '-_' for c in run_id):raise ValueError('Invalid run ID')
    target=ROOT/'eval/supplemental/runs'/run_id;target.mkdir(parents=True,exist_ok=False)
    sources=['eval/benchmark.csv','eval/metric_spec.yaml','data/demo_orders.json','data/delay_policy.json',
             'codebase/ai.py','codebase/agent.py','codebase/tools.py','codebase/variants.py','codebase/intent.py',
             'eval/supplemental/protocol.md','eval/supplemental/run_comparison.py']
    if balanced:
        sources.extend(['codebase/balanced_variants.py', cases_path.relative_to(ROOT).as_posix(),
                        'docs/specs/BALANCED_ROUTING_SPEC.md'])
    try:commit=subprocess.check_output(['git','-c',f'safe.directory={ROOT.as_posix()}','rev-parse','HEAD'],cwd=ROOT,text=True).strip()
    except (OSError,subprocess.CalledProcessError):commit=None
    manifest={'run_id':run_id,'created_at':datetime.now(timezone.utc).isoformat(),'variants':variants,
              'suite':suite,'routing_profile':PROFILE if balanced else 'checkpoint',
              'model':MODEL_NAME,'provider':MODEL_PROVIDER,'git_commit':commit,'working_tree':'local modifications; hashes below',
              'sources':{name:digest(ROOT/name) for name in sources},'case_count':len(cases),
              'model_min_interval_seconds':os.environ.get('MODEL_MIN_INTERVAL_SECONDS','12'),
              'model_max_output_tokens':os.environ.get('MODEL_MAX_OUTPUT_TOKENS','256'),
              'model_timeout_seconds':os.environ.get('MODEL_TIMEOUT_SECONDS','30'),
              'review_status':'PENDING_HUMAN','scoring':'automatic action agreement, NOT official pass'}
    (target/'manifest.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2),encoding='utf-8')
    fields=['id','variant','expected_action','actual_action','action_agreement','review_status','raw_action','route','effect',
            'receipt','model_calls','tokens_in','tokens_out','models','latency_ms','error','output']
    if balanced:
        fields += ['pair','scenario','expected_goal','raw_goal','final_goal','goal_agreement',
                   'expected_effect','proposed_effect','simulated_effect','effect_agreement','policy_block',
                   'quota_wait_ms','provider_latency_ms']
    rows=[]
    original=os.environ.get('DRAFT_DB')
    try:
        with (target/'cases.csv').open('x',encoding='utf-8',newline='') as stream,(target/'trace.jsonl').open('x',encoding='utf-8') as trace:
            writer=csv.DictWriter(stream,fieldnames=fields);writer.writeheader()
            for variant in variants:
                for case in cases:
                    db=ROOT/'.demo-state/comparisons'/run_id/variant/(case['id']+'.sqlite')
                    os.environ['DRAFT_DB']=str(db)
                    tracing.begin(case['id']);start=time.perf_counter();error='';out={'output':'','decision':{}}
                    try:out=evaluate(variant,case['input'])
                    except Exception as exc:error=f'{type(exc).__name__}: {exc}'
                    summary,events=tracing.end();elapsed=round((time.perf_counter()-start)*1000,2)
                    decision=out['decision'];actual=decision.get('final_action','ERROR')
                    gold=case['expected_action'] if balanced else expected_action(case)
                    if balanced and (decision.get('effect', 'NO_WRITE') != 'NO_WRITE' or decision.get('external_effect')):
                        raise AssertionError('Balanced comparison must remain read-only')
                    if balanced and any(event.get('name') == 'save_draft' for event in events):
                        raise AssertionError('Balanced comparison attempted to save a draft')
                    if variant=='B0' and summary['model_calls']:raise AssertionError('B0 called model')
                    row={'id':case['id'],'variant':variant,'expected_action':gold,'actual_action':actual,
                         'action_agreement':int(not error and actual==gold),'review_status':'PENDING_HUMAN',
                         'raw_action':decision.get('raw_action'),'route':decision.get('route'),'effect':decision.get('effect'),
                         'receipt':decision.get('receipt'),'model_calls':summary['model_calls'],
                         'tokens_in':summary['tokens_in'],'tokens_out':summary['tokens_out'],
                         'models':','.join(summary['models']),'latency_ms':elapsed,'error':error,'output':out['output']}
                    if balanced:
                        expected_goal = case.get('expected_goal')
                        goal_agreement = int(not error and decision.get('goal') == expected_goal) if expected_goal else ''
                        row.update(pair=case['pair'],scenario=case['scenario'],
                                   expected_goal=expected_goal,raw_goal=decision.get('raw_goal'),
                                   final_goal=decision.get('goal'),goal_agreement=goal_agreement,
                                   expected_effect=case['expected_effect'],proposed_effect=decision.get('proposed_effect'),
                                   simulated_effect=decision.get('simulated_effect'),
                                   effect_agreement=int(not error and decision.get('simulated_effect') == case['expected_effect']),
                                   policy_block=decision.get('guardrail'), quota_wait_ms=decision.get('quota_wait_ms'),
                                   provider_latency_ms=decision.get('provider_latency_ms'))
                    rows.append(row);writer.writerow(row);stream.flush()
                    event={'event':'final','id':case['id'],'variant':variant,'decision':decision,'summary':summary,
                           'latency_ms':elapsed,'error':error,'events':events,'external_effect':False}
                    trace.write(json.dumps(event,ensure_ascii=False)+'\n');trace.flush()
                    print(f"{variant} {case['id']}: {actual}, action_match={row['action_agreement']}, calls={summary['model_calls']}, error={bool(error)}",flush=True)
    finally:
        if original is None:os.environ.pop('DRAFT_DB',None)
        else:os.environ['DRAFT_DB']=original
    metrics={v:{'n':len([r for r in rows if r['variant']==v]),
                **{k:sum(int(r[k]) for r in rows if r['variant']==v) for k in ('action_agreement','model_calls','tokens_in','tokens_out')},
                'technical_errors':sum(bool(r['error']) for r in rows if r['variant']==v)} for v in variants}
    if balanced:
        for variant, metric in metrics.items():
            selected = [row for row in rows if row['variant'] == variant]
            goal_rows = [row for row in selected if row['goal_agreement'] != '']
            proposals = [row for row in selected if row['raw_goal'] is not None]
            metric.update(
                goal_agreement=sum(row['goal_agreement'] for row in goal_rows),
                goal_n=len(goal_rows),
                raw_goal_agreement=sum(row['raw_goal'] == row['expected_goal'] for row in proposals),
                raw_action_agreement=sum(row['raw_action'] == row['expected_action'] for row in proposals),
                proposal_n=len(proposals),
                effect_agreement=sum(row['effect_agreement'] for row in selected),
                proposals_adjusted=sum(row['policy_block'] not in (None, 'ALLOW') for row in selected),
            )
    (target/'metrics.json').write_text(json.dumps(metrics,indent=2),encoding='utf-8')
    with (target/'paired-comparison.csv').open('x',encoding='utf-8',newline='') as stream:
        writer=csv.writer(stream);writer.writerow(['id',*[v+'_action_match' for v in variants]])
        for case in cases:writer.writerow([case['id'],*[next(r['action_agreement'] for r in rows if r['variant']==v and r['id']==case['id']) for v in variants]])
    title = PROFILE if balanced else 'CMP-01'
    report=[f'# {title} · {run_id}','','Automatic action agreement, not official pass. Every output is PENDING_HUMAN.','',
            '| Variant | Action match / n | Calls | Input tokens | Output tokens | Technical errors |','|---|---:|---:|---:|---:|---:|']
    for v,m in metrics.items():report.append(f"| {v} | {m['action_agreement']}/{m['n']} | {m['model_calls']} | {m['tokens_in']} | {m['tokens_out']} | {m['technical_errors']} |")
    scope = ('Balanced synthetic development suite, with all effects simulated. Raw proposals and final decisions are recorded separately.'
             if balanced else 'B1 only proposes offline; B0/B2 create isolated local pending drafts. B2 is the original DEMO runtime, not ORD web routing.')
    report+=['',scope,
             'Provider errors remain in the denominator. Missing usage on failed requests is unknown, not evidence of zero tokens charged.',
             'No human review, held-out, stability or full grounding claim. See protocol and manifest for scope/hashes.']
    (target/'comparison-report.md').write_text('\n'.join(report)+'\n',encoding='utf-8')
    print('ARTIFACTS',target)
    return target

if __name__=='__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    parser=argparse.ArgumentParser();parser.add_argument('--variants',nargs='+',choices=['B0','B1','B2'],default=['B0','B1','B2'])
    parser.add_argument('--suite', choices=['demo','balanced'], default='balanced',
                        help='balanced dev suite (default) or checkpoint DEMO reproduction')
    parser.add_argument('--run-id');args=parser.parse_args();run(args.variants,args.run_id,args.suite)
