import { request } from './httpClient.js';

export const authApi = {
    register(username, password) {
        return request('/auth/register', { method: 'POST', body: { username, password } });
    },

    async login(username, password) {
        const data = await request('/auth/login', { method: 'POST', body: { username, password } });
        return data.access_token;
    }
};
