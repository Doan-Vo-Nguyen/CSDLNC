import React, { useMemo } from 'react'
import { MapContainer, TileLayer, Marker, Popup } from 'react-leaflet'
import 'leaflet/dist/leaflet.css'

// eslint-disable-next-line react/prop-types
export default function MapView({ places }) {
  const center = useMemo(() => {
    // eslint-disable-next-line react/prop-types
    if (places?.length && places[0]?.lat && places[0]?.lng) {
      return [places[0].lat, places[0].lng]
    }
    return [-6.2, 106.8] // Jakarta default
  }, [places])

  const zoom = useMemo(() => {
    // If we have specific city coordinates, zoom in more
    // eslint-disable-next-line react/prop-types
    if (places?.length === 1 && places[0]?.lat && places[0]?.lng) {
      return 10
    }
    // If we have multiple places, zoom out to show all
    // eslint-disable-next-line react/prop-types
    if (places?.length > 1) {
      return 8
    }
    return 6 // Default zoom for Indonesia
  }, [places])

  return (
    <div>
      <h2>🗺️ Bản Đồ</h2>
      <div style={{ marginBottom: 8, fontSize: '0.9em', color: '#666' }}>
        {/* eslint-disable-next-line react/prop-types */}
        {places?.length > 0 
          ? `Hiển thị ${places.length} vị trí trên bản đồ`
          : 'Chưa có dữ liệu để hiển thị trên bản đồ'
        }
      </div>
      <MapContainer center={center} zoom={zoom} style={{ height: 400 }}>
        <TileLayer url="https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png" />
        {(places || []).filter(p => p.lat && p.lng).map((p, i) => (
          <Marker key={`marker-${p.name}-${i}`} position={[p.lat, p.lng]}>
            <Popup>
              <div>
                <strong>{p.name}</strong>
                {p.city && <div>Thành phố: {p.city}</div>}
                {p.province && <div>Tỉnh: {p.province}</div>}
                {p.description && <div>{p.description}</div>}
              </div>
            </Popup>
          </Marker>
        ))}
      </MapContainer>
    </div>
  )
}


