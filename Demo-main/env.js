const isLocal = false;

export const BASE_URL = isLocal
  ? 'http://localhost:8000'
  : 'https://your-domain.com';

export const API_URL = `${BASE_URL}/api/v1`;