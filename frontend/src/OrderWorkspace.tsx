import { useEffect, useRef, useState } from 'react'
import type { FormEvent } from 'react'
import { ArrowLeft, ArrowRight, Bot, Check, ChevronRight, CircleAlert, Clock3, MapPin, MessageCircle,
  Package, PackageOpen, PanelLeftClose, PanelLeftOpen, Phone, Pin, RotateCcw, Send, ShoppingBag, Truck, UserRound, X } from 'lucide-react'
import JourneyMap from './JourneyMap'
import { orderApi } from './services/orders'
import type { Cancellation, ChatMode, Decision, Diagnosis, Handoff, OrderListItem, Pickup, Shop } from './services/orders'
import './OrderWorkspace.css'

type Message = { id: string; role: ChatMode | 'BUYER' | 'HANDOFF'; text: string; name?: string; source?: string; opensDiagnosis?: boolean; decision?: Decision }
type Solution = { type: 'pickup'; pickup: Pickup } | { type: 'alternatives' } | null
type Panel = 'orders' | 'chat' | 'map'
type CancelOptions = { shop: Shop | null; suggest: boolean }

const money = new Intl.NumberFormat('vi-VN', { style: 'currency', currency: 'VND' })
const number = new Intl.NumberFormat('vi-VN', { maximumFractionDigits: 2 })
const thumbnails: Record<string, string> = { 'Mẹ & Bé': 'warmer', 'Gia dụng': 'fryer', 'Công nghệ': 'headphones', 'Thời trang': 'jacket' }
const tabs = [{ key: 'orders', label: 'Đơn hàng', Icon: Package }, { key: 'chat', label: 'Trò chuyện', Icon: MessageCircle },
  { key: 'map', label: 'Bản đồ', Icon: MapPin }] as const

function Thumbnail({ category }: { category: string }) {
  return <span className={`product-thumb thumb-${thumbnails[category] ?? 'warmer'}`} aria-hidden="true" />
}

function tone(order: OrderListItem) {
  if (order.cancelled) return 'success'
  if (order.instant_cancel_eligible || order.root_cause === 'LOCAL_HUB_BACKLOG' || order.root_cause === 'TRANSIT_HUB_STUCK') return 'danger'
  if (order.root_cause === 'SHOP_DELAY_HANDOVER') return 'warning'
  if (order.root_cause === 'OUT_FOR_DELIVERY') return 'info'
  return 'warning'
}

function prettyDate(value: string) { return value.slice(0, 10).split('-').reverse().slice(0, 2).join('/') }

function ChatMessage({ message }: { message: Message }) {
  if (message.role === 'HANDOFF') return <div className="handoff-divider"><span />{message.text}<span /></div>
  if (message.role === 'BUYER') return <div className="buyer-message"><p>{message.text}</p></div>
  const fromAi = message.role === 'AI_AGENT'
  return <div className="assistant-message">
    <span className={`message-icon ${fromAi ? 'ai-icon' : 'direct-icon'}`}>{fromAi ? <Bot size={17} /> : <MessageCircle size={16} />}</span>
    <div><p className="message-author">{message.name ?? 'Trợ lý AI'}
      {message.source === 'demo' && fromAi && <small>Mô phỏng</small>}
      {message.source === 'fallback' && <small>AI tạm chưa sẵn sàng</small>}
    </p><p className="message-bubble">{message.text}</p>
      {message.decision && <details className="decision-inspector"><summary>Kiểm chứng phản hồi</summary>
        <dl><div><dt>Cách xử lý</dt><dd>{message.decision.model_calls ? 'AI phân loại nhu cầu + dữ liệu đã kiểm' : 'Quy tắc từ dữ liệu'}</dd></div>
          <div><dt>Model</dt><dd>{message.decision.model ?? 'Không gọi model'}</dd></div>
          <div><dt>Token vào / ra</dt><dd>{message.decision.tokens_in ?? 'Chưa đo'} / {message.decision.tokens_out ?? 'Chưa đo'}</dd></div>
          <div><dt>Thời gian</dt><dd>{message.decision.latency_ms} ms</dd></div>
          <div><dt>Tác động</dt><dd>Chỉ đọc · chưa gửi ra ngoài</dd></div></dl>
        {message.decision.error_category && <p>AI chưa xử lý được yêu cầu. Bạn vẫn có thể xem dữ kiện đơn.</p>}
      </details>}
    </div>
  </div>
}

function CancelDialog({ order, options, busy, error, onToggle, onClose, onConfirm }: {
  order: Diagnosis; options: CancelOptions; busy: boolean; error: string;
  onToggle: (checked: boolean) => void; onClose: () => void; onConfirm: () => void;
}) {
  const ref = useRef<HTMLDialogElement>(null)
  useEffect(() => { const element = ref.current; element?.showModal(); return () => element?.close() }, [])
  return <dialog className="cancel-dialog" ref={ref} aria-labelledby="cancel-title" onCancel={event => { event.preventDefault(); if (!busy) onClose() }}>
    <div className="dialog-content">
      <div className="dialog-top"><span className="problem-symbol"><CircleAlert size={25} /></span>
        <button className="icon-control" type="button" aria-label="Đóng hộp thoại" onClick={onClose} disabled={busy}><X size={20} /></button></div>
      <h2 id="cancel-title">Xác nhận gửi nháp kiểm tra hủy</h2>
      <p>Đơn <strong>#{order.order_id}</strong> đủ điều kiện gửi yêu cầu kiểm tra trong bản demo.</p>
      <ul>{order.cancel_reasons.map(reason => <li key={reason}>{reason}</li>)}</ul>
      <div className="refund-total"><div><span>Giá trị đơn tham chiếu</span><small>Chưa hủy đơn, chưa hoàn tiền · chờ người duyệt</small></div><strong>{money.format(order.product.price)}</strong></div>
      {options.shop && <label className="reorder-option"><input type="checkbox" checked={options.suggest} disabled={busy} onChange={event => onToggle(event.target.checked)} />
        Hiện gợi ý đặt lại tại {options.shop.name} (chưa xác minh tồn kho)</label>}
      {error && <p className="inline-error" role="alert">{error}</p>}
      <div className="dialog-actions"><button className="button button-neutral" type="button" autoFocus disabled={busy} onClick={onClose}>Giữ lại đơn</button>
        <button className="button button-danger-solid" type="button" disabled={busy} onClick={onConfirm}>{busy ? 'Đang xử lý…' : 'Lưu nháp chờ duyệt'}</button></div>
    </div>
  </dialog>
}

function PickupCard({ pickup }: { pickup: Pickup }) {
  return <div className="map-card solution-card">
    <div className="solution-caption"><MapPin size={15} /> Hỏi điều kiện nhận tại bưu cục</div>
    <h3>{pickup.receipt} · Chờ duyệt</h3>
    <p role="status">{pickup.message}</p>
  </div>
}

export default function OrderWorkspace() {
  const [items, setItems] = useState<OrderListItem[]>([])
  const [demoNow, setDemoNow] = useState('')
  const [loadAttempt, setLoadAttempt] = useState(0)
  const [loading, setLoading] = useState(true)
  const [loadError, setLoadError] = useState('')
  const [order, setOrder] = useState<Diagnosis | null>(null)
  const [handoff, setHandoff] = useState<Handoff | null>(null)
  const [solution, setSolution] = useState<Solution>(null)
  const [cancelOptions, setCancelOptions] = useState<CancelOptions | null>(null)
  const [ordersCollapsed, setOrdersCollapsed] = useState(false)
  const [panel, setPanel] = useState<Panel>('orders')
  const [messages, setMessages] = useState<Record<string, Message[]>>({})
  const [input, setInput] = useState('')
  const [typing, setTyping] = useState<{ id: string; name: string } | null>(null)
  const [pending, setPending] = useState('')
  const [error, setError] = useState('')
  const scroll = useRef<HTMLDivElement>(null)
  const inputRef = useRef<HTMLTextAreaElement>(null)
  const greetingTimer = useRef<number | undefined>(undefined)
  const messageCounter = useRef(0)
  const activeId = order?.order_id ?? ''
  const cancelled = order?.cancellation
  const taggedShop = cancelled?.alternative_shops.find(shop => shop.shop_id === cancelled.tagged_shop_id)
  const draft = cancelled?.reorder_draft
  const draftNotice = draft ? `Đã lưu bản nháp đặt lại tại ${draft.shop_name}. Đang chờ duyệt.` : ''
  const currentMessages = messages[activeId]
  const diagnosisStart = (currentMessages?.findIndex(entry => entry.opensDiagnosis) ?? -1) + 1
  const visibleShops = cancelled?.alternative_shops ?? order?.rules.browse_shops ?? order?.rules.alternative_shops
  const shopsForDraft = cancelled?.alternative_shops ?? order?.rules.alternative_shops
  const altShops = solution?.type === 'alternatives' ? visibleShops : undefined
  const state = !order ? 'S0' : cancelOptions ? 'S4' : cancelled ? 'S5' : solution ? 'S3' : handoff ? 'S2' : 'S1'

  useEffect(() => {
    const controller = new AbortController()
    orderApi.list(controller.signal).then(async result => {
      const restored = result.active_order_id ? await orderApi.diagnose(result.active_order_id, controller.signal) : null
      if (controller.signal.aborted) return
      setItems(result.orders)
      setDemoNow(result.demo_now)
      if (restored) {
        setOrder(restored)
        setPanel('chat')
        if (restored.cancellation?.reorder_shop_id) setSolution({ type: 'alternatives' })
      }
    }).catch(reason => {
      if (!controller.signal.aborted) setLoadError(reason.message)
    }).finally(() => { if (!controller.signal.aborted) setLoading(false) })
    return () => controller.abort()
  }, [loadAttempt])
  useEffect(() => () => window.clearTimeout(greetingTimer.current), [])
  useEffect(() => {
    const view = scroll.current
    if (view) view.scrollTop = view.scrollHeight
  }, [activeId, currentMessages, handoff, typing, cancelled, panel])

  function message(role: Message['role'], text: string, name?: string, source?: string): Message {
    return { id: String(++messageCounter.current), role, text, name, source }
  }
  function add(key: string, ...entries: Message[]) {
    setMessages(previous => ({ ...previous, [key]: [...(previous[key] ?? []), ...entries] }))
  }
  async function perform(name: string, operation: () => Promise<void>) {
    if (pending) return
    setPending(name)
    setError('')
    try { await operation() }
    catch (reason) { setError(reason instanceof Error ? reason.message : 'Chưa thực hiện được thao tác. Hãy thử lại.') }
    finally { setPending('') }
  }
  function showOrder(next: Diagnosis) {
    setOrder(next)
    setHandoff(null)
    setSolution(next.cancellation?.reorder_shop_id ? { type: 'alternatives' } : null)
    setPanel('chat')
  }
  function selectOrder(id: string) {
    if (id === activeId) { setPanel('chat'); return }
    void perform('order', async () => { showOrder(await orderApi.diagnose(id)); setInput('') })
  }
  function send(raw: string) {
    const text = raw.trim()
    if (!text || loading || loadError || typing?.id === activeId) return
    void perform('send', async () => {
      const buyer = message('BUYER', text)
      add(activeId, buyer)
      setInput('')
      const response = await orderApi.chat(text)
      const name = response.chat_mode === handoff?.chat_mode ? handoff.contact.name : undefined
      const reply = { ...message(response.chat_mode, response.text, name, response.source), decision: response.decision }
      if (response.diagnosis && response.diagnosis.order_id !== activeId) {
        showOrder(response.diagnosis)
        setMessages(previous => ({ ...previous, [activeId]: (previous[activeId] ?? []).filter(entry => entry.id !== buyer.id) }))
        const entries = [{ ...buyer, opensDiagnosis: true }]
        if (reply.text !== response.diagnosis.summary) entries.push({ ...reply, opensDiagnosis: false })
        add(response.diagnosis.order_id, ...entries)
      } else add(activeId, reply)
      if (response.show_alternatives) {
        setSolution({ type: 'alternatives' })
        setPanel('map')
      }
    })
  }
  function submit(event: FormEvent<HTMLFormElement>) { event.preventDefault(); send(input) }

  function startHandoff() {
    if (!order?.handoff) return
    const { order_id: id, handoff: { kind } } = order
    void perform('handoff', async () => {
      const next = await orderApi.handoff(id, kind)
      setHandoff(next)
      setSolution(null)
      setPanel('chat')
      add(id, message('HANDOFF', `Mở hồ sơ #${id} trong hội thoại mô phỏng`))
      window.clearTimeout(greetingTimer.current)
      setTyping({ id, name: next.contact.name })
      greetingTimer.current = window.setTimeout(() => {
        add(id, message(next.chat_mode, next.greeting, next.contact.name, 'demo'))
        setTyping(null)
      }, 1200)
    })
  }
  function returnToAi() {
    void perform('return', async () => {
      await orderApi.returnToAi(activeId)
      setHandoff(null)
      setSolution(null)
      inputRef.current?.focus()
    })
  }
  function openPickup() {
    const hub = order?.route_points.at(-1)
    if (!order || !order.rules.hub_inquiry_eligible || !hub) return
    void perform('pickup', async () => setSolution({ type: 'pickup', pickup: await orderApi.pickup(activeId, hub.location_id, order.assessment_id) }))
  }
  function openCancel(shop?: Shop) {
    if (!order?.rules.instant_cancel_eligible || cancelled) return
    const selectedShop = shop ?? order.rules.alternative_shops[0] ?? null
    setError('')
    setCancelOptions({ shop: selectedShop, suggest: !!selectedShop })
  }
  function runCancel() {
    if (!order || !cancelOptions) return
    const shop = cancelOptions.suggest ? cancelOptions.shop : null
    void perform('cancel', async () => {
      const result = await orderApi.cancel(order.order_id, shop?.shop_id ?? null, order.assessment_id)
      setOrder({ ...order, cancellation: result })
      setItems(previous => previous.map(item => item.order_id === activeId ? { ...item, cancelled: true } : item))
      setCancelOptions(null)
      setHandoff(null)
      setSolution(result.alternative_shops.length ? { type: 'alternatives' } : null)
      setPanel('chat')
    })
  }
  function reorder(shop: Shop) {
    if (!order || !cancelled) return
    void perform('draft', async () => {
      const result = await orderApi.reorder(activeId, shop.shop_id, order.assessment_id)
      setOrder({ ...order, cancellation: { ...cancelled, reorder_draft: result } })
    })
  }
  function tagReplacement(shop: Shop | null) {
    if (!order || !cancelled) return
    void perform('tag', async () => {
      const result = await orderApi.tagReplacement(order.order_id, shop?.shop_id ?? null, order.assessment_id)
      setOrder({ ...order, cancellation: { ...cancelled, tagged_shop_id: result.tagged_shop_id } })
      setHandoff(null)
      setPanel('chat')
      window.requestAnimationFrame(() => inputRef.current?.focus())
    })
  }
  function resetDemoOrder() {
    if (!order || !cancelled) return
    const { order_id, assessment_id } = order
    void perform('reset', async () => {
      const next = await orderApi.resetDemoOrder(order_id, assessment_id)
      setMessages(previous => {
        const updated = { ...previous }
        delete updated[order_id]
        return updated
      })
      setItems(previous => previous.map(item => item.order_id === order_id ? { ...item, cancelled: false } : item))
      window.clearTimeout(greetingTimer.current)
      setTyping(null)
      setInput('')
      showOrder(next)
    })
  }
  function refundCard(receipt: Cancellation) {
    return <div className="refund-card"><span className="refund-icon"><Check size={20} /></span><div>
      <h3>Đã lưu nháp kiểm tra hủy #{activeId}</h3><p><strong>{receipt.receipt}</strong> · Chờ người duyệt. Đơn chưa bị hủy, chưa hoàn tiền.</p>
      {receipt.alternative_shops.length > 0 && <button className="text-action" type="button" onClick={() => { setSolution({ type: 'alternatives' }); setPanel('map') }}>
        Xem gợi ý đặt lại<ArrowRight size={15} /></button>}
      {draftNotice && <p className="draft-notice" role="status">{draftNotice}</p>}
      <button className="text-action" type="button" disabled={!!pending} onClick={resetDemoOrder}>
        <RotateCcw size={15} /> Thử lại đơn demo</button>
    </div></div>
  }

  return <div className="order-app" data-state={state} data-mobile-panel={panel}>
    <a className="workspace-skip" href="#order-workspace">Đến nội dung chính</a>
    <header className="workspace-header"><div className="workspace-identity"><span className="brand-icon"><Package size={23} strokeWidth={1.8} /></span>
      <span className="workspace-brand">parcelly<span>.</span></span><span className="brand-divider" /><h1>Trợ lý đơn hàng</h1></div>
      <div className="account"><span className="demo-pill"><span /> Bản demo</span><span className="account-icon"><UserRound size={16} /></span><span className="account-name">Khách demo</span></div>
    </header>

    <main id="order-workspace" className="workspace-body">
      <div className="workspace-title"><h2>Theo dõi đơn hàng</h2>
        {demoNow && <p><Clock3 size={15} /> Dữ liệu demo · {demoNow.slice(11, 16)} UTC+7 · {demoNow.slice(0, 10).split('-').reverse().join('/')}</p>}
      </div>
      <nav className="workspace-tabs" aria-label="Nội dung theo dõi đơn">
        {tabs.map(({ key, label, Icon }) => <button key={key} type="button" aria-pressed={panel === key} onClick={() => {
          if (key === 'orders') setOrdersCollapsed(false)
          setPanel(key)
        }}><Icon size={16} />{label}</button>)}
      </nav>
      {error && !cancelOptions && <div className="workspace-error" role="alert"><CircleAlert size={18} />{error}
        <button type="button" className="icon-control" aria-label="Đóng thông báo" onClick={() => setError('')}><X size={16} /></button></div>}
      <div className={`workspace-grid${ordersCollapsed ? ' orders-collapsed' : ''}`}>
        <section className="workspace-panel orders-panel" aria-labelledby="orders-heading">
          <div className="panel-heading orders-heading"><span className="panel-icon"><Package size={20} /></span>
            <div className="orders-heading-copy"><h2 id="orders-heading">Đơn hàng</h2><p>{items.length} đơn trong phiên demo</p></div>
            <button type="button" className="icon-control orders-toggle" aria-controls="workspace-orders"
              aria-expanded={!ordersCollapsed} aria-label={ordersCollapsed ? 'Mở danh sách đơn' : 'Thu gọn danh sách đơn'}
              onClick={() => setOrdersCollapsed(value => !value)}>
              {ordersCollapsed ? <PanelLeftOpen size={18} /> : <PanelLeftClose size={18} />}
            </button>
          </div>
          <div id="workspace-orders" className="orders-list" hidden={ordersCollapsed} aria-busy={loading || pending === 'order'}>
            {loading && <p className="panel-feedback" role="status">Đang tải danh sách đơn…</p>}
            {loadError && <div className="panel-feedback"><p role="alert">{loadError}</p><button className="button button-neutral" type="button" onClick={() => { setLoadError(''); setLoading(true); setLoadAttempt(loadAttempt + 1) }}>Thử lại</button></div>}
            {items.map(item => <button className="order-list-item" type="button" key={item.order_id} aria-pressed={activeId === item.order_id} disabled={!!pending} onClick={() => selectOrder(item.order_id)}>
              <Thumbnail category={item.product.category} /><div className="order-list-copy"><span className="order-code">#{item.order_id}</span><strong>{item.product.name}</strong>
                <span className={`order-status ${tone(item)}`}><i />{item.cancelled ? 'Có nháp chờ duyệt' : item.status_label}</span></div><ChevronRight className="order-chevron" size={15} />
            </button>)}
          </div>
          {!ordersCollapsed && <div className="orders-footer"><PackageOpen size={15} />Dữ liệu tổng hợp · thao tác chỉ là nháp</div>}
        </section>

        <section className="workspace-panel chat-panel" aria-label="Khung trò chuyện">
          <div className={`panel-heading chat-heading ${handoff ? 'handoff-heading' : ''}`}>
            {handoff ? <><button type="button" className="icon-control back-to-ai" title="Quay lại Trợ lý AI" aria-label="Quay lại Trợ lý AI" disabled={!!pending} onClick={returnToAi}><ArrowLeft size={19} /><span>Quay lại AI</span></button>
              <div><h2>{handoff.contact.name}</h2><p>{handoff.contact.kind === 'shop' ? 'Chat với Shop' : handoff.contact.kind === 'hub' ? 'Chat với bưu cục' : 'Chat với bưu tá'} · Mô phỏng</p></div>
              {handoff.contact.phone && <a className="icon-control phone-control" aria-label={`Gọi số demo ${handoff.contact.phone}`} title={`Số demo ${handoff.contact.phone}`} href={`tel:${handoff.contact.phone.replaceAll('.', '')}`}><Phone size={17} /><span>{handoff.contact.phone}</span></a>}
            </> : <><span className="panel-icon ai-icon"><Bot size={22} /></span><div><h2>Trợ lý AI</h2><p>{activeId ? `Đang xem #${activeId}` : 'Hỗ trợ theo từng đơn'}</p></div><span className="chat-header-tag"><span /> Đơn hàng demo</span></>}
          </div>
          {handoff && <div className="context-ticket"><p><Pin size={14} /> Hồ sơ bàn giao <span>#{handoff.context_ticket.order_id}</span></p>
            <strong>{handoff.context_ticket.product.name} · {handoff.context_ticket.status_label}</strong><p>{handoff.context_ticket.summary}</p>
            <div className="eta-line"><span>Ngày giao dự kiến</span><strong>{handoff.context_ticket.eta_history.map(prettyDate).join(' → ') || 'Chưa xác minh'}</strong></div></div>}
          <div className="chat-content" ref={scroll} role="log" aria-label="Nội dung trò chuyện" aria-busy={pending === 'send'}>
            {!order && !currentMessages?.length && <div className="chat-empty"><span><MessageCircle size={28} strokeWidth={1.65} /></span><h3>Bạn muốn xem đơn nào?</h3><p>Chọn đơn trong danh sách hoặc nhập mã đơn để kiểm tra tiến độ giao hàng.</p>
              <button type="button" className="button button-neutral jump-orders" onClick={() => { setOrdersCollapsed(false); setPanel('orders') }}>Chọn đơn hàng<ArrowRight size={15} /></button></div>}
            {currentMessages?.slice(0, diagnosisStart).map(entry => <ChatMessage key={entry.id} message={entry} />)}
            {order && <>
              <ChatMessage message={{ id: 'diagnosis', role: 'AI_AGENT', text: order.summary }} />
              <div className="diagnosis-card"><div className="diagnosis-product"><Thumbnail category={order.product.category} />
                <div><span className="order-code">#{activeId}</span><h3>{order.product.name}</h3><p>{order.shop_name}</p></div><strong className="price">{money.format(order.product.price)}</strong></div>
                <details className="decision-inspector evidence-inspector"><summary>Căn cứ dữ liệu · ảnh chụp, không trực tiếp</summary>
                  <p>Mốc đối chiếu: {order.as_of}. Tọa độ bản đồ được làm thô; đường nối minh họa.</p>
                  <ul>{order.facts.map(fact => <li key={fact.id}><code>{fact.source_ref}</code> · {fact.value}</li>)}</ul>
                </details>
                <div className="diagnosis-facts"><div><span>Trạng thái</span><strong>{order.status_label}</strong></div><div><span>Từ lần cập nhật</span><strong className={order.rules.instant_cancel_eligible ? 'fact-alert' : ''}>{order.rules.stuck_days === null ? 'Chưa có' : `${number.format(order.rules.stuck_days)} ngày`}</strong></div>
                  <div><span>Dời lịch</span><strong className={order.rules.instant_cancel_eligible ? 'fact-alert' : ''}>{order.rules.delay_count === null ? 'Chưa xác minh' : `${order.rules.delay_count} lần`}</strong></div></div>
                {!handoff && !cancelled && (order.handoff || order.rules.instant_cancel_eligible) && <div className="diagnosis-actions">
                  {order.handoff && <button type="button" className="button button-primary" disabled={!!pending} onClick={startHandoff}><MessageCircle size={16} />{order.handoff.label}<ChevronRight className="button-end" size={16} /></button>}
                  {order.rules.instant_cancel_eligible && <button type="button" className="button button-danger" disabled={!!pending} onClick={() => openCancel()}><CircleAlert size={16} />Yêu cầu kiểm tra hủy</button>}
                </div>}
              </div>
            </>}
            {currentMessages?.slice(diagnosisStart).map(entry => <ChatMessage key={entry.id} message={entry} />)}
            {((typing && typing.id === activeId) || pending === 'send') && <p className="chat-typing" role="status"><span /><span /><span />{typing?.id === activeId ? `${typing.name} đang nhập…` : 'Đang lấy phản hồi…'}</p>}
            {cancelled && refundCard(cancelled)}
          </div>
          <div className="composer">
            {handoff && <div className="quick-chips" aria-label="Gợi ý trả lời nhanh">{handoff.quick_chips.map(chip => <button type="button" key={chip} disabled={!!pending || typing?.id === activeId} onClick={() => send(chip)}>{chip}</button>)}</div>}
            {taggedShop && <div className="tagged-product" aria-live="polite">
              <Pin size={16} /><div><strong>{taggedShop.product.name}</strong><span>{taggedShop.name} · {money.format(taggedShop.product.price)} tham khảo</span></div>
              <button className="icon-control" type="button" aria-label="Bỏ gắn sản phẩm" disabled={!!pending} onClick={() => tagReplacement(null)}><X size={16} /></button>
            </div>}
            <form className="composer-form" onSubmit={submit}>
              <textarea ref={inputRef} aria-label="Tin nhắn" rows={1} value={input} maxLength={1000} disabled={loading || !!loadError} onChange={event => setInput(event.target.value)}
                placeholder={taggedShop ? 'Hỏi về sản phẩm đang gắn…' : handoff ? `Nhắn cho ${handoff.contact.name}…` : 'Hỏi về đơn hàng của bạn…'}
                onKeyDown={event => { if (event.key === 'Enter' && !event.shiftKey && !event.nativeEvent.isComposing) { event.preventDefault(); send(input) } }} />
              <button className="send-button" type="submit" aria-label="Gửi tin nhắn" disabled={!input.trim() || !!pending || typing?.id === activeId}><Send size={18} /></button>
            </form>
          </div>
        </section>

        <section className="workspace-panel map-panel" aria-labelledby="map-heading">
          <div className="panel-heading"><span className="panel-icon map-icon"><MapPin size={20} /></span><div><h2 id="map-heading">Bản đồ hành trình</h2><p>{activeId ? `Đơn hàng #${activeId}` : 'Hành trình giao nhận'}</p></div>
            <span className="map-city">HÀ NỘI</span></div>
          <div className={`map-stage ${solution ? 'with-solution' : ''}`}>
            <JourneyMap order={order} shops={altShops} overlay={!!solution} />
            <div className={`map-details ${solution ? 'map-overlay' : ''}`}>
            {!order && <div className="map-card no-route"><MapPin size={20} /><p>Chọn một đơn để xem các điểm giao nhận.</p></div>}
            {solution?.type === 'pickup' && <><PickupCard pickup={solution.pickup} /><button className="text-action close-solution" type="button" onClick={() => setSolution(null)}><ArrowLeft size={15} /> Về hành trình đơn</button></>}
            {altShops && altShops.length > 0 && <><h3 className="alternatives-title"><ShoppingBag size={17} /> Điểm bán tham khảo</h3>
              {altShops.map(shop => <div className="map-card solution-card shop-card" key={shop.shop_id}>
                <div className="solution-caption">{shop.catalog_reference ? 'Danh mục Lazada tham khảo'
                  : typeof shop.distance_km === 'number' ? `${number.format(shop.distance_km)} km đường chim bay` : null}
                  {typeof shop.rating === 'number' && <strong>{number.format(shop.rating)} ★</strong>}</div>
                <h3>{shop.product.name}</h3><p><strong>{money.format(shop.product.price)}</strong> · {shop.name}</p>
                {shop.address && <p>{shop.address}</p>}<p><Truck size={14} /> Chưa xác minh tồn kho hoặc thời gian giao</p>
                {cancelled && <button className="button button-neutral" disabled={!!pending} type="button" onClick={() => tagReplacement(shop)}>
                  <Pin size={15} />{taggedShop?.shop_id === shop.shop_id ? 'Mở chat về sản phẩm' : 'Gắn sản phẩm vào chat'}</button>}
                {shopsForDraft?.some(option => option.shop_id === shop.shop_id) && <button className="button button-primary" disabled={!!pending || !!draft} type="button" onClick={() => cancelled ? reorder(shop) : openCancel(shop)}>
                  {cancelled ? (draft?.shop_id === shop.shop_id ? 'Đã lưu bản nháp' : 'Tạo bản nháp đặt lại') : 'Lưu yêu cầu kiểm tra & xem gợi ý'}<ArrowRight size={16} /></button>
                }
              </div>)}
              {draftNotice && <p className="draft-notice" role="status">{draftNotice}</p>}
              <button className="text-action close-solution" type="button" onClick={() => setSolution(null)}><ArrowLeft size={15} /> Về hành trình đơn</button>
            </>}
            {order && !solution && <div className="map-card map-summary"><div className="map-summary-title"><span className="map-point-icon"><MapPin size={17} /></span><div>
              <h3>{order.status_label}</h3><p>{order.current_eta_display ? `Dự kiến trên đơn ${order.current_eta_display}` : 'Chưa có mốc dự kiến'}</p></div></div>
              {!cancelled && order.rules.hub_inquiry_eligible && <button className="button button-primary" type="button" disabled={!!pending} onClick={openPickup}><MapPin size={16} />Hỏi điều kiện nhận tại bưu cục<ChevronRight className="button-end" size={16} /></button>}
              {!!visibleShops?.length && <button className="button button-primary" type="button" disabled={!!pending} onClick={() => setSolution({ type: 'alternatives' })}><ShoppingBag size={16} />
                {cancelled ? 'Xem Shop thay thế' : 'Tìm Điểm bán tham khảo'}<ChevronRight className="button-end" size={16} /></button>}
            </div>}
            </div>
          </div>
          <div className="map-legend" aria-label="Chú thích bản đồ"><span><i className="complete" /> Đã qua</span><span><i className="stuck" /> Ghi nhận cuối</span><span><i className="active" /> Sự kiện giao</span><span><i className="receive" /> Điểm nhận</span></div>
        </section>
      </div>
    </main>
    {order && cancelOptions && <CancelDialog order={order} options={cancelOptions} error={error} busy={pending === 'cancel'}
      onToggle={suggest => setCancelOptions({ ...cancelOptions, suggest })} onClose={() => { setCancelOptions(null); setError('') }} onConfirm={runCancel} />}
  </div>
}
