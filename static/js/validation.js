import {
    MAX_MESSAGE_LENGTH,
    PASSWORD_MAX_BYTES,
    PASSWORD_MIN_LENGTH,
    USERNAME_MAX_LENGTH,
    USERNAME_MIN_LENGTH,
    USERNAME_PATTERN
} from './config.js';

const textEncoder = new TextEncoder();

function validateUsername(value) {
    const username = value.trim();
    if (username === '') {
        return 'Введите имя пользователя.';
    }
    if (username.length < USERNAME_MIN_LENGTH) {
        return `Имя должно быть не короче ${USERNAME_MIN_LENGTH} символов.`;
    }
    if (username.length > USERNAME_MAX_LENGTH) {
        return `Имя должно быть не длиннее ${USERNAME_MAX_LENGTH} символов.`;
    }
    if (!USERNAME_PATTERN.test(username)) {
        return 'Используйте только латинские буквы, цифры и знак _.';
    }
    return null;
}

function validateNewPassword(value) {
    if (value === '') {
        return 'Введите пароль.';
    }
    if (value.length < PASSWORD_MIN_LENGTH) {
        return `Пароль должен быть не короче ${PASSWORD_MIN_LENGTH} символов.`;
    }
    if (textEncoder.encode(value).length > PASSWORD_MAX_BYTES) {
        return 'Пароль слишком длинный. Сократите его.';
    }
    return null;
}

function validateRequired(value, message) {
    return value.trim() === '' ? message : null;
}

function withoutEmpty(errors) {
    return Object.fromEntries(Object.entries(errors).filter(([, message]) => message !== null));
}

export function validateLoginForm({ username, password }) {
    return withoutEmpty({
        username: validateRequired(username, 'Введите имя пользователя.'),
        password: validateRequired(password, 'Введите пароль.')
    });
}

export function validateRegistrationForm({ username, password, confirmation }) {
    return withoutEmpty({
        username: validateUsername(username),
        password: validateNewPassword(password),
        confirmation: password === confirmation ? null : 'Пароли не совпадают.'
    });
}

export function validateMessage(text) {
    const trimmed = text.trim();
    if (trimmed === '') {
        return 'Напишите вопрос перед отправкой.';
    }
    if (trimmed.length > MAX_MESSAGE_LENGTH) {
        return `Сообщение не должно быть длиннее ${MAX_MESSAGE_LENGTH} символов.`;
    }
    return null;
}
