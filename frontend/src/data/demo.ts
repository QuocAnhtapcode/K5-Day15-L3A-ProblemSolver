export type OrderStatus = 'delayed' | 'stale' | 'delivered'
export type Order = {
  id: string; name: string; shop: string
  category: 'headphones' | 'lamp' | 'bag' | 'keyboard'
  price: number; status: OrderStatus; originalPromise: string
  eta: string | null; shifts: number
  events: { at: string; label: string; place: string }[]
}

// Synthetic UI fixtures. Not the official benchmark or a live feed.
export const DEMO_NOW = '2026-11-27T10:00:00+07:00'
export const orders: Order[] = [
  {
    id: 'DEMO-1001', name: 'Tai nghe không dây Studio', shop: 'Everyday Audio',
    category: 'headphones', price: 890000, status: 'delayed',
    originalPromise: '2026-11-24T10:00:00+07:00', eta: '2026-11-28T18:00:00+07:00', shifts: 2,
    events: [
      { at: '2026-11-26T22:00:00+07:00', label: 'Đã đến kho phân loại', place: 'Kho demo A' },
      { at: '2026-11-23T15:30:00+07:00', label: 'Đang vận chuyển đến kho', place: 'Trung tâm demo miền Bắc' },
      { at: '2026-11-21T09:00:00+07:00', label: 'Người bán đã gửi hàng', place: 'Everyday Audio' },
    ],
  },
  {
    id: 'DEMO-1002', name: 'Đèn bàn Nordic Mini', shop: 'Nhà & Những Điều Nhỏ',
    category: 'lamp', price: 345000, status: 'stale',
    originalPromise: '2026-11-25T10:00:00+07:00', eta: null, shifts: 1,
    events: [
      { at: '2026-11-24T09:00:00+07:00', label: 'Ghi nhận tại kho trung chuyển', place: 'Kho demo B' },
      { at: '2026-11-22T16:00:00+07:00', label: 'Người bán đã gửi hàng', place: 'Nhà & Những Điều Nhỏ' },
    ],
  },
  {
    id: 'DEMO-1003', name: 'Túi đeo chéo Everyday', shop: 'The Daily Store',
    category: 'bag', price: 420000, status: 'delivered',
    originalPromise: '2026-11-26T18:00:00+07:00', eta: null, shifts: 0,
    events: [
      { at: '2026-11-26T17:20:00+07:00', label: 'Hệ thống ghi nhận đã giao', place: 'Điểm giao demo' },
      { at: '2026-11-26T08:00:00+07:00', label: 'Đang giao hàng', place: 'Bưu cục demo C' },
      { at: '2026-11-24T10:00:00+07:00', label: 'Người bán đã gửi hàng', place: 'The Daily Store' },
    ],
  },
  {
    id: 'DEMO-1004', name: 'Bàn phím cơ Workmate', shop: 'Desk Essentials',
    category: 'keyboard', price: 1250000, status: 'delayed',
    originalPromise: '2026-11-22T10:00:00+07:00', eta: null, shifts: 3,
    events: [
      { at: '2026-11-26T14:00:00+07:00', label: 'Đang phân loại tại kho', place: 'Kho demo D' },
      { at: '2026-11-21T08:00:00+07:00', label: 'Người bán đã gửi hàng', place: 'Desk Essentials' },
    ],
  },
]

export const statusLabels: Record<OrderStatus, string> = {
  delayed: 'Giao trễ', stale: 'Cần kiểm tra', delivered: 'Đã giao',
}

export function money(value: number) {
  return new Intl.NumberFormat('vi-VN', { style: 'currency', currency: 'VND' }).format(value)
}

export function date(value: string, withTime = false, withYear = false) {
  return new Intl.DateTimeFormat('vi-VN', {
    timeZone: 'Asia/Bangkok', day: '2-digit', month: '2-digit',
    ...(withYear ? { year: 'numeric' } as const : {}),
    ...(withTime ? { hour: '2-digit', minute: '2-digit', hour12: false } as const : {}),
  }).format(new Date(value))
}

export function assess(order: Order) {
  const delayHours = Math.max(0, (Date.parse(DEMO_NOW) - Date.parse(order.originalPromise)) / 3600000)
  const trackingAge = (Date.parse(DEMO_NOW) - Date.parse(order.events[0].at)) / 3600000
  // Illustrative policy from docs/tech/02. Not an approved commercial policy.
  const amount = order.status === 'delivered' ? 0 : delayHours >= 120 ? 50000 : delayHours >= 72 ? 30000 : delayHours >= 24 ? 15000 : 0
  return { delayHours, trackingAge, amount, exceedsLimit: amount > 30000 }
}
