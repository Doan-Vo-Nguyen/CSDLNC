import React, { useEffect, useState } from 'react'
import { getTopPlaces, getCityCoordinates } from '../api'

// eslint-disable-next-line react/prop-types
export default function TopPlaces({ onLoaded }) {
  const [places, setPlaces] = useState([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')

  useEffect(() => {
    loadTopPlaces()
  }, [])

  const loadTopPlaces = async () => {
    setLoading(true)
    setError('')
    
    try {
      const data = await getTopPlaces(10)
      setPlaces(data)
      
      // Convert to map format with enhanced coordinates
      const mapPlaces = await Promise.all(
        data.map(async (place, index) => {
          let lat = null
          let lng = null
          let city = null
          
          // Try to get coordinates for the place
          if (place.name && typeof place.name === 'string' && place.name.trim()) {
            try {
              const cityCoords = await getCityCoordinates(place.name.trim())
              if (cityCoords.coordinates) {
                lat = cityCoords.coordinates.lat
                lng = cityCoords.coordinates.lng
                city = cityCoords.city
              }
            } catch (error_) {
              console.warn('Could not get coordinates for:', place.name, error_)
            }
          }
          
          return {
            name: place.name || `Địa điểm #${index + 1}`,
            lat: lat,
            lng: lng,
            city: city,
            rank: place.rank,
            description: `Xếp hạng PageRank: ${Number(place.rank).toFixed(1)} (#${index + 1})`
          }
        })
      )
      
      onLoaded?.(mapPlaces)
    } catch (e) {
      console.error('TopPlaces error:', e)
      setError(e?.response?.data?.error || e?.message || 'Lỗi tải dữ liệu')
    } finally {
      setLoading(false)
    }
  }

  if (loading) return <div>Đang tải Top Địa Điểm...</div>
  if (error) return <div style={{ color: 'red' }}>{error}</div>

  return (
    <div>
      <h2>🏆 Top Địa Điểm Nổi Bật (GDS PageRank)</h2>
      <p style={{ color: '#666', marginBottom: 16 }}>
        Sử dụng thuật toán PageRank của Neo4j GDS để xếp hạng địa điểm
      </p>
      <div style={{ display: 'grid', gap: 12 }}>
        {places.length === 0 ? (
          <div style={{ 
            padding: 20, 
            textAlign: 'center', 
            color: '#666',
            backgroundColor: '#f8f9fa',
            borderRadius: 8,
            border: '1px solid #e9ecef'
          }}>
            Không có dữ liệu địa điểm. Vui lòng kiểm tra kết nối database.
          </div>
        ) : (
          places.map((p, i) => (
            <div key={`top-${p.name}-${i}`} style={{ 
              display: 'flex', 
              justifyContent: 'space-between', 
              alignItems: 'center',
              padding: 12, 
              backgroundColor: '#f8f9fa', 
              borderRadius: 8,
              border: '1px solid #e9ecef',
              boxShadow: '0 2px 4px rgba(0,0,0,0.1)'
            }}>
              <div style={{ display: 'flex', alignItems: 'center', gap: 8 }}>
                <span style={{ 
                  backgroundColor: '#dc3545', 
                  color: 'white', 
                  padding: '4px 8px', 
                  borderRadius: 12,
                  fontSize: '0.8em',
                  fontWeight: 'bold'
                }}>
                  #{i + 1}
                </span>
                <strong style={{ fontSize: '1.1em' }}>
                  🏆 {p.name?.trim() ? p.name.replaceAll(/[[\]]'/g, '').trim() : 'Địa điểm nổi bật'}
                </strong>
              </div>
              <div style={{ 
                display: 'flex', 
                alignItems: 'center', 
                gap: 8,
                fontSize: '0.9em',
                color: '#666'
              }}>
                <span>⭐</span>
                <span style={{ fontWeight: 'bold' }}>
                  {p.rank ? Number(p.rank).toFixed(1) : 'N/A'}
                </span>
              </div>
            </div>
          ))
        )}
      </div>
    </div>
  )
}


