import React, { useEffect, useState } from 'react'
import { getPopularRecommendations, getCityCoordinates } from '../api'

// eslint-disable-next-line react/prop-types
export default function PopularRecommendations({ onPlacesFound }) {
  const [recommendations, setRecommendations] = useState([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')

  useEffect(() => {
    loadRecommendations()
  }, [])

  const loadRecommendations = async () => {
    setLoading(true)
    setError('')
    
    try {
      const data = await getPopularRecommendations(10)
      setRecommendations(data.recommendations || [])
      
      // Convert to map format for display with enhanced coordinates
      const mapPlaces = await Promise.all(
        data.recommendations.map(async (place) => {
          let lat = place.lat
          let lng = place.lng
          let city = null
          
          // If no coordinates, try to get city coordinates
          if ((!lat || !lng) && place.name && typeof place.name === 'string' && place.name.trim()) {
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
            name: place.name,
            lat: lat,
            lng: lng,
            city: city,
            score: place.score,
            review_count: place.review_count,
            description: place.description || `Điểm đánh giá: ${Number(place.score).toFixed(1)}/5 (${place.review_count} đánh giá)`
          }
        })
      )
      
      onPlacesFound(mapPlaces)
    } catch (err) {
      setError(err?.response?.data?.error || 'Lỗi tải gợi ý phổ biến')
      setRecommendations([])
    } finally {
      setLoading(false)
    }
  }

  if (loading) return <div>Đang tải gợi ý phổ biến...</div>
  if (error) return <div style={{ color: 'red' }}>{error}</div>

  return (
    <div>
      <h2>🎯 Gợi Ý Phổ Biến</h2>
      <p style={{ color: '#666', marginBottom: 16 }}>
        Các địa điểm được đánh giá cao và phổ biến nhất dựa trên rating của người dùng
      </p>
      <div style={{ display: 'grid', gap: 12 }}>
        {recommendations.map((rec, i) => (
          <div key={`rec-${rec.name}-${i}`} style={{ 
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
                backgroundColor: '#ffc107', 
                color: 'black', 
                padding: '4px 8px', 
                borderRadius: 12,
                fontSize: '0.8em',
                fontWeight: 'bold'
              }}>
                #{i + 1}
              </span>
              <div>
                <strong style={{ fontSize: '1.1em' }}>⭐ {rec.name}</strong>
                {rec.description && (
                  <div style={{ fontSize: '0.8em', color: '#666', marginTop: 2 }}>
                    {rec.description}
                  </div>
                )}
              </div>
            </div>
            <div style={{ 
              display: 'flex', 
              flexDirection: 'column',
              alignItems: 'flex-end',
              fontSize: '0.9em',
              color: '#666'
            }}>
              <div style={{ display: 'flex', alignItems: 'center', gap: 4 }}>
                <span>⭐</span>
                <span style={{ fontWeight: 'bold', color: '#28a745' }}>
                  {Number(rec.score).toFixed(1)}
                </span>
              </div>
              <div style={{ fontSize: '0.8em' }}>
                {rec.review_count} đánh giá
              </div>
            </div>
          </div>
        ))}
      </div>
    </div>
  )
}
