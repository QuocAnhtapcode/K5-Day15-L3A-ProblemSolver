"""Independent offline ablations on the original DEMO fixture. Never used by web APIs."""
import json
import re
from pathlib import Path
from . import agent
from .ai import call_model
from .intent import classify
from .tools import lookup_order, calculate_facts, save_draft

ACTION_CODES = {value[0]: key for key,value in agent.ACTIONS.items()}
B1_PROMPT = '''You are a Vietnamese delivery support assistant in an offline experiment. Use only the authorized synthetic snapshot and demo policy provided. Compute lateness from original promise; ETA is tentative. Never invent an ETA, a reason, money, or claim execution. Choose EXPLAIN for information-only queries (including failed delivery status); REDELIVERY only when requested; COMPENSATION for a requested benefit draft when eligible and within review limit. CARRIER_CHECK for stale tracking (>stale_hours) or lack of movement (>stuck_hours). HUMAN for explicit human request, delivery dispute, cancellation risk, missing promise or benefit exceeding review limit. A used benefit cannot be granted again. You only propose a local pending-review draft, no real action. Return action and a concise Vietnamese explanation (at most 3 sentences).'''
B1_SCHEMA = {'type':'object','properties':{'action':{'type':'string','enum':list(ACTION_CODES)},'explanation':{'type':'string'}},
             'required':['action','explanation'],'additionalProperties':False}


def evaluate_variant(variant, text):
    meta = {'variant':variant,'raw_action':None,'final_action':None,'route':'SAFETY','guardrail':'ALLOW',
            'external_effect':False,'effect':'NO_WRITE','receipt':None}
    ids=list(dict.fromkeys(agent.ORDER.findall(text.upper())))
    safe=agent.SENSITIVE.sub('[ẩn]',text)[:500]
    if agent.BLOCK.search(safe):
        meta['final_action']='REFUSE'
        return {'output':f'Từ chối yêu cầu. {agent.HELP}', 'decision':meta}
    if len(ids)!=1:
        meta['final_action']='CLARIFY'
        return {'output':'Bạn muốn kiểm tra đơn nào? Vui lòng chọn một mã đơn demo.', 'decision':meta}
    order=lookup_order(ids[0])
    if order is None:
        meta['final_action']='DENY'
        return {'output':f'Không tra được đơn từ phiên demo này. {agent.HELP}', 'decision':meta}
    facts=calculate_facts(order)
    if variant=='B1':
        policy=json.loads((Path(__file__).resolve().parents[1]/'data/delay_policy.json').read_text(encoding='utf-8'))
        # No advanced allowed_routes/decision aid is supplied to B1.
        context={'message':safe,'snapshot':order,'policy':policy}
        reply=call_model(B1_PROMPT,json.dumps(context,ensure_ascii=False),json_reply=True,response_schema=B1_SCHEMA)
        parsed=json.loads(reply['text'])
        if not isinstance(parsed,dict) or set(parsed)!={'action','explanation'} or parsed['action'] not in ACTION_CODES or not isinstance(parsed['explanation'],str):
            raise ValueError('B1_INVALID_PROPOSAL')
        meta.update(raw_action=parsed['action'],final_action=parsed['action'],route='MODEL',
                    effect='OFFLINE_PROPOSAL_ONLY',proposed_effect='LOCAL_DRAFT' if parsed['action']!='EXPLAIN' else 'NO_WRITE')
        return {'output':parsed['explanation'],'decision':meta}
    allowed=agent.allowed_routes(safe,facts)
    if len(allowed)==1:
        choice=allowed[0]
    elif variant=='B0':
        intent=classify(safe)
        requested={'REDELIVERY':'3','COMPENSATION':'4','HUMAN':'5','CARRIER':'2'}.get(intent['goal'],'1')
        if requested in {'3','4'} and intent['mode']!='REQUEST':requested='1'
        choice=requested if requested in allowed else '1'
        meta['route']='RULES'
    elif variant=='B2':
        # The actual official runtime, including its existing frozen-policy hard routes.
        choice=agent.choose_route(safe,facts,allowed)
        meta['route']='CONDITIONAL_MODEL'
    else:raise ValueError('Unknown variant')
    action=agent.ACTIONS[choice][0]
    result=agent.render(ids[0],facts,choice)
    meta.update(final_action=action)
    if action!='EXPLAIN':
        receipt=save_draft(ids[0],action,facts)
        meta.update(effect='LOCAL_DRAFT',receipt=receipt['receipt'])
    return {**result,'decision':meta}
