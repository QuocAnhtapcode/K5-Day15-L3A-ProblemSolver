import { useCallback, useEffect, useRef, useState } from 'react'
import { LocateFixed, MapPin, Minus, Plus } from 'lucide-react'
import Map, { Layer, Marker, Popup, Source } from 'react-map-gl/mapbox'
import type { MapRef } from 'react-map-gl/mapbox'
import { LngLatBounds } from 'mapbox-gl'
import 'mapbox-gl/dist/mapbox-gl.css'
import demoRoutes from './data/demo-road-routes.json'
import type { Coordinates, Diagnosis, Shop } from './services/orders'

const initialView = { longitude: 105.845, latitude: 21.013, zoom: 13 }
const roadRoutes: Record<string, { coordinates: number[][]; distance_km: number }> = demoRoutes
const emptyShops: Shop[] = []
const emptyLocations: Diagnosis['route_points'] = []
const uncertainTracking = new Set(['TRACKING_MISSING', 'TRACKING_INVALID', 'UNKNOWN_STATUS',
  'FUTURE_TRACKING', 'CONFLICTING_TRACKING_EVENTS', 'CONFLICTING_LATEST_EVENTS'])
const token = import.meta.env.VITE_MAPBOX_ACCESS_TOKEN?.trim()
const mapStyle = import.meta.env.VITE_MAPBOX_STYLE || 'mapbox://styles/mapbox/light-v11'
const symbols = { completed: '✓', stuck: '!', pending: '•', active_shipper: '🏍', assigned: '•', alternative: '+' }

export default function JourneyMap({ order, shops = emptyShops, overlay }: {
  order: Diagnosis | null; shops?: Shop[]; overlay: boolean;
}) {
  const container = useRef<HTMLDivElement>(null)
  const map = useRef<MapRef>(null)
  const [selected, setSelected] = useState<string | null>(null)
  const [mapError, setMapError] = useState(false)
  const locations = order?.route_points ?? emptyLocations
  const showRoad = order && locations.length > 1 && order.rules.root_cause !== 'TERMINAL'
    && !order.rules.data_quality_flags.some(flag => uncertainTracking.has(flag))
  const road = showRoad && order.dataset !== 'lazada' ? roadRoutes[order.order_id] : undefined
  const scanLine = showRoad && order.dataset === 'lazada'
    ? locations.map(({ lng, lat }): Coordinates => [lng, lat]) : undefined
  const route = road?.coordinates.map(([lat, lng]): Coordinates => [lng, lat]) ?? scanLine
  const pins = [
    ...locations.map((point, index) => ({
      id: `${order?.order_id}-${index}`, lat: point.lat, lng: point.lng, kind: point.status, label: point.label,
      caption: point.status === 'stuck' ? 'Ghi nhận cuối'
        : point.status === 'active_shipper' ? 'Đã ghi nhận đang phát' : undefined,
    })),
    ...shops.flatMap(shop => typeof shop.lat === 'number' && typeof shop.lng === 'number' ? [{
      id: shop.shop_id, lat: shop.lat, lng: shop.lng, kind: 'alternative' as const,
      label: `${shop.product.name} · ${shop.name}`, caption: shop.name,
    }] : []),
  ]
  const activePin = pins.find(pin => pin.id === selected)

  const recenter = useCallback((animate: boolean) => {
    const view = map.current
    if (!view || !container.current?.clientWidth) return
    const bounds = new LngLatBounds()
    for (const point of locations) bounds.extend([point.lng, point.lat])
    for (const [lat, lng] of road?.coordinates ?? []) bounds.extend([lng, lat])
    for (const shop of shops) {
      if (typeof shop.lat === 'number' && typeof shop.lng === 'number') bounds.extend([shop.lng, shop.lat])
    }
    if (bounds.isEmpty()) {
      view.jumpTo({ center: [initialView.longitude, initialView.latitude], zoom: initialView.zoom })
      return
    }
    const card = overlay ? container.current.closest('.map-stage')?.querySelector<HTMLElement>('.map-overlay') : null
    view.fitBounds(bounds, { padding: { top: 70, left: 34, right: 50, bottom: (card?.offsetHeight ?? 0) + 29 },
      maxZoom: 16, duration: animate && !window.matchMedia('(prefers-reduced-motion: reduce)').matches ? 420 : 0 })
  }, [locations, shops, overlay, road])

  useEffect(() => {
    const element = container.current
    if (!element) return
    recenter(true)
    const observer = new ResizeObserver(() => {
      if (!element.clientWidth) return
      map.current?.resize()
      recenter(false)
    })
    observer.observe(element)
    return () => observer.disconnect()
  }, [recenter])

  return <div className="journey-frame">
    <div className="journey-canvas" ref={container} aria-label="Bản đồ tương tác hành trình đơn hàng">
      {token?.startsWith('pk.') ? <Map ref={map} mapboxAccessToken={token} mapStyle={mapStyle}
        initialViewState={initialView} scrollZoom renderWorldCopies={false}
        onLoad={() => { setMapError(false); recenter(false) }}
        onError={() => { if (!map.current?.isStyleLoaded()) setMapError(true) }}
        onClick={() => setSelected(null)}
        style={{ width: '100%', height: '100%' }}>
        {route && <Source id="journey-route" type="geojson" data={{ type: 'LineString', coordinates: route }}>
          <Layer id="journey-glow" type="line" layout={{ 'line-cap': 'round', 'line-join': 'round' }}
            paint={{ 'line-color': '#57a1ff', 'line-width': 16, 'line-opacity': .48, 'line-blur': 5 }} />
          <Layer id="journey-line" type="line" layout={{ 'line-cap': 'round', 'line-join': 'round' }}
            paint={{ 'line-color': '#2563eb', 'line-width': 5 }} />
        </Source>}
        {pins.map(pin => <Marker key={pin.id} latitude={pin.lat} longitude={pin.lng}
          onClick={event => { event.originalEvent.stopPropagation(); setSelected(pin.id) }}>
          <button type="button" className={`pin-dot ${pin.kind}`} aria-label={pin.label}>
            {symbols[pin.kind]}
            {pin.caption && <span className={`pin-label ${pin.kind}`}>{pin.caption}</span>}
          </button>
        </Marker>)}
        {activePin && <Popup latitude={activePin.lat} longitude={activePin.lng} offset={18}
          closeOnClick={false} onClose={() => setSelected(null)}>{activePin.label}</Popup>}
      </Map> : <div className="map-token-message" role="status">
        <MapPin size={27} /><strong>Bản đồ đang chờ cấu hình</strong>
        <span>Thêm token Mapbox công khai để xem tuyến và các điểm giao nhận.</span>
      </div>}
    </div>
    {token?.startsWith('pk.') && <div className="map-controls" aria-label="Điều khiển bản đồ">
      <button type="button" aria-label="Phóng to" title="Phóng to" onClick={() => map.current?.zoomIn()}><Plus size={17} /></button>
      <button type="button" aria-label="Thu nhỏ" title="Thu nhỏ" onClick={() => map.current?.zoomOut()}><Minus size={17} /></button>
      <button type="button" aria-label="Định vị hành trình" title="Định vị hành trình" onClick={() => recenter(true)}><LocateFixed size={17} /></button>
    </div>}
    {mapError && <p className="map-offline" role="status">Chưa tải được Mapbox. Kiểm tra token và kết nối.</p>}
    {order && road && <div className="map-region route-info" role="status">
      <strong>Tuyến giao gợi ý</strong> · {road.distance_km.toLocaleString('vi-VN')} km
      <div><a href="https://routing.openstreetmap.de/about.html">OSRM / FOSSGIS</a> · <a href="https://www.openstreetmap.org/fixthemap">Báo lỗi bản đồ</a></div>
    </div>}
    {scanLine && <div className="map-region route-info" role="status">Đường nối minh họa giữa các mốc ghi nhận</div>}
  </div>
}
