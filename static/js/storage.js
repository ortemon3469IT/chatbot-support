import { STORAGE_KEYS } from './config.js';

function readFromBrowser(key) {
    try {
        return localStorage.getItem(key);
    } catch {
        return null;
    }
}

function writeToBrowser(key, value) {
    try {
        localStorage.setItem(key, value);
    } catch {
        return false;
    }
    return true;
}

function removeFromBrowser(key) {
    try {
        localStorage.removeItem(key);
    } catch {
        return false;
    }
    return true;
}

class AppStorage {
    #cache = new Map();

    #get(key) {
        if (!this.#cache.has(key)) {
            this.#cache.set(key, readFromBrowser(key));
        }
        return this.#cache.get(key);
    }

    #set(key, value) {
        this.#cache.set(key, value);
        writeToBrowser(key, value);
    }

    #remove(key) {
        this.#cache.set(key, null);
        removeFromBrowser(key);
    }

    getToken() {
        return this.#get(STORAGE_KEYS.TOKEN);
    }

    setToken(token) {
        this.#set(STORAGE_KEYS.TOKEN, token);
    }

    getUsername() {
        return this.#get(STORAGE_KEYS.USERNAME);
    }

    setUsername(username) {
        this.#set(STORAGE_KEYS.USERNAME, username);
    }

    getSessionId() {
        return this.#get(STORAGE_KEYS.SESSION_ID);
    }

    setSessionId(sessionId) {
        this.#set(STORAGE_KEYS.SESSION_ID, sessionId);
    }

    removeSessionId() {
        this.#remove(STORAGE_KEYS.SESSION_ID);
    }

    getTheme() {
        return this.#get(STORAGE_KEYS.THEME);
    }

    setTheme(theme) {
        this.#set(STORAGE_KEYS.THEME, theme);
    }

    clearUserData() {
        this.#remove(STORAGE_KEYS.TOKEN);
        this.#remove(STORAGE_KEYS.USERNAME);
        this.#remove(STORAGE_KEYS.SESSION_ID);
    }
}

export const appStorage = new AppStorage();
