const isLocal = false;

export const BASE_URL = isLocal
  ? 'http://localhost:8000'
  : 'https://zutzut.cn';

export const API_URL = `${BASE_URL}/api/v1`;