import { ErrorContext, HTTP_STATUS, MIN_TYPING_DELAY_MS, Sender } from '../config.js';
import { describeError } from '../errors.js';
import { ApiError } from '../api/httpClient.js';
import { validateMessage } from '../validation.js';

const LOST_SESSION_STATUSES = [HTTP_STATUS.FORBIDDEN, HTTP_STATUS.NOT_FOUND, HTTP_STATUS.UNPROCESSABLE];

function pause(milliseconds) {
    return new Promise((resolve) => setTimeout(resolve, milliseconds));
}

function isLostSession(error) {
    return error instanceof ApiError && LOST_SESSION_STATUSES.includes(error.status);
}

export class ChatController {
    #isBusy = false;

    constructor({ view, api, storage, onUnauthorized }) {
        this.view = view;
        this.api = api;
        this.storage = storage;
        this.onUnauthorized = onUnauthorized;
    }

    bind() {
        this.view.onSubmit((text) => this.send(text));
        this.view.onClear(() => this.startNewSession());
    }

    async open() {
        this.#setBusy(true);
        this.view.clearError();
        this.view.showLoading();
        try {
            const restored = await this.#restoreHistory();
            if (!restored) {
                await this.#createSession();
                this.view.showEmpty();
            }
        } catch (error) {
            this.view.showEmpty();
            this.#reportError(error, ErrorContext.SESSION);
        } finally {
            this.#setBusy(false);
            this.view.focusInput();
        }
    }

    async send(rawText) {
        if (this.#isBusy) {
            return;
        }
        const validationError = validateMessage(rawText);
        if (validationError) {
            this.view.showError(validationError);
            return;
        }

        const text = rawText.trim();
        this.view.clearError();
        this.#setBusy(true);
        this.view.appendMessage({ sender: Sender.USER, text, created_at: new Date().toISOString() });
        this.view.clearInput();
        this.view.setTyping(true);

        try {
            const sessionId = await this.#ensureSessionId();
            const [reply] = await Promise.all([
                this.api.sendMessage(sessionId, text),
                pause(MIN_TYPING_DELAY_MS)
            ]);
            this.view.setTyping(false);
            this.view.appendMessage(reply.bot_message);
        } catch (error) {
            this.view.setTyping(false);
            this.view.removeLastMessage();
            this.view.setInput(text);
            this.#reportError(error, ErrorContext.CHAT);
        } finally {
            this.#setBusy(false);
            this.view.focusInput();
        }
    }

    async startNewSession() {
        if (this.#isBusy) {
            return;
        }
        this.#setBusy(true);
        this.view.clearError();
        try {
            await this.#createSession();
            this.view.showEmpty();
        } catch (error) {
            this.#reportError(error, ErrorContext.SESSION);
        } finally {
            this.#setBusy(false);
            this.view.focusInput();
        }
    }

    reset() {
        this.view.clear();
        this.view.clearError();
        this.view.clearInput();
        this.storage.removeSessionId();
    }

    async #restoreHistory() {
        const sessionId = this.storage.getSessionId();
        if (!sessionId) {
            return false;
        }
        try {
            const history = await this.api.getHistory(sessionId);
            this.view.renderHistory(history.messages);
            return true;
        } catch (error) {
            if (isLostSession(error)) {
                this.storage.removeSessionId();
                return false;
            }
            throw error;
        }
    }

    async #createSession() {
        const session = await this.api.createSession();
        this.storage.setSessionId(session.id);
        return session.id;
    }

    async #ensureSessionId() {
        return this.storage.getSessionId() ?? this.#createSession();
    }

    #setBusy(isBusy) {
        this.#isBusy = isBusy;
        this.view.setBusy(isBusy);
    }

    #reportError(error, context) {
        if (isLostSession(error)) {
            this.storage.removeSessionId();
            this.view.showEmpty();
        }
        if (error instanceof ApiError && error.status === HTTP_STATUS.UNAUTHORIZED) {
            this.onUnauthorized();
            return;
        }
        this.view.showError(describeError(error, context));
    }
}
