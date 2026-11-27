import { useEffect, useRef, useState } from 'react'
import { LocateFixed, Minus, Plus } from 'lucide-react'
import L from 'leaflet'
import 'leaflet/dist/leaflet.css'
import type { Diagnosis, Pickup, Shop } from './services/orders'

const center: L.LatLngTuple = [21.013, 105.845]
const emptyShops: Shop[] = []
const symbols = { completed: '✓', stuck: '!', pending: '•', active_shipper: '🏍', assigned: '•', alternative: '+' }

function marker(point: L.LatLngTuple, variant: keyof typeof symbols, label: string, caption?: string) {
  const pin = L.marker(point, {
    title: label,
    alt: label,
    icon: L.divIcon({ className: 'journey-pin', iconSize: [32, 32], iconAnchor: [16, 16],
      html: `<span class="pin-dot ${variant}">${symbols[variant]}</span>` }),
  })
  const name = document.createElement('span')
  name.textContent = label
  pin.bindPopup(name)
  if (caption) {
    const content = document.createElement('span')
    content.textContent = caption
    pin.bindTooltip(content, { permanent: true, direction: 'top', offset: [0, -18], className: `pin-label ${variant}` })
  }
  return pin
}

function fitJourney(view: L.Map, bounds: L.LatLngBounds, overlay: HTMLElement | null) {
  view.fitBounds(bounds, { paddingTopLeft: [34, 45], paddingBottomRight: [34, (overlay?.offsetHeight ?? 0) + 35],
    maxZoom: 16, animate: false })
}

export default function JourneyMap({ order, pickup, shops = emptyShops, overlay }: {
  order: Diagnosis | null; pickup?: Pickup; shops?: Shop[]; overlay: boolean;
}) {
  const element = useRef<HTMLDivElement>(null)
  const map = useRef<L.Map | null>(null)
  const layer = useRef<L.LayerGroup | null>(null)
  const bounds = useRef<L.LatLngBounds | null>(null)
  const [tilesUnavailable, setTilesUnavailable] = useState(false)

  useEffect(() => {
    if (!element.current) return
    const view = L.map(element.current, { zoomControl: false, scrollWheelZoom: false }).setView(center, 13)
    const tiles = L.tileLayer(import.meta.env.VITE_MAP_TILES_URL || 'https://tile.openstreetmap.org/{z}/{x}/{y}.png', {
      maxZoom: 19, attribution: '© <a href="https://www.openstreetmap.org/copyright" target="_blank" rel="noopener noreferrer">OpenStreetMap</a>',
    })
    let loaded = false
    tiles.on('loading', () => { loaded = false })
    tiles.on('tileload', () => { loaded = true; setTilesUnavailable(false) })
    tiles.on('load', () => { if (!loaded) setTilesUnavailable(true) })
    tiles.addTo(view)
    map.current = view
    layer.current = L.layerGroup().addTo(view)
    const observer = new ResizeObserver(() => {
      if (!element.current?.clientWidth) return
      view.invalidateSize({ pan: false })
      const card = element.current.closest('.map-stage')?.querySelector<HTMLElement>('.map-overlay') ?? null
      if (bounds.current) fitJourney(view, bounds.current, card)
    })
    observer.observe(element.current)
    return () => { observer.disconnect(); view.remove(); map.current = null; layer.current = null }
  }, [])

  useEffect(() => {
    const view = map.current
    const features = layer.current
    if (!view || !features) return
    features.clearLayers()
    bounds.current = null
    if (!order) return
    const points: L.LatLngTuple[] = order.route_points.map(point => [point.lat, point.lng])
    let visiblePoints = points
    if (points.length > 1) L.polyline(points, { color: '#627b79', weight: 2, dashArray: '5 8', opacity: .75 }).addTo(features)
    if (pickup) {
      const route: L.LatLngTuple[] = pickup.route.geometry.coordinates.map(([lng, lat]) => [lat, lng])
      L.polyline(route, { color: '#2563eb', weight: 5, opacity: .9 }).addTo(features)
      visiblePoints = route
    }
    for (const point of order.route_points) {
      const variant = point.status in symbols ? point.status : 'pending'
      const caption = variant === 'stuck' ? `Kẹt ${order.rules.stuck_days.toLocaleString('vi-VN')} ngày`
        : variant === 'active_shipper' ? 'Bưu tá đang giao' : undefined
      marker([point.lat, point.lng], variant, point.label, caption).addTo(features)
    }
    for (const shop of shops) {
      marker([shop.lat, shop.lng], 'alternative', shop.product.name + ' · ' + shop.name, shop.name).addTo(features)
      points.push([shop.lat, shop.lng])
    }
    if (visiblePoints.length) {
      const card = overlay ? element.current?.closest('.map-stage')?.querySelector<HTMLElement>('.map-overlay') : null
      bounds.current = L.latLngBounds(visiblePoints)
      if (element.current?.clientWidth) fitJourney(view, bounds.current, card ?? null)
    }
  }, [order, pickup, shops, overlay])

  function recenter() {
    const view = map.current
    if (!view) return
    const card = overlay ? element.current?.closest('.map-stage')?.querySelector<HTMLElement>('.map-overlay') : null
    if (bounds.current) fitJourney(view, bounds.current, card ?? null)
    else view.setView(center, 13)
  }

  return <div className="journey-frame">
    <div className="journey-canvas" ref={element} aria-label="Bản đồ tương tác hành trình đơn hàng" />
    <div className="map-controls" aria-label="Điều khiển bản đồ">
      <button type="button" aria-label="Phóng to" title="Phóng to" onClick={() => map.current?.zoomIn()}><Plus size={17} /></button>
      <button type="button" aria-label="Thu nhỏ" title="Thu nhỏ" onClick={() => map.current?.zoomOut()}><Minus size={17} /></button>
      <button type="button" aria-label="Định vị hành trình" title="Định vị hành trình" onClick={recenter}><LocateFixed size={17} /></button>
    </div>
    {tilesUnavailable && <p className="map-offline" role="status">Chưa tải được nền bản đồ</p>}
    {!order && <span className="map-region">Hà Nội</span>}
  </div>
}
