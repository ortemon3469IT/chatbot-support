import { appStorage } from '../storage.js';
import { request } from './httpClient.js';

function authorized(options = {}) {
    return { ...options, token: appStorage.getToken() };
}

export const chatApi = {
    createSession() {
        return request('/chat/session', authorized({ method: 'POST' }));
    },

    sendMessage(sessionId, text) {
        return request('/chat/message', authorized({ method: 'POST', body: { session_id: sessionId, text } }));
    },

    getHistory(sessionId) {
        return request(`/chat/history/${encodeURIComponent(sessionId)}`, authorized());
    }
};
