export type ChatMode = 'AI_AGENT' | 'SHOP_DIRECT' | 'SHIPPER_DIRECT'
export type Coordinates = [number, number]
type Cause = 'ON_TRACK' | 'SHOP_DELAY_HANDOVER' | 'TRANSIT_HUB_STUCK' | 'LOCAL_HUB_BACKLOG' | 'OUT_FOR_DELIVERY' | 'CARRIER_EXCEPTION' | 'UNKNOWN' | 'TERMINAL'

export type Product = { name: string; price: number; category: string }
export type Shop = { shop_id: string; name: string; address?: string; lat?: number; lng?: number; rating?: number;
  distance_km?: number; catalog_reference?: boolean; product: Product }
export type OrderListItem = {
  order_id: string; product: Product; shop_name: string; status_label: string; root_cause: Cause;
  delay_count: number | null; stuck_days: number | null; instant_cancel_eligible: boolean; cancelled: boolean;
}
export type RoutePoint = {
  step: number; location_id: string; label: string; lat: number; lng: number; timestamp_label: string;
  status: 'completed' | 'stuck' | 'pending' | 'active_shipper' | 'assigned';
}
type Rules = {
  root_cause: Cause; routing_target: string; show_phone: boolean; quick_chips: string[]; delay_count: number | null;
  stuck_days: number | null; hub_pickup_eligible: boolean; hub_inquiry_eligible: boolean; hub_distance_km: number | null;
  instant_cancel_eligible: boolean; alternative_shops: Shop[]; browse_shops: Shop[];
  data_quality_flags: string[]; matched_rule_ids: string[]; policy_version: string;
}
type Contact = { name: string; label: string; kind: 'shop' | 'hub' | 'shipper'; mode: ChatMode; phone: string | null }
type ReorderDraft = { status: 'PENDING_REVIEW'; receipt: string; shop_id: string; shop_name: string; external_effect: false }
export type Cancellation = {
  status: 'PENDING_REVIEW'; receipt: string; external_effect: false; simulated: true;
  alternative_shops: Shop[]; reorder_shop_id: string | null;
  tagged_shop_id?: string | null; reorder_draft?: ReorderDraft | null;
}
export type Diagnosis = {
  order_id: string; assessment_id: string; order_version: string; product: Product; shop_name: string; status_label: string; summary: string; last_scan_at: string | null;
  dataset?: 'ord' | 'lazada';
  current_eta_display: string | null; eta_history: string[]; rules: Rules; route_points: RoutePoint[]; handoff: Contact | null;
  cancel_reasons: string[]; cancellation: Cancellation | null;
  facts: { id: string; value: string | number | null; source_ref: string }[]; as_of: string;
}
export type Handoff = {
  chat_mode: ChatMode; contact: Contact; context_ticket: Pick<Diagnosis, 'order_id' | 'product' | 'status_label' | 'summary' | 'eta_history'>;
  quick_chips: string[]; greeting: string;
}
export type Pickup = {
  receipt: string; status: 'PENDING_REVIEW'; message: string; external_effect: false;
}
export type Decision = {
  route: string; final_action: string; model: string | null; model_calls: number;
  tokens_in: number | null; tokens_out: number | null; latency_ms: number; error_category: string | null;
  guardrail_verdict: string; write_status: string; external_effect: false;
}

async function api<T>(path: string, payload?: object, signal?: AbortSignal): Promise<T> {
  let response: Response
  try {
    response = await fetch(`/api/${path}`, payload ? {
      method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(payload), signal,
    } : { signal })
  } catch (error) {
    if (signal?.aborted) throw error
    throw new Error('Chưa kết nối được máy chủ đơn hàng. Hãy thử lại.', { cause: error })
  }
  const result = await response.json().catch(() => null)
  if (!response.ok || !result) throw new Error(result?.error ?? 'Chưa tải được dữ liệu đơn hàng. Hãy thử lại.')
  return result as T
}

export const orderApi = {
  list: (signal?: AbortSignal) => api<{ orders: OrderListItem[]; demo_now: string; active_order_id: string | null }>('orders', undefined, signal),
  diagnose: (order_id: string, signal?: AbortSignal) => api<Diagnosis>('diagnose_order', { order_id }, signal),
  chat: (text: string) => api<{ text: string; chat_mode: ChatMode; source: 'demo' | 'model' | 'fallback' | 'system'; diagnosis: Diagnosis | null; show_alternatives?: boolean; decision?: Decision }>('chat', { text }),
  handoff: (order_id: string, kind: Contact['kind']) => api<Handoff>('initiate_handoff', { order_id, target_type: kind.toUpperCase() }),
  returnToAi: (order_id: string) => api<{ chat_mode: ChatMode }>('return_to_ai', { order_id }),
  pickup: (order_id: string, hub_id: string, assessment_id: string) => api<Pickup>('generate_hub_pickup', { order_id, hub_id, assessment_id }),
  cancel: (order_id: string, alternative_shop_id: string | null, assessment_id: string) => api<Cancellation>('execute_instant_cancel', {
    order_id, alternative_shop_id, assessment_id, confirmed: true, reason_code: 'SLA_BREACHED',
  }),
  reorder: (order_id: string, shop_id: string, assessment_id: string) => api<ReorderDraft>('draft_reorder', { order_id, shop_id, assessment_id }),
  tagReplacement: (order_id: string, shop_id: string | null, assessment_id: string) =>
    api<{ tagged_shop_id: string | null; external_effect: false }>('tag_replacement', { order_id, shop_id, assessment_id }),
  resetDemoOrder: (order_id: string, assessment_id: string) => api<Diagnosis>('reset_demo_order', { order_id, assessment_id }),
}
