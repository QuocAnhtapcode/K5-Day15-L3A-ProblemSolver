import { useEffect, useRef, useState } from 'react'
import type { FormEvent } from 'react'
import { Bell, Check, CheckCheck, ChevronDown, ChevronRight, CircleHelp, Clock3, ExternalLink, FileCheck2, Headphones, Headset, Info, Keyboard, LampDesk, Leaf, Menu, MessageCircle, Package, PackageCheck, Plus, Search, Send, ShieldCheck, ShoppingBag, Sparkles, Truck, X } from 'lucide-react'
import { assess, date, DEMO_NOW, money, orders, statusLabels } from './data/demo'
import type { Order, OrderStatus } from './data/demo'
import { draftLabels, goalLabels, requestSupport } from './services/support'
import type { Draft, Goal, Reply } from './services/support'
import './App.css'

type Message = { id: string; role: 'assistant' | 'user'; text: string; suggestion?: Reply['suggestedDraft'] }
type Filter = 'all' | OrderStatus
const productIcons = { headphones: Headphones, lamp: LampDesk, bag: ShoppingBag, keyboard: Keyboard }
const quickGoals: Goal[] = ['status', 'benefit', 'carrier', 'human']

function Product({ order, small = false }: { order: Order; small?: boolean }) {
  const Icon = productIcons[order.category]
  return <div className={`product-art ${order.category} ${small ? 'small' : ''}`}><Icon aria-hidden="true" strokeWidth={1.2} /></div>
}
function welcome(order: Order): Message[] {
  return [{ id: `welcome-${order.id}`, role: 'assistant', text: `Chào bạn! Tôi đang hỗ trợ đơn ${order.id}. Bạn muốn biết đơn đang ở đâu hay cần hỗ trợ điều gì? Chọn một gợi ý, hoặc viết câu hỏi của bạn nhé.` }]
}

function App() {
  const [selectedId, setSelectedId] = useState(orders[0].id)
  const [filter, setFilter] = useState<Filter>('all')
  const [search, setSearch] = useState('')
  const [view, setView] = useState<'orders' | 'drafts'>('orders')
  const [histories, setHistories] = useState<Record<string, Message[]>>({})
  const [drafts, setDrafts] = useState<Draft[]>([])
  const [input, setInput] = useState('')
  const [busy, setBusy] = useState(false)
  const [modal, setModal] = useState<'demo' | 'guide' | null>(null)
  const [mobileMenu, setMobileMenu] = useState(false)
  const [notice, setNotice] = useState('')
  const messagesEnd = useRef<HTMLDivElement>(null)
  const chatInput = useRef<HTMLTextAreaElement>(null)
  const selected = orders.find(order => order.id === selectedId)!
  const messages = histories[selectedId] ?? welcome(selected)
  const pending = drafts.filter(draft => draft.status === 'PENDING_REVIEW')
  const visible = orders.filter(order => (filter === 'all' || order.status === filter) && `${order.id} ${order.name} ${order.shop}`.toLocaleLowerCase('vi').includes(search.toLocaleLowerCase('vi')))

  useEffect(() => {
    const container = messagesEnd.current?.parentElement
    container?.scrollTo({ top: container.scrollHeight, behavior: 'smooth' })
  }, [histories, selectedId])
  useEffect(() => {
    if (!notice) return
    const timer = window.setTimeout(() => setNotice(''), 5000)
    return () => window.clearTimeout(timer)
  }, [notice])
  useEffect(() => {
    if (!mobileMenu) return
    const handleEscape = (event: KeyboardEvent) => { if (event.key === 'Escape') setMobileMenu(false) }
    document.addEventListener('keydown', handleEscape)
    return () => document.removeEventListener('keydown', handleEscape)
  }, [mobileMenu])

  function selectOrder(order: Order) { setSelectedId(order.id); setInput('') }
  async function send(text: string, goal?: Goal) {
    if (!text.trim() || busy) return
    const order = selected
    setBusy(true)
    setInput('')
    const user: Message = { id: crypto.randomUUID(), role: 'user', text: text.trim() }
    setHistories(old => ({ ...old, [order.id]: [...(old[order.id] ?? welcome(order)), user] }))
    try {
      const reply = await requestSupport(order, text.trim(), goal)
      setHistories(old => ({ ...old, [order.id]: [...(old[order.id] ?? welcome(order)), { id: crypto.randomUUID(), role: 'assistant', text: reply.text, suggestion: reply.suggestedDraft }] }))
    } catch {
      setHistories(old => ({ ...old, [order.id]: [...(old[order.id] ?? welcome(order)), { id: crypto.randomUUID(), role: 'assistant', text: 'Chưa lấy được phản hồi. Bạn vui lòng thử lại. Chưa có đề nghị nào được tạo từ câu hỏi này.' }] }))
    } finally { setBusy(false) }
  }
  function createDraft(suggestion: NonNullable<Reply['suggestedDraft']>) {
    const existing = pending.find(draft => draft.orderId === selectedId && draft.type === suggestion.type)
    if (existing) { setNotice(`Đã có đề nghị ${existing.id} chờ duyệt. Không tạo trùng.`); return }
    const id = `DRAFT-${crypto.randomUUID().slice(0, 8).toUpperCase()}`
    setDrafts(old => [...old, { ...suggestion, id, orderId: selectedId, status: 'PENDING_REVIEW', createdAt: new Date().toISOString() }])
    setHistories(old => ({ ...old, [selectedId]: [...(old[selectedId] ?? welcome(selected)), { id: crypto.randomUUID(), role: 'assistant', text: `Đã lưu bản nháp ${id}, đang chờ duyệt trong phiên demo. Chưa gửi hãng vận chuyển, chưa cấp voucher và chưa có nhân viên tiếp nhận.` }] }))
    setNotice('Đã lưu đề nghị chờ duyệt trong phiên demo.')
  }
  function navigate(next: 'orders' | 'drafts') { setView(next); setMobileMenu(false) }
  function submit(event: FormEvent<HTMLFormElement>) { event.preventDefault(); void send(input) }

  return <div className="app-shell">
    <a className="skip-link" href="#main-content">Đến nội dung chính</a>
    {mobileMenu && <button className="nav-scrim" aria-label="Đóng menu" onClick={() => setMobileMenu(false)} />}
    <aside className={`sidebar ${mobileMenu ? 'is-open' : ''}`} aria-label="Điều hướng chính">
      <a className="brand" href="#" onClick={event => { event.preventDefault(); navigate('orders') }}><span className="brand-mark"><Package size={25} strokeWidth={1.7} /></span>parcelly<span className="brand-period">.</span></a>
      <div className="workspace"><span className="workspace-avatar">PS</span><div><strong>Problem Solver</strong><span>Không gian người mua</span></div><ChevronDown size={15} /></div>
      <p className="nav-caption">KHÔNG GIAN CỦA BẠN</p>
      <nav>
        <button className={`nav-item ${view === 'orders' ? 'active' : ''}`} onClick={() => navigate('orders')}><Package size={19} />Đơn hàng của tôi<span className="nav-count">{orders.length}</span></button>
        <button className={`nav-item ${view === 'drafts' ? 'active' : ''}`} onClick={() => navigate('drafts')}><FileCheck2 size={19} />Đề nghị hỗ trợ{pending.length > 0 && <span className="nav-count">{pending.length}</span>}</button>
        <button className="nav-item" onClick={() => { navigate('orders'); window.setTimeout(() => chatInput.current?.focus(), 0) }}><MessageCircle size={19} />Trò chuyện hỗ trợ</button>
      </nav>
      <div className="sidebar-help"><div className="help-illustration"><Headset size={30} strokeWidth={1.4} /><span>✦</span></div><h3>Có chúng tôi ở đây.</h3><p>Một câu hỏi nhỏ.<br />Một bước tiếp theo rõ ràng.</p><button onClick={() => setModal('guide')}>Tìm hiểu cách hỗ trợ<ExternalLink size={14} /></button></div>
      <div className="sidebar-bottom"><button className="nav-item" onClick={() => setModal('guide')}><CircleHelp size={19} />Trung tâm trợ giúp</button><button className="profile" onClick={() => setModal('demo')}><span className="profile-avatar">B</span><span><strong>Người mua demo</strong><small>Tài khoản thử nghiệm</small></span><ChevronDown size={15} /></button></div>
    </aside>
    <div className="app-body">
      <header className="topbar"><div className="breadcrumb"><button className="icon-button mobile-toggle" aria-label="Mở menu" onClick={() => setMobileMenu(true)}><Menu size={21} /></button><span>Không gian của bạn</span><ChevronRight size={14} /><strong>{view === 'orders' ? 'Đơn hàng của tôi' : 'Đề nghị hỗ trợ'}</strong></div><div className="topbar-actions"><button className="demo-badge" onClick={() => setModal('demo')}><span />Bản demo<Info size={14} /></button><span className="topbar-divider" /><button className="icon-button notifications" aria-label={`Xem ${pending.length} đề nghị chờ duyệt`} onClick={() => navigate('drafts')}><Bell size={19} />{pending.length > 0 && <i />}</button><span className="top-avatar">B</span></div></header>
      <main id="main-content" className="main-content">
        <div className="page-heading"><div><p className="eyebrow">BỚT LO LẮNG. THÊM AN TÂM.</p><h1>{view === 'orders' ? 'Đơn hàng của tôi' : 'Đề nghị hỗ trợ'}</h1><p>{view === 'orders' ? 'Biết đơn đang ở đâu. Biết mình có thể làm gì tiếp theo.' : 'Mọi đề nghị đều rõ trạng thái, từ lúc tạo đến khi chờ duyệt.'}</p></div><button className="secondary-button page-help" onClick={() => setModal('guide')}><CircleHelp size={16} />Cần giúp đỡ?</button></div>
        {view === 'orders' ? <>
          <section className="welcome-banner" aria-label="Giới thiệu hỗ trợ"><div className="banner-copy"><span className="banner-kicker"><Sparkles size={14} />HỖ TRỢ THEO TỪNG ĐƠN HÀNG</span><h2>Chờ hàng, không cần<br />chờ câu trả lời.</h2><p>Thông tin rõ ràng. Quyền lợi minh bạch.<br />Luôn có bước tiếp theo dành cho bạn.</p><button onClick={() => { chatInput.current?.focus(); document.querySelector('.assistant-panel')?.scrollIntoView({ behavior: 'smooth', block: 'nearest' }) }}>Trò chuyện ngay<MessageCircle size={16} /></button></div><div className="parcel-scene" aria-hidden="true"><div className="scene-orbit orbit-one" /><div className="scene-orbit orbit-two" /><span className="scene-spark spark-one">✦</span><span className="scene-spark spark-two">✧</span><div className="floating-label label-location"><span><Truck size={17} /></span>Có thông tin, bớt băn khoăn</div><div className="parcel-box"><div className="box-tape" /><div className="box-sticker"><PackageCheck size={31} strokeWidth={1.3} /><span>HANDLE WITH CARE</span></div></div><div className="floating-label label-check"><span><Check size={16} /></span>Rõ ràng từng bước</div><div className="scene-shadow" /></div></section>
          <section className="summary-row" aria-label="Tổng quan đơn demo"><div><span className="summary-icon green"><Package size={20} /></span><span>Đơn đang theo dõi<strong>{orders.length.toString().padStart(2, '0')}</strong></span><small>Trong dữ liệu demo</small></div><div><span className="summary-icon amber"><Clock3 size={20} /></span><span>Đơn giao trễ<strong>{orders.filter(order => order.status === 'delayed').length.toString().padStart(2, '0')}</strong></span><small>Có thể xem quyền lợi</small></div><div><span className="summary-icon blue"><FileCheck2 size={20} /></span><span>Đề nghị chờ duyệt<strong>{pending.length.toString().padStart(2, '0')}</strong></span><button onClick={() => navigate('drafts')}>Xem đề nghị<ChevronRight size={13} /></button></div></section>
          <div className="orders-workspace"><section className="order-section" aria-label="Danh sách đơn hàng"><div className="section-heading"><h2>Tất cả đơn hàng <span>{orders.length}</span></h2><span className="section-note">Dữ liệu minh họa</span></div><div className="order-toolbar"><div className="filter-tabs" aria-label="Lọc đơn hàng">{([['all', 'Tất cả'], ['delayed', 'Giao trễ'], ['stale', 'Cần kiểm tra'], ['delivered', 'Đã giao']] as [Filter, string][]).map(([key, label]) => <button key={key} aria-pressed={filter === key} className={filter === key ? 'selected' : ''} onClick={() => setFilter(key)}>{label}</button>)}</div><label className="search-field"><Search size={16} /><input type="search" aria-label="Tìm đơn hàng" placeholder="Tìm mã đơn, sản phẩm…" value={search} onChange={event => setSearch(event.target.value)} /></label></div>
            <div className="order-list">{visible.length === 0 ? <div className="empty-state"><Search size={32} /><h3>Chưa tìm thấy đơn phù hợp</h3><p>Thử tên sản phẩm hoặc mã đơn khác nhé.</p><button className="secondary-button" onClick={() => { setSearch(''); setFilter('all') }}>Xóa bộ lọc</button></div> : visible.map(order => <article key={order.id} className={`order-card ${selectedId === order.id ? 'is-selected' : ''}`}><button className="order-select" aria-expanded={selectedId === order.id} aria-controls={selectedId === order.id ? `detail-${order.id}` : undefined} onClick={() => selectOrder(order)}><div className="order-meta"><span><ShoppingBag size={13} />{order.shop}</span><span className={`status-badge ${order.status}`}><span />{statusLabels[order.status]}</span></div><div className="product-row"><Product order={order} /><div className="product-info"><h3>{order.name}</h3><p>{order.id}<span>·</span>Số lượng: 1</p><strong>{money(order.price)}</strong></div><ChevronRight size={17} className="product-chevron" /></div></button>
              {selectedId === order.id && <div className="order-detail" id={`detail-${order.id}`}><div className={`delivery-note ${order.status === 'delivered' ? 'delivered-note' : ''}`}><span className="delivery-note-icon">{order.status === 'delivered' ? <PackageCheck size={19} /> : <Clock3 size={19} />}</span><div><strong>{order.status === 'delivered' ? 'Hệ thống ghi nhận đơn đã giao' : order.eta ? `Dự kiến giao: ${date(order.eta)}` : 'Chưa xác định ngày giao mới'}</strong><p>{order.status === 'delivered' ? 'Nếu bạn chưa nhận hàng, hãy cho chúng tôi biết.' : order.status === 'stale' ? 'Tracking đã cũ. Bạn có thể đề nghị kiểm tra.' : `Đã quá cam kết gốc ${Math.floor(assess(order).delayHours)} giờ · Dự kiến đã dời ${order.shifts} lần`}</p></div>{order.eta && <span className="estimate-tag">Dự kiến</span>}</div>
                <div className="timeline-heading"><h4>Hành trình đơn hàng</h4><span>Lần ghi nhận cuối</span></div><ol className="timeline">{order.events.map((event, index) => <li key={event.at} className={index === 0 ? 'latest' : ''}><span className="timeline-dot">{index === 0 ? <Truck size={13} /> : <Check size={10} />}</span><div><strong>{event.label}</strong><span>{event.place}</span></div><time dateTime={event.at}>{date(event.at, true)}</time></li>)}</ol>
                <div className="order-bottom"><span><ShieldCheck size={15} />Thông tin từ dữ liệu demo</span><button onClick={() => { void send(goalLabels[order.status === 'delivered' ? 'not_received' : 'status'], order.status === 'delivered' ? 'not_received' : 'status'); chatInput.current?.focus() }}>{order.status === 'delivered' ? 'Tôi chưa nhận hàng' : 'Hỏi về đơn này'}<MessageCircle size={15} /></button></div>
              </div>}
            </article>)}</div><p className="list-footer"><Leaf size={14} />Một chút rõ ràng, một hành trình an tâm hơn.</p>
          </section>
          <aside className="assistant-panel" aria-label="Trợ lý đơn hàng"><div className="assistant-heading"><span className="assistant-logo"><Sparkles size={21} /></span><div><h2>Trợ lý đơn hàng</h2><p>Cùng bạn tìm bước tiếp theo</p></div><button className="icon-button" aria-label="Thông tin trợ lý mô phỏng" onClick={() => setModal('demo')}><Info size={17} /></button></div><div className="assistant-context"><Product order={selected} small /><div><strong>{selected.name}</strong><span>{selected.id}</span></div><span className="context-label">Đang xem</span></div>
            <div className="chat-scroll" role="log" aria-label="Nội dung trò chuyện"><div className="chat-date">PHIÊN HỖ TRỢ DEMO</div>{messages.map(message => <div className={`chat-message ${message.role}`} key={message.id}>{message.role === 'assistant' && <span className="message-avatar"><Sparkles size={14} /></span>}<div><div className="message-bubble">{message.text}</div>{message.suggestion && <div className="draft-suggestion"><span><FileCheck2 size={17} />{draftLabels[message.suggestion.type]}</span>{message.suggestion.amount !== null && <strong>{money(message.suggestion.amount)}</strong>}<p>Bản nháp nội bộ · Chưa thực hiện</p><button onClick={() => createDraft(message.suggestion!)}><Plus size={14} />{pending.some(draft => draft.orderId === selectedId && draft.type === message.suggestion!.type) ? 'Kiểm tra đề nghị đã có' : 'Tạo đề nghị chờ duyệt'}</button></div>}{message.role === 'assistant' && <span className="message-caption"><CheckCheck size={12} />Phản hồi mô phỏng</span>}</div></div>)}{busy && <p className="loading-message">Đang lấy phản hồi…</p>}<div ref={messagesEnd} /></div>
            <div className="chat-bottom"><p className="quick-title">BẠN CẦN HỖ TRỢ GÌ?</p><div className="quick-actions">{quickGoals.map(goal => <button key={goal} disabled={busy} onClick={() => void send(goalLabels[goal], goal)}>{goal === 'status' ? <Truck size={14} /> : goal === 'benefit' ? <ShieldCheck size={14} /> : goal === 'carrier' ? <Search size={14} /> : <Headset size={14} />}{goal === 'status' ? 'Ngày giao dự kiến' : goal === 'benefit' ? 'Xem quyền lợi' : goal === 'carrier' ? 'Nhờ kiểm tra' : 'Gặp nhân viên'}</button>)}</div><form className="chat-form" onSubmit={submit}><textarea ref={chatInput} aria-label="Câu hỏi về đơn hàng" placeholder="Bạn muốn hỏi gì về đơn này?" value={input} rows={2} maxLength={2000} onChange={event => setInput(event.target.value)} onKeyDown={event => { if (event.key === 'Enter' && !event.shiftKey && !event.nativeEvent.isComposing) { event.preventDefault(); void send(input) } }} /><div><span>Enter để gửi · Shift + Enter xuống dòng</span><button type="submit" aria-label="Gửi câu hỏi" disabled={!input.trim() || busy}><Send size={17} /></button></div></form><p className="assistant-disclaimer"><ShieldCheck size={12} />Mô phỏng giao diện · Chưa kết nối AI hoặc sàn</p></div>
          </aside></div>
        </> : <section className="drafts-page"><div className="section-heading"><h2>Đề nghị trong phiên <span>{drafts.length}</span></h2><span className="section-note">Chỉ lưu trong phiên demo này</span></div>{drafts.length === 0 ? <div className="empty-state"><span className="empty-icon"><FileCheck2 size={34} /></span><h3>Mọi đề nghị sẽ ở đây</h3><p>Chọn một đơn và trò chuyện với trợ lý để tạo đề nghị hỗ trợ.</p><button className="primary-button" onClick={() => navigate('orders')}>Xem đơn hàng</button></div> : <div className="draft-list">{drafts.map(draft => <article className="draft-card" key={draft.id}><div className="draft-card-icon"><FileCheck2 size={23} /></div><div className="draft-card-content"><h3>{draftLabels[draft.type]}</h3><p>{draft.id} · {draft.orderId}</p><p>{draft.reason}</p>{draft.amount !== null && <strong>Quyền lợi minh họa: {money(draft.amount)}</strong>}<small>Tạo lúc {date(draft.createdAt, true)} · Chưa gửi ra ngoài</small></div><div className="draft-card-actions"><span className={`status-badge ${draft.status === 'CANCELLED' ? 'cancelled' : 'delayed'}`}>{draft.status === 'CANCELLED' ? 'Đã hủy nháp' : 'Chờ duyệt'}</span>{draft.status === 'PENDING_REVIEW' && <button onClick={() => { setDrafts(old => old.map(item => item.id === draft.id ? { ...item, status: 'CANCELLED' } : item)); setNotice('Đã hủy bản nháp trong phiên demo.') }}>Hủy đề nghị</button>}</div></article>)}</div>}<div className="drafts-note"><Info size={18} /><p>Đề nghị mới là bản nháp. Chưa có voucher được cấp, yêu cầu được gửi đến hãng vận chuyển hoặc nhân viên tiếp nhận. Tải lại trang sẽ bắt đầu phiên mới.</p></div></section>}
        <footer className="page-footer"><span>parcelly · Đồng hành cùng mỗi đơn hàng.</span><button onClick={() => setModal('demo')}>Dữ liệu giả lập · Mốc 10:00, 27/11/2026<Info size={13} /></button></footer>
      </main>
    </div>
    {notice && <div className="toast" role="status"><span><Check size={17} /></span>{notice}<button aria-label="Đóng thông báo" onClick={() => setNotice('')}><X size={15} /></button></div>}
    {modal && <InfoDialog kind={modal} close={() => setModal(null)} facts={assess(selected)} />}
  </div>
}

function InfoDialog({ kind, close, facts }: { kind: 'demo' | 'guide'; close: () => void; facts: ReturnType<typeof assess> }) {
  const dialogRef = useRef<HTMLDialogElement>(null)
  useEffect(() => { const dialog = dialogRef.current; dialog?.showModal(); return () => { dialog?.close() } }, [])
  return <dialog ref={dialogRef} className="info-dialog" aria-labelledby="dialog-title" onCancel={close} onClick={event => { if (event.target === event.currentTarget) close() }}><div className="dialog-heading"><span className="summary-icon green">{kind === 'demo' ? <Info size={22} /> : <Headset size={22} />}</span><button className="icon-button" aria-label="Đóng hộp thoại" onClick={close} autoFocus><X size={20} /></button></div><p className="eyebrow">PARCELLY · PROBLEM SOLVER</p><h2 id="dialog-title">{kind === 'demo' ? 'Một không gian để thử nghiệm.' : 'Một câu hỏi. Một bước rõ ràng.'}</h2>{kind === 'demo' ? <><p>Đây là frontend demo cho lát cắt hỗ trợ người mua có đơn trễ hoặc kẹt. Toàn bộ sản phẩm, đơn hàng, tracking và chính sách là giả lập.</p><div className="dialog-callout"><ShieldCheck size={20} /><p>Trợ lý hiện dùng phản hồi mô phỏng, chưa kết nối LLM, backend hay dịch vụ của sàn. Mọi đề nghị chỉ là nháp trong bộ nhớ phiên.</p></div><dl className="demo-details"><div><dt>Mốc dữ liệu cố định</dt><dd>{date(DEMO_NOW, true, true)} (UTC+7)</dd></div><div><dt>Chính sách minh họa</dt><dd>delay-demo-v1 · Chưa được duyệt</dd></div><div><dt>Quyền lợi đơn đang chọn</dt><dd>{facts.amount ? money(facts.amount) : 'Chưa đủ căn cứ'}</dd></div><div><dt>Trần nháp thông thường</dt><dd>30.000 ₫ · Vượt trần cần người xem xét</dd></div></dl></> : <><p>Chọn đơn hàng ở danh sách. Trợ lý sẽ giữ ngữ cảnh riêng cho đúng đơn bạn đang xem.</p><ul className="guide-list"><li><Truck size={21} /><div><strong>Xem thông tin có căn cứ</strong><p>Ngày dự kiến và lịch sử cập nhật; chưa có ngày giao thì nói rõ là chưa biết.</p></div></li><li><ShieldCheck size={21} /><div><strong>Hiểu quyền lợi của mình</strong><p>Xem mức minh họa và tạo đề nghị chờ duyệt nếu phù hợp.</p></div></li><li><Headset size={21} /><div><strong>Cần người hỗ trợ? Cứ nói.</strong><p>Đơn báo đã giao nhưng chưa nhận cần được xem xét. Trợ lý không tự kết luận ai sai.</p></div></li></ul></>}<button className="primary-button dialog-done" onClick={close}>Đã hiểu<Check size={16} /></button></dialog>
}

export default App
