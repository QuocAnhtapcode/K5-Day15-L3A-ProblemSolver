export type ChatMode = 'AI_AGENT' | 'SHOP_DIRECT' | 'SHIPPER_DIRECT'
export type Coordinates = [number, number]
type Cause = 'ON_TRACK' | 'SHOP_DELAY_HANDOVER' | 'TRANSIT_HUB_STUCK' | 'LOCAL_HUB_BACKLOG' | 'OUT_FOR_DELIVERY'

export type Product = { name: string; price: number; category: string }
export type Shop = { shop_id: string; name: string; address: string; lat: number; lng: number; rating: number; distance_km: number;
  fast_delivery_2h?: boolean; product: Product }
export type OrderListItem = {
  order_id: string; product: Product; shop_name: string; status_label: string; root_cause: Cause;
  delay_count: number; stuck_days: number; instant_cancel_eligible: boolean; cancelled: boolean;
}
export type RoutePoint = {
  step: number; location_id: string; label: string; lat: number; lng: number; timestamp_label: string;
  status: 'completed' | 'stuck' | 'pending' | 'active_shipper' | 'assigned';
}
type Rules = {
  root_cause: Cause; routing_target: string; show_phone: boolean; quick_chips: string[]; delay_count: number;
  stuck_days: number; hub_pickup_eligible: boolean; hub_distance_km: number | null;
  instant_cancel_eligible: boolean; alternative_shops: Shop[];
}
type Contact = { name: string; label: string; kind: 'shop' | 'hub' | 'shipper'; mode: ChatMode; phone: string | null }
type ReorderDraft = { status: 'PENDING_REVIEW'; shop_id: string; shop_name: string }
export type Cancellation = {
  status: 'CANCELLED_BY_SLA'; refund_amount: number; refund_minutes: number; simulated: true;
  alternative_shops: Shop[]; reorder_shop_id: string | null;
  tagged_shop_id?: string;
  reorder_draft?: ReorderDraft;
}
export type Diagnosis = {
  order_id: string; product: Product; shop_name: string; status_label: string; summary: string; last_scan_at: string;
  current_eta_display: string; eta_history: string[]; rules: Rules; route_points: RoutePoint[]; handoff: Contact | null;
  cancel_reasons: string[]; refund_minutes: number; cancellation: Cancellation | null;
}
export type Handoff = {
  chat_mode: ChatMode; contact: Contact; context_ticket: Pick<Diagnosis, 'order_id' | 'product' | 'status_label' | 'summary' | 'eta_history'>;
  quick_chips: string[]; greeting: string;
}
export type Pickup = {
  pickup_pin: string; hub_name: string; hub_address: string; open_hours: string | null; hub_coords: Coordinates; buyer_coords: Coordinates;
  route: { source: string; distance_km: number; geometry: { coordinates: Coordinates[] } };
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
  chat: (text: string) => api<{ text: string; chat_mode: ChatMode; source: 'demo' | 'model' | 'fallback' | 'system'; diagnosis: Diagnosis | null; show_alternatives?: boolean }>('chat', { text }),
  handoff: (order_id: string, kind: Contact['kind']) => api<Handoff>('initiate_handoff', { order_id, target_type: kind.toUpperCase() }),
  returnToAi: (order_id: string) => api<{ chat_mode: ChatMode }>('return_to_ai', { order_id }),
  pickup: (order_id: string, hub_id: string) => api<Pickup>('generate_hub_pickup', { order_id, hub_id }),
  cancel: (order_id: string, alternative_shop_id: string | null) => api<Cancellation>('execute_instant_cancel', {
    order_id, alternative_shop_id, confirmed: true, reason_code: 'SLA_BREACHED',
  }),
  reorder: (order_id: string, shop_id: string) => api<ReorderDraft>('draft_reorder', { order_id, shop_id }),
  tagReplacement: (order_id: string, shop_id: string) => api<Cancellation>('tag_replacement', { order_id, shop_id }),
  resetDemoOrder: (order_id: string) => api<Diagnosis>('reset_demo_order', { order_id }),
}
