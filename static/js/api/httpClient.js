import { API_BASE_URL } from '../config.js';

export class ApiError extends Error {
    constructor(status, detail) {
        super(detail);
        this.name = 'ApiError';
        this.status = status;
    }
}

export class NetworkError extends Error {
    constructor() {
        super('Network request failed');
        this.name = 'NetworkError';
    }
}

async function readJson(response) {
    try {
        return await response.json();
    } catch {
        return null;
    }
}

function buildHeaders(hasBody, token) {
    const headers = { Accept: 'application/json' };
    if (hasBody) {
        headers['Content-Type'] = 'application/json';
    }
    if (token) {
        headers.Authorization = `Bearer ${token}`;
    }
    return headers;
}

function extractDetail(data, fallback) {
    return typeof data?.detail === 'string' ? data.detail : fallback;
}

export async function request(path, { method = 'GET', body, token } = {}) {
    const hasBody = body !== undefined;
    let response;
    try {
        response = await fetch(`${API_BASE_URL}${path}`, {
            method,
            headers: buildHeaders(hasBody, token),
            body: hasBody ? JSON.stringify(body) : undefined
        });
    } catch {
        throw new NetworkError();
    }

    const data = await readJson(response);
    if (!response.ok) {
        throw new ApiError(response.status, extractDetail(data, response.statusText));
    }
    return data;
}
