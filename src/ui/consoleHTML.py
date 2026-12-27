"""Embedded console panel ported from the Windows UI."""

content = r"""
<section class="console-panel" id="consolePanel" aria-label="Console" hidden>
    <div class="console-resizer" id="consoleResizer" role="separator" aria-orientation="horizontal" aria-label="Resize console" aria-valuenow="204" aria-valuemin="110" tabindex="0" title="Drag to resize console"></div>
    <div class="console-header">
        <div class="console-title-group">
            <svg aria-hidden="true" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><rect x="3" y="4" width="18" height="16" rx="2"/><path d="m7 9 3 3-3 3"/><path d="M13 15h4"/></svg>
            <strong id="consoleTitle">Console</strong>
            <span class="console-meta" id="consoleMeta">0 lines</span>
        </div>
        <div class="console-search">
            <svg class="console-search-icon" aria-hidden="true" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><circle cx="11" cy="11" r="8"/><path d="m21 21-4.3-4.3"/></svg>
            <input id="consoleFilter" type="text" aria-label="Filter console output" placeholder="Filter output" autocomplete="off" spellcheck="false">
            <button type="button" id="consoleSearchClear" class="console-search-clear" aria-label="Clear filter" data-tooltip="Clear filter" hidden><svg aria-hidden="true" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round"><path d="M6 6l12 12M6 18 18 6"/></svg></button>
        </div>
        <div class="console-level" id="consoleLevelDropdown">
            <button type="button" class="console-level-trigger" id="consoleLevelTrigger" aria-haspopup="listbox" aria-expanded="false" aria-label="Filter by severity">
                <span class="console-level-label" id="consoleLevelTriggerLabel">All</span>
                <span class="console-count" id="consoleLevelTriggerCount">0</span>
                <svg aria-hidden="true" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="m6 9 6 6 6-6"/></svg>
            </button>
            <div class="console-level-menu" id="consoleLevelMenu" role="listbox" aria-label="Severity filter" hidden>
                <button type="button" class="console-level-option" role="option" data-filter="all" aria-selected="true"><span>All</span><span class="console-count" data-count="all">0</span></button>
                <button type="button" class="console-level-option" role="option" data-filter="warning" aria-selected="false"><span>Warnings</span><span class="console-count" data-count="warning">0</span></button>
                <button type="button" class="console-level-option" role="option" data-filter="error" aria-selected="false"><span>Errors</span><span class="console-count" data-count="error">0</span></button>
            </div>
        </div>
        <span class="console-divider" aria-hidden="true"></span>
        <div class="console-actions">
            <button type="button" class="console-icon-button" id="consoleClearButton" aria-label="Clear console" title="Clear console"><svg draggable="false" aria-hidden="true" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="m7 21-4.3-4.3c-1-1-1-2.5 0-3.4l9.6-9.6c1-1 2.5-1 3.4 0l5.6 5.6c1 1 1 2.5 0 3.4L13 21"/><path d="M22 21H7"/><path d="m5 11 9 9"/></svg></button>
            <button type="button" class="console-icon-button" id="consoleCopyButton" aria-label="Copy console output" title="Copy visible output"><svg class="icon-copy" draggable="false" aria-hidden="true" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><rect x="9" y="9" width="13" height="13" rx="2"/><path d="M5 15H4a2 2 0 0 1-2-2V4a2 2 0 0 1 2-2h9a2 2 0 0 1 2 2v1"/></svg><svg class="icon-check" draggable="false" aria-hidden="true" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"><path d="m5 12 4.5 4.5L19 7"/></svg></button>
        </div>
    </div>
    <div class="console-output-wrap">
        <div class="console-output" id="consoleOutput" role="log"></div>
        <button type="button" class="console-jump" id="consoleJump" hidden>Jump to latest <svg aria-hidden="true" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M12 5v14M5 12l7 7 7-7"/></svg></button>
    </div>
    <form id="consoleInputForm" hidden>
        <span class="console-input-prompt" aria-hidden="true">&gt;</span>
        <input id="consoleInput" type="text" aria-label="Console input" placeholder="Type a response and press Enter" autocomplete="off" spellcheck="false">
        <button type="submit" class="console-send" id="consoleInputSubmit">Send</button>
    </form>
</section>
"""

styles = r"""
/* Embedded console */
.console-panel {
    position: relative;
    z-index: 2;
    display: flex;
    flex-direction: column;
    flex: 0 0 auto;
    height: 204px;
    min-height: 110px;
    max-height: calc(100% - 180px);
    background: var(--console, var(--editor, #242424));
    border-top: 1px solid color-mix(in srgb, var(--text, #e2e2e2) 10%, transparent);
    color: var(--text, #e2e2e2);
    font: 400 12px/1.5 Inter, system-ui, sans-serif;
}
.console-panel[hidden] { display: none; }
body.console-resizing, body.console-resizing * {
    cursor: ns-resize !important;
    user-select: none !important;
}
.console-resizer {
    position: absolute;
    top: -3px;
    left: 0;
    right: 0;
    height: 7px;
    z-index: 6;
    cursor: ns-resize;
    touch-action: none;
}
.console-resizer::after {
    content: "";
    position: absolute;
    left: 50%;
    top: 3px;
    width: 34px;
    height: 2px;
    transform: translateX(-50%);
    border-radius: 2px;
    background: color-mix(in srgb, var(--text, #e2e2e2) 34%, transparent);
    opacity: 0;
    transition: opacity .12s ease, width .12s ease;
}
.console-resizer:hover::after,
.console-resizer:focus-visible::after,
.console-panel.resizing .console-resizer::after { opacity: 1; width: 52px; }
.console-resizer:focus-visible { outline: none; }

.console-header {
    display: flex;
    align-items: center;
    flex: none;
    gap: 6px;
    height: 34px;
    padding: 0 6px 0 12px;
    box-sizing: border-box;
    background: var(--editor, #242424);
    border-bottom: 1px solid color-mix(in srgb, var(--text, #e2e2e2) 7%, transparent);
    user-select: none;
}
.console-title-group {
    display: flex;
    align-items: center;
    gap: 7px;
    flex: 0 1 auto;
    min-width: 0;
}
.console-title-group > svg {
    width: 13px;
    height: 13px;
    flex: none;
    color: var(--muted, #b6b6b6);
    opacity: .7;
}
.console-title-group strong {
    min-width: 0;
    overflow: hidden;
    text-overflow: ellipsis;
    white-space: nowrap;
    font-size: 12px;
    font-weight: 600;
    line-height: 1;
    letter-spacing: -.15px;
}
.console-meta {
    flex: none;
    padding-left: 8px;
    border-left: 1px solid color-mix(in srgb, var(--text, #e2e2e2) 12%, transparent);
    color: var(--muted, #b6b6b6);
    font: 500 10.5px/1 Inter, system-ui, sans-serif;
    letter-spacing: .01em;
    opacity: .7;
    white-space: nowrap;
    font-variant-numeric: tabular-nums;
}

.console-search {
    display: flex;
    align-items: center;
    flex: 0 1 190px;
    min-width: 56px;
    height: 24px;
    gap: 5px;
    margin-left: auto;
    padding: 0 3px 0 7px;
    border: 1px solid transparent;
    border-radius: 4px;
    background: color-mix(in srgb, var(--text, #e2e2e2) 4%, transparent);
    transition: border-color .12s ease, background-color .12s ease;
}
.console-search:hover { background: color-mix(in srgb, var(--text, #e2e2e2) 5.5%, transparent); }
.console-search:focus-within {
    border-color: color-mix(in srgb, var(--text, #e2e2e2) 16%, transparent);
    background: color-mix(in srgb, var(--text, #e2e2e2) 6%, transparent);
}
.console-search-icon {
    width: 11px;
    height: 11px;
    flex: none;
    color: var(--muted, #b6b6b6);
    opacity: .6;
}
.console-search input {
    min-width: 0;
    width: 100%;
    height: 22px;
    padding: 0;
    border: none;
    outline: none;
    background: transparent;
    color: var(--text, #e2e2e2);
    font: 400 11.5px Inter, system-ui, sans-serif;
}
.console-search input::placeholder { color: var(--muted, #b6b6b6); opacity: .65; }
.console-search-clear {
    display: grid;
    place-items: center;
    flex: none;
    width: 18px;
    height: 18px;
    padding: 0;
    border: none;
    border-radius: 3px;
    background: transparent;
    color: var(--muted, #b6b6b6);
    cursor: pointer;
}
.console-search-clear[hidden] { display: none; }
.console-search-clear svg { width: 9px; height: 9px; }
.console-search-clear:hover { background: color-mix(in srgb, var(--text, #e2e2e2) 10%, transparent); color: var(--text, #e2e2e2); }

.console-level { position: relative; flex: none; }
.console-level-trigger {
    display: inline-flex;
    align-items: center;
    gap: 5px;
    height: 24px;
    padding: 0 4px 0 7px;
    border: 1px solid transparent;
    border-radius: 4px;
    background: transparent;
    color: var(--muted, #b6b6b6);
    font: 500 11.5px Inter, system-ui, sans-serif;
    cursor: pointer;
    transition: background-color .12s ease, color .12s ease, border-color .12s ease;
}
.console-level-trigger:hover,
.console-level-trigger[aria-expanded="true"] {
    background: color-mix(in srgb, var(--text, #e2e2e2) 6%, transparent);
    color: var(--text, #e2e2e2);
}
.console-level-trigger[aria-expanded="true"] { border-color: color-mix(in srgb, var(--text, #e2e2e2) 10%, transparent); }
.console-level-trigger[data-level="warning"] .console-level-label { color: var(--warning, #e3bd82); }
.console-level-trigger[data-level="error"] .console-level-label { color: var(--error, #e58f8f); }
.console-level-label { white-space: nowrap; }
.console-level-trigger svg {
    width: 10px;
    height: 10px;
    flex: none;
    color: var(--muted, #b6b6b6);
    opacity: .8;
    transition: transform .12s ease;
}
.console-level-trigger[aria-expanded="true"] svg { transform: rotate(180deg); }
.console-level-menu {
    position: absolute;
    top: calc(100% + 5px);
    right: 0;
    z-index: 40;
    display: flex;
    flex-direction: column;
    gap: 1px;
    width: 164px;
    padding: 4px;
    border: 1px solid color-mix(in srgb, var(--text, #e2e2e2) 15%, transparent);
    border-radius: 5px;
    background: var(--popup, var(--editor, #242424));
    box-shadow: 0 8px 24px #0005;
}
.console-level-menu[hidden] { display: none; }
.console-level-option {
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 8px;
    width: 100%;
    height: 26px;
    padding: 0 8px;
    border: none;
    border-radius: 3px;
    background: transparent;
    color: var(--muted, #b6b6b6);
    font: 500 11.5px Inter, system-ui, sans-serif;
    text-align: left;
    cursor: pointer;
}
.console-level-option:hover,
.console-level-option:focus-visible,
.console-level-option[aria-selected="true"] {
    background: color-mix(in srgb, var(--text, #e2e2e2) 8%, transparent);
    color: var(--text, #e2e2e2);
}
.console-count {
    min-width: 16px;
    padding: 1px 4px;
    border-radius: 3px;
    background: color-mix(in srgb, var(--text, #e2e2e2) 7%, transparent);
    color: var(--muted, #b6b6b6);
    font: 500 10px Inter, system-ui, sans-serif;
    text-align: center;
    font-variant-numeric: tabular-nums;
}
.console-count[hidden] { display: none; }
.console-level-option[data-filter="warning"][data-nonzero="true"] .console-count { color: var(--warning, #e3bd82); }
.console-level-option[data-filter="error"][data-nonzero="true"] .console-count { color: var(--error, #e58f8f); }

.console-divider {
    flex: none;
    width: 1px;
    height: 14px;
    margin: 0 2px;
    background: color-mix(in srgb, var(--text, #e2e2e2) 10%, transparent);
}
.console-actions {
    display: flex;
    align-items: center;
    gap: 1px;
    flex: none;
}
.console-icon-button {
    display: grid;
    place-items: center;
    flex: none;
    width: 26px;
    height: 26px;
    padding: 0;
    border: none;
    border-radius: 4px;
    background: transparent;
    color: var(--muted, #b6b6b6);
    cursor: pointer;
    transition: background-color .12s ease, color .12s ease;
}
.console-icon-button svg { width: 13px; height: 13px; }
.console-icon-button:hover { background: color-mix(in srgb, var(--text, #e2e2e2) 7%, transparent); color: var(--text, #e2e2e2); }
.console-icon-button:active { background: color-mix(in srgb, var(--text, #e2e2e2) 11%, transparent); }
#consoleCopyButton.copied { color: var(--success, #93c9a3); }
#consoleCopyButton.failed { color: var(--error, #e58f8f); }
#consoleCopyButton .icon-check { display: none; }
#consoleCopyButton.copied .icon-copy,
#consoleCopyButton.failed .icon-copy { display: none; }
#consoleCopyButton.copied .icon-check,
#consoleCopyButton.failed .icon-check { display: block; }
.console-icon-button:focus-visible,
.console-level-trigger:focus-visible,
.console-level-option:focus-visible,
.console-search-clear:focus-visible,
.console-jump:focus-visible,
.console-send:focus-visible {
    outline: 2px solid var(--text, #e2e2e2);
    outline-offset: 1px;
}

.console-output-wrap {
    position: relative;
    display: flex;
    flex: 1;
    min-height: 0;
    overflow: hidden;
    background: var(--console, var(--editor, #242424));
}
.console-output {
    flex: 1;
    min-height: 0;
    overflow: auto;
    padding: 6px 0;
    scrollbar-width: thin;
    scrollbar-color: color-mix(in srgb, var(--muted, #b6b6b6) 34%, transparent) transparent;
    overscroll-behavior: contain;
}
.console-output::-webkit-scrollbar { width: 8px; height: 8px; }
.console-output::-webkit-scrollbar-thumb {
    border: 2px solid transparent;
    border-radius: 4px;
    background: color-mix(in srgb, var(--muted, #b6b6b6) 34%, transparent);
    background-clip: content-box;
}
.console-output::-webkit-scrollbar-thumb:hover { background: color-mix(in srgb, var(--muted, #b6b6b6) 56%, transparent); background-clip: content-box; }

.console-log-row {
    display: grid;
    grid-template-columns: 42px 4px minmax(0, 1fr);
    column-gap: 8px;
    align-items: start;
    padding: 2px 12px;
    font: 12px/1.65 "Cascadia Mono", Consolas, monospace;
}
.console-log-row[hidden] { display: none; }
.console-log-row:hover { background: color-mix(in srgb, var(--text, #e2e2e2) 3.5%, transparent); }
.console-log-time {
    padding-top: 1px;
    color: var(--muted, #b6b6b6);
    font-size: 10.5px;
    line-height: 1.65;
    text-align: right;
    font-variant-numeric: tabular-nums;
    opacity: .5;
    user-select: none;
    white-space: nowrap;
}
.console-log-mark {
    width: 4px;
    height: 4px;
    margin-top: 8px;
    justify-self: center;
    border-radius: 50%;
    background: transparent;
}
.console-log-message {
    min-width: 0;
    color: var(--text, #e2e2e2);
    white-space: pre-wrap;
    overflow-wrap: anywhere;
}
.console-log-row.info .console-log-mark { background: var(--muted, #b6b6b6); opacity: .75; }
.console-log-row.info .console-log-message { color: color-mix(in srgb, var(--text, #e2e2e2) 84%, var(--muted, #b6b6b6)); }
.console-log-row.warning { background: color-mix(in srgb, var(--warning, #e3bd82) 4.5%, transparent); }
.console-log-row.warning:hover { background: color-mix(in srgb, var(--warning, #e3bd82) 8%, transparent); }
.console-log-row.warning .console-log-mark { background: var(--warning, #e3bd82); }
.console-log-row.warning .console-log-message { color: var(--warning, #e3bd82); }
.console-log-row.error { background: color-mix(in srgb, var(--error, #e58f8f) 5.5%, transparent); }
.console-log-row.error:hover { background: color-mix(in srgb, var(--error, #e58f8f) 9%, transparent); }
.console-log-row.error .console-log-mark { background: var(--error, #e58f8f); }
.console-log-row.error .console-log-message { color: var(--error, #e58f8f); }

.console-jump {
    position: absolute;
    right: 12px;
    bottom: 10px;
    display: inline-flex;
    align-items: center;
    gap: 5px;
    height: 25px;
    padding: 0 9px;
    border: 1px solid color-mix(in srgb, var(--text, #e2e2e2) 15%, transparent);
    border-radius: 4px;
    background: var(--popup, var(--editor, #242424));
    color: var(--text, #e2e2e2);
    box-shadow: 0 4px 14px #0004;
    font: 500 11px Inter, system-ui, sans-serif;
    cursor: pointer;
    transition: background-color .12s ease, border-color .12s ease;
}
.console-jump[hidden] { display: none; }
.console-jump:hover {
    background: color-mix(in srgb, var(--text, #e2e2e2) 6%, var(--popup, var(--editor, #242424)));
    border-color: color-mix(in srgb, var(--text, #e2e2e2) 22%, transparent);
}
.console-jump svg { width: 11px; height: 11px; }

#consoleInputForm {
    display: flex;
    align-items: center;
    flex: none;
    gap: 8px;
    padding: 7px 10px;
    background: var(--editor, #242424);
    border-top: 1px solid color-mix(in srgb, var(--text, #e2e2e2) 7%, transparent);
}
#consoleInputForm[hidden] { display: none; }
.console-input-prompt {
    padding: 0 1px 0 2px;
    color: var(--accent, #cfa77e);
    font: 600 12px "Cascadia Mono", Consolas, monospace;
    user-select: none;
}
#consoleInput {
    flex: 1;
    min-width: 0;
    height: 28px;
    padding: 0 9px;
    box-sizing: border-box;
    color: var(--text, #e2e2e2);
    background: color-mix(in srgb, var(--text, #e2e2e2) 4%, var(--console, #242424));
    border: 1px solid color-mix(in srgb, var(--text, #e2e2e2) 10%, transparent);
    border-radius: 4px;
    outline: none;
    font: 12px/1.5 "Cascadia Mono", Consolas, monospace;
    transition: border-color .12s ease, background-color .12s ease;
}
#consoleInput::placeholder { color: var(--muted, #b6b6b6); opacity: .65; }
#consoleInput:focus {
    border-color: color-mix(in srgb, var(--text, #e2e2e2) 22%, transparent);
    background: color-mix(in srgb, var(--text, #e2e2e2) 5%, var(--console, #242424));
}
.console-send {
    display: inline-flex;
    align-items: center;
    justify-content: center;
    flex: none;
    height: 28px;
    padding: 0 12px;
    border: 1px solid color-mix(in srgb, var(--accent, #cfa77e) 32%, transparent);
    border-radius: 4px;
    background: color-mix(in srgb, var(--accent, #cfa77e) 14%, var(--editor, #242424));
    color: var(--text, #e2e2e2);
    font: 600 11.5px Inter, system-ui, sans-serif;
    cursor: pointer;
    transition: background-color .12s ease, border-color .12s ease;
}
.console-send:hover:not(:disabled) {
    background: color-mix(in srgb, var(--accent, #cfa77e) 24%, var(--editor, #242424));
    border-color: color-mix(in srgb, var(--accent, #cfa77e) 48%, transparent);
}
.console-send:active:not(:disabled) { background: color-mix(in srgb, var(--accent, #cfa77e) 30%, var(--editor, #242424)); }
.console-send:disabled { opacity: .45; cursor: default; }

@media (max-width: 720px) {
    .console-title-group > svg,
    .console-meta,
    .console-divider { display: none; }
    .console-header { gap: 4px; padding-left: 10px; }
    .console-search { flex: 1 1 70px; max-width: none; }
}
@media (max-width: 560px) {
    .console-log-row { grid-template-columns: 4px minmax(0, 1fr); padding: 2px 10px; }
    .console-log-time { display: none; }
}
@media (prefers-reduced-motion: reduce) {
    .console-search, .console-search-clear, .console-level-trigger, .console-level-trigger svg,
    .console-icon-button, .console-jump, #consoleInput, .console-send, .console-resizer::after { transition: none; }
}
"""

script = r"""
/* Embedded console */
const consoleController = (() => {
    const panel = document.getElementById('consolePanel');
    if (!panel) return null;
    const titleElement = document.getElementById('consoleTitle');
    const metaElement = document.getElementById('consoleMeta');
    const consoleToggle = document.getElementById('consoleToggle');
    const resizer = document.getElementById('consoleResizer');
    const clearButton = document.getElementById('consoleClearButton');
    const copyButton = document.getElementById('consoleCopyButton');
    const output = document.getElementById('consoleOutput');
    const jumpButton = document.getElementById('consoleJump');
    const searchInput = document.getElementById('consoleFilter');
    const searchClear = document.getElementById('consoleSearchClear');
    const levelDropdown = document.getElementById('consoleLevelDropdown');
    const levelTrigger = document.getElementById('consoleLevelTrigger');
    const levelTriggerLabel = document.getElementById('consoleLevelTriggerLabel');
    const levelTriggerCount = document.getElementById('consoleLevelTriggerCount');
    const levelMenu = document.getElementById('consoleLevelMenu');
    const filterOptions = Array.from(levelMenu.querySelectorAll('.console-level-option'));
    const inputForm = document.getElementById('consoleInputForm');
    const inputField = document.getElementById('consoleInput');
    const inputSubmit = document.getElementById('consoleInputSubmit');
    const toolbarButton = document.getElementById('console');
    const levelLabels = { all: 'All', warning: 'Warnings', error: 'Errors' };
    const messageTypeMapping = {
        'Enum.MessageType.MessageOutput': 'message',
        'Enum.MessageType.MessageInfo': 'info',
        'Enum.MessageType.MessageError': 'error',
        'Enum.MessageType.MessageWarning': 'warning'
    };
    const CLOSE_MARGIN = 28;
    const CONSOLE_MIN_HEIGHT = 110;
    const CONSOLE_DEFAULT_HEIGHT = 204;
    const CONSOLE_EDITOR_RESERVE = 180;
    const consoleReduceMotion = window.matchMedia('(prefers-reduced-motion: reduce)');
    let activeLevel = 'all';
    let copyResetTimer = 0;
    let updateQueued = false;
    let inputRequest = null;
    let checkingInput = false;

    function isNearBottom() {
        return output.scrollHeight - output.scrollTop - output.clientHeight <= CLOSE_MARGIN;
    }
    function scrollToLatest(behavior) {
        output.scrollTo({
            top: output.scrollHeight,
            behavior: behavior || (consoleReduceMotion.matches ? 'auto' : 'smooth')
        });
    }
    function updateJump() {
        const canScroll = output.scrollHeight > output.clientHeight + 1;
        jumpButton.hidden = !canScroll || isNearBottom();
    }
    function rowType(row) {
        const type = row.dataset.type;
        if (type) return type;
        if (row.classList.contains('error')) return 'error';
        if (row.classList.contains('warning')) return 'warning';
        if (row.classList.contains('info')) return 'info';
        return 'message';
    }
    function matchesFilters(row) {
        if (activeLevel === 'warning' && rowType(row) !== 'warning') return false;
        if (activeLevel === 'error' && rowType(row) !== 'error') return false;
        const query = searchInput.value.trim().toLowerCase();
        if (query && !(row.dataset.search || '').includes(query)) return false;
        return true;
    }
    function applyFilters() {
        const rows = Array.from(output.children);
        let warnings = 0;
        let errors = 0;
        for (const row of rows) {
            const type = rowType(row);
            if (type === 'warning') warnings += 1;
            if (type === 'error') errors += 1;
            row.hidden = !matchesFilters(row);
        }
        const total = rows.length;
        const counts = { all: total, warning: warnings, error: errors };
        for (const option of filterOptions) {
            const key = option.dataset.filter;
            const badge = option.querySelector('.console-count');
            if (badge) badge.textContent = String(counts[key] || 0);
            option.dataset.nonzero = String((counts[key] || 0) > 0);
            option.setAttribute('aria-selected', String(key === activeLevel));
        }
        levelTriggerLabel.textContent = levelLabels[activeLevel];
        const activeCount = counts[activeLevel] || 0;
        levelTriggerCount.textContent = String(activeCount);
        levelTriggerCount.hidden = activeCount === 0;
        levelTrigger.dataset.level = activeLevel;
        if (metaElement) {
            if (total === 0) metaElement.textContent = '0 lines';
            else if (activeLevel === 'all') metaElement.textContent = total === 1 ? '1 line' : total + ' lines';
            else metaElement.textContent = activeCount + ' of ' + total;
        }
        searchClear.hidden = searchInput.value === '';
        updateJump();
    }
    function scheduleUpdate() {
        if (updateQueued) return;
        updateQueued = true;
        requestAnimationFrame(() => {
            updateQueued = false;
            applyFilters();
        });
    }

    const observer = new MutationObserver(scheduleUpdate);
    observer.observe(output, { childList: true });

    searchInput.addEventListener('input', () => {
        applyFilters();
        if (isNearBottom()) scrollToLatest('auto');
    });
    searchInput.addEventListener('keydown', event => {
        if (event.key === 'Escape') {
            if (searchInput.value) {
                searchInput.value = '';
                applyFilters();
            } else {
                searchInput.blur();
            }
            event.stopPropagation();
        }
    });
    searchClear.addEventListener('click', () => {
        searchInput.value = '';
        applyFilters();
        searchInput.focus();
    });

    function setLevelMenu(open, focusSelected = false) {
        levelMenu.hidden = !open;
        levelTrigger.setAttribute('aria-expanded', String(open));
        if (open && focusSelected) {
            const selected = filterOptions.find(option => option.dataset.filter === activeLevel);
            (selected || filterOptions[0]).focus();
        }
    }
    levelTrigger.addEventListener('click', () => setLevelMenu(levelMenu.hidden, true));
    levelTrigger.addEventListener('keydown', event => {
        if (event.key === 'ArrowDown' || event.key === 'ArrowUp') {
            event.preventDefault();
            setLevelMenu(true, true);
        }
    });
    filterOptions.forEach(option => {
        option.addEventListener('click', () => {
            activeLevel = option.dataset.filter;
            setLevelMenu(false);
            levelTrigger.focus();
            applyFilters();
            if (isNearBottom()) scrollToLatest('auto');
        });
    });
    levelMenu.addEventListener('keydown', event => {
        if (event.key === 'Escape') {
            event.preventDefault();
            event.stopPropagation();
            setLevelMenu(false);
            levelTrigger.focus();
            return;
        }
        if (event.key !== 'ArrowDown' && event.key !== 'ArrowUp') return;
        event.preventDefault();
        const index = filterOptions.indexOf(document.activeElement);
        const step = event.key === 'ArrowDown' ? 1 : -1;
        const next = (index + step + filterOptions.length) % filterOptions.length;
        filterOptions[next].focus();
    });
    document.addEventListener('pointerdown', event => {
        if (!levelDropdown.contains(event.target)) setLevelMenu(false);
    });
    panel.addEventListener('keydown', event => {
        if (!(event.ctrlKey || event.metaKey) || event.altKey || event.key.toLowerCase() !== 'f') return;
        if (event.target === inputField) return;
        event.preventDefault();
        event.stopPropagation();
        searchInput.focus();
        searchInput.select();
    });
    output.addEventListener('scroll', updateJump, { passive: true });
    jumpButton.addEventListener('click', () => scrollToLatest());

    setInterval(async () => {
        if (panel.hidden || document.hidden || checkingInput || !window.pywebview || !window.pywebview.api) return;
        checkingInput = true;
        try {
            const id = await window.pywebview.api.ConsoleInputPending();
            inputForm.hidden = !id;
            if (id !== inputRequest) {
                inputRequest = id;
                inputField.value = '';
                if (id && !panel.hidden) {
                    inputField.focus();
                    scrollToLatest('auto');
                }
            }
        } catch (error) {
            inputForm.hidden = true;
        } finally {
            checkingInput = false;
        }
    }, 100);
    inputForm.addEventListener('submit', async event => {
        event.preventDefault();
        if (!inputRequest || inputField.disabled) return;
        inputField.disabled = true;
        if (inputSubmit) inputSubmit.disabled = true;
        try {
            if (await window.pywebview.api.ConsoleInputSubmit(inputRequest, inputField.value)) {
                inputField.value = '';
                inputForm.hidden = true;
                inputRequest = null;
            }
        } catch (error) {
        } finally {
            inputField.disabled = false;
            if (inputSubmit) inputSubmit.disabled = false;
        }
    });

    function syncVisibilityState(open) {
        if (toolbarButton) toolbarButton.setAttribute('aria-expanded', String(open));
        if (!consoleToggle) return;
        consoleToggle.setAttribute('data-enabled', String(open));
        consoleToggle.setAttribute('aria-pressed', String(open));
        consoleToggle.classList.toggle('on', open);
    }
    function setVisible(open, syncBackend = false) {
        const next = Boolean(open);
        if (panel.hidden === !next) {
            syncVisibilityState(next);
        } else {
            panel.hidden = !next;
            syncVisibilityState(next);
            if (next) {
                applyFilters();
                scrollToLatest('auto');
                if (!inputForm.hidden) inputField.focus();
                requestAnimationFrame(() => {
                    layoutActiveEditor();
                    scrollToLatest('auto');
                });
            } else {
                setLevelMenu(false);
                layoutActiveEditor();
                if (panel.contains(document.activeElement) && typeof document.activeElement.blur === 'function') {
                    document.activeElement.blur();
                }
            }
        }
        if (syncBackend && window.pywebview && window.pywebview.api && pywebview.api.SetConsoleVisible) {
            try {
                const result = pywebview.api.SetConsoleVisible(next);
                if (result && typeof result.catch === 'function') result.catch(() => {});
            } catch (error) {}
        }
    }
    function setTitle(title) {
        if (titleElement) titleElement.textContent = String(title ?? 'Console');
    }
    function clear() {
        output.innerHTML = '';
        output.scrollTop = 0;
        applyFilters();
    }
    function consolePrintMessages(messages) {
        if (!Array.isArray(messages) || !messages.length) return;
        const nearBottom = isNearBottom();
        const fragment = document.createDocumentFragment();
        for (const entry of messages) {
            if (!Array.isArray(entry)) continue;
            const message = entry[0];
            const type = entry[1] || 'Enum.MessageType.MessageOutput';
            const kind = messageTypeMapping[type] || 'message';
            const now = new Date();
            const hours = now.getHours().toString().padStart(2, '0');
            const minutes = now.getMinutes().toString().padStart(2, '0');
            const seconds = now.getSeconds().toString().padStart(2, '0');
            const row = document.createElement('div');
            row.className = 'console-log-row ' + kind;
            row.dataset.type = kind;
            const text = String(message);
            row.dataset.search = text.toLowerCase();
            const time = document.createElement('span');
            time.className = 'console-log-time';
            time.textContent = hours + ':' + minutes + ':' + seconds;
            const mark = document.createElement('span');
            mark.className = 'console-log-mark';
            mark.setAttribute('aria-hidden', 'true');
            const body = document.createElement('span');
            body.className = 'console-log-message';
            body.textContent = text;
            row.append(time, mark, body);
            fragment.appendChild(row);
        }
        if (!fragment.childNodes.length) return;
        output.appendChild(fragment);
        while (output.childElementCount > 2000) output.firstElementChild.remove();
        applyFilters();
        if (nearBottom) scrollToLatest('auto');
        else updateJump();
    }

    function consoleMaxHeight() {
        const workspace = panel.parentElement;
        const available = workspace ? workspace.clientHeight : window.innerHeight;
        return Math.max(CONSOLE_MIN_HEIGHT, available - CONSOLE_EDITOR_RESERVE);
    }
    function setConsoleHeight(height) {
        const next = Math.round(Math.min(Math.max(height, CONSOLE_MIN_HEIGHT), consoleMaxHeight()));
        panel.style.height = next + 'px';
        resizer.setAttribute('aria-valuenow', String(next));
    }
    let resizingConsole = false;
    let resizeStartY = 0;
    let resizeStartHeight = 0;
    resizer.addEventListener('pointerdown', event => {
        if (event.button !== 0) return;
        event.preventDefault();
        resizingConsole = true;
        resizeStartY = event.clientY;
        resizeStartHeight = panel.getBoundingClientRect().height;
        panel.classList.add('resizing');
        document.body.classList.add('console-resizing');
        if (resizer.setPointerCapture) resizer.setPointerCapture(event.pointerId);
    });
    resizer.addEventListener('pointermove', event => {
        if (!resizingConsole) return;
        setConsoleHeight(resizeStartHeight + (resizeStartY - event.clientY));
    });
    function finishConsoleResize(event) {
        if (!resizingConsole) return;
        resizingConsole = false;
        panel.classList.remove('resizing');
        document.body.classList.remove('console-resizing');
        if (event && resizer.hasPointerCapture && resizer.hasPointerCapture(event.pointerId)) {
            resizer.releasePointerCapture(event.pointerId);
        }
        layoutActiveEditor();
    }
    resizer.addEventListener('pointerup', finishConsoleResize);
    resizer.addEventListener('pointercancel', finishConsoleResize);
    resizer.addEventListener('lostpointercapture', () => {
        if (resizingConsole) finishConsoleResize(null);
    });
    resizer.addEventListener('dblclick', () => setConsoleHeight(CONSOLE_DEFAULT_HEIGHT));
    resizer.addEventListener('keydown', event => {
        let delta = null;
        if (event.key === 'ArrowUp') delta = 16;
        else if (event.key === 'ArrowDown') delta = -16;
        else if (event.key === 'Home') delta = CONSOLE_MIN_HEIGHT - panel.getBoundingClientRect().height;
        else if (event.key === 'End') delta = consoleMaxHeight() - panel.getBoundingClientRect().height;
        if (delta === null) return;
        event.preventDefault();
        setConsoleHeight(panel.getBoundingClientRect().height + delta);
    });
    window.addEventListener('resize', () => {
        const max = consoleMaxHeight();
        resizer.setAttribute('aria-valuemax', String(max));
        if (!panel.hidden && panel.getBoundingClientRect().height > max) setConsoleHeight(max);
    });

    function flashCopy(state, message) {
        if (!copyButton) return;
        clearTimeout(copyResetTimer);
        copyButton.classList.remove('copied', 'failed');
        if (state) copyButton.classList.add(state);
        copyButton.dataset.tooltip = message;
        copyResetTimer = setTimeout(() => {
            copyButton.classList.remove('copied', 'failed');
            copyButton.dataset.tooltip = 'Copy visible output';
        }, 1300);
    }
    clearButton.addEventListener('click', () => {
        clear();
        if (window.pywebview && window.pywebview.api && pywebview.api.ConsoleClear) {
            pywebview.api.ConsoleClear().catch(() => {});
        }
    });
    copyButton.addEventListener('click', async () => {
        const rows = Array.from(output.children).filter(row => !row.hidden);
        const text = rows.map(row => {
            const body = row.querySelector('.console-log-message');
            return body ? body.textContent : row.textContent;
        }).join('\n');
        if (!text) {
            flashCopy('failed', 'Nothing to copy');
            return;
        }
        let copied = false;
        if (navigator.clipboard && navigator.clipboard.writeText) {
            try {
                await navigator.clipboard.writeText(text);
                copied = true;
            } catch (error) {}
        }
        if (!copied) {
            const textarea = document.createElement('textarea');
            textarea.value = text;
            textarea.style.position = 'fixed';
            textarea.style.opacity = '0';
            document.body.appendChild(textarea);
            textarea.select();
            try {
                copied = document.execCommand('copy');
            } catch (error) {}
            document.body.removeChild(textarea);
        }
        flashCopy(copied ? 'copied' : 'failed', copied ? 'Copied' : 'Copy failed');
    });
    if (toolbarButton) {
        toolbarButton.addEventListener('click', () => setVisible(panel.hidden, true));
    }
    applyFilters();
    resizer.setAttribute('aria-valuemax', String(consoleMaxHeight()));
    return { setVisible, setTitle, consolePrintMessages, clear };
})();
window.setConsoleVisible = (open, syncBackend = false) => consoleController?.setVisible(open, syncBackend);
window.setConsoleTitle = title => consoleController?.setTitle(title);
window.consolePrintMessages = messages => consoleController?.consolePrintMessages(messages);
window.consoleClearOutput = () => consoleController?.clear();
"""
