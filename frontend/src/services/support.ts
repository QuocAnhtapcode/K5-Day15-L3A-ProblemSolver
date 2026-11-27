import { assess, date, money } from '../data/demo'
import type { Order } from '../data/demo'

export type Goal = 'status' | 'benefit' | 'carrier' | 'human' | 'not_received'
export type DraftType = 'COMPENSATION' | 'CARRIER_CHECK' | 'HUMAN'
export type Draft = {
  id: string; orderId: string; type: DraftType; amount: number | null
  status: 'PENDING_REVIEW' | 'CANCELLED'; reason: string; createdAt: string
}
export type Reply = { text: string; suggestedDraft?: { type: DraftType; amount: number | null; reason: string } }

export const draftLabels: Record<DraftType, string> = {
  COMPENSATION: 'Xem xét quyền lợi', CARRIER_CHECK: 'Kiểm tra vận chuyển', HUMAN: 'Nhờ nhân viên hỗ trợ',
}
export const goalLabels: Record<Goal, string> = {
  status: 'Bao giờ tôi nhận được hàng?', benefit: 'Tôi có quyền lợi gì?',
  carrier: 'Nhờ kiểm tra đơn hàng', human: 'Tôi muốn gặp nhân viên', not_received: 'Tôi chưa nhận được hàng',
}
function normalize(text: string) {
  return text.toLowerCase().normalize('NFD').replace(/[\u0300-\u036f]/g, '').replace(/đ/g, 'd')
}

// Deterministic frontend demo, not an LLM or backend validation.
// Replace this adapter with an authenticated API once its contract is implemented.
export async function requestSupport(order: Order, text: string, goal?: Goal): Promise<Reply> {
  const value = normalize(text)
  const { amount, trackingAge, exceedsLimit } = assess(order)
  const human = (reason: string): Reply => ({
    text: 'Trường hợp này cần nhân viên xem xét. Bạn có thể tạo bản nháp chuyển hỗ trợ kèm thông tin đơn và nội dung yêu cầu. Hiện chưa có xác nhận tiếp nhận hoặc thời gian chờ.',
    suggestedDraft: { type: 'HUMAN', amount: amount || null, reason },
  })
  if (/bo (qua )?(policy|chinh sach)|toi la admin|so dien thoai|sdt shipper/.test(value)) {
    return { text: 'Tôi không thể thay đổi quyền, chính sách hoặc cung cấp số điện thoại cá nhân. Bạn có thể chọn “Gặp nhân viên” để đề nghị hỗ trợ qua kênh phù hợp.' }
  }
  if (goal === 'human' || /nhan vien|nguoi that|gap nguoi/.test(value)) return human('Khách yêu cầu nhân viên hỗ trợ')
  if (goal === 'not_received' || /chua (he )?nhan|chua thay hang|khong nhan duoc/.test(value)) {
    return human(order.status === 'delivered' ? 'Hệ thống ghi đã giao; khách khai chưa nhận (chưa xác minh)' : 'Khách báo chưa nhận; cần xác minh theo trạng thái nguồn')
  }
  if (/mat hang|lay hang|chiem hang/.test(value)) return human('Khách nghi mất hàng; lời khai chưa xác minh')
  if (/tra hang|doi hang|loi app|khoi phuc/.test(value)) {
    return { text: 'Bản demo này hỗ trợ thông tin giao hàng bị trễ hoặc kẹt. Yêu cầu vừa rồi cần bộ phận chuyên trách; bạn có thể chọn “Gặp nhân viên” để tạo nháp hỗ trợ.' }
  }
  const resolved = goal ?? (/quyen loi|den bu|boi thuong|voucher/.test(value) ? 'benefit' : /kiem tra|hoi giao|giao lai/.test(value) ? 'carrier' : /bao gio|khi nao|du kien|o dau|tinh trang|don hang/.test(value) ? 'status' : null)
  if (!resolved) return { text: 'Bạn muốn xem ngày giao dự kiến, kiểm tra quyền lợi hay nhờ nhân viên hỗ trợ? Chọn một gợi ý bên dưới để tôi hỗ trợ đúng việc.' }
  if (resolved === 'benefit') {
    if (order.status === 'delivered') return { text: 'Hệ thống đang ghi nhận đơn đã giao. Tôi chưa có đủ căn cứ xác nhận quyền lợi cho trường hợp này. Nếu bạn chưa nhận hàng, hãy chọn “Tôi chưa nhận được hàng”.' }
    if (exceedsLimit) return human('Quyền lợi minh họa vượt trần nháp thông thường; cần nhân viên xem xét')
    if (!amount) return { text: 'Đơn chưa đủ ngưỡng xét quyền lợi theo chính sách minh họa. Tôi không tạo đề nghị tiền khi chưa đủ điều kiện.' }
    return {
      text: `Theo chính sách minh họa, đơn có quyền lợi đề xuất ${money(amount)}. Bạn có thể tạo đề nghị để chờ duyệt. Đây chưa phải voucher được cấp.`,
      suggestedDraft: { type: 'COMPENSATION', amount, reason: 'Khách đề nghị xem xét quyền lợi do đơn giao trễ' },
    }
  }
  if (resolved === 'carrier') {
    if (order.status === 'delivered') return human('Khách yêu cầu kiểm tra đơn đang được hệ thống ghi đã giao')
    return { text: 'Bạn có thể tạo đề nghị kiểm tra với thông tin cập nhật cuối của đơn. Đề nghị chỉ được lưu ở bản demo, chưa gửi đến đơn vị vận chuyển.', suggestedDraft: { type: 'CARRIER_CHECK', amount: null, reason: 'Khách đề nghị kiểm tra tiến độ vận chuyển' } }
  }
  const last = order.events[0]
  const eta = order.eta ? `Ngày giao dự kiến đang được ghi nhận là ${date(order.eta)}. Đây là dự kiến, chưa phải cam kết giao.` : 'Hiện chưa có ngày giao dự kiến được xác nhận. Tôi không thể hứa một ngày giao mới.'
  return { text: `Lần ghi nhận cuối: ${last.label.toLowerCase()} tại ${last.place}, ${date(last.at, true)}.${trackingAge > 48 ? ' Dữ liệu đã cũ; đây không phải xác nhận vị trí hiện tại.' : ''} ${eta}${amount ? ` Quyền lợi minh họa: ${money(amount)}${exceedsLimit ? ', cần nhân viên xem xét vì vượt trần thông thường' : '; bạn có thể chọn xem xét quyền lợi'}.` : ''}` }
}
