import { request } from './client';

export const authApi = {
  register: (data) => request('/users/register', { method: 'POST', body: data }),
  login: (data) => request('/auth/login', { method: 'POST', body: data }),
  me: () => request('/auth/me'),
};
