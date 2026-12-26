"""Console panel embedded in the main editor in both layouts."""

content = r"""
<section id="consoleDock" aria-label="Console" hidden>
    <header>
        <strong>Console</strong>
        <input type="search" id="logFilter" aria-label="Filter console" placeholder="Filter console">
        <button type="button" id="copyLog">Copy</button>
        <button type="button" id="clearLog">Clear</button>
        <button type="button" id="closeLog" aria-label="Close console" title="Close console">{{lucide:x}}</button>
    </header>
    <div id="logOutput" role="log" aria-live="off" tabindex="0"></div>
</section>
"""

styles = """
        #consoleDock:not([hidden]) {
            display: flex;
            flex-direction: column;
            flex: 0 0 clamp(110px, 32%, 280px);
            min-height: 0;
            background: var(--console, #242424);
            color: var(--text, #e2e2e2);
            border-top: 1px solid var(--line, #454545);
        }
        #consoleDock header {
            display: flex;
            align-items: center;
            gap: 5px;
            padding: 6px 12px;
            font-size: 12px;
        }
        #consoleDock strong { margin-right: auto; }
        #consoleDock :is(button,input) {
            border: none;
            background: transparent;
            color: inherit;
            font: inherit;
            border-radius: 14px;
            padding: 5px 9px;
        }
        #consoleDock button { cursor: pointer; }
        #consoleDock button:hover { background: var(--hover, #454545); }
        #consoleDock #closeLog svg { display: block; }
        #consoleDock input { min-width: 0; width: min(40%, 220px); background: var(--button, #383838); }
        #consoleDock input::placeholder { color: var(--muted, #b6b6b6); }
        #logOutput {
            flex: 1;
            min-height: 0;
            overflow: auto;
            padding: 0 14px 8px;
            font: 12px/1.65 monospace;
            white-space: pre-wrap;
            overflow-wrap: anywhere;
        }
        #logOutput time { color: var(--muted, #b6b6b6); }
        #logOutput .error { color: var(--error, #ff7777); }
        #logOutput .warning { color: var(--warning, #ffc251); }
"""

script = r"""
        const dock = document.getElementById('consoleDock');
        const logOutput = document.getElementById('logOutput');
        const logFilter = document.getElementById('logFilter');
        const logTypes = {
            'Enum.MessageType.MessageError': 'error',
            'Enum.MessageType.MessageWarning': 'warning'
        };

        function toggleConsole(open) {
            dock.hidden = !open;
            consoleButton.setAttribute('aria-expanded', String(open));
            if (open) logOutput.scrollTop = logOutput.scrollHeight;
            else consoleButton.focus({preventScroll:true});
            layoutActiveEditor();
        }
        consoleButton.addEventListener('click', () => toggleConsole(dock.hidden));
        document.getElementById('closeLog').addEventListener('click', () => toggleConsole(false));
        document.getElementById('clearLog').addEventListener('click', () => logOutput.replaceChildren());
        document.getElementById('copyLog').addEventListener('click', async () => {
            const text = Array.from(logOutput.children).filter(line => !line.hidden)
                .map(line => line.lastChild.textContent).join('\n');
            if (!text) return;
            try {
                if (navigator.clipboard?.writeText) await navigator.clipboard.writeText(text);
                else {
                    const area = document.createElement('textarea');
                    area.value = text;
                    area.style.position = 'fixed';
                    area.style.opacity = '0';
                    document.body.appendChild(area);
                    try {
                        area.select();
                        if (!document.execCommand('copy')) throw Error('Copy unavailable');
                    } finally { area.remove(); }
                }
                notify('success', 'Console copied.');
            } catch { notify('error', 'Could not copy console output.'); }
        });
        function filterLine(line) {
            line.hidden = !!logFilter.value && !line.textContent.toLowerCase().includes(logFilter.value.toLowerCase());
        }
        logFilter.addEventListener('input', () => {
            for (const line of logOutput.children) filterLine(line);
        });

        function printMessages(messages) {
            const follow = !dock.hidden && logOutput.scrollHeight - logOutput.clientHeight - logOutput.scrollTop < 8;
            const fragment = document.createDocumentFragment();
            for (const [message, type] of messages) {
                const line = document.createElement('div');
                line.className = logTypes[type] || 'message';
                const stamp = document.createElement('time');
                stamp.textContent = '[' + new Date().toTimeString().slice(0, 8) + '] ';
                line.append(stamp, document.createTextNode(String(message)));
                filterLine(line);
                fragment.appendChild(line);
            }
            logOutput.appendChild(fragment);
            while (logOutput.childElementCount > 2000) logOutput.firstElementChild.remove();
            if (follow) logOutput.scrollTop = logOutput.scrollHeight;
        }
"""
