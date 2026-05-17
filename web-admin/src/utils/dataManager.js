class DataManager {
  constructor() {
    this.cache = new Map()
    this.pollingIntervals = new Map()
    this.updateCallbacks = new Map()
    this.defaultPollingInterval = 30000
  }

  setCache(key, data, ttl = 30000) {
    this.cache.set(key, {
      data,
      timestamp: Date.now(),
      ttl
    })
  }

  getCache(key) {
    const item = this.cache.get(key)
    if (!item) return null
    
    if (Date.now() - item.timestamp > item.ttl) {
      this.cache.delete(key)
      return null
    }
    return item.data
  }

  clearCache(key) {
    this.cache.delete(key)
  }

  clearAllCache() {
    this.cache.clear()
  }

  startPolling(key, fetchFn, interval = this.defaultPollingInterval) {
    if (this.pollingIntervals.has(key)) {
      this.stopPolling(key)
    }

    const intervalId = setInterval(async () => {
      try {
        const newData = await fetchFn()
        const oldData = this.getCache(key)
        
        if (oldData && JSON.stringify(oldData) !== JSON.stringify(newData)) {
          this.notifyUpdate(key, { oldData, newData })
        }
        
        this.setCache(key, newData)
      } catch (error) {
        console.error(`Polling error for ${key}:`, error)
      }
    }, interval)

    this.pollingIntervals.set(key, intervalId)
  }

  stopPolling(key) {
    const intervalId = this.pollingIntervals.get(key)
    if (intervalId) {
      clearInterval(intervalId)
      this.pollingIntervals.delete(key)
    }
  }

  stopAllPolling() {
    this.pollingIntervals.forEach((intervalId) => {
      clearInterval(intervalId)
    })
    this.pollingIntervals.clear()
  }

  onUpdate(key, callback) {
    if (!this.updateCallbacks.has(key)) {
      this.updateCallbacks.set(key, [])
    }
    this.updateCallbacks.get(key).push(callback)
  }

  offUpdate(key, callback) {
    const callbacks = this.updateCallbacks.get(key)
    if (callbacks) {
      const index = callbacks.indexOf(callback)
      if (index > -1) {
        callbacks.splice(index, 1)
      }
    }
  }

  notifyUpdate(key, data) {
    const callbacks = this.updateCallbacks.get(key)
    if (callbacks) {
      callbacks.forEach(callback => callback(data))
    }
  }

  async fetchWithCache(key, fetchFn, forceRefresh = false) {
    if (!forceRefresh) {
      const cached = this.getCache(key)
      if (cached) {
        return cached
      }
    }

    try {
      const data = await fetchFn()
      this.setCache(key, data)
      return data
    } catch (error) {
      console.error(`Fetch error for ${key}:`, error)
      throw error
    }
  }

  compareData(oldData, newData) {
    const diff = {}
    const keys = new Set([...Object.keys(oldData || {}), ...Object.keys(newData || {})])
    
    keys.forEach(key => {
      const oldVal = oldData?.[key]
      const newVal = newData?.[key]
      
      if (typeof oldVal === 'object' && typeof newVal === 'object') {
        const nestedDiff = this.compareData(oldVal, newVal)
        if (Object.keys(nestedDiff).length > 0) {
          diff[key] = nestedDiff
        }
      } else if (oldVal !== newVal) {
        diff[key] = { old: oldVal, new: newVal }
      }
    })
    
    return diff
  }
}

export const dataManager = new DataManager()

export const debounce = (func, wait) => {
  let timeout
  return function executedFunction(...args) {
    const later = () => {
      clearTimeout(timeout)
      func(...args)
    }
    clearTimeout(timeout)
    timeout = setTimeout(later, wait)
  }
}

export const throttle = (func, limit) => {
  let inThrottle
  return function executedFunction(...args) {
    if (!inThrottle) {
      func(...args)
      inThrottle = true
      setTimeout(() => (inThrottle = false), limit)
    }
  }
}