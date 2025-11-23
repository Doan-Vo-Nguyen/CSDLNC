import React, { useState, useEffect } from 'react'
import { searchPlaces, getPopularSearches, getCityCoordinates } from '../api'

// eslint-disable-next-line react/prop-types
export default function SearchPlaces({ onPlacesFound }) {
  const [query, setQuery] = useState('')
  const [results, setResults] = useState([])
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')
  const [popularSearches, setPopularSearches] = useState({
    provinces: [],
    cities: [],
    packages: []
  })
  const [loadingPopular, setLoadingPopular] = useState(true)

  // Load popular searches on component mount
  useEffect(() => {
    loadPopularSearches()
  }, [])

  const loadPopularSearches = async () => {
    try {
      setLoadingPopular(true)
      const data = await getPopularSearches(4)
      setPopularSearches(data.popular_searches || {
        provinces: [],
        cities: [],
        packages: []
      })
    } catch (err) {
      console.error('Error loading popular searches:', err)
      // Fallback to empty data
      setPopularSearches({
        provinces: [],
        cities: [],
        packages: []
      })
    } finally {
      setLoadingPopular(false)
    }
  }

  const handleSearch = async (searchQuery = null) => {
    const queryToSearch = searchQuery || query
    
    if (!queryToSearch || typeof queryToSearch !== 'string' || !queryToSearch.trim()) {
      return
    }
    
    setLoading(true)
    setError('')
    
    try {
      // Always search with 'all' type to get comprehensive results
      const data = await searchPlaces(queryToSearch, 'all', 20)
      setResults(data.results || [])
      
      // Convert results to map format and notify parent
      let mapPlaces = data.results.map(place => ({
        name: place.name,
        lat: place.lat,
        lng: place.lng,
        city: place.city,
        province: place.province,
        packages: place.packages,
        description: place.description
      }))
      
      // If no results with coordinates, try to get city coordinates
      if (mapPlaces.length === 0 || !mapPlaces.some(place => place.lat && place.lng)) {
        try {
          const cityCoords = await getCityCoordinates(queryToSearch)
          if (cityCoords.coordinates) {
            // Add the searched city as a marker on the map
            mapPlaces = [{
              name: cityCoords.city,
              lat: cityCoords.coordinates.lat,
              lng: cityCoords.coordinates.lng,
              city: cityCoords.city,
              province: null,
              packages: null,
              description: `Vị trí của ${cityCoords.city}`
            }]
          }
        } catch (error_) {
          console.warn('Could not get city coordinates:', error_)
        }
      }
      
      onPlacesFound(mapPlaces)
    } catch (err) {
      setError(err?.response?.data?.error || 'Lỗi tìm kiếm')
      setResults([])
    } finally {
      setLoading(false)
    }
  }

  const handleKeyPress = (e) => {
    if (e.key === 'Enter') {
      handleSearch()
    }
  }

  return (
    <div style={{ marginBottom: 24, padding: 16, border: '1px solid #ddd', borderRadius: 8 }}>
      <h2>🔍 Tìm Kiếm Địa Điểm Du Lịch</h2>
      
      {/* Popular searches */}
      <div style={{ marginBottom: 16 }}>
        <p style={{ marginBottom: 12, fontSize: '0.9em', color: '#666' }}>
          Tìm kiếm phổ biến:
        </p>
        
        {loadingPopular ? (
          <div style={{ color: '#666', fontSize: '0.9em' }}>Đang tải dữ liệu phổ biến...</div>
        ) : (
          <>
            {/* Tỉnh */}
            {popularSearches.provinces.length > 0 && (
              <div style={{ marginBottom: 12 }}>
                <h4 style={{ margin: '0 0 8px 0', fontSize: '0.85em', color: '#495057', fontWeight: 'bold' }}>
                  🗺️ Tỉnh:
                </h4>
                <div style={{ display: 'flex', flexWrap: 'wrap', gap: 6 }}>
                  {popularSearches.provinces.map((search, index) => (
                    <button
                      key={`province-${search.name}-${index}`}
                      onClick={() => {
                        setQuery(search.name)
                        handleSearch(search.name)
                      }}
                      style={{
                        padding: '4px 12px',
                        backgroundColor: '#e3f2fd',
                        border: '1px solid #2196f3',
                        borderRadius: 16,
                        cursor: 'pointer',
                        fontSize: '0.8em',
                        color: '#1976d2'
                      }}
                    >
                      {search.name}
                    </button>
                  ))}
                </div>
              </div>
            )}

            {/* Thành phố */}
            {popularSearches.cities.length > 0 && (
              <div style={{ marginBottom: 12 }}>
                <h4 style={{ margin: '0 0 8px 0', fontSize: '0.85em', color: '#495057', fontWeight: 'bold' }}>
                  🏙️ Thành phố:
                </h4>
                <div style={{ display: 'flex', flexWrap: 'wrap', gap: 6 }}>
                  {popularSearches.cities.map((search, index) => (
                    <button
                      key={`city-${search.name}-${index}`}
                      onClick={() => {
                        setQuery(search.name)
                        handleSearch(search.name)
                      }}
                      style={{
                        padding: '4px 12px',
                        backgroundColor: '#f3e5f5',
                        border: '1px solid #9c27b0',
                        borderRadius: 16,
                        cursor: 'pointer',
                        fontSize: '0.8em',
                        color: '#7b1fa2'
                      }}
                    >
                      {search.name}
                    </button>
                  ))}
                </div>
              </div>
            )}

            {/* Gói du lịch */}
            {popularSearches.packages.length > 0 && (
              <div style={{ marginBottom: 12 }}>
                <h4 style={{ margin: '0 0 8px 0', fontSize: '0.85em', color: '#495057', fontWeight: 'bold' }}>
                  📦 Gói du lịch:
                </h4>
                <div style={{ display: 'flex', flexWrap: 'wrap', gap: 6 }}>
                  {popularSearches.packages.map((search, index) => (
                    <button
                      key={`package-${search.name}-${index}`}
                      onClick={() => {
                        setQuery(search.name)
                        handleSearch(search.name)
                      }}
                      style={{
                        padding: '4px 12px',
                        backgroundColor: '#e8f5e8',
                        border: '1px solid #4caf50',
                        borderRadius: 16,
                        cursor: 'pointer',
                        fontSize: '0.8em',
                        color: '#388e3c'
                      }}
                    >
                      {search.name}
                    </button>
                  ))}
                </div>
              </div>
            )}
          </>
        )}
      </div>
      
      <div style={{ marginBottom: 16 }}>
        <input
          type="text"
          value={query}
          onChange={(e) => setQuery(e.target.value)}
          onKeyPress={handleKeyPress}
          placeholder="Nhập tên thành phố, tỉnh, địa điểm hoặc gói du lịch..."
          style={{ 
            width: '100%', 
            padding: 12, 
            marginBottom: 16,
            border: '1px solid #ccc',
            borderRadius: 8,
            fontSize: '1em'
          }}
        />
      </div>

      <button
        onClick={() => handleSearch()}
        disabled={loading || !query.trim()}
        style={{
          padding: '12px 24px',
          backgroundColor: loading ? '#ccc' : '#007bff',
          color: 'white',
          border: 'none',
          borderRadius: 8,
          cursor: loading ? 'not-allowed' : 'pointer',
          fontSize: '1em',
          fontWeight: 'bold'
        }}
      >
        {loading ? '🔍 Đang tìm...' : '🔍 Tìm kiếm'}
      </button>

      {error && (
        <div style={{ color: 'red', marginTop: 8 }}>
          {error}
        </div>
      )}

      {results.length > 0 && (
        <div style={{ marginTop: 16 }}>
          <h3>🎯 Kết quả tìm kiếm ({results.length} địa điểm):</h3>
          <div style={{ maxHeight: 300, overflowY: 'auto' }}>
            {results.map((place, index) => (
              <div key={`result-${place.name}-${index}`} style={{ 
                padding: 12, 
                border: '1px solid #eee', 
                marginBottom: 8,
                borderRadius: 8,
                backgroundColor: '#f9f9f9',
                boxShadow: '0 2px 4px rgba(0,0,0,0.1)'
              }}>
                <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start' }}>
                  <div style={{ flex: 1 }}>
                    <strong style={{ fontSize: '1.1em', color: '#007bff' }}>📍 {place.name}</strong>
                    <div style={{ marginTop: 4, fontSize: '0.9em', color: '#666' }}>
                      {place.city && <span>🏙️ {place.city}</span>}
                      {place.province && <span> 🗺️ {place.province}</span>}
                    </div>
                    {place.packages && place.packages.length > 0 && (
                      <div style={{ fontSize: '0.8em', color: '#28a745', marginTop: 4 }}>
                        📦 Gói: {place.packages.join(', ')}
                      </div>
                    )}
                    {place.description && (
                      <div style={{ fontSize: '0.8em', color: '#888', marginTop: 4, fontStyle: 'italic' }}>
                        {place.description}
                      </div>
                    )}
                  </div>
                  {place.lat && place.lng && (
                    <div style={{ fontSize: '0.8em', color: '#666', marginLeft: 8 }}>
                      🗺️ {Number(place.lat).toFixed(4)}, {Number(place.lng).toFixed(4)}
                    </div>
                  )}
                </div>
              </div>
            ))}
          </div>
        </div>
      )}
    </div>
  )
}

