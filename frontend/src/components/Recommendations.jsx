import React, { useEffect, useState } from 'react'
import { getRecommendations } from '../api'

export default function Recommendations({ userId }) {
  const [recs, setRecs] = useState([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')

  useEffect(() => {
    if (!userId) return
    setLoading(true)
    getRecommendations(userId, 5, 5)
      .then((data) => setRecs(data))
      .catch((e) => setError(e?.response?.data?.error || e?.message || 'Lỗi tải gợi ý'))
      .finally(() => setLoading(false))
  }, [userId])

  if (loading) return <div>Đang tải gợi ý cho {userId}...</div>
  if (error) return <div style={{ color: 'red' }}>{error}</div>

  return (
    <div>
      <h2>🎯 Gợi Ý Cho Người Dùng {userId}</h2>
      <p style={{ color: '#666', marginBottom: 16 }}>
        Dựa trên collaborative filtering và lịch sử đánh giá của người dùng tương tự
      </p>
      <ul>
        {recs.map((r, i) => (
          <li key={i} style={{ marginBottom: 8, padding: 8, backgroundColor: '#f8f9fa', borderRadius: 4 }}>
            <strong>{r.name}</strong> — Điểm TB: {Number(r.score).toFixed(2)}
          </li>
        ))}
      </ul>
    </div>
  )
}


