import { AuthMode } from '../config.js';

const FIELD_NAMES = ['username', 'password', 'confirmation'];

const MODE_TEXTS = {
    [AuthMode.LOGIN]: {
        title: 'Войдите, чтобы спрашивать бота',
        lead: 'Аккаунт нужен, чтобы история ваших диалогов хранилась только у вас.',
        submit: 'Войти',
        passwordAutocomplete: 'current-password'
    },
    [AuthMode.REGISTER]: {
        title: 'Создайте аккаунт',
        lead: 'Придумайте имя и пароль. После регистрации вы войдёте автоматически.',
        submit: 'Создать аккаунт',
        passwordAutocomplete: 'new-password'
    }
};

export class AuthView {
    #mode = AuthMode.LOGIN;

    constructor(root) {
        this.root = root;
        this.form = root.querySelector('#auth-form');
        this.title = root.querySelector('#auth-title');
        this.lead = root.querySelector('#auth-lead');
        this.tabs = [...root.querySelectorAll('.tabs__tab')];
        this.notice = root.querySelector('#auth-notice');
        this.formError = root.querySelector('#auth-form-error');
        this.submitButton = root.querySelector('#auth-submit');
        this.confirmationField = root.querySelector('#auth-confirmation-field');
        this.inputs = Object.fromEntries(
            FIELD_NAMES.map((name) => [name, root.querySelector(`#auth-${name}`)])
        );
        this.errors = Object.fromEntries(
            FIELD_NAMES.map((name) => [name, root.querySelector(`#auth-${name}-error`)])
        );

        this.tabs.forEach((tab) => {
            tab.addEventListener('click', () => this.setMode(tab.dataset.mode));
        });
    }

    show() {
        this.root.hidden = false;
    }

    hide() {
        this.root.hidden = true;
    }

    getMode() {
        return this.#mode;
    }

    setMode(mode) {
        this.#mode = mode;
        const texts = MODE_TEXTS[mode];
        this.title.textContent = texts.title;
        this.lead.textContent = texts.lead;
        this.submitButton.textContent = texts.submit;
        this.inputs.password.autocomplete = texts.passwordAutocomplete;
        this.confirmationField.hidden = mode !== AuthMode.REGISTER;
        this.tabs.forEach((tab) => {
            const isActive = tab.dataset.mode === mode;
            tab.setAttribute('aria-selected', String(isActive));
            tab.tabIndex = isActive ? 0 : -1;
            if (isActive) {
                this.form.setAttribute('aria-labelledby', tab.id);
            }
        });
        this.clearMessages();
    }

    onSubmit(handler) {
        this.form.addEventListener('submit', (event) => {
            event.preventDefault();
            handler({
                mode: this.#mode,
                username: this.inputs.username.value,
                password: this.inputs.password.value,
                confirmation: this.inputs.confirmation.value
            });
        });
    }

    showFieldErrors(errors) {
        FIELD_NAMES.forEach((name) => {
            const message = errors[name] ?? '';
            this.errors[name].textContent = message;
            this.inputs[name].setAttribute('aria-invalid', String(message !== ''));
        });
        const firstInvalid = FIELD_NAMES.find((name) => errors[name]);
        if (firstInvalid) {
            this.inputs[firstInvalid].focus();
        }
    }

    showFormError(message) {
        this.formError.textContent = message;
    }

    showNotice(message) {
        this.notice.textContent = message;
        this.notice.hidden = false;
        this.inputs.username.focus();
    }

    clearMessages() {
        this.showFieldErrors({});
        this.formError.textContent = '';
        this.notice.textContent = '';
        this.notice.hidden = true;
    }

    setBusy(isBusy) {
        this.submitButton.disabled = isBusy;
        this.submitButton.setAttribute('aria-busy', String(isBusy));
        Object.values(this.inputs).forEach((input) => {
            input.disabled = isBusy;
        });
    }

    reset() {
        this.form.reset();
        this.setMode(AuthMode.LOGIN);
    }
}
