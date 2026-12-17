const CODE_INDENT = '  ';

function createTextLine(text) {
    const line = document.createElement('p');
    line.className = 'message__line';
    line.textContent = text;
    return line;
}

function createCodeBlock(lines) {
    const pre = document.createElement('pre');
    pre.className = 'message__code';
    const code = document.createElement('code');
    code.textContent = lines.map((line) => line.slice(CODE_INDENT.length)).join('\n');
    pre.append(code);
    return pre;
}

export function buildMessageBody(text) {
    const fragment = document.createDocumentFragment();
    let codeLines = [];

    const flushCode = () => {
        if (codeLines.length > 0) {
            fragment.append(createCodeBlock(codeLines));
            codeLines = [];
        }
    };

    for (const line of text.split('\n')) {
        if (line.startsWith(CODE_INDENT)) {
            codeLines.push(line);
        } else {
            flushCode();
            fragment.append(createTextLine(line));
        }
    }
    flushCode();

    return fragment;
}
