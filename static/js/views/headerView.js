export class HeaderView {
    constructor(root) {
        this.userPanel = root.querySelector('#user-panel');
        this.userName = root.querySelector('#user-name');
        this.logoutButton = root.querySelector('#logout-button');
    }

    showUser(username) {
        this.userName.textContent = username;
        this.userPanel.hidden = false;
    }

    hideUser() {
        this.userName.textContent = '';
        this.userPanel.hidden = true;
    }

    onLogout(handler) {
        this.logoutButton.addEventListener('click', handler);
    }
}
