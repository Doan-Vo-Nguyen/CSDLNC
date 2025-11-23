import React, { useState, useEffect } from 'react'
import { getCommunities } from '../api'

export default function CommunityDetection({ onCommunitiesFound }) {
  const [algorithm, setAlgorithm] = useState('louvain')
  const [communities, setCommunities] = useState([])
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')

  const algorithms = [
    { value: 'louvain', label: 'Louvain Algorithm' },
    { value: 'label_propagation', label: 'Label Propagation' }
  ]

  const loadCommunities = async () => {
    setLoading(true)
    setError('')
    
    try {
      const data = await getCommunities(algorithm, 50)
      setCommunities(data.communities || [])
      
      // Group by community for better display
      const groupedCommunities = data.communities.reduce((acc, item) => {
        if (!acc[item.communityId]) {
          acc[item.communityId] = []
        }
        acc[item.communityId].push(item.name)
        return acc
      }, {})
      
      onCommunitiesFound(groupedCommunities)
    } catch (err) {
      setError(err?.response?.data?.error || 'Lỗi tải communities')
      setCommunities([])
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => {
    loadCommunities()
  }, [algorithm])

  return (
    <div style={{ marginBottom: 24, padding: 16, border: '1px solid #ddd', borderRadius: 8 }}>
      <h2>🏘️ Phân Nhóm Địa Điểm (Community Detection)</h2>
      
      <div style={{ marginBottom: 16 }}>
        <label style={{ display: 'block', marginBottom: 8 }}>
          Thuật toán:
          <select
            value={algorithm}
            onChange={(e) => setAlgorithm(e.target.value)}
            style={{ 
              marginLeft: 8,
              padding: 4,
              border: '1px solid #ccc',
              borderRadius: 4
            }}
          >
            {algorithms.map(algo => (
              <option key={algo.value} value={algo.value}>
                {algo.label}
              </option>
            ))}
          </select>
        </label>
        
        <button
          onClick={loadCommunities}
          disabled={loading}
          style={{
            padding: '8px 16px',
            backgroundColor: loading ? '#ccc' : '#28a745',
            color: 'white',
            border: 'none',
            borderRadius: 4,
            cursor: loading ? 'not-allowed' : 'pointer'
          }}
        >
          {loading ? 'Đang phân tích...' : 'Tải lại'}
        </button>
      </div>

      {error && (
        <div style={{ color: 'red', marginBottom: 16 }}>
          {error}
        </div>
      )}

      {communities.length > 0 && (
        <div>
          <h3>Kết quả phân nhóm ({communities.length} địa điểm):</h3>
          <div style={{ maxHeight: 400, overflowY: 'auto' }}>
            {Object.entries(
              communities.reduce((acc, item) => {
                if (!acc[item.communityId]) {
                  acc[item.communityId] = []
                }
                acc[item.communityId].push(item.name)
                return acc
              }, {})
            ).map(([communityId, places]) => (
              <div key={communityId} style={{ 
                marginBottom: 16,
                padding: 12,
                border: '1px solid #ddd',
                borderRadius: 8,
                backgroundColor: '#f8f9fa',
                boxShadow: '0 2px 4px rgba(0,0,0,0.1)'
              }}>
                <div style={{ 
                  display: 'flex', 
                  justifyContent: 'space-between', 
                  alignItems: 'center',
                  marginBottom: 8
                }}>
                  <strong style={{ color: '#28a745', fontSize: '1.1em' }}>
                    🏘️ Nhóm {communityId}
                  </strong>
                  <span style={{ 
                    backgroundColor: '#28a745', 
                    color: 'white', 
                    padding: '2px 8px', 
                    borderRadius: 12,
                    fontSize: '0.8em'
                  }}>
                    {places.length} địa điểm
                  </span>
                </div>
                <div style={{ 
                  display: 'grid', 
                  gridTemplateColumns: 'repeat(auto-fill, minmax(200px, 1fr))',
                  gap: '4px',
                  fontSize: '0.9em'
                }}>
                  {places.map((place, index) => (
                    <div key={index} style={{
                      padding: '4px 8px',
                      backgroundColor: 'white',
                      border: '1px solid #e9ecef',
                      borderRadius: 4,
                      fontSize: '0.85em'
                    }}>
                      📍 {place}
                    </div>
                  ))}
                </div>
              </div>
            ))}
          </div>
        </div>
      )}
    </div>
  )
}
