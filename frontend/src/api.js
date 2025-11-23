import axios from 'axios'

const baseURL = import.meta.env.VITE_API_BASE || 'http://localhost:5000'

export const api = axios.create({ baseURL })

// API functions for new endpoints
export const searchPlaces = async (query, type = 'all', limit = 20) => {
  const response = await api.get('/api/search', {
    params: { q: query, type, limit }
  })
  return response.data
}

export const getCommunities = async (algorithm = 'louvain', limit = 20) => {
  const response = await api.get('/api/communities', {
    params: { algorithm, limit }
  })
  return response.data
}

export const getTopPlaces = async (limit = 10) => {
  const response = await api.get('/api/top-places', {
    params: { limit }
  })
  return response.data
}

export const getRecommendations = async (userId, k = 5, limit = 5) => {
  const response = await api.get(`/api/recommend/${encodeURIComponent(userId)}`, {
    params: { k, limit }
  })
  return response.data
}

export const getPopularRecommendations = async (limit = 10) => {
  const response = await api.get('/api/popular-recommendations', {
    params: { limit }
  })
  return response.data
}

export const getPopularSearches = async (limit = 4) => {
  const response = await api.get('/api/popular-searches', {
    params: { limit }
  })
  return response.data
}

export const getCityCoordinates = async (cityName) => {
  if (!cityName || typeof cityName !== 'string') {
    throw new Error('City name is required and must be a string')
  }
  
  const response = await api.get('/api/city-coordinates', {
    params: { city: cityName }
  })
  return response.data
}


