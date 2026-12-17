function createChip(item, onSelect) {
    const listItem = document.createElement('li');
    const button = document.createElement('button');
    button.type = 'button';
    button.className = 'chip';
    button.textContent = item.label;
    button.addEventListener('click', () => onSelect(item.query));
    listItem.append(button);
    return listItem;
}

function createGroup(group, onSelect) {
    const section = document.createElement('section');
    section.className = 'topics__group';

    const title = document.createElement('h3');
    title.className = 'topics__group-title';
    title.textContent = group.title;

    const list = document.createElement('ul');
    list.className = 'topics__items';
    list.append(...group.items.map((item) => createChip(item, onSelect)));

    section.append(title, list);
    return section;
}

export class TopicsView {
    constructor(root) {
        this.container = root.querySelector('#topics-list');
    }

    render(groups, onSelect) {
        this.container.replaceChildren(...groups.map((group) => createGroup(group, onSelect)));
    }
}
