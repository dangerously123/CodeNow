const BASE_URL = '/api/v1'

const getToken = () => {
  return localStorage.getItem('token')
}

const request = async (url, options = {}) => {
  const token = getToken()
  
  const config = {
    ...options,
    headers: {
      'Content-Type': 'application/json',
      ...(token && { Authorization: `Bearer ${token}` }),
      ...options.headers,
    },
  }

  try {
    const response = await fetch(`${BASE_URL}${url}`, config)
    
    if (!response.ok) {
      const errorData = await response.json().catch(() => ({}))
      let errorMessage = errorData.detail || errorData.message || `请求失败: ${response.status}`
      
      if (response.status === 422 && errorData.detail) {
        if (Array.isArray(errorData.detail)) {
          errorMessage = errorData.detail.map(err => err.msg || err.message || JSON.stringify(err)).join(', ')
        } else if (typeof errorData.detail === 'object') {
          errorMessage = Object.values(errorData.detail).map(v => 
            Array.isArray(v) ? v.join(', ') : v
          ).join(', ')
        }
      }
      
      throw new Error(errorMessage)
    }
    
    return await response.json()
  } catch (error) {
    console.error('API请求错误:', error)
    if (error.message.includes('Failed to fetch')) {
      throw new Error('网络连接失败，请检查网络设置')
    }
    if (error.message.includes('401')) {
      throw new Error('未授权，请重新登录')
    }
    if (error.message.includes('403')) {
      throw new Error('权限不足，无法操作')
    }
    throw error
  }
}

export const api = {
  announcements: {
    getAllAnnouncements: (params = {}) => {
      let url = '/announcements/admin/all'
      const queryParams = new URLSearchParams()
      if (params.skip) queryParams.append('skip', params.skip)
      if (params.limit) queryParams.append('limit', params.limit)
      if (params.status) queryParams.append('status', params.status)
      if (params.keyword) queryParams.append('keyword', encodeURIComponent(params.keyword))
      const queryString = queryParams.toString()
      if (queryString) url += `?${queryString}`
      return request(url)
    },
    createAnnouncement: (data) => request('/announcements/admin', {
      method: 'POST',
      body: JSON.stringify(data)
    }),
    updateAnnouncement: (id, data) => request(`/announcements/admin/${id}`, {
      method: 'PUT',
      body: JSON.stringify(data)
    }),
    deleteAnnouncement: (id) => request(`/announcements/admin/${id}`, {
      method: 'DELETE',
      headers: {
        'Content-Type': undefined
      }
    }),
    getAnnouncementDetail: (id) => request(`/announcements/admin/${id}`),
    uploadImage: (file) => {
      const formData = new FormData()
      formData.append('file', file)
      return fetch(`${BASE_URL}/upload/image`, {
        method: 'POST',
        body: formData,
        headers: {
          'Authorization': `Bearer ${getToken()}`
        }
      }).then(response => {
        if (!response.ok) {
          return response.json().then(err => Promise.reject(err))
        }
        return response.json()
      })
    }
  },
  
  auth: {
    login: (data) => request('/auth/login', { method: 'POST', body: JSON.stringify(data) }),
    register: (data) => request('/auth/register', { method: 'POST', body: JSON.stringify(data) }),
    getProfile: () => request('/auth/profile'),
    logout: () => request('/auth/logout', { method: 'POST' })
  },
  
  manager: {
    getDashboard: (period = 'week') => request(`/manager/dashboard?period=${period}`),
    getApprovalList: (status = 'all', skip = 0, limit = 20) => 
      request(`/manager/approval?status=${status}&skip=${skip}&limit=${limit}`),
    getApprovalDetail: (id) => request(`/manager/approval/${id}`),
    getFeedbackTimeline: (id) => request(`/feedbacks/${id}/timeline`),
    approvalAction: (id, data) => request(`/manager/approval/${id}/action`, { 
      method: 'POST', 
      body: JSON.stringify(data) 
    }),
    assignToStaff: (feedbackId, staffId) => request(`/manager/assign/${feedbackId}?staff_id=${staffId}`, { 
      method: 'POST' 
    }),
    getManagePage: () => request('/manager/manage'),
    getEntrances: (page = 1, pageSize = 10, keyword = '', type = '') => {
      let url = `/entrances?page=${page}&page_size=${pageSize}`
      if (keyword) url += `&keyword=${encodeURIComponent(keyword)}`
      if (type) url += `&type=${encodeURIComponent(type)}`
      return request(url)
    },
    createEntrance: (data) => request('/entrances', { 
      method: 'POST', 
      body: JSON.stringify(data) 
    }),
    updateEntrance: (id, data) => request(`/entrances/${id}`, { 
      method: 'PUT', 
      body: JSON.stringify(data) 
    }),
    deleteEntrance: (id) => request(`/entrances/${id}`, { 
      method: 'DELETE' 
    }),
  },
  
  users: {
    getUsers: (username, role, skip = 0, limit = 20) => {
      let url = `/users?skip=${skip}&limit=${limit}`
      if (username) url += `&username=${encodeURIComponent(username)}`
      if (role) url += `&role=${role}`
      return request(url)
    },
    createUser: (data) => request('/users', { 
      method: 'POST', 
      body: JSON.stringify(data) 
    }),
    updateUser: (id, data) => request(`/users/${id}`, { 
      method: 'PUT', 
      body: JSON.stringify(data) 
    }),
    deleteUser: (id) => request(`/users/${id}`, { 
      method: 'DELETE' 
    }),
  },
  
  staff: {
    getHomeData: () => request('/staff/home'),
    getOrders: (tab = 'all', skip = 0, limit = 20) => 
      request(`/staff/orders?tab=${tab}&skip=${skip}&limit=${limit}`),
    acceptOrder: (feedbackId) => request(`/staff/orders/${feedbackId}/accept`, { method: 'POST' }),
    startProcessing: (feedbackId) => request(`/staff/orders/${feedbackId}/start`, { method: 'POST' }),
    completeOrder: (feedbackId, solution, media_urls) => request(`/staff/orders/${feedbackId}/complete`, { 
      method: 'POST', 
      body: JSON.stringify({ solution, media_urls }) 
    }),
    getStats: (period = 'week') => request(`/staff/stats?period=${period}`),
  },
  
  roles: {
    getRoles: (name, skip = 0, limit = 20) => {
      let url = `/roles?skip=${skip}&limit=${limit}`
      if (name) url += `&name=${encodeURIComponent(name)}`
      return request(url)
    },
    createRole: (data) => request('/roles', { 
      method: 'POST', 
      body: JSON.stringify(data) 
    }),
    updateRole: (id, data) => request(`/roles/${id}`, { 
      method: 'PUT', 
      body: JSON.stringify(data) 
    }),
    deleteRole: (id) => request(`/roles/${id}`, { 
      method: 'DELETE' 
    }),
    getPermissions: () => request('/roles/permissions/list'),
    getRoleByCode: (code) => request(`/roles/code/${code}`),
  },
  
  whitelist: {
    getWhitelist: (skip = 0, limit = 20) => request(`/permission/whitelist?skip=${skip}&limit=${limit}`),
    addWhitelist: (data) => request('/permission/whitelist', { 
      method: 'POST', 
      body: JSON.stringify(data) 
    }),
    deleteWhitelist: (id) => request(`/permission/whitelist/${id}`, { 
      method: 'DELETE' 
    }),
    importWhitelist: (file) => {
      const formData = new FormData()
      formData.append('file', file)
      return fetch(`${BASE_URL}/permission/whitelist/import`, {
        method: 'POST',
        body: formData,
        headers: {
          'Authorization': `Bearer ${getToken()}`
        }
      }).then(response => response.json())
    },
    downloadTemplate: () => `${BASE_URL}/permission/whitelist/template`,
    activateWhitelist: (phone) => request(`/permission/whitelist/activate?phone=${encodeURIComponent(phone)}`, {
      method: 'POST'
    })
  },
  
  auditLogs: {
    getAuditLogs: (action, resource_type, username, start_time, end_time, skip = 0, limit = 20) => {
      let url = `/audit-logs/?skip=${skip}&limit=${limit}`
      if (action) url += `&action=${encodeURIComponent(action)}`
      if (resource_type) url += `&resource_type=${encodeURIComponent(resource_type)}`
      if (username) url += `&username=${encodeURIComponent(username)}`
      if (start_time) url += `&start_time=${encodeURIComponent(start_time)}`
      if (end_time) url += `&end_time=${encodeURIComponent(end_time)}`
      return request(url)
    },
    getAuditLogDetail: (id) => request(`/audit-logs/${id}`),
    getActions: () => request('/audit-logs/actions/list'),
  },
  
  backup: {
    getBackupList: () => request('/backup/list'),
    createBackup: () => request('/backup/create', { method: 'POST' }),
    deleteBackup: (filename) => request(`/backup/delete/${encodeURIComponent(filename)}`, { method: 'DELETE' }),
    getAutoBackupSettings: () => request('/backup/auto-backup/settings'),
    updateAutoBackupSettings: (settings) => request('/backup/auto-backup/settings', {
      method: 'PUT',
      body: JSON.stringify(settings)
    })
  },
  
  reservations: {
    getReservations: (params = {}) => {
      let url = '/reservations'
      const queryParams = new URLSearchParams()
      for (const [key, value] of Object.entries(params)) {
        if (value) queryParams.append(key, value)
      }
      const queryString = queryParams.toString()
      if (queryString) url += `?${queryString}`
      return request(url)
    },
    getAllReservations: (params = {}) => {
      let url = '/reservations/admin/all'
      const queryParams = new URLSearchParams()
      for (const [key, value] of Object.entries(params)) {
        if (value) queryParams.append(key, value)
      }
      const queryString = queryParams.toString()
      if (queryString) url += `?${queryString}`
      return request(url)
    },
    getReservationDetail: (id) => request(`/reservations/${id}`),
    updateReservation: (id, data) => request(`/reservations/${id}`, {
      method: 'PUT',
      body: JSON.stringify(data)
    }),
  },
  
  feedbacks: {
    getFeedbacks: (params = {}) => {
      let url = '/feedbacks/admin/all'
      const queryParams = new URLSearchParams()
      if (params.skip) queryParams.append('skip', params.skip)
      if (params.limit) queryParams.append('limit', params.limit)
      if (params.type) queryParams.append('feedback_type', params.type)
      if (params.status) queryParams.append('status', params.status)
      if (params.username) queryParams.append('username', params.username)
      const queryString = queryParams.toString()
      if (queryString) url += `?${queryString}`
      return request(url)
    },
    getFeedbackDetail: (id) => request(`/feedbacks/${id}`),
    getFeedbackTimeline: (id) => request(`/feedbacks/${id}/timeline`),
    addComment: (id, content) => request(`/feedbacks/${id}/comments`, {
      method: 'POST',
      body: JSON.stringify({ content })
    }),
    getComments: (id) => request(`/feedbacks/${id}/comments`),
  },
  
  problemFeedbacks: {
    getProblemFeedbacks: (params = {}) => {
      let url = '/problem-feedbacks/admin/all'
      const queryParams = new URLSearchParams()
      if (params.skip) queryParams.append('skip', params.skip)
      if (params.limit) queryParams.append('limit', params.limit)
      if (params.type) queryParams.append('type', params.type)
      if (params.status) queryParams.append('status', params.status)
      if (params.username) queryParams.append('username', params.username)
      const queryString = queryParams.toString()
      if (queryString) url += `?${queryString}`
      return request(url)
    },
    getProblemFeedbackDetail: (id) => request(`/problem-feedbacks/${id}`),
    getProblemFeedbackTimeline: (id) => request(`/problem-feedbacks/${id}/timeline`),
    updateProblemFeedback: (id, data) => request(`/problem-feedbacks/admin/${id}`, {
      method: 'PUT',
      body: JSON.stringify(data)
    }),
  },
  
  feedback: {
    getFeedbackCategories: (params = {}) => {
      let url = '/feedbacks/categories'
      const queryParams = new URLSearchParams()
      for (const [key, value] of Object.entries(params)) {
        if (value) queryParams.append(key, value)
      }
      const queryString = queryParams.toString()
      if (queryString) url += `?${queryString}`
      return request(url)
    },
    getFeedbackCategory: (id) => request(`/feedbacks/categories/${id}`),
    createFeedbackCategory: (data) => request('/feedbacks/categories', {
      method: 'POST',
      body: JSON.stringify(data)
    }),
    updateFeedbackCategory: (id, data) => request(`/feedbacks/categories/${id}`, {
      method: 'PUT',
      body: JSON.stringify(data)
    }),
    deleteFeedbackCategory: (id) => request(`/feedbacks/categories/${id}`, {
      method: 'DELETE'
    }),
  },
  
  notifications: {
    getNotifications: (params = {}) => {
      let url = '/notifications'
      const queryParams = new URLSearchParams()
      if (params.skip) queryParams.append('skip', params.skip)
      if (params.limit) queryParams.append('limit', params.limit)
      if (params.type) queryParams.append('notification_type', params.type)
      if (params.unreadOnly) queryParams.append('unread_only', params.unreadOnly)
      const queryString = queryParams.toString()
      if (queryString) url += `?${queryString}`
      return request(url)
    },
    getUnreadCount: () => request('/notifications/unread-count'),
    markAsRead: (notificationIds) => request('/notifications/mark-read', {
      method: 'POST',
      body: JSON.stringify({ notification_ids: notificationIds })
    }),
  },
  
  restaurant: {
    categories: {
      getCategories: (page = 1, pageSize = 10) => 
        request(`/restaurant/categories?page=${page}&page_size=${pageSize}`),
      createCategory: (data) => request('/restaurant/categories', {
        method: 'POST',
        body: JSON.stringify(data)
      }),
      updateCategory: (id, data) => request(`/restaurant/categories/${id}`, {
        method: 'PUT',
        body: JSON.stringify(data)
      }),
      deleteCategory: (id) => request(`/restaurant/categories/${id}`, {
        method: 'DELETE'
      }),
    },
    dishes: {
      getDishes: (page = 1, pageSize = 10, categoryId = null, keyword = null) => {
        let url = `/restaurant/dishes?page=${page}&page_size=${pageSize}`
        if (categoryId) url += `&category_id=${categoryId}`
        if (keyword) url += `&keyword=${encodeURIComponent(keyword)}`
        return request(url)
      },
      getAllDishes: (params = {}) => {
        let url = '/restaurant/dishes/all'
        const queryParams = new URLSearchParams()
        for (const [key, value] of Object.entries(params)) {
          if (value) queryParams.append(key, value)
        }
        const queryString = queryParams.toString()
        if (queryString) url += `?${queryString}`
        return request(url)
      },
      getDish: (id) => request(`/restaurant/dishes/${id}`),
      createDish: (data) => request('/restaurant/dishes', {
        method: 'POST',
        body: JSON.stringify(data)
      }),
      updateDish: (id, data) => request(`/restaurant/dishes/${id}`, {
        method: 'PUT',
        body: JSON.stringify(data)
      }),
      deleteDish: (id) => request(`/restaurant/dishes/${id}`, {
        method: 'DELETE'
      }),
    },
    orders: {
      getOrders: (page = 1, pageSize = 10, status = null, keyword = null) => {
        let url = `/restaurant/orders?page=${page}&page_size=${pageSize}`
        if (status) url += `&status=${status}`
        if (keyword) url += `&keyword=${encodeURIComponent(keyword)}`
        return request(url)
      },
      getAllOrders: (params = {}) => {
        let url = '/restaurant/orders/all'
        const queryParams = new URLSearchParams()
        for (const [key, value] of Object.entries(params)) {
          if (value) queryParams.append(key, value)
        }
        const queryString = queryParams.toString()
        if (queryString) url += `?${queryString}`
        return request(url)
      },
      getOrder: (id) => request(`/restaurant/orders/${id}`),
      updateOrderStatus: (id, status) => request(`/restaurant/orders/${id}/status?status=${status}`, {
        method: 'PUT'
      }),
      updateOrder: (id, data) => request(`/restaurant/orders/${id}`, {
        method: 'PUT',
        body: JSON.stringify(data)
      }),
      deleteOrder: (id) => request(`/restaurant/orders/${id}`, {
        method: 'DELETE'
      }),
    },
    inventory: {
      getInventory: (page = 1, pageSize = 10, keyword = null) => {
        let url = `/restaurant/inventory?page=${page}&page_size=${pageSize}`
        if (keyword) url += `&keyword=${encodeURIComponent(keyword)}`
        return request(url)
      },
      getAllInventory: (params = {}) => {
        let url = '/restaurant/inventory/all'
        const queryParams = new URLSearchParams()
        for (const [key, value] of Object.entries(params)) {
          if (value) queryParams.append(key, value)
        }
        const queryString = queryParams.toString()
        if (queryString) url += `?${queryString}`
        return request(url)
      },
      createInventory: (data) => request('/restaurant/inventory', {
        method: 'POST',
        body: JSON.stringify(data)
      }),
      updateInventory: (id, data) => request(`/restaurant/inventory/${id}`, {
        method: 'PUT',
        body: JSON.stringify(data)
      }),
    },
  },
  
  orders: {
    getAllOrders: (params = {}) => {
      let url = '/orders/all'
      const queryParams = new URLSearchParams()
      for (const [key, value] of Object.entries(params)) {
        if (value) queryParams.append(key, value)
      }
      const queryString = queryParams.toString()
      if (queryString) url += `?${queryString}`
      return request(url)
    },
    updateOrder: (id, data) => request(`/orders/${id}`, {
      method: 'PUT',
      body: JSON.stringify(data)
    }),
  },
  
  inventory: {
    getAllInventory: (params = {}) => {
      let url = '/inventory/all'
      const queryParams = new URLSearchParams()
      for (const [key, value] of Object.entries(params)) {
        if (value) queryParams.append(key, value)
      }
      const queryString = queryParams.toString()
      if (queryString) url += `?${queryString}`
      return request(url)
    },
  },
  
  dishes: {
    getAllDishes: (params = {}) => {
      let url = '/dishes/all'
      const queryParams = new URLSearchParams()
      for (const [key, value] of Object.entries(params)) {
        if (value) queryParams.append(key, value)
      }
      const queryString = queryParams.toString()
      if (queryString) url += `?${queryString}`
      return request(url)
    },
  },
  
  statistics: {
    getTicketStats: () => request('/statistics/ticket'),
    getUserStats: () => request('/statistics/user'),
    getOperationStats: () => request('/statistics/operation'),
    getKitchenStats: () => request('/statistics/kitchen'),
    getReceptionStats: () => request('/statistics/reception'),
  },
  
  venue: {
    getVenues: (params = {}) => {
      let url = '/venue'
      const queryParams = new URLSearchParams()
      for (const [key, value] of Object.entries(params)) {
        if (value) queryParams.append(key, value)
      }
      const queryString = queryParams.toString()
      if (queryString) url += `?${queryString}`
      return request(url)
    },
    getVenue: (id) => request(`/venue/${id}`),
    createVenue: (data) => request('/venue', {
      method: 'POST',
      body: JSON.stringify(data)
    }),
    updateVenue: (id, data) => request(`/venue/${id}`, {
      method: 'PUT',
      body: JSON.stringify(data)
    }),
    deleteVenue: (id) => request(`/venue/${id}`, {
      method: 'DELETE'
    }),
    getVenueTypes: (params = {}) => {
      let url = '/venue-types'
      const queryParams = new URLSearchParams()
      for (const [key, value] of Object.entries(params)) {
        if (value) queryParams.append(key, value)
      }
      const queryString = queryParams.toString()
      if (queryString) url += `?${queryString}`
      return request(url)
    },
    getVenueType: (typeCode) => request(`/venue-types/${typeCode}`),
    createVenueType: (data) => request('/venue-types', {
      method: 'POST',
      body: JSON.stringify(data)
    }),
    updateVenueType: (typeCode, data) => request(`/venue-types/${typeCode}`, {
      method: 'PUT',
      body: JSON.stringify(data)
    }),
    deleteVenueType: (typeCode) => request(`/venue-types/${typeCode}`, {
      method: 'DELETE'
    }),
    getVenueStaff: () => request('/venue-staff'),
    assignVenueStaff: (venueId, staffIds) => request(`/venue/${venueId}/staff`, {
      method: 'POST',
      body: JSON.stringify({ staff_ids: staffIds })
    }),
  },
  
  foodSafety: {
    getReports: (params = {}) => {
      let url = '/food-safety/reports'
      const queryParams = new URLSearchParams()
      for (const [key, value] of Object.entries(params)) {
        if (value) queryParams.append(key, value)
      }
      const queryString = queryParams.toString()
      if (queryString) url += `?${queryString}`
      return request(url)
    },
    getSamples: (params = {}) => {
      let url = '/food-safety/samples'
      const queryParams = new URLSearchParams()
      for (const [key, value] of Object.entries(params)) {
        if (value) queryParams.append(key, value)
      }
      const queryString = queryParams.toString()
      if (queryString) url += `?${queryString}`
      return request(url)
    },
    getTraces: (params = {}) => {
      let url = '/food-safety/traces'
      const queryParams = new URLSearchParams()
      for (const [key, value] of Object.entries(params)) {
        if (value) queryParams.append(key, value)
      }
      const queryString = queryParams.toString()
      if (queryString) url += `?${queryString}`
      return request(url)
    },
    getSummary: () => request('/food-safety/summary'),
    reports: {
      getReports: () => request('/food-safety/reports'),
      createReport: (data) => request('/food-safety/reports', {
        method: 'POST',
        body: JSON.stringify(data)
      }),
      updateReport: (id, data) => request(`/food-safety/reports/${id}`, {
        method: 'PUT',
        body: JSON.stringify(data)
      }),
      deleteReport: (id) => request(`/food-safety/reports/${id}`, {
        method: 'DELETE'
      }),
      importReports: (file) => {
        const formData = new FormData()
        formData.append('file', file)
        return fetch(`${BASE_URL}/food-safety/reports/import`, {
          method: 'POST',
          body: formData,
          headers: {
            'Authorization': `Bearer ${getToken()}`
          }
        }).then(response => {
          if (!response.ok) {
            return response.json().then(err => Promise.reject(err))
          }
          return response.json()
        })
      },
    },
    samples: {
      getSamples: () => request('/food-safety/samples'),
      createSample: (data) => request('/food-safety/samples', {
        method: 'POST',
        body: JSON.stringify(data)
      }),
      updateSample: (id, data) => request(`/food-safety/samples/${id}`, {
        method: 'PUT',
        body: JSON.stringify(data)
      }),
      deleteSample: (id) => request(`/food-safety/samples/${id}`, {
        method: 'DELETE'
      }),
      importSamples: (file) => {
        const formData = new FormData()
        formData.append('file', file)
        return fetch(`${BASE_URL}/food-safety/samples/import`, {
          method: 'POST',
          body: formData,
          headers: {
            'Authorization': `Bearer ${getToken()}`
          }
        }).then(response => {
          if (!response.ok) {
            return response.json().then(err => Promise.reject(err))
          }
          return response.json()
        })
      },
    },
    traces: {
      getTraces: () => request('/food-safety/traces'),
      createTrace: (data) => request('/food-safety/traces', {
        method: 'POST',
        body: JSON.stringify(data)
      }),
      updateTrace: (id, data) => request(`/food-safety/traces/${id}`, {
        method: 'PUT',
        body: JSON.stringify(data)
      }),
      deleteTrace: (id) => request(`/food-safety/traces/${id}`, {
        method: 'DELETE'
      }),
      importTraces: (file) => {
        const formData = new FormData()
        formData.append('file', file)
        return fetch(`${BASE_URL}/food-safety/traces/import`, {
          method: 'POST',
          body: formData,
          headers: {
            'Authorization': `Bearer ${getToken()}`
          }
        }).then(response => {
          if (!response.ok) {
            return response.json().then(err => Promise.reject(err))
          }
          return response.json()
        })
      },
    },
  },

  
}