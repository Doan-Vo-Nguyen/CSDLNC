import React, { useState } from 'react'
import TopPlaces from './components/TopPlaces.jsx'
import PopularRecommendations from './components/PopularRecommendations.jsx'
import SearchPlaces from './components/SearchPlaces.jsx'
import CommunityDetection from './components/CommunityDetection.jsx'
import MapView from './components/MapView.jsx'

export default function App() {
  const [placesForMap, setPlacesForMap] = useState([])
  const [activeTab, setActiveTab] = useState('search')

  const handlePlacesFound = (places) => {
    setPlacesForMap(places)
  }

  const handleCommunitiesFound = (communities) => {
    // Convert communities to places format for map display
    const allPlaces = Object.values(communities).flat().map(name => ({
      name,
      lat: null, // Will need to be fetched separately if needed
      lng: null
    }))
    setPlacesForMap(allPlaces)
  }

  return (
    <div style={{ maxWidth: 1200, margin: '0 auto', padding: 16 }}>
      <h1>🗺️ Hệ Thống Gợi Ý Du Lịch Thông Minh</h1>
      <p style={{ color: '#666', marginBottom: 24 }}>
        Sử dụng Neo4j GDS algorithms (PageRank, Community Detection) để tìm kiếm và gợi ý địa điểm du lịch
      </p>

      {/* Tab Navigation */}
      <div style={{ marginBottom: 24, borderBottom: '1px solid #ddd' }}>
        <button
          onClick={() => setActiveTab('search')}
          style={{
            padding: '8px 16px',
            marginRight: 8,
            backgroundColor: activeTab === 'search' ? '#007bff' : 'transparent',
            color: activeTab === 'search' ? 'white' : '#007bff',
            border: '1px solid #007bff',
            borderRadius: '4px 4px 0 0',
            cursor: 'pointer'
          }}
        >
          🔍 Tìm Kiếm
        </button>
        <button
          onClick={() => setActiveTab('communities')}
          style={{
            padding: '8px 16px',
            marginRight: 8,
            backgroundColor: activeTab === 'communities' ? '#28a745' : 'transparent',
            color: activeTab === 'communities' ? 'white' : '#28a745',
            border: '1px solid #28a745',
            borderRadius: '4px 4px 0 0',
            cursor: 'pointer'
          }}
        >
          🏘️ Phân Nhóm
        </button>
        <button
          onClick={() => setActiveTab('recommendations')}
          style={{
            padding: '8px 16px',
            marginRight: 8,
            backgroundColor: activeTab === 'recommendations' ? '#ffc107' : 'transparent',
            color: activeTab === 'recommendations' ? 'black' : '#ffc107',
            border: '1px solid #ffc107',
            borderRadius: '4px 4px 0 0',
            cursor: 'pointer'
          }}
        >
          🎯 Gợi Ý Phổ Biến
        </button>
        <button
          onClick={() => setActiveTab('top')}
          style={{
            padding: '8px 16px',
            backgroundColor: activeTab === 'top' ? '#dc3545' : 'transparent',
            color: activeTab === 'top' ? 'white' : '#dc3545',
            border: '1px solid #dc3545',
            borderRadius: '4px 4px 0 0',
            cursor: 'pointer'
          }}
        >
          ⭐ Top Địa Điểm
        </button>
      </div>

      {/* Tab Content */}
      {activeTab === 'search' && (
        <section style={{ marginBottom: 24 }}>
          <SearchPlaces onPlacesFound={handlePlacesFound} />
        </section>
      )}

      {activeTab === 'communities' && (
        <section style={{ marginBottom: 24 }}>
          <CommunityDetection onCommunitiesFound={handleCommunitiesFound} />
        </section>
      )}

      {activeTab === 'recommendations' && (
        <section style={{ marginBottom: 24 }}>
          <PopularRecommendations onPlacesFound={handlePlacesFound} />
        </section>
      )}

      {activeTab === 'top' && (
        <section style={{ marginBottom: 24 }}>
          <TopPlaces onLoaded={handlePlacesFound} />
        </section>
      )}

      {/* Map View */}
      <section>
        <MapView places={placesForMap} />
      </section>
    </div>
  )
}


