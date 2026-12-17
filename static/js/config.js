export const API_BASE_URL = '';

export const MIN_TYPING_DELAY_MS = 800;
export const MAX_MESSAGE_LENGTH = 1000;

export const USERNAME_MIN_LENGTH = 3;
export const USERNAME_MAX_LENGTH = 32;
export const USERNAME_PATTERN = /^[a-zA-Z0-9_]+$/;
export const PASSWORD_MIN_LENGTH = 8;
export const PASSWORD_MAX_BYTES = 72;

export const HTTP_STATUS = Object.freeze({
    UNAUTHORIZED: 401,
    FORBIDDEN: 403,
    NOT_FOUND: 404,
    CONFLICT: 409,
    UNPROCESSABLE: 422,
    SERVER_ERROR: 500
});

export const Sender = Object.freeze({
    USER: 'user',
    BOT: 'bot'
});

export const AuthMode = Object.freeze({
    LOGIN: 'login',
    REGISTER: 'register'
});

export const ErrorContext = Object.freeze({
    LOGIN: 'login',
    REGISTER: 'register',
    CHAT: 'chat',
    SESSION: 'session'
});

export const Theme = Object.freeze({
    LIGHT: 'light',
    DARK: 'dark'
});

export const STORAGE_KEYS = Object.freeze({
    TOKEN: 'support-bot.token',
    USERNAME: 'support-bot.username',
    SESSION_ID: 'support-bot.session-id',
    THEME: 'support-bot.theme'
});
