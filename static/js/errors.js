import { ErrorContext, HTTP_STATUS } from './config.js';
import { ApiError, NetworkError } from './api/httpClient.js';

const NETWORK_MESSAGE = 'Нет связи с сервером. Проверьте подключение и повторите.';
const SERVER_MESSAGE = 'На сервере произошла ошибка. Повторите чуть позже.';
const VALIDATION_MESSAGE = 'Сервер не принял данные. Проверьте поля и повторите.';
const UNKNOWN_MESSAGE = 'Что-то пошло не так. Повторите действие.';
const LOGIN_FAILED_MESSAGE = 'Неверное имя пользователя или пароль.';
const SESSION_EXPIRED_MESSAGE = 'Вход устарел. Войдите снова.';
const USERNAME_TAKEN_MESSAGE = 'Это имя уже занято. Выберите другое или войдите.';
const DIALOG_LOST_MESSAGE = 'Диалог не найден. Отправьте сообщение ещё раз, и бот начнёт новый.';

function describeApiError(error, context) {
    switch (error.status) {
        case HTTP_STATUS.UNAUTHORIZED:
            return context === ErrorContext.LOGIN ? LOGIN_FAILED_MESSAGE : SESSION_EXPIRED_MESSAGE;
        case HTTP_STATUS.CONFLICT:
            return USERNAME_TAKEN_MESSAGE;
        case HTTP_STATUS.FORBIDDEN:
        case HTTP_STATUS.NOT_FOUND:
            return DIALOG_LOST_MESSAGE;
        case HTTP_STATUS.UNPROCESSABLE:
            return VALIDATION_MESSAGE;
        default:
            return error.status >= HTTP_STATUS.SERVER_ERROR ? SERVER_MESSAGE : UNKNOWN_MESSAGE;
    }
}

export function describeError(error, context) {
    if (error instanceof NetworkError) {
        return NETWORK_MESSAGE;
    }
    if (error instanceof ApiError) {
        return describeApiError(error, context);
    }
    return UNKNOWN_MESSAGE;
}
