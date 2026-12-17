import { AuthMode, ErrorContext } from '../config.js';
import { describeError } from '../errors.js';
import { validateLoginForm, validateRegistrationForm } from '../validation.js';

export class AuthController {
    constructor({ view, api, storage, onAuthenticated }) {
        this.view = view;
        this.api = api;
        this.storage = storage;
        this.onAuthenticated = onAuthenticated;
    }

    bind() {
        this.view.onSubmit((values) => this.submit(values));
    }

    async submit({ mode, username, password, confirmation }) {
        this.view.clearMessages();

        const isRegistration = mode === AuthMode.REGISTER;
        const errors = isRegistration
            ? validateRegistrationForm({ username, password, confirmation })
            : validateLoginForm({ username, password });
        if (Object.keys(errors).length > 0) {
            this.view.showFieldErrors(errors);
            return;
        }

        const normalizedUsername = username.trim().toLowerCase();
        this.view.setBusy(true);
        try {
            if (isRegistration) {
                await this.api.register(normalizedUsername, password);
            }
            const token = await this.api.login(normalizedUsername, password);
            this.storage.setToken(token);
            this.storage.setUsername(normalizedUsername);
            this.view.reset();
            this.onAuthenticated();
        } catch (error) {
            const context = isRegistration ? ErrorContext.REGISTER : ErrorContext.LOGIN;
            this.view.showFormError(describeError(error, context));
        } finally {
            this.view.setBusy(false);
        }
    }
}
