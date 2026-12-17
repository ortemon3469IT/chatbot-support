import { Theme } from './config.js';

export class ThemeController {
    constructor(button, storage) {
        this.button = button;
        this.storage = storage;
    }

    init() {
        this.apply(this.#initialTheme());
        this.button.addEventListener('click', () => this.toggle());
    }

    toggle() {
        const next = this.#current() === Theme.DARK ? Theme.LIGHT : Theme.DARK;
        this.apply(next);
        this.storage.setTheme(next);
    }

    apply(theme) {
        document.documentElement.dataset.theme = theme;
        const isDark = theme === Theme.DARK;
        this.button.setAttribute('aria-pressed', String(isDark));
        this.button.setAttribute('aria-label', isDark ? 'Светлая тема' : 'Тёмная тема');
    }

    #current() {
        return document.documentElement.dataset.theme;
    }

    #initialTheme() {
        const saved = this.storage.getTheme();
        if (saved === Theme.DARK || saved === Theme.LIGHT) {
            return saved;
        }
        return window.matchMedia('(prefers-color-scheme: dark)').matches ? Theme.DARK : Theme.LIGHT;
    }
}
