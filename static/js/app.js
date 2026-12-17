import { authApi } from './api/authApi.js';
import { chatApi } from './api/chatApi.js';
import { AuthController } from './controllers/authController.js';
import { ChatController } from './controllers/chatController.js';
import { QUICK_TOPICS } from './data/quickTopics.js';
import { appStorage } from './storage.js';
import { ThemeController } from './theme.js';
import { AuthView } from './views/authView.js';
import { ChatView } from './views/chatView.js';
import { HeaderView } from './views/headerView.js';
import { TopicsView } from './views/topicsView.js';

const LOGIN_REQUIRED_NOTICE = 'Войдите или зарегистрируйтесь, чтобы задавать вопросы боту.';
const SESSION_EXPIRED_NOTICE = 'Вход устарел. Войдите снова.';

export class App {
    constructor(document) {
        this.theme = new ThemeController(document.querySelector('#theme-toggle'), appStorage);
        this.header = new HeaderView(document.querySelector('.topbar'));
        this.topics = new TopicsView(document.querySelector('.topics'));
        this.authView = new AuthView(document.querySelector('#auth-view'));
        this.chatView = new ChatView(document.querySelector('#chat-view'));

        this.authController = new AuthController({
            view: this.authView,
            api: authApi,
            storage: appStorage,
            onAuthenticated: () => this.showChat()
        });
        this.chatController = new ChatController({
            view: this.chatView,
            api: chatApi,
            storage: appStorage,
            onUnauthorized: () => this.logout(SESSION_EXPIRED_NOTICE)
        });
    }

    start() {
        this.theme.init();
        this.topics.render(QUICK_TOPICS, (query) => this.askTopic(query));
        this.header.onLogout(() => this.logout());
        this.authController.bind();
        this.chatController.bind();

        if (appStorage.getToken()) {
            this.showChat();
        } else {
            this.showAuth();
        }
    }

    showAuth(notice) {
        this.header.hideUser();
        this.chatView.hide();
        this.authView.show();
        if (notice) {
            this.authView.showNotice(notice);
        }
    }

    showChat() {
        this.authView.hide();
        this.header.showUser(appStorage.getUsername() ?? '');
        this.chatView.show();
        return this.chatController.open();
    }

    logout(notice) {
        appStorage.clearUserData();
        this.chatController.reset();
        this.showAuth(notice);
    }

    askTopic(query) {
        if (appStorage.getToken()) {
            this.chatController.send(query);
        } else {
            this.authView.showNotice(LOGIN_REQUIRED_NOTICE);
        }
    }
}
