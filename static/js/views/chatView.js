import { Sender } from '../config.js';
import { buildMessageBody } from './messageFormatter.js';

const TYPING_DOT_COUNT = 3;
const SENDER_LABELS = { [Sender.USER]: 'Вы', [Sender.BOT]: 'Бот' };
const timeFormatter = new Intl.DateTimeFormat('ru-RU', { hour: '2-digit', minute: '2-digit' });

function formatTime(isoString) {
    const date = new Date(isoString);
    return Number.isNaN(date.getTime()) ? '' : timeFormatter.format(date);
}

function createElement(tag, className, text) {
    const element = document.createElement(tag);
    element.className = className;
    if (text !== undefined) {
        element.textContent = text;
    }
    return element;
}

export class ChatView {
    #typingElement = null;

    constructor(root) {
        this.root = root;
        this.messages = root.querySelector('#chat-messages');
        this.form = root.querySelector('#chat-form');
        this.input = root.querySelector('#chat-input');
        this.sendButton = root.querySelector('#chat-send');
        this.clearButton = root.querySelector('#clear-chat');
        this.errorBox = root.querySelector('#chat-error');
    }

    show() {
        this.root.hidden = false;
    }

    hide() {
        this.root.hidden = true;
    }

    onSubmit(handler) {
        this.form.addEventListener('submit', (event) => {
            event.preventDefault();
            handler(this.input.value);
        });
    }

    onClear(handler) {
        this.clearButton.addEventListener('click', handler);
    }

    setInput(value) {
        this.input.value = value;
    }

    clearInput() {
        this.input.value = '';
    }

    focusInput() {
        if (!this.input.disabled) {
            this.input.focus();
        }
    }

    setBusy(isBusy) {
        this.input.disabled = isBusy;
        this.sendButton.disabled = isBusy;
        this.clearButton.disabled = isBusy;
        this.sendButton.setAttribute('aria-busy', String(isBusy));
        this.messages.setAttribute('aria-busy', String(isBusy));
    }

    appendMessage({ sender, text, created_at: createdAt }) {
        this.#removeState();
        this.#detachTyping();
        this.messages.append(this.#createMessage(sender, text, createdAt));
        this.#attachTyping();
        this.#scrollToBottom();
    }

    removeLastMessage() {
        const messages = this.messages.querySelectorAll('.message:not(.message--typing)');
        messages[messages.length - 1]?.remove();
        if (this.#countMessages() === 0) {
            this.showEmpty();
        }
    }

    renderHistory(messages) {
        this.clear();
        if (messages.length === 0) {
            this.showEmpty();
            return;
        }
        messages.forEach((message) => this.appendMessage(message));
    }

    clear() {
        this.#typingElement = null;
        this.messages.replaceChildren();
    }

    showLoading() {
        this.clear();
        const state = createElement('div', 'chat-state');
        state.setAttribute('role', 'status');
        state.append(createElement('p', 'chat-state__text', 'Загружаю историю диалога...'));
        this.messages.append(state);
    }

    showEmpty() {
        this.clear();
        const state = createElement('div', 'chat-state');
        state.append(
            createElement('h2', 'chat-state__title', 'Страница пока чистая'),
            createElement(
                'p',
                'chat-state__text',
                'Задайте вопрос про HTML, CSS, JavaScript, HTTP или SQL. Не знаете, с чего начать? Напишите «помощь» или выберите тему.'
            )
        );
        this.messages.append(state);
    }

    setTyping(isTyping) {
        if (isTyping && this.#typingElement === null) {
            this.#removeState();
            this.#typingElement = this.#createTypingIndicator();
            this.messages.append(this.#typingElement);
            this.#scrollToBottom();
        }
        if (!isTyping && this.#typingElement !== null) {
            this.#typingElement.remove();
            this.#typingElement = null;
        }
    }

    showError(message) {
        this.errorBox.textContent = message;
        this.errorBox.hidden = false;
    }

    clearError() {
        this.errorBox.textContent = '';
        this.errorBox.hidden = true;
    }

    #createMessage(sender, text, createdAt) {
        const article = createElement('article', `message message--${sender}`);
        article.setAttribute('aria-label', SENDER_LABELS[sender]);

        const bubble = createElement('div', 'message__bubble');
        bubble.append(buildMessageBody(text));

        const time = createElement('time', 'message__time', formatTime(createdAt));
        time.dateTime = createdAt;

        article.append(bubble, time);
        return article;
    }

    #createTypingIndicator() {
        const wrapper = createElement('div', 'message message--bot message--typing');
        wrapper.setAttribute('role', 'status');

        const bubble = createElement('div', 'message__bubble');
        for (let index = 0; index < TYPING_DOT_COUNT; index += 1) {
            bubble.append(createElement('span', 'typing__dot'));
        }
        wrapper.append(bubble, createElement('span', 'visually-hidden', 'Бот печатает'));
        return wrapper;
    }

    #detachTyping() {
        this.#typingElement?.remove();
    }

    #attachTyping() {
        if (this.#typingElement !== null) {
            this.messages.append(this.#typingElement);
        }
    }

    #countMessages() {
        return this.messages.querySelectorAll('.message:not(.message--typing)').length;
    }

    #removeState() {
        this.messages.querySelector('.chat-state')?.remove();
    }

    #scrollToBottom() {
        this.messages.scrollTop = this.messages.scrollHeight;
    }
}
