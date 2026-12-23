import { request } from './client';

export const reportsApi = {
  list: () => request('/documents'),
  upload: (file) => {
    const body = new FormData();
    body.append('file', file);
    return request('/documents/upload', { method: 'POST', body });
  },
  extract: (id) => request(`/ocr/extract/${id}`, { method: 'POST' }),
  remove: (id) => request(`/documents/${id}`, { method: 'DELETE' }),
  confirmed: (id) => request(`/documents/${id}/grades`),
  confirm: (id, data) => request(`/documents/${id}/confirm`, { method: 'POST', body: data }),
};
