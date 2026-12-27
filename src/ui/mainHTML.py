if __package__:
    from . import consoleHTML, lucide_icons
else:
    import consoleHTML, lucide_icons

content=r"""

<!DOCTYPE html>
<html lang="en">
<head>
    <link rel="preconnect" href="https://fonts.googleapis.com">
    <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
    <link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;600;700&display=swap" rel="stylesheet" media="print" onload="this.media='all'">
    <meta charset="UTF-8">
    <title>BetterIncognito V3 BETA</title>
    <style id="originalStyles" media="not all">
        body, html {
            height: 100%;
            margin: 0;
            background-color: #242424;
            color-scheme: dark;
        }

        body {
            display: flex;
            flex-direction: row;
            background-color: #242424;
            color: #e2e2e2;
            font-family: "Inter", sans-serif;
            font-style: normal;
            font-weight: 300;
            overflow: hidden;
        }

        ::-webkit-scrollbar {
            width: 5px;
            height: 5px;
            margin-top: 4px;
        }

        ::-webkit-scrollbar-track {
            background: transparent;
            margin-top: 10px;
        }

        ::-webkit-scrollbar-thumb {
            background-color: #303030;
            border-radius: 5px;
        }

        ::-webkit-scrollbar-thumb:hover {
            background: #3b3b3b;
        }


        .left-container {
            position: relative;
            display: flex;
            flex-direction: column;
            background-color: #282828;
            width: 300px;
            height: 100%;
            border-right: 1px solid #3a3a3a;
            flex: none;
            overflow: hidden;
        }

        .bottom-left-container {
            flex: 1;
            min-height: 0;
            overflow-y: auto;
            margin-top: 8px;
            padding: 0 12px 10px;
            font-weight: 500;
        }

        .folder-section {
            margin-bottom: 6px;
        }

        .folder-section + .folder-section {
            border-top: 1px solid #343434;
            padding-top: 6px;
        }

        .folder-header {
            display: flex;
            align-items: center;
            height: 28px;
            padding: 0 8px;
            gap: 7px;
            border-radius: 5px;
            color: #b6b6b6;
            font-size: 11px;
            font-weight: 600;
            letter-spacing: 0.05em;
            text-transform: uppercase;
            cursor: pointer;
            user-select: none;
            transition: background-color 0.12s ease, color 0.12s ease;
        }

        .folder-header:hover {
            background-color: #2f2f2f;
            color: #ededed;
        }

        .folder-header > img, .folder-header > svg:first-child {
            width: 14px;
            height: 14px;
            flex: none;
            opacity: 0.65;
        }

        .folder-arrow {
            margin-left: auto;
            width: 13px;
            height: 13px;
            flex: none;
            opacity: 0.55;
            transition: transform 0.2s ease, opacity 0.12s ease;
        }

        .folder-header:hover .folder-arrow {
            opacity: 0.9;
        }

        .files-container-wrapper {
            position: relative;
            max-height: 170px;
            overflow: hidden;
            overflow-y: auto;
            padding: 2px 0 4px;
        }

        .files-container {
            overflow: visible;
            margin-top: 0;
        }

        .file-wrapper {
            width: 100%;
            border-radius: 5px;
            transition: background-color 0.12s ease;
        }

        .file-wrapper:hover {
            background-color: #2f2f2f;
        }

        .file {
            display: flex;
            align-items: center;
            width: 100%;
            box-sizing: border-box;
            padding: 5px 8px 5px 15px;
            border-radius: 5px;
            font-size: 12px;
            font-weight: 400;
            color: #c4c4c4;
            cursor: pointer;
            overflow: hidden;
            transition: color 0.12s ease;
        }

        .file-wrapper:hover .file {
            color: #f0f0f0;
        }

        .file > img, .file > span > svg {
            width: 14px;
            height: 14px;
            margin-right: 8px;
            flex: none;
            opacity: 0.5;
        }

        .file > span:first-child {
            display: inline-flex;
            align-items: center;
            flex: none;
        }

        .file-name {
            min-width: 0;
            overflow: hidden;
            text-overflow: ellipsis;
            white-space: nowrap;
        }

        .files-empty {
            padding: 6px 15px 7px;
            color: #6f6f6f;
            font-size: 11px;
            font-weight: 400;
        }

        .main-container {
            display: flex;
            flex-direction: column;
            flex-grow: 1;
            min-width: 0;
            min-height: 0;
            height: 100%;
            box-sizing: border-box;
            padding: 10px 14px 14px;
            overflow: hidden;
        }

        .actions {
            display: flex;
            justify-content: space-between;
            align-items: center; 
            width: 100%
        }

        .action-buttons {
            display: flex;
            justify-content: space-between;
            gap: 4px;
        }

        .action-buttons > button {
            display: flex;
            align-items: center;
            background-color: #303030;
            border: 1px solid #3d3d3d;
            border-radius: 6px;
            padding: 10px;
            width: 20px;
            height: 20px;
            cursor: pointer;
            box-shadow: inset 0 1px 2px 0 rgba(255, 255, 255, 0.08);
            overflow: hidden;
            white-space: nowrap;
            interpolate-size: allow-keywords;
            transition: width 0.2s ease-in-out, background-color 0.15s ease;
        }

        .action-buttons > button > span {
            visibility: hidden;
            opacity: 0;
            transition: visibility 0s, opacity 0.5s ease;
            padding-left: 6px;
            font-weight: 600;
        }

        .action-buttons > button:hover > span {
            visibility: visible;
            opacity: 1;
        }

        .action-buttons > button > img, .action-buttons > button > svg {
            width: 20px;
            height: 20px;
            flex-shrink: 0;
        }

        .action-buttons > button:hover {
            background-color: #363636;
            width: fit-content;
        }

        .action-buttons > button:active {
            background-color: #454545;
        }

        .tabs-wrapper {
            display: flex;
            align-items: center;
            position: relative;
            gap: 4px;
            width: 100%;
            max-width: 100%;
            height: 30px;
            flex: none;
            margin-top: 10px;
            overflow: hidden;
            overflow-anchor: none;
        }

        .tabs-gradient-wrapper {
            display: flex;
            align-items: center;
            flex: 1;
            min-width: 0;
            height: 100%;
            overflow: hidden;
        }

        .tabs-container {
            display: flex;
            width: 100%;
            align-items: center;
            gap: 4px;
            height: 100%;
            overflow-y: hidden;
            overflow-x: auto;
            position: relative;
            scrollbar-width: none;
            overflow-anchor: none;
        }

        .tabs-container::-webkit-scrollbar {
            display: none;
        }

        .tab {
            position: relative;
            display: flex;
            align-items: center;
            gap: 7px;
            height: 29px;
            min-width: 0;
            max-width: 190px;
            padding: 0 7px 0 10px;
            box-sizing: border-box;
            flex: none;
            background-color: transparent;
            border: 1px solid transparent;
            border-radius: 6px;
            color: #9c9c9c;
            font-size: 12px;
            font-weight: 500;
            white-space: nowrap;
            user-select: none;
            cursor: pointer;
            transition: background-color 0.12s ease, color 0.12s ease, border-color 0.12s ease;
        }

        .tab:hover {
            background-color: #2b2b2b;
            color: #d6d6d6;
        }

        .tab.active {
            background-color: #323232;
            border-color: #464646;
            color: #f2f2f2;
            box-shadow: none;
        }

        .tab > img, .tab > svg:not(.close-tab) {
            width: 13px;
            height: 13px;
            flex: none;
            opacity: 0.45;
        }

        .tab.active > img, .tab.active > svg:not(.close-tab) {
            opacity: 0.8;
        }

        .tab > span {
            min-width: 0;
            overflow: hidden;
            text-overflow: ellipsis;
            white-space: nowrap;
        }

        .tab > svg.close-tab {
            width: 18px;
            height: 18px;
            padding: 4px;
            box-sizing: border-box;
            margin-left: 1px;
            flex: none;
            border-radius: 4px;
            cursor: pointer;
            opacity: 0;
            transition: opacity 0.12s ease, background-color 0.12s ease, color 0.12s ease;
        }

        .tab:hover > svg.close-tab,
        .tab.active > svg.close-tab {
            opacity: 0.5;
        }

        .tab > svg.close-tab:hover {
            opacity: 1;
            background-color: #464646;
            color: #ffffff;
        }

        .tab.unsaved::after {
            content: '';
            position: absolute;
            right: 14px;
            top: 50%;
            width: 6px;
            height: 6px;
            border-radius: 50%;
            background: #cfcfcf;
            transform: translateY(-50%);
            pointer-events: none;
            transition: opacity 0.12s ease;
        }

        .tab.unsaved > svg.close-tab {
            opacity: 0;
        }

        .tab.unsaved:hover::after {
            opacity: 0;
        }

        .tab.unsaved:hover > svg.close-tab {
            opacity: 0.6;
        }

        .tab.unsaved > svg.close-tab:hover {
            opacity: 1;
        }

        .editor-container {
            flex: 1;
            min-height: 0;
            width: 100%;
            margin-top: 8px;
            overflow: hidden;
            border-radius: 8px;
            border: 1px solid #383838;
            background-color: #292929;
            box-shadow: 0 1px 0 rgba(255, 255, 255, 0.02), 0 8px 20px rgba(0, 0, 0, 0.14);
        }

        #newTab {
            width: 30px;
            height: 30px;
            padding: 7px;
            box-sizing: border-box;
            flex: none;
            background-color: transparent;
            border: 1px solid transparent;
            border-radius: 6px;
            color: #8f8f8f;
            cursor: pointer;
            transition: background-color 0.12s ease, color 0.12s ease;
        }

        #newTab:hover {
            background-color: #2f2f2f;
            color: #e8e8e8;
        }

        #newTab:active {
            background-color: #383838;
        }

        .drag {
            display: flex;
            align-items: center;
            justify-content: space-between;
            position: absolute;
            background-color: #303030;
            width: 100%;
            height: 30px;
            border-bottom: 1px solid #454545;
            user-select: none;
            touch-action: none;
        }

        .left-drag-bar {
            display: flex;
            align-items: center;
            gap: 8px;
            font-size: 8px;
            padding-left: 12px;
        }

        .left-drag-bar > span {
            font-size: 9px;
        }
        .top-island {
            position: absolute;
            top: 0;
            left: 50%;
            transform: translateX(-50%);
            display: flex;
            align-items: center;
            height: 100%;
            gap: 7px;
            justify-content: center;
            flex-grow: 0;
        }
        .top-navigation {
            position: relative;
            display: flex;
            gap: 7px;
            height: 100%;
            flex: none;
        }

        .icon-container {
            display: flex;
            justify-content: center;
            align-items: center;
            border-radius: 6px;
            padding: 5px;
            width: 25px;
            height: 100%;
            box-sizing: border-box;
            cursor: pointer;
            overflow: visible;
            white-space: nowrap;
            position: relative;
            transition: background-color 0.15s ease, color 0.15s ease;
        }

        .icon-container > img, .icon-container > svg {
            width: 15px;
            height: 15px;
            flex: none;
            opacity: 0.75;
            transition: opacity 0.12s ease;
        }

        .icon-container:hover img, .icon-container:hover svg {
            opacity: 1;
        }

        .top-navigation::after {
            content: '';
            position: absolute;
            bottom: 0;
            left: 0;
            width: 25px;
            height: 2px;
            background-color: white;
            pointer-events: none;
            transform: translateX(0);
            transition: transform 0.2s cubic-bezier(0.2, 0.8, 0.2, 1);
        }

        .top-navigation:has(> .icon-container:nth-child(2).active)::after {
            transform: translateX(32px);
        }

        .top-navigation:has(> .icon-container:nth-child(3).active)::after {
            transform: translateX(64px);
        }

        .window-controls {
            display: flex;
            align-items: center;
            gap: 1px;
            width: 120px;
            height: 100%;
            margin-left: auto;
        }
        
        .window-button :is(img, svg) {
            width: 11px;
            height: 11px;
            margin: 0 5px;
            background-color: transparent;
            color: #b0b0b0;
            border: none;
            cursor: pointer;
            transition: color 0.15s ease;
        }

        .window-button {
            display: flex;
            justify-content: center;
            align-items: center;
            height: 100%;
            width: 80px;
        }

        .window-button:hover {
            background-color: #3a3a3a;
        }

        .window-button:hover > svg {
            color: #ffffff;
        }

        #attach > img, #attach > svg {
            width: 20px;
            height: 20px;
        }

        .status-holder {
            display: flex;
            align-items: center;
            justify-content: space-between;
            gap: 4px;
        }

        .action-buttons > button {
            cursor: pointer;
        }   

        .status-holder > button:first-child, .action-buttons > button {
            background-color: #303030;
            border-radius: 6px;
            padding: 10px;
            width: 20px;
            height: 20px;
            box-shadow: inset 0 1px 2px 0 rgba(255, 255, 255, 0.08);
        }

        .status-holder > button:first-child:hover, .action-buttons > button:hover {
            background-color: #363636;
        }

        .status-holder > button:first-child {
            border-top-right-radius: 0;
            border-bottom-right-radius: 0;
            cursor: pointer;
        }

        .status {
            width: 9px;
            height: 9px;
            flex: none;
            background-color: #ff4545;
            border-radius: 50%;
            transition: background-color 0.25s ease, box-shadow 0.25s ease;
        }

        .status.on {
            background-color: #7dffa8;
            box-shadow: 0 0 8px rgba(125, 255, 168, 0.65);
        }

        .status.busy {
            background-color: #ffb84d;
            box-shadow: 0 0 8px rgba(255, 184, 77, 0.65);
            animation: statusPulse 1s ease-in-out infinite;
        }

        @keyframes statusPulse {
            50% { opacity: 0.45; }
        }

        .status-label {
            white-space: nowrap;
        }

        .holder {
            display: flex;
            align-items: center;
            gap: 10px;
            font-weight: 500;
            padding: 12px;
            background-color: #303030;
            border-radius: 7px;
            height: 16px;
            border-top-left-radius: 0;
            border-bottom-left-radius: 0;
            box-shadow: inset 0 1px 2px 0 rgba(255, 255, 255, 0.08);
        }

        .file-name-input {
            outline: none;
            border: 1px solid #4a4a4a;
            border-radius: 4px;
            padding: 2px 6px;
            width: 110px;
            color: #f0f0f0;
            background-color: #303030;
            font-family: inherit;
            font-size: 12px;
            min-width: 0;
            flex: 1;
        }

        .notification {
            position: fixed;
            z-index: 999999;
            left: 50%;
            bottom: 16px;
            box-sizing: border-box;
            width: max-content;
            max-width: min(440px, calc(100vw - 32px));
            padding: 9px 12px;
            background-color: #2d2d2d;
            border: 1px solid #3e3e3e;
            border-radius: 6px;
            box-shadow: 0 2px 6px rgba(0, 0, 0, 0.18);
            color: #d8d8d8;
            font-size: 12px;
            font-weight: 400;
            line-height: 1.5;
            text-align: left;
            pointer-events: none;
            opacity: 0;
            transform: translate(-50%, 4px);
            will-change: transform, opacity;
        }

        .file-context-menu {
            position: fixed;
            z-index: 1000000;
            min-width: 190px;
            max-width: calc(100vw - 16px);
            max-height: calc(100vh - 16px);
            overflow-y: auto;
            padding: 4px;
            box-sizing: border-box;
            border: 1px solid #414141;
            border-radius: 6px;
            background-color: #292929;
            box-shadow: 0 4px 12px rgba(0, 0, 0, 0.25);
        }

        .context-item {
            display: flex;
            align-items: center;
            justify-content: space-between;
            gap: 24px;
            width: 100%;
            padding: 7px 9px;
            border: 0;
            border-radius: 3px;
            background: transparent;
            color: #d6d6d6;
            font: 12px "Inter", sans-serif;
            text-align: left;
            white-space: nowrap;
            cursor: pointer;
        }

        .context-item:hover:not(:disabled), .context-item:focus-visible {
            background-color: #3a3a3a;
            outline: none;
        }

        .context-item:disabled {
            color: #727272;
            cursor: default;
        }

        .context-item.danger {
            color: #e38a8a;
        }

        .context-shortcut {
            color: #909090;
            font-size: 11px;
        }

        .context-separator {
            height: 1px;
            margin: 4px 5px;
            background-color: #3b3b3b;
        }

        .file-confirm-dialog {
            width: 350px;
            max-width: calc(100vw - 32px);
            max-height: calc(100vh - 32px);
            box-sizing: border-box;
            overflow: auto;
            padding: 0;
            border: 1px solid #454545;
            border-radius: 8px;
            background-color: #2c2c2c;
            color: #e2e2e2;
            font: 12px "Inter", sans-serif;
            box-shadow: 0 8px 24px rgba(0, 0, 0, 0.25);
        }

        .file-confirm-dialog::backdrop {
            background: rgba(0, 0, 0, 0.4);
        }

        .file-confirm-body {
            padding: 18px 20px;
        }

        .file-confirm-title {
            margin: 0 0 8px;
            font-size: 13px;
            font-weight: 600;
            overflow-wrap: anywhere;
        }

        .file-confirm-description {
            margin: 0;
            color: #a8a8a8;
            line-height: 1.5;
        }

        .file-confirm-actions {
            display: flex;
            justify-content: flex-end;
            gap: 8px;
            padding: 12px 20px;
            border-top: 1px solid #3a3a3a;
        }

        .file-confirm-actions button {
            padding: 7px 12px;
            border: 1px solid #494949;
            border-radius: 4px;
            background: #353535;
            color: #e2e2e2;
            font: inherit;
            cursor: pointer;
        }

        .file-confirm-actions button:hover {
            background: #414141;
        }

        .file-confirm-actions button:focus-visible {
            outline: 1px solid #aaa;
            outline-offset: 2px;
        }

        .file-confirm-actions .file-confirm-delete, .file-confirm-actions .file-confirm-overwrite {
            border-color: #a64a4a;
            background: #903b3b;
            color: #fff;
        }

        .file-confirm-actions .file-confirm-delete:hover, .file-confirm-actions .file-confirm-overwrite:hover {
            background: #a34444;
        }

        .file-confirm-actions .file-confirm-save, .file-confirm-actions .file-confirm-unique {
            border-color: #d6d6d6;
            background: #d6d6d6;
            color: #202020;
        }

        .file-confirm-actions .file-confirm-save:hover, .file-confirm-actions .file-confirm-unique:hover {
            background: #ededed;
        }

        .notification-message {
            color: inherit;
            overflow-wrap: anywhere;
            white-space: pre-wrap;
        }

        .notification.show {
            animation: notifyIn 0.14s ease-out both;
        }

        .notification.hide {
            animation: notifyOut 0.12s ease-in both;
        }

        @keyframes notifyIn {
            from {
                opacity: 0;
                transform: translate(-50%, 4px);
            }
            to {
                opacity: 1;
                transform: translate(-50%, 0);
            }
        }

        @keyframes notifyOut {
            0% {
                opacity: 1;
                transform: translate(-50%, 0);
            }
            100% {
                opacity: 0;
                transform: translate(-50%, 4px);
            }
        }

        .files-container-wrapper.collapsed {
            max-height: 0;
            padding-top: 0;
            padding-bottom: 0;
        }

        .collapse-icon {
            transition: transform 0.16s ease-out;
        }

        .rotated {
            transform: rotate(90deg);
        }

        .main-background, .settings-background, .hub-background {
            position: absolute;
            inset: 30px 0 0;
            contain: layout;
        }

        .view-inactive {
            visibility: hidden;
            pointer-events: none;
        }

        .main-background {
            display: flex;
            flex-grow: 1;
            min-width: 0;
            box-sizing: border-box;
            overflow: hidden;
        }

        .settings-background {
            display: flex;
            background-color: #242424;
            -webkit-font-smoothing: antialiased;
            -moz-osx-font-smoothing: grayscale; 
        }
        
        .settings-page {
            width: 100%;
            max-width: 760px;
            height: 100%;
            margin: 0 auto;
            box-sizing: border-box;
            padding: 20px 24px 28px;
            overflow-x: hidden;
            overflow-y: auto;
        }

        .settings-rail {
            display: flex;
            align-items: center;
            justify-content: space-between;
            margin-bottom: 20px;
        }

        .page-title {
            margin: 0;
            color: #eeeeee;
            font-size: 17px;
            font-weight: 600;
        }

        .settings-section {
            margin-bottom: 20px;
        }

        .settings-section-title {
            margin: 0 0 8px 2px;
            color: #9d9d9d;
            font-size: 11px;
            font-weight: 600;
            letter-spacing: 0.05em;
            text-transform: uppercase;
        }

        .settings-card {
            overflow: hidden;
            border: 1px solid #383838;
            border-radius: 8px;
            background-color: #2b2b2b;
        }

        .setting-option {
            display: flex;
            align-items: center;
            justify-content: space-between;
            gap: 20px;
            padding: 13px 15px;
            border-bottom: 1px solid #353535;
        }

        .setting-option:last-child {
            border-bottom: 0;
        }

        .settings-option-info {
            display: flex;
            flex-direction: column;
            gap: 4px;
            min-width: 0;
        }

        .settings-title {
            color: #e4e4e4;
            font-size: 13px;
            font-weight: 500;
            line-height: 1.3;
        }

        .settings-description {
            color: #969696;
            font-size: 11px;
            font-weight: 400;
            line-height: 1.4;
        }

        .settings-option-button-1 {
            display: inline-flex;
            align-items: center;
            justify-content: center;
            flex: none;
            height: 28px;
            padding: 0 12px;
            border: 1px solid #4c4c4c;
            border-radius: 5px;
            background-color: #383838;
            color: #e2e2e2;
            font-family: inherit;
            font-size: 11px;
            font-weight: 500;
            cursor: pointer;
            transition: background-color 0.12s ease, border-color 0.12s ease;
        }

        .settings-option-button-1:hover {
            background-color: #454545;
            border-color: #626262;
        }

        .settings-option-button-1:active {
            background-color: #313131;
        }

        .settings-option-button-2 {
            position: relative;
            flex: none;
            width: 34px;
            height: 20px;
            padding: 0;
            border: 1px solid #595959;
            border-radius: 999px;
            background-color: #3d3d3d;
            cursor: pointer;
            transition: background-color 0.15s ease, border-color 0.15s ease;
        }

        .settings-option-button-2::after {
            content: '';
            position: absolute;
            top: 2px;
            left: 2px;
            width: 14px;
            height: 14px;
            border-radius: 50%;
            background-color: #bdbdbd;
            transition: transform 0.15s ease, background-color 0.15s ease;
        }

        .settings-option-button-2:hover {
            border-color: #727272;
        }

        .settings-option-button-2.on {
            background-color: #3f9162;
            border-color: #50a974;
        }

        .settings-option-button-2.on:hover {
            background-color: #48a16d;
            border-color: #5db886;
        }

        .settings-option-button-2.on::after {
            background-color: #ffffff;
            transform: translateX(14px);
        }

        .settings-option-slider {
            display: flex;
            align-items: center;
            flex: none;
            gap: 10px;
        }

        .settings-option-button-3 {
            -webkit-appearance: none;
            appearance: none;
            width: 120px;
            height: 4px;
            border-radius: 4px;
            background: #464646;
            outline: none;
            cursor: pointer;
        }

        .settings-option-button-3::-webkit-slider-thumb {
            -webkit-appearance: none;
            appearance: none;
            width: 12px;
            height: 12px;
            border-radius: 50%;
            background: #d2d2d2;
            cursor: pointer;
            transition: background-color 0.12s ease;
        }

        .settings-option-button-3::-webkit-slider-thumb:hover {
            background: #ffffff;
        }

        .slider-value {
            min-width: 30px;
            color: #d8d8d8;
            font-size: 11px;
            font-weight: 500;
            font-variant-numeric: tabular-nums;
            text-align: right;
        }

        .hub-background {
            display: flex;
            flex-direction: column;
            gap: 10px;
            box-sizing: border-box;
            padding: 14px 16px 12px;
            background-color: #242424;
        }

        .hub-toolbar {
            display: flex;
            align-items: center;
            flex: none;
            flex-wrap: wrap;
            gap: 8px;
        }

        .ui-dropdown {
            position: relative;
            flex: none;
            z-index: 1;
        }

        .ui-dropdown.open {
            z-index: 6000;
        }

        #hubProviderDropdown, #hubSortDropdown {
            width: auto;
        }

        .ui-dropdown-trigger {
            display: flex;
            align-items: center;
            justify-content: flex-start;
            gap: 5px;
            width: auto;
            height: 31px;
            padding: 0 10px;
            box-sizing: border-box;
            border: 1px solid #3d3d3d;
            border-radius: 6px;
            background-color: #2b2b2b;
            color: #e6e6e6;
            font-family: inherit;
            font-size: 12px;
            font-weight: 500;
            cursor: pointer;
            outline: none;
            transition: background-color 0.12s ease, border-color 0.12s ease;
        }

        .ui-dropdown-trigger:hover {
            background-color: #323232;
            border-color: #525252;
        }

        .ui-dropdown.open .ui-dropdown-trigger,
        .ui-dropdown-trigger:focus-visible {
            background-color: #323232;
            border-color: #6a6a6a;
        }

        .ui-dropdown-label {
            overflow: hidden;
            text-overflow: ellipsis;
            white-space: nowrap;
        }

        .ui-dropdown-chevron {
            margin-left: 0;
            width: 12px;
            height: 13px;
            flex: none;
            color: #b5b5b5;
            transform: rotate(0deg);
            transform-origin: center;
            transition: transform 0.18s cubic-bezier(0.2, 0.8, 0.2, 1), color 0.12s ease;
        }

        .ui-dropdown.open .ui-dropdown-chevron {
            color: #ffffff;
            transform: rotate(90deg);
        }

        .ui-dropdown-menu {
            position: absolute;
            top: calc(100% + 6px);
            left: 0;
            z-index: 6000;
            width: max-content;
            min-width: 100%;
            max-width: 240px;
            max-height: 240px;
            margin: 0;
            padding: 4px;
            box-sizing: border-box;
            overflow-y: auto;
            border: 1px solid #434343;
            border-radius: 7px;
            background-color: #2b2b2b;
            box-shadow: 0 4px 12px rgba(0, 0, 0, 0.24);
            opacity: 0;
            visibility: hidden;
            transform: translateY(-5px) scale(0.98);
            transform-origin: top center;
            pointer-events: none;
            transition: opacity 0.13s ease, transform 0.17s cubic-bezier(0.2, 0.8, 0.2, 1), visibility 0s linear 0.17s;
        }

        .ui-dropdown.align-right .ui-dropdown-menu {
            right: 0;
            left: auto;
            transform-origin: top right;
        }

        .ui-dropdown.open .ui-dropdown-menu {
            opacity: 1;
            visibility: visible;
            transform: translateY(0) scale(1);
            pointer-events: auto;
            transition: opacity 0.14s ease, transform 0.18s cubic-bezier(0.2, 0.8, 0.2, 1), visibility 0s linear 0s;
        }

        .ui-dropdown-option {
            display: flex;
            align-items: center;
            width: 100%;
            padding: 7px 10px;
            border: 0;
            border-radius: 4px;
            background: transparent;
            color: #cfcfcf;
            font-family: inherit;
            font-size: 12px;
            text-align: left;
            white-space: nowrap;
            cursor: pointer;
            transition: background-color 0.1s ease, color 0.1s ease;
        }

        .ui-dropdown-option.selected {
            background-color: #404040;
            color: #ffffff;
            font-weight: 500;
        }

        .ui-dropdown-option:hover,
        .ui-dropdown-option.highlighted {
            background-color: #383838;
            color: #ffffff;
        }

        .hub-search {
            flex: 1;
            min-width: 140px;
            height: 31px;
            padding: 0 11px;
            box-sizing: border-box;
            border: 1px solid #3d3d3d;
            border-radius: 6px;
            background-color: #2b2b2b;
            color: #e8e8e8;
            font-family: inherit;
            font-size: 12px;
            outline: none;
        }

        .hub-search::placeholder {
            color: #7d7d7d;
        }

        .hub-search:focus {
            border-color: #5c5c5c;
        }

        .hub-action-btn {
            height: 31px;
            flex: none;
            padding: 0 12px;
            border: 1px solid #474747;
            border-radius: 6px;
            background-color: #383838;
            color: #e6e6e6;
            font-family: inherit;
            font-size: 12px;
            font-weight: 500;
            cursor: pointer;
            transition: background-color 0.12s ease, border-color 0.12s ease;
        }

        .hub-action-btn:hover:not(:disabled) {
            background-color: #464646;
            border-color: #5e5e5e;
        }

        .hub-action-btn:disabled {
            opacity: 0.55;
            cursor: default;
        }

        .hub-action-btn[hidden] {
            display: none;
        }

        .hub-grid.loading {
            opacity: 0.55;
            pointer-events: none;
        }

        .hub-grid {
            transition: opacity 0.12s ease;
            display: grid;
            grid-template-columns: repeat(auto-fill, minmax(210px, 1fr));
            grid-auto-rows: 296px;
            align-content: start;
            flex: 1;
            min-height: 0;
            gap: 12px;
            padding-right: 4px;
            overflow-x: hidden;
            overflow-y: auto;
        }

        .hub-status-box {
            display: flex;
            grid-column: 1 / -1;
            flex-direction: column;
            align-items: center;
            justify-content: center;
            gap: 10px;
            padding: 42px 20px;
            color: #8f8f8f;
            font-size: 12px;
            text-align: center;
        }

        .hub-card {
            display: flex;
            flex-direction: column;
            height: 100%;
            min-width: 0;
            overflow: hidden;
            border: 1px solid #383838;
            border-radius: 8px;
            background-color: #2b2b2b;
            transition: border-color 0.12s ease;
        }

        .hub-card:hover {
            border-color: #4d4d4d;
        }

        .hub-card-media {
            position: relative;
            width: 100%;
            height: 124px;
            flex: none;
            overflow: hidden;
            background-color: #232323;
        }

        .hub-card-media img {
            position: relative;
            z-index: 1;
            display: block;
            width: 100%;
            height: 100%;
            object-fit: cover;
        }

        .hub-card-fallback {
            position: absolute;
            inset: 0;
            display: flex;
            align-items: center;
            justify-content: center;
            color: #525252;
        }

        .hub-card-fallback svg {
            width: 28px;
            height: 28px;
        }

        .hub-card-body {
            display: flex;
            flex: 1;
            min-height: 0;
            flex-direction: column;
            gap: 6px;
            padding: 10px 12px 11px;
        }

        .hub-card-title {
            display: -webkit-box;
            height: 32px;
            flex: none;
            overflow: hidden;
            color: #eaeaea;
            font-size: 12px;
            font-weight: 600;
            line-height: 16px;
            overflow-wrap: anywhere;
            -webkit-box-orient: vertical;
            -webkit-line-clamp: 2;
        }

        .hub-card-tags {
            display: flex;
            flex: none;
            flex-wrap: nowrap;
            height: 19px;
            overflow: hidden;
            gap: 4px;
        }

        .hub-tag {
            flex: none;
            max-width: 46%;
            padding: 2px 6px;
            overflow: hidden;
            border-radius: 4px;
            background-color: #363636;
            color: #bdbdbd;
            font-size: 10px;
            line-height: 1.3;
            text-overflow: ellipsis;
            white-space: nowrap;
        }

        .hub-tag.key {
            background-color: #3a352b;
            color: #d8c28a;
        }

        .hub-card-desc {
            display: -webkit-box;
            height: 48px;
            flex: none;
            overflow: hidden;
            color: #9d9d9d;
            font-size: 11px;
            line-height: 16px;
            overflow-wrap: anywhere;
            -webkit-box-orient: vertical;
            -webkit-line-clamp: 3;
        }

        .hub-card-actions {
            display: flex;
            flex: none;
            gap: 6px;
            margin-top: auto;
            padding-top: 0;
        }

        .hub-card-btn {
            flex: 1;
            height: 28px;
            border: 1px solid #4a4a4a;
            border-radius: 5px;
            background-color: #383838;
            color: #e2e2e2;
            font-family: inherit;
            font-size: 11px;
            font-weight: 500;
            cursor: pointer;
            transition: background-color 0.12s ease, border-color 0.12s ease;
        }

        .hub-card-btn:hover:not(:disabled) {
            background-color: #474747;
            border-color: #626262;
        }

        .hub-card-btn.primary {
            background-color: #464646;
            border-color: #5f5f5f;
            color: #ffffff;
        }

        .hub-card-btn.primary:hover:not(:disabled) {
            background-color: #545454;
            border-color: #7a7a7a;
        }

        .hub-card-btn:disabled {
            opacity: 0.55;
            cursor: default;
        }

        .hub-pagination {
            display: flex;
            align-items: center;
            justify-content: center;
            flex: none;
            gap: 5px;
            min-height: 30px;
        }

        .hub-pagination[hidden] {
            display: none;
        }

        .hub-page-numbers {
            display: flex;
            align-items: center;
            gap: 4px;
        }

        .hub-page-btn {
            height: 28px;
            min-width: 28px;
            padding: 0 8px;
            border: 1px solid #3d3d3d;
            border-radius: 5px;
            background-color: #2b2b2b;
            color: #cfcfcf;
            font-family: inherit;
            font-size: 11px;
            font-weight: 500;
            cursor: pointer;
            transition: background-color 0.12s ease, border-color 0.12s ease, color 0.12s ease;
        }

        .hub-page-btn:hover:not(:disabled):not(.active) {
            background-color: #383838;
            border-color: #565656;
        }

        .hub-page-btn.active {
            background-color: #404040;
            border-color: #6a6a6a;
            color: #ffffff;
            font-weight: 600;
        }

        .hub-page-btn:disabled {
            opacity: 0.45;
            cursor: default;
        }

        .hub-page-ellipsis {
            padding: 0 2px;
            color: #7c7c7c;
            font-size: 12px;
        }

        .left-container-handle {
            position: absolute;
            width: 6px;
            height: 100%;
            z-index: 99999;
            right: 0;
            cursor: e-resize
        }

        .handle {
            position: absolute;
            width: 6px;
            height: 6px;
            z-index: 99999;
        }
        #top-left-handle { top: 0; left: 0; cursor: nw-resize; z-index: 999999; }
        #top-right-handle { top: 0; right: 0; cursor: ne-resize; z-index: 999999; }
        #bottom-left-handle { bottom: 0; left: 0; cursor: sw-resize; z-index: 999999; }
        #bottom-right-handle { bottom: 0; right: 0; cursor: se-resize; z-index: 999999; }
        #left-handle { height: 100%; top: 50%; left: 0; transform: translateY(-50%); cursor: w-resize; }
        #right-handle { height: 100%; top: 50%; right: 0; transform: translateY(-50%); cursor: e-resize; }
        #top-handle { width: 100%; top: 0; left: 50%; transform: translateX(-50%); cursor: n-resize; }
        #bottom-handle { width: 100%; bottom: 0; left: 50%; transform: translateX(-50%); cursor: s-resize; }
        
        .seperator {
            background-color: rgb(138, 138, 138);
            width: 5px;
            height: 5px;
            border-radius: 50%;
        }

        /* The two layouts share native buttons, editor models and file state. */
        .capsule, .window-button {
            font: inherit;
            color: inherit;
            background: transparent;
            border: none;
            padding: 0;
            cursor: pointer;
        }
        .action-buttons > button, #attach { box-sizing: content-box; }
        .action-buttons > button { border: 1px solid #3d3d3d; }
        .actions { order: -1; }
        .status-holder .holder { flex-direction: row-reverse; }
        #newTab svg { width: 100%; height: 100%; }
        .left-drag-bar svg, .icon-container span, #attach span, #filesToggle, #newTab span,
        .settings-rail nav, .settings-rail svg, .settings-section-title svg, #themePanel,
        .hub-toolbar .page-title, .hub-query svg, .context-item svg, .notice-symbol,
        .file-confirm-body > svg { display: none; }
        .hub-query { display: flex; flex: 1; }
        #openEditorFile, #saveEditorFile { display: none; }
        #quickBlur { display: flex; align-items: center; justify-content: center; width: 30px; height: 30px; border-radius: 6px; }
        #quickBlur:hover { background: #383838; }
        #quickBlur > span { display: none; }
        .layout-switch { margin-left: auto; margin-right: 8px; }
        .left-container { max-width: 45%; }
    </style>
    <style id="capsuleStyles">
        body, html {
            --header: 58px;
            height: 100%;
            margin: 0;
            background-color: var(--shell, #303030);
            color-scheme: var(--scheme, dark);
        }

        body {
            display: flex;
            flex-direction: row;
            background-color: var(--shell, #303030);
            color: var(--text, #e2e2e2);
            font-family: "Inter", sans-serif;
            font-style: normal;
            font-weight: 300;
            overflow: hidden;
        }

        ::-webkit-scrollbar {
            width: 5px;
            height: 5px;
            margin-top: 4px;
        }

        ::-webkit-scrollbar-track {
            background: transparent;
            margin-top: 10px;
        }

        ::-webkit-scrollbar-thumb {
            background-color: var(--shell, #303030);
            border-radius: 5px;
        }

        ::-webkit-scrollbar-thumb:hover {
            background: var(--hover, #3b3b3b);
        }


        .left-container {
            position: relative;
            display: flex;
            flex-direction: column;
            background-color: var(--sidebar, #282828);
            width: 218px;
            height: 100%;
            max-width: 40%;
            border-right: 1px solid var(--line, #454545);
            flex: none;
            overflow: hidden;
        }

        .left-container[hidden] { display: none; }

        .bottom-left-container {
            flex: 1;
            min-height: 0;
            overflow-y: auto;
            margin-top: 8px;
            padding: 0 12px 10px;
            font-weight: 500;
        }

        .folder-section {
            margin-bottom: 6px;
        }

        .folder-section + .folder-section {
            border-top: 1px solid var(--line, #343434);
            padding-top: 6px;
        }

        .folder-header {
            display: flex;
            align-items: center;
            height: 28px;
            padding: 0 8px;
            gap: 7px;
            border-radius: 5px;
            color: var(--muted, #b6b6b6);
            font-size: 11px;
            font-weight: 600;
            letter-spacing: 0.05em;
            text-transform: uppercase;
            cursor: pointer;
            user-select: none;
            transition: background-color 0.12s ease, color 0.12s ease;
        }

        .folder-header:hover {
            background-color: var(--hover, #2f2f2f);
            color: var(--text);
        }

        .folder-header > img, .folder-header > svg:first-child {
            width: 14px;
            height: 14px;
            flex: none;
            opacity: 0.65;
        }

        .folder-arrow {
            margin-left: auto;
            width: 13px;
            height: 13px;
            flex: none;
            opacity: 0.55;
            transition: transform 0.2s ease, opacity 0.12s ease;
        }

        .folder-header:hover .folder-arrow {
            opacity: 0.9;
        }

        .files-container-wrapper {
            position: relative;
            max-height: 170px;
            overflow: hidden;
            overflow-y: auto;
            padding: 2px 0 4px;
        }

        .files-container {
            overflow: visible;
            margin-top: 0;
        }

        .file-wrapper {
            width: 100%;
            border-radius: 5px;
            transition: background-color 0.12s ease;
        }

        .file-wrapper:hover {
            background-color: var(--hover, #2f2f2f);
        }

        .file {
            display: flex;
            align-items: center;
            width: 100%;
            box-sizing: border-box;
            padding: 5px 8px 5px 15px;
            border-radius: 5px;
            font-size: 12px;
            font-weight: 400;
            color: var(--text, #c4c4c4);
            cursor: pointer;
            overflow: hidden;
            transition: color 0.12s ease;
        }

        .file-wrapper:hover .file {
            color: var(--text);
        }

        .file > img, .file > span > svg {
            width: 14px;
            height: 14px;
            margin-right: 8px;
            flex: none;
            opacity: 0.5;
        }

        .file > span:first-child {
            display: inline-flex;
            align-items: center;
            flex: none;
        }

        .file-name {
            min-width: 0;
            overflow: hidden;
            text-overflow: ellipsis;
            white-space: nowrap;
        }

        .files-empty {
            padding: 6px 15px 7px;
            color: var(--muted);
            font-size: 11px;
            font-weight: 400;
        }

        .main-container {
            flex: 1;
            min-width: 0;
            display: flex;
            flex-direction: column;
        }

        .tabs-wrapper {
            display: flex;
            align-items: center;
            flex: none;
            padding: 3px 10px;
            gap: 2px;
            height: 30px;
            background: var(--editor, #242424);
        }

        .tabs-gradient-wrapper {
            display: flex;
            align-items: center;
            flex: 1;
            min-width: 0;
            height: 100%;
            overflow: hidden;
        }

        .tabs-container {
            display: flex;
            width: 100%;
            align-items: center;
            gap: 4px;
            height: 100%;
            overflow-y: hidden;
            overflow-x: auto;
            position: relative;
            scrollbar-width: none;
            overflow-anchor: none;
        }

        .tabs-container::-webkit-scrollbar {
            display: none;
        }

        .tab {
            position: relative;
            display: flex;
            align-items: center;
            gap: 5px;
            height: 26px;
            min-width: 0;
            max-width: 165px;
            padding: 0 5px 0 8px;
            box-sizing: border-box;
            flex: none;
            background-color: transparent;
            border: 1px solid transparent;
            border-radius: 10px;
            color: var(--muted, #b6b6b6);
            font-size: 11px;
            font-weight: 500;
            white-space: nowrap;
            user-select: none;
            cursor: pointer;
            transition: background-color 0.12s ease, color 0.12s ease, border-color 0.12s ease;
        }

        .tab:hover {
            background-color: var(--hover, #2b2b2b);
            color: var(--text);
        }

        .tab.active {
            background-color: var(--active, #454545);
            border-color: transparent;
            color: var(--text, #f2f2f2);
            box-shadow: none;
        }

        .tab > img, .tab > svg:not(.close-tab) {
            width: 13px;
            height: 13px;
            flex: none;
            opacity: 0.45;
        }

        .tab.active > img, .tab.active > svg:not(.close-tab) {
            opacity: 0.8;
        }

        .tab > span {
            min-width: 0;
            overflow: hidden;
            text-overflow: ellipsis;
            white-space: nowrap;
        }

        .tab > svg.close-tab {
            width: 18px;
            height: 18px;
            padding: 4px;
            box-sizing: border-box;
            margin-left: 1px;
            flex: none;
            border-radius: 4px;
            cursor: pointer;
            opacity: 0;
            transition: opacity 0.12s ease, background-color 0.12s ease, color 0.12s ease;
        }

        .tab:hover > svg.close-tab,
        .tab.active > svg.close-tab {
            opacity: 0.5;
        }

        .tab > svg.close-tab:hover {
            opacity: 1;
            background-color: var(--hover, #464646);
            color: var(--text);
        }

        .tab.unsaved::after {
            content: '';
            position: absolute;
            right: 14px;
            top: 50%;
            width: 6px;
            height: 6px;
            border-radius: 50%;
            background: var(--text, #cfcfcf);
            transform: translateY(-50%);
            pointer-events: none;
            transition: opacity 0.12s ease;
        }

        .tab.unsaved > svg.close-tab {
            opacity: 0;
        }

        .tab.unsaved:hover::after {
            opacity: 0;
        }

        .tab.unsaved:hover > svg.close-tab {
            opacity: 0.6;
        }

        .tab.unsaved > svg.close-tab:hover {
            opacity: 1;
        }

        .editor-container {
            flex: 1;
            min-height: 0;
            overflow: hidden;
            background: var(--editor, #242424);
        }

        .drag, .left-drag-bar, .top-navigation, .holder {
            display: flex;
            align-items: center;
            user-select: none;
        }

        .drag {
            position: absolute;
            inset: 0 0 auto;
            height: var(--header);
            padding: 0 12px 0 18px;
            justify-content: space-between;
            touch-action: none;
        }

        .left-drag-bar { gap: 8px; }
        .left-drag-bar h2 { font-size: 15px; letter-spacing: -.45px; margin: 0; }
        #version_app, .actions { display: none; }
        .drag > #attach {
            margin-left: auto;
            margin-right: 8px;
            padding: 0 9px;
            background: transparent;
        }
        .drag > #attach:is(:hover, :focus-visible) { color: var(--accent); }
        :is(.starting, .choosing) .drag > #attach { visibility: hidden; }
        .top-island { position: absolute; left: 50%; transform: translateX(-50%); }
        .top-navigation { background: var(--surface, #242424); padding: 4px; border-radius: 24px; gap: 3px; }
        .window-controls {
            display: flex;
            align-items: center;
            gap: 3px;
            padding: 3px;
            flex: none;
            border-radius: 22px;
            background: var(--surface, #242424);
        }
        .window-button {
            display: grid;
            place-items: center;
            width: 32px;
            height: 30px;
            border-radius: 18px;
            padding: 0;
            border: none;
            color: var(--text, #e2e2e2);
            background: transparent;
            cursor: pointer;
            transition: background-color .16s ease, color .16s ease;
        }
        .window-button svg { width: 16px; height: 16px; stroke-width: 2.2; }
        .window-button:hover { background: var(--hover, #454545); }
        #close:hover { background: var(--accent, #e2e2e2); color: var(--accentText, #242424); }
        .window-button:focus-visible { outline: 2px solid var(--text, #e2e2e2); }
        @media (prefers-reduced-motion: reduce) {
            .window-button { transition: none; }
        }

        .capsule {
            display: inline-flex;
            align-items: center;
            justify-content: center;
            flex: none;
            height: 32px;
            padding: 0 11px;
            color: var(--text, #e2e2e2);
            font: 600 12px Inter, system-ui, sans-serif;
            background: transparent;
            border: none;
            border-radius: 18px;
            cursor: pointer;
            transition: background-color .16s ease, color .16s ease;
        }


        .capsule svg { width: 17px; height: 17px; flex: none; }
        .capsule:hover { background: var(--hover, #383838); }
        .capsule.active, .capsule[aria-expanded="true"] { background: var(--active, #454545); }
        .capsule:focus-visible {
            outline: 2px solid var(--text, #e2e2e2);
            outline-offset: 1px;
        }

        /* Intrinsic label width keeps the transition independent of font metrics. */
        .capsule > span {
            display: grid;
            grid-template-columns: 0fr;
            opacity: 0;
            transform: translateX(-4px);
            transition: grid-template-columns .22s cubic-bezier(.2,.75,.25,1),
                        opacity .16s ease, transform .22s ease;
        }
        .capsule > span > span { overflow: hidden; white-space: nowrap; text-indent: 7px; }
        .capsule:is(:hover, :focus-visible) > span {
            grid-template-columns: 1fr;
            opacity: 1;
            transform: none;
        }
        @media (prefers-reduced-motion: reduce) {
            .capsule, .capsule > span { transition: none; }
        }

        :is(.tabs-wrapper, .action-buttons) .capsule {
            height: 28px;
            padding: 0 8px;
            background: transparent;
            font-size: 11px;
        }
        :is(.tabs-wrapper, .action-buttons) .capsule:hover { background: var(--hover); }
        :is(.tabs-wrapper, .action-buttons) .capsule[aria-expanded=true] { color: var(--accent); }
        :is(.tabs-wrapper, .action-buttons) .capsule svg { width: 16px; height: 16px; }
        .action-buttons {
            display: flex;
            flex: none;
            align-items: center;
            gap: 2px;
            padding: 4px 10px;
            border-bottom: 1px solid var(--line);
        }
        .editor-action > span {
            grid-template-columns: 1fr;
            opacity: 1;
            transform: none;
            transition: none;
        }
        .editor-action > span > span { text-indent: 5px; }
        @media (prefers-reduced-motion: no-preference) {
            html:not(.reduce-motion) .editor-action {
                transition: background-color 180ms ease-out, color 180ms ease-out;
            }
            html:not(.reduce-motion) .editor-action > :is(svg, span) {
                transition: transform 240ms cubic-bezier(.2,.8,.25,1);
            }
            html:not(.reduce-motion) .editor-action:enabled:is(:hover, :focus-visible) > svg {
                transform: translateY(-1px) scale(1.1);
            }
            html:not(.reduce-motion) .editor-action:enabled:active {
                background: var(--active);
                transition-duration: 70ms;
            }
            html:not(.reduce-motion) .editor-action:enabled:active > :is(svg, span) {
                transform: translateY(1px) scale(.96);
                transition-duration: 80ms;
            }
        }
        html.reduce-motion .editor-action { transition: none; }
        #filesToggle { margin-left: auto; }
        .tabs-gradient-wrapper { margin-right: 7px; }
        @media (max-width: 880px) {
            .main-background :is(.tabs-wrapper, .action-buttons) .capsule { padding: 0 6px; }
        }

        .status {
            width: 9px;
            height: 9px;
            flex: none;
            background-color: var(--error, #ff4545);
            border-radius: 50%;
            transition: background-color 0.25s ease, box-shadow 0.25s ease;
        }

        .status.on {
            background-color: var(--success, #7dffa8);
            box-shadow: 0 0 6px var(--success);
        }

        .status.busy {
            background-color: var(--warning, #ffb84d);
            box-shadow: 0 0 6px var(--warning);
            animation: statusPulse 1s ease-in-out infinite;
        }

        @keyframes statusPulse {
            50% { opacity: 0.45; }
        }

        /* Keep the live status available to screen readers. */
        .status-label {
            position: absolute;
            width: 1px;
            height: 1px;
            overflow: hidden;
            clip-path: inset(50%);
            white-space: nowrap;
        }

        .file-name-input {
            outline: none;
            border: 1px solid var(--line, #4a4a4a);
            border-radius: 4px;
            padding: 2px 6px;
            width: 110px;
            color: var(--text);
            background-color: var(--shell, #303030);
            font-family: inherit;
            font-size: 12px;
            min-width: 0;
            flex: 1;
        }

        .notification, .file-context-menu, .file-confirm-dialog {
            box-sizing: border-box;
            background: var(--popup);
            border: 1px solid var(--line);
            color: var(--text);
            box-shadow: 0 8px 26px #0004;
            font: 500 12px/1.5 Inter, system-ui, sans-serif;
        }
        .notification {
            position: fixed;
            z-index: 999999;
            left: 50%;
            bottom: 16px;
            display: flex;
            align-items: center;
            gap: 10px;
            padding: 8px 18px 8px 9px;
            border-radius: 22px;
            width: max-content;
            max-width: min(460px, calc(100vw - 32px));
            pointer-events: none;
            transform: translateX(-50%);
        }
        .notice-symbol, .file-confirm-body > svg {
            display: grid;
            place-items: center;
            background: var(--button);
            border-radius: 50%;
            width: 26px;
            height: 26px;
            flex: none;
        }
        .success .notice-symbol { color: var(--success); }
        .warning .notice-symbol { color: var(--warning); }
        .error .notice-symbol, .context-item.danger { color: var(--error); }
        .file-context-menu {
            position: fixed;
            z-index: 1000000;
            min-width: 212px;
            max-width: calc(100vw - 16px);
            max-height: calc(100vh - 16px);
            overflow-y: auto;
            padding: 6px;
            border-radius: 19px;
        }
        .context-item {
            display: flex;
            align-items: center;
            gap: 10px;
            width: 100%;
            padding: 7px 11px;
            border: 0;
            border-radius: 18px;
            background: transparent;
            color: inherit;
            font: inherit;
            white-space: nowrap;
            cursor: pointer;
        }
        .context-item svg, .notice-symbol svg { width: 16px; height: 16px; }
        .context-item:hover:not(:disabled), .context-item:focus-visible {
            background: var(--hover);
            outline: none;
        }
        .context-item:disabled { opacity: .5; cursor: default; }
        .context-shortcut { margin-left: auto; padding-left: 18px; color: var(--muted); font-size: 11px; }
        .context-separator { height: 1px; margin: 5px 10px; background: var(--line); }
        .file-confirm-dialog {
            width: 384px;
            max-width: calc(100vw - 32px);
            max-height: calc(100vh - 32px);
            overflow: auto;
            padding: 22px;
            border-radius: 22px;
        }
        .file-confirm-dialog::backdrop { background: #0008; }
        .file-confirm-body > svg { padding: 9px; width: 21px; height: 21px; }
        .file-confirm-title { margin: 14px 0 6px; font-size: 17px; overflow-wrap: anywhere; }
        .file-confirm-description { margin: 0; color: var(--muted); overflow-wrap: anywhere; }
        .file-confirm-actions { display: flex; justify-content: flex-end; flex-wrap: wrap; gap: 8px; margin-top: 22px; }
        .file-confirm-actions button {
            padding: 8px 15px;
            border: none;
            border-radius: 22px;
            background: var(--button);
            color: var(--text);
            font: inherit;
            cursor: pointer;
        }
        .file-confirm-actions button:hover { background: var(--hover); }
        .file-confirm-actions button:focus-visible { outline: 2px solid var(--text); outline-offset: 2px; }
        .file-confirm-actions :is(.file-confirm-delete,.file-confirm-overwrite) {
            background: var(--error);
            color: var(--accentText, #242424);
        }
        .file-confirm-actions :is(.file-confirm-save,.file-confirm-unique) {
            background: var(--accent);
            color: var(--accentText);
        }
        .file-confirm-actions button:not(.file-confirm-cancel):hover { filter: brightness(1.12); }
        body .monaco-menu-container > .monaco-scrollable-element,
        body .monaco-menu .monaco-action-bar.vertical, body .monaco-editor .suggest-widget,
        body .monaco-editor .monaco-hover, body .monaco-editor .find-widget,
        body .monaco-editor .quick-input-widget, body .monaco-quick-input-widget {
            border-radius: 15px;
            overflow: hidden;
        }
        body .monaco-menu .monaco-action-bar.vertical .action-menu-item,
        body .monaco-editor .suggest-widget .monaco-list-row { border-radius: 14px; }
        body .monaco-menu .monaco-action-bar.vertical .action-menu-item:not(.separator) { padding: 3px 8px; }
        body .monaco-menu .monaco-action-bar.vertical .action-label { font-size: 12px; }

        .notification-message {
            color: inherit;
            overflow-wrap: anywhere;
            white-space: pre-wrap;
        }

        .notification.show {
            animation: notifyIn 0.14s ease-out both;
        }

        .notification.hide {
            animation: notifyOut 0.12s ease-in both;
        }

        @keyframes notifyIn {
            from {
                opacity: 0;
                transform: translate(-50%, 4px);
            }
            to {
                opacity: 1;
                transform: translate(-50%, 0);
            }
        }

        @keyframes notifyOut {
            0% {
                opacity: 1;
                transform: translate(-50%, 0);
            }
            100% {
                opacity: 0;
                transform: translate(-50%, 4px);
            }
        }

        .files-container-wrapper.collapsed {
            max-height: 0;
            padding-top: 0;
            padding-bottom: 0;
        }

        .collapse-icon {
            transition: transform 0.16s ease-out;
        }

        .rotated {
            transform: rotate(90deg);
        }

        .main-background, .settings-background, .hub-background {
            position: absolute;
            inset: var(--header) 12px 0;
            contain: layout;
        }

        .view-inactive {
            visibility: hidden;
            pointer-events: none;
        }

        .main-background {
            inset: var(--header) 0 0;
            display: flex;
            flex-grow: 1;
            min-width: 0;
            box-sizing: border-box;
            overflow: hidden;
        }

        .settings-background {
            display: flex;
            background-color: var(--surface, #242424);
            -webkit-font-smoothing: antialiased;
            -moz-osx-font-smoothing: grayscale; 
        }
        
        .settings-page {
            box-sizing: border-box;
            display: grid;
            grid-template-columns: 184px minmax(0,1fr);
            grid-template-rows: minmax(0,1fr);
            gap: 20px;
            width: 100%;
            max-width: 1120px;
            margin: 0 auto;
            padding: 20px;
        }
        .settings-rail { display: flex; flex-direction: column; gap: 20px; }
        .settings-rail .page-title { margin: 8px 12px; }
        .settings-rail nav { display: grid; gap: 5px; }
        .settings-rail nav button, .theme-tools button {
            display: flex;
            align-items: center;
            justify-content: flex-start;
            gap: 9px;
            background: transparent;
            color: var(--text);
            border: 0;
            padding: 11px 14px;
            border-radius: 22px;
            cursor: pointer;
            font: 600 13px Inter, system-ui, sans-serif;
        }
        .settings-rail svg { width: 17px; height: 17px; }
        .settings-rail nav button:hover, .theme-tools button:hover { background: var(--hover); }
        .settings-rail nav button[aria-pressed=true] { background: var(--active); }
        .settings-rail #resetEditorSettings[hidden] { display: none; }
        .settings-rail #resetEditorSettings { margin-top: auto; justify-content: center; }
        .settings-page small {
            font-size: 10px;
            font-weight: 600;
            padding: 3px 8px;
            border-radius: 14px;
            background: var(--accent);
            color: var(--accentText);
        }
        .settings-rail small { margin-left: auto; }
        .settings-page .settings-section { overflow: auto; padding: 10px 20px; }
        .settings-page .settings-section-title { font-size: 16px; margin: 10px 0; }
        .settings-page .setting-option { padding: clamp(10px, calc(5vh - 12px), 18px) 0; }
        .settings-page .settings-description { font-size: 12px; }
        #themePanel:not([hidden]) { display: flex; flex-direction: column; gap: 10px; }
        .theme-tools, .theme-preview, .hub-toolbar { display: flex; align-items: center; gap: 8px; }
        #themePanel .settings-section-title { margin-right: auto; }
        .theme-tools button { font-size: 12px; padding: 8px 12px; background: var(--button); }
        .theme-tools button:disabled { opacity: .5; cursor: default; }
        /* Keep a recovery action legible even with matching foreground and background. */
        #themeUndo:focus-visible, #themeUndo:hover { color: #242424; background: #e2e2e2; }
        #themeSave, .theme-preview strong { background: var(--accent); color: var(--accentText); }
        #themeSave:hover:not(:disabled) { filter: brightness(1.1); }
        .theme-preview {
            background: var(--editor);
            padding: 12px 16px;
            color: var(--code);
            border-radius: 14px;
            font: 13px/1.65 monospace;
            justify-content: space-between;
        }
        .theme-preview strong { border-radius: 18px; font: 600 12px system-ui; padding: 7px 14px; }
        .theme-preview span { color: var(--numbers); margin-right: 10px; }
        .theme-preview b { color: var(--keyword); }
        .theme-preview i { color: var(--string); font-style: normal; }
        .theme-preview em { color: var(--functionName); font-style: normal; }
        .theme-preview u { color: var(--comment); text-decoration: none; }
        #themeFields { overflow: auto; padding: 0 6px 10px 0; }
        #themeFields::-webkit-scrollbar-thumb { background: var(--muted); }
        #themeFields h4 { margin: 10px 0; font-size: 13px; }
        .swatches { display: grid; grid-template-columns: repeat(auto-fit,minmax(216px,1fr)); gap: 6px; }
        .swatch {
            display: flex;
            align-items: center;
            gap: 6px;
            border-radius: 16px;
            background: var(--surface);
            padding: 6px 10px;
            font-size: 12px;
        }
        .swatch input[type=color] {
            cursor: pointer;
            width: 24px;
            height: 24px;
            border: 1px solid var(--line);
            padding: 0;
            border-radius: 50%;
            overflow: hidden;
            background: transparent;
        }
        .swatch input::-webkit-color-swatch-wrapper { padding: 0; }
        .swatch input::-webkit-color-swatch { border: none; border-radius: 50%; }
        .swatch input[type=text] {
            border: none;
            margin-left: auto;
            background: transparent;
            color: var(--muted);
            font: 12px monospace;
            width: 7.5ch;
        }
        .swatch input[aria-invalid=true] { outline: 1px solid var(--error); }
        .page-title {
            flex: none;
            margin: 0 8px 0 2px;
            font-size: 19px;
            letter-spacing: -.5px;
            font-weight: 600;
        }
        .settings-section {
            padding: 6px 16px;
            border-radius: 16px;
            background: var(--card, #2b2b2b);
        }
        .settings-section-title, .settings-option-button-1, .hub-query {
            display: flex;
            align-items: center;
            gap: 8px;
        }
        .settings-section-title { margin: 10px 0 6px; font-size: 14px; font-weight: 600; }
        .settings-section-title svg, .hub-query svg, .settings-option-button-1 svg {
            width: 16px;
            height: 16px;
            flex: none;
        }
        .setting-option {
            display: flex;
            align-items: center;
            justify-content: space-between;
            gap: 8px;
            padding: 12px 0;
        }
        .setting-option + .setting-option { border-top: 1px solid var(--line, #383838); }
        .settings-option-info { display: grid; gap: 3px; }
        .settings-title { font-size: 13px; font-weight: 600; }
        .settings-description { font-size: 11px; color: var(--muted, #b6b6b6); line-height: 1.4; }
        .settings-option-button-1, .hub-action-btn, .hub-card-btn, .hub-page-btn, .ui-dropdown-trigger {
            border: none;
            border-radius: 20px;
            padding: 0 14px;
            background: var(--button, #383838);
            color: var(--text, #e2e2e2);
            font: 600 12px Inter, system-ui, sans-serif;
            height: 34px;
            cursor: pointer;
            transition: background-color .16s ease, color .16s ease;
        }
        .settings-option-button-1:hover, .ui-dropdown-trigger:hover, .hub-action-btn:hover:not(:disabled), .hub-page-btn:hover:not(:disabled):not(.active) {
            background: var(--hover, #454545);
        }
        .settings-page :focus-visible, .hub-background button:focus-visible {
            outline: 2px solid var(--text, #e2e2e2);
            outline-offset: 1px;
        }
        @media (max-height: 505px) {
            .settings-page { padding: 14px; gap: 12px; }
            .setting-option { padding: 8px 0; }
        }

        .settings-option-button-2 {
            position: relative;
            flex: none;
            width: 34px;
            height: 20px;
            padding: 0;
            border: 1px solid var(--line, #595959);
            border-radius: 999px;
            background-color: var(--active, #3d3d3d);
            cursor: pointer;
            transition: background-color 0.15s ease, border-color 0.15s ease;
        }

        .settings-option-button-2::after {
            content: '';
            position: absolute;
            top: 2px;
            left: 2px;
            width: 14px;
            height: 14px;
            border-radius: 50%;
            background-color: var(--muted, #bdbdbd);
            transition: transform 0.15s ease, background-color 0.15s ease;
        }

        .settings-option-button-2:hover {
            border-color: var(--line, #727272);
        }

        .settings-option-button-2.on { background: var(--accent); border-color: var(--accent); }
        .settings-option-button-2.on:hover { filter: brightness(1.12); }
        .settings-option-button-2.on::after { background: var(--accentText, #242424); transform: translateX(14px); }

        .settings-option-slider {
            display: flex;
            align-items: center;
            flex: none;
            gap: 10px;
        }

        .settings-option-button-3 {
            -webkit-appearance: none;
            appearance: none;
            width: clamp(88px, 12vw, 140px);
            height: 4px;
            border-radius: 4px;
            background: var(--line);
            outline: none;
            cursor: pointer;
        }

        .settings-option-button-3::-webkit-slider-thumb {
            -webkit-appearance: none;
            appearance: none;
            width: 12px;
            height: 12px;
            border-radius: 50%;
            background: var(--accent, #d2d2d2);
            cursor: pointer;
            transition: background-color 0.12s ease;
        }

        .settings-option-button-3::-webkit-slider-thumb:hover {
            filter: brightness(1.12);
        }

        .slider-value {
            background: var(--button, #383838);
            padding: 5px 8px;
            border-radius: 14px;
            color: var(--text, #e2e2e2);
            font-size: 11px;
            font-weight: 500;
            font-variant-numeric: tabular-nums;
            text-align: right;
        }

        .hub-background {
            display: flex;
            flex-direction: column;
            gap: 10px;
            box-sizing: border-box;
            padding: 14px 16px 12px;
            background-color: var(--surface, #242424);
        }

        .hub-toolbar { flex: none; }
        .hub-query {
            flex: 1;
            min-width: 0;
            height: 34px;
            padding: 0 14px;
            color: var(--muted, #b6b6b6);
            border-radius: 20px;
            background: var(--button, #303030);
        }
        .hub-query:focus-within { outline: 1px solid var(--muted, #b6b6b6); }
        .hub-search {
            flex: 1;
            min-width: 0;
            background: transparent;
            color: var(--text, #e2e2e2);
            border: none;
            outline: none;
            font: 12px Inter, system-ui, sans-serif;
        }
        .hub-search::placeholder { color: var(--muted, #b6b6b6); }

        .ui-dropdown {
            position: relative;
            flex: none;
            z-index: 1;
        }

        .ui-dropdown.open {
            z-index: 6000;
        }

        #hubProviderDropdown, #hubSortDropdown {
            width: auto;
        }

        .ui-dropdown-trigger { display: flex; align-items: center; gap: 10px; }
        .ui-dropdown.open .ui-dropdown-trigger { background: var(--active, #454545); }

        .ui-dropdown-label {
            overflow: hidden;
            text-overflow: ellipsis;
            white-space: nowrap;
        }

        .ui-dropdown-chevron {
            margin-left: 0;
            width: 12px;
            height: 13px;
            flex: none;
            color: var(--muted);
            transform: rotate(0deg);
            transform-origin: center;
            transition: transform 0.18s cubic-bezier(0.2, 0.8, 0.2, 1), color 0.12s ease;
        }

        .ui-dropdown.open .ui-dropdown-chevron {
            color: var(--text);
            transform: rotate(90deg);
        }

        .ui-dropdown-menu {
            position: absolute;
            top: calc(100% + 6px);
            left: 0;
            z-index: 6000;
            width: max-content;
            min-width: 100%;
            max-width: 240px;
            max-height: 240px;
            margin: 0;
            padding: 4px;
            box-sizing: border-box;
            overflow-y: auto;
            border: 1px solid var(--line, #434343);
            border-radius: 14px;
            background-color: var(--popup, #2b2b2b);
            box-shadow: 0 4px 12px rgba(0, 0, 0, 0.24);
            opacity: 0;
            visibility: hidden;
            transform: translateY(-5px) scale(0.98);
            transform-origin: top center;
            pointer-events: none;
            transition: opacity 0.13s ease, transform 0.17s cubic-bezier(0.2, 0.8, 0.2, 1), visibility 0s linear 0.17s;
        }

        .ui-dropdown.align-right .ui-dropdown-menu {
            right: 0;
            left: auto;
            transform-origin: top right;
        }

        .ui-dropdown.open .ui-dropdown-menu {
            opacity: 1;
            visibility: visible;
            transform: translateY(0) scale(1);
            pointer-events: auto;
            transition: opacity 0.14s ease, transform 0.18s cubic-bezier(0.2, 0.8, 0.2, 1), visibility 0s linear 0s;
        }

        .ui-dropdown-option {
            display: flex;
            align-items: center;
            width: 100%;
            padding: 7px 10px;
            border: 0;
            border-radius: 12px;
            background: transparent;
            color: var(--text, #cfcfcf);
            font-family: inherit;
            font-size: 12px;
            text-align: left;
            white-space: nowrap;
            cursor: pointer;
            transition: background-color 0.1s ease, color 0.1s ease;
        }

        .ui-dropdown-option.selected {
            background-color: var(--active);
            color: var(--text);
            font-weight: 500;
        }

        .ui-dropdown-option:hover,
        .ui-dropdown-option.highlighted {
            background-color: var(--hover, #383838);
            color: var(--text);
        }

        .hub-background button:disabled { opacity: .5; cursor: default; }

        .hub-grid.loading {
            opacity: 0.55;
            pointer-events: none;
        }

        .hub-grid {
            transition: opacity 0.12s ease;
            display: grid;
            grid-template-columns: repeat(auto-fill, minmax(210px, 1fr));
            grid-auto-rows: clamp(252px, calc(100vh - 180px), 300px);
            align-content: start;
            flex: 1;
            min-height: 0;
            gap: 12px;
            padding-right: 4px;
            overflow-x: hidden;
            overflow-y: auto;
        }

        .hub-status-box {
            display: flex;
            grid-column: 1 / -1;
            flex-direction: column;
            align-items: center;
            justify-content: center;
            gap: 10px;
            padding: 0 20px;
            color: var(--muted, #b6b6b6);
            font-size: 12px;
            text-align: center;
        }

        .hub-card {
            display: flex;
            flex-direction: column;
            min-width: 0;
            padding: 7px;
            border-radius: 16px;
            background: var(--card, #303030);
            transition: background-color .16s ease;
        }
        .hub-card:hover { background: var(--hover, #353535); }
        .hub-card-media {
            position: relative;
            flex: 1;
            min-height: 0;
            overflow: hidden;
            border-radius: 11px;
            background: var(--surface, #242424);
        }

        .hub-card-media img {
            position: relative;
            z-index: 1;
            display: block;
            width: 100%;
            height: 100%;
            object-fit: cover;
        }

        .hub-card-fallback {
            position: absolute;
            inset: 0;
            display: flex;
            align-items: center;
            justify-content: center;
            color: var(--muted, #969696);
        }

        .hub-card-fallback svg {
            width: 28px;
            height: 28px;
        }

        .hub-card-body {
            display: flex;
            flex-direction: column;
            height: 144px;
            padding: 10px 5px 5px;
            gap: 7px;
        }

        .hub-card-title {
            display: -webkit-box;
            height: 32px;
            flex: none;
            overflow: hidden;
            color: var(--text, #eaeaea);
            font-size: 13px;
            font-weight: 600;
            line-height: 16px;
            overflow-wrap: anywhere;
            -webkit-box-orient: vertical;
            -webkit-line-clamp: 2;
        }

        .hub-card-tags {
            display: flex;
            flex: none;
            flex-wrap: nowrap;
            height: 19px;
            overflow: hidden;
            gap: 4px;
        }

        .hub-tag {
            min-width: 0;
            max-width: 50%;
            padding: 2px 6px;
            overflow: hidden;
            border-radius: 12px;
            background-color: var(--active, #454545);
            color: var(--muted, #bdbdbd);
            font-size: 10px;
            line-height: 1.3;
            text-overflow: ellipsis;
            white-space: nowrap;
        }

        .hub-tag.key {
            background-color: #3a352b;
            color: #d8c28a;
        }

        .hub-card-desc {
            display: -webkit-box;
            height: 32px;
            flex: none;
            overflow: hidden;
            color: var(--muted, #b6b6b6);
            font-size: 11px;
            line-height: 16px;
            overflow-wrap: anywhere;
            -webkit-box-orient: vertical;
            -webkit-line-clamp: 2;
        }

        .hub-card-actions {
            display: flex;
            flex: none;
            gap: 6px;
            margin-top: auto;
            padding-top: 0;
        }

        .hub-card-btn { flex: 1; height: 30px; padding: 0 6px; background: var(--button); }
        .hub-card-btn:hover:not(:disabled) { background: var(--hover, #545454); }
        .hub-card-btn.primary, .hub-page-btn.active { background: var(--accent, #e2e2e2); color: var(--accentText, #242424); }
        .hub-card-btn.primary:hover:not(:disabled) { filter: brightness(1.12); }

        .hub-pagination {
            display: flex;
            align-items: center;
            justify-content: center;
            flex: none;
            gap: 5px;
            min-height: 30px;
        }

        .hub-pagination[hidden] {
            display: none;
        }

        .hub-page-numbers {
            display: flex;
            align-items: center;
            gap: 4px;
        }

        .hub-page-btn { min-width: 28px; height: 28px; padding: 0 8px; background: transparent; }
        .hub-page-nav { padding: 0 14px; background: var(--button, #383838); }
        .hub-page-ellipsis {
            padding: 0 2px;
            color: #7c7c7c;
            font-size: 12px;
        }

        .left-container-handle {
            position: absolute;
            width: 6px;
            height: 100%;
            z-index: 99999;
            right: 0;
            cursor: e-resize
        }

        .handle {
            position: absolute;
            width: 6px;
            height: 6px;
            z-index: 99999;
        }
        #top-left-handle { top: 0; left: 0; cursor: nw-resize; z-index: 999999; }
        #top-right-handle { top: 0; right: 0; cursor: ne-resize; z-index: 999999; }
        #bottom-left-handle { bottom: 0; left: 0; cursor: sw-resize; z-index: 999999; }
        #bottom-right-handle { bottom: 0; right: 0; cursor: se-resize; z-index: 999999; }
        #left-handle { height: 100%; top: 50%; left: 0; transform: translateY(-50%); cursor: w-resize; }
        #right-handle { height: 100%; top: 50%; right: 0; transform: translateY(-50%); cursor: e-resize; }
        #top-handle { width: 100%; top: 0; left: 50%; transform: translateX(-50%); cursor: n-resize; }
        #bottom-handle { width: 100%; bottom: 0; left: 50%; transform: translateX(-50%); cursor: s-resize; }
        
        .settings-background, .hub-background {
            bottom: 12px;
            border-radius: 16px;
            overflow: hidden;
        }
        #themePanel { padding: 10px 16px 14px; }
        #themePanel .theme-tools h3 { margin: 0 auto 0 0; }
        #themePanel [hidden] { display: none; }
        .theme-tabs, .image-actions, .theme-footer, .library-row {
            display: flex;
            align-items: center;
            gap: 6px;
        }
        .theme-tabs, .theme-footer, .theme-tools, .theme-preview { flex: none; }
        #themePanel :is(.theme-tabs,.image-actions,.theme-footer,.library-row) button,
        #presetList button, #themeName {
            min-width: 0;
            border: 0;
            padding: 8px 12px;
            border-radius: 20px;
            color: var(--text);
            background: var(--button);
            font: 600 12px Inter, system-ui, sans-serif;
            cursor: pointer;
        }
        #themePanel .theme-tabs button { background: transparent; padding: 7px 10px; }
        #themePanel .theme-tabs button[aria-pressed=true] { background: var(--active); }
        #themePanel :is(.theme-tabs,.image-actions,.theme-footer,.library-row,#presetList) button:hover:not(:disabled) {
            background: var(--hover);
        }
        #themePanel button:disabled { opacity: .5; cursor: default; }
        #themeImport { margin-left: auto; }
        #themePanel .theme-tabs :is(#themeImport,#themeExport) { background: var(--surface); }
        #themePanel .theme-tabs :is(#themeImport,#themeExport):hover { background: var(--hover); }
        #themeName { flex: 1; cursor: text; background: var(--surface); padding-left: 15px; }
        #themeName::placeholder { color: var(--muted); }
        #themePanel .theme-footer #themeCopy { padding-inline: 19px; }
        .theme-scroll { flex: 1; overflow: auto; min-height: 0; padding: 0 5px 0 2px; }
        .theme-scroll::-webkit-scrollbar-thumb { background: var(--muted); }
        .theme-scroll h4 { font-size: 12px; margin: 6px 0 9px; }
        #savedList, #themeImage { font-size: 12px; color: var(--muted); }
        #presetList { display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: 7px; margin-bottom: 14px; }
        #presetList button, #themePanel .library-row button:first-child {
            display: flex;
            align-items: center;
            gap: 10px;
            background: var(--surface);
            height: 42px;
        }
        #themePanel button:not([data-selected=true]) .lucide-check { display: none; }
        #themePanel button[data-selected=true] {
            box-shadow: inset 0 0 0 1px var(--accent);
        }
        #themePanel button[data-selected=true] .lucide-check {
            flex: none;
            color: var(--accent);
            margin-left: auto;
        }
        .preset-dots { display: flex; padding-left: 4px; }
        .preset-dots i { width: 14px; height: 14px; border-radius: 50%; border: 1px solid var(--surface); margin-left: -4px; }
        .library-row { margin: 4px 0; }
        .library-row button:first-child { flex: 1; overflow-wrap: anywhere; text-align: left; }
        .image-actions { gap: 12px; margin: 12px 0; }
        #imageDim { accent-color: var(--accent); flex: 1; }
        #dimValue { width: 5ch; }
        #themePanel .theme-preview { padding: 7px 13px; }
        .theme-preview, .editor-container { position: relative; isolation: isolate; }
        .with-wallpaper .editor-container::before, .with-wallpaper .theme-preview::before {
            content: "";
            position: absolute;
            inset: 0;
            z-index: -1;
            background: var(--wallpaper) center / cover no-repeat;
            opacity: var(--image-opacity);
            border-radius: inherit;
            pointer-events: none;
        }
        .with-wallpaper .editor-container :is(.monaco-editor,.monaco-editor-background,.margin) {
            background-color: transparent !important;
        }
        @media (max-height: 490px) {
            #themePanel:not([hidden]) { gap: 6px; }
            #presetList button { height: 36px; }
        }
        .seperator { display: none; }
        /* New UI settings. Keep navigation and content moving independently. */
        @keyframes settingsEnter {
            from { opacity: 0; transform: translateY(8px); }
            to { opacity: 1; transform: none; }
        }
        @keyframes settingsReveal {
            from { opacity: .35; transform: translateX(10px); }
            to { opacity: 1; transform: none; }
        }
        @keyframes presetSelected {
            from { opacity: 0; transform: scale(.55); }
            to { opacity: 1; transform: scale(1); }
        }
        @media (prefers-reduced-motion: no-preference) {
            .settings-background:not(.view-inactive, .reduce-motion) .settings-page {
                animation: settingsEnter 220ms cubic-bezier(.2,.75,.25,1);
            }
            .settings-background:not(.reduce-motion) .settings-section:not([hidden]),
            .settings-background:not(.reduce-motion) #themePanel > :is(.theme-scroll, #themeFields, .theme-preview):not([hidden]) {
                animation: settingsReveal 190ms cubic-bezier(.2,.75,.25,1);
            }
            .settings-background:not(.reduce-motion) .settings-rail nav {
                position: relative;
                isolation: isolate;
                grid-auto-rows: 1fr;
            }
            .settings-background:not(.reduce-motion) .settings-rail nav::before {
                content: "";
                position: absolute;
                inset: 0;
                height: calc((100% - 15px) / 4);
                border-radius: 22px;
                background: var(--active);
                pointer-events: none;
                z-index: -1;
                transition: transform 240ms cubic-bezier(.2,.8,.2,1);
            }
            .settings-rail nav:has([aria-controls="editorPanel"][aria-pressed=true])::before {
                transform: translateY(calc(100% + 5px));
            }
            .settings-rail nav:has([aria-controls="themePanel"][aria-pressed=true])::before {
                transform: translateY(calc(300% + 15px));
            }
            .settings-background:not(.reduce-motion) .settings-rail nav button[aria-pressed=true] {
                background: transparent;
            }
            .settings-background:not(.reduce-motion) :is(.settings-rail, #themePanel) button {
                transition: transform 140ms ease, background-color 160ms ease, box-shadow 160ms ease;
            }
            .settings-background:not(.reduce-motion) #presetList button:hover {
                transform: translateY(-2px);
            }
            .settings-background:not(.reduce-motion) :is(.settings-rail, #themePanel) button:active:not(:disabled) {
                transform: scale(.97);
            }
            .settings-background:not(.reduce-motion) #themePanel button[data-selected=true] .lucide-check {
                animation: presetSelected 180ms ease-out;
            }
        }
        @media (prefers-reduced-motion: reduce) {
            .settings-page *, .settings-page *::after { transition: none !important; }
        }

        .settings-rail nav:has([aria-controls="effectsPanel"][aria-pressed=true])::before {
            transform: translateY(calc(200% + 10px));
        }
        .season-picker { display: flex; gap: 5px; margin: 12px 0; }
        .season-picker button {
            flex: 1;
            border: none;
            border-radius: 20px;
            padding: 8px;
            color: var(--text);
            background: var(--button);
            font: 600 12px Inter, system-ui, sans-serif;
            cursor: pointer;
        }
        .season-picker button:hover { background: var(--hover); }
        .season-picker button[aria-pressed=true] { background: var(--accent); color: var(--accentText); }
        #seasonPreview {
            position: relative;
            height: clamp(70px, 17vh, 160px);
            border-radius: 14px;
            overflow: hidden;
        }
        .season-control {
            display: flex;
            align-items: center;
            gap: 12px;
            font-size: 13px;
            font-weight: 600;
            padding: 9px 0;
        }
        .season-control input { width: 45%; margin-left: auto; accent-color: var(--accent); }
        .season-control output { width: 52px; color: var(--muted); font-size: 12px; text-align: right; }
        .season-layer {
            position: absolute;
            inset: 0;
            width: 100%;
            height: 100%;
            pointer-events: none;
        }
        .editor-container > .season-layer { z-index: -1; opacity: .52; }
        .editor-container.has-season :is(.monaco-editor, .monaco-editor-background, .margin) {
            background-color: transparent !important;
        }
        .layout-switch { justify-content: center; }
        .settings-rail #resetEditorSettings { margin-top: 0; }
        .settings-rail .layout-switch { margin-top: auto; }
    </style>
    <style>
        html.maximized .handle,
        html.maximized #maximize .lucide-square,
        html:not(.maximized) #maximize .lucide-copy { display: none; }
        #quickBlur svg { width: 17px; height: 17px; }
        #quickBlur[aria-pressed="true"] { background: var(--accent, #e2e2e2); color: var(--accentText, #242424); }
        #quickBlur[aria-pressed="true"] .lucide-eye,
        #quickBlur:not([aria-pressed="true"]) .lucide-eye-off { display: none; }

        /* Conceal Monaco itself, including its minimap and widgets. Only the
           decorative placeholder is blurred, never the actual document. */
        .script-hidden .editor-container { position: relative; }
        .script-hidden .editor-container > :not(.season-layer, .privacy-lines),
        .script-hidden .monaco-menu-container, .script-hidden .monaco-quick-input-widget {
            visibility: hidden !important;
            opacity: 0 !important;
            pointer-events: none;
        }
        .script-hidden .editor-container::after {
            content: "Script hidden";
            position: absolute;
            inset: 50% auto auto 50%;
            transform: translate(-50%, -50%);
            background: var(--popup, #303030);
            color: var(--text, #e2e2e2);
            border: 1px solid var(--line, #454545);
            border-radius: 22px;
            padding: 10px 18px;
            font: 600 13px Inter, system-ui, sans-serif;
        }
        .script-hidden .editor-container > .privacy-lines {
            opacity: .45;
            position: absolute;
            inset: 18px 6%;
            display: grid;
            align-content: start;
            gap: 12px;
            filter: blur(6px);
            pointer-events: none;
        }
        .privacy-lines { display: none; }
        .privacy-lines i { height: 9px; background: var(--code, #b0c4de); border-radius: 5px; }
        .privacy-lines i:nth-child(3n) { background: var(--keyword, #c586c0); margin-left: 5%; }
        .privacy-lines i:nth-child(4n) { background: var(--string, #ce9178); margin-left: 9%; }
        /*console-styles*/
        #layoutPicker {
            position: fixed;
            inset: 0;
            z-index: 99;
            background: #242424;
            color: #e2e2e2;
            font: 14px Inter, system-ui, sans-serif;
            text-align: center;
            overflow: auto;
        }
        #layoutPicker:not([hidden]) { display: grid; place-items: center; }
        .layout-options { width: min(90%, 1050px); padding: 38px 0 20px; }
        .layout-options h1 { margin: 0; font-size: 24px; letter-spacing: -.65px; }
        .layout-options p { margin: 8px 0 24px; color: #b6b6b6; font-size: 13px; }
        .layout-previews { display: grid; grid-template-columns: 1fr 1fr; gap: 18px; }
        .layout-previews button {
            padding: 9px;
            border: 1px solid #454545;
            background: #303030;
            border-radius: 18px;
            color: inherit;
            cursor: pointer;
            min-width: 0;
        }
        .layout-previews button:hover, .layout-previews button:focus-visible {
            background: #383838;
            border-color: #e2e2e2;
        }
        .layout-previews button:focus-visible { outline: 2px solid #e2e2e2; outline-offset: 3px; }
        .layout-previews img { display: block; width: 100%; height: auto; border-radius: 10px; }
        .layout-previews span {
            display: flex;
            align-items: center;
            justify-content: space-between;
            padding: 13px 9px 5px;
            font: 600 16px Inter, system-ui, sans-serif;
        }
        .layout-previews span svg { width: 20px; height: 20px; }
        #layoutError { margin-top: 10px; color: #ffacac; }
        #layoutError:empty { display: none; }
        .startup {
            color: var(--text, #e2e2e2);
            position: fixed;
            inset: 0;
            z-index: 100;
            display: grid;
            place-content: center;
            justify-items: center;
            gap: 16px;
            background: var(--shell, #303030);
            font: 700 21px Inter, system-ui, sans-serif;
            letter-spacing: -.7px;
            user-select: none;
            transition: opacity .22s ease;
        }
        .startup svg {
            width: 49px;
            height: 56px;
            color: var(--accent, #e2e2e2);
            animation: unfold .52s cubic-bezier(.2,.85,.28,1) both;
        }
        .startup-track {
            width: 132px;
            height: 5px;
            margin-top: 5px;
            border-radius: 12px;
            background: var(--active, #454545);
            overflow: hidden;
        }
        .startup-track::after {
            display: block;
            content: "";
            width: 40%;
            height: 100%;
            border-radius: inherit;
            background: var(--accent, #e2e2e2);
            animation: sweep .85s ease-in-out infinite alternate;
        }
        @keyframes unfold {
            from { opacity: 0; transform: translateY(9px) scale(.78) rotate(-10deg); }
            to { opacity: 1; transform: none; }
        }
        @keyframes sweep {
            from { transform: translateX(0); }
            to { transform: translateX(150%); }
        }
        .choosing .top-island { visibility: hidden; }
        .choosing .window-controls, .starting .window-controls { position: relative; z-index: 101; }
        .starting .top-island, .starting .main-background { visibility: hidden; }
        .startup.leaving { opacity: 0; pointer-events: none; }
        @media (prefers-reduced-motion: reduce) {
            .startup { transition: none; }
            .startup svg, .startup-track::after { animation: none; }
            .startup-track::after { width: 100%; }
        }
    </style>
    <script>
        document.documentElement.classList.toggle('script-hidden', /*blur-script*/false);
        let originalUI = /*original-ui*/false;
        function selectStyles(original) {
            document.getElementById('originalStyles').media = original ? 'all' : 'not all';
            document.getElementById('capsuleStyles').media = original ? 'not all' : 'all';
        }
        selectStyles(originalUI);
        const initialColors = /*saved-theme*/{};
        for (const key of ['shell', 'text', 'accent', 'active', 'surface', 'muted']) {
            if (initialColors[key]) document.documentElement.style.setProperty('--' + key, initialColors[key]);
        }
    </script>
</head>
<body class="starting">
    <section id="layoutPicker" aria-labelledby="layoutTitle" hidden>
        <div class="layout-options">
            <h1 id="layoutTitle">Choose your layout</h1>
            <p>You can switch layouts anytime in Settings.</p>
            <div class="layout-previews">
                <button type="button" data-layout="old" aria-label="Old UI">
                    <img alt="" width="980" height="525" draggable="false" src="__OLD_PREVIEW__">
                    <span>Old UI{{lucide:arrow-right}}</span>
                </button>
                <button type="button" data-layout="new" aria-label="New UI">
                    <img alt="" width="980" height="525" draggable="false" src="__NEW_PREVIEW__">
                    <span>New UI{{lucide:arrow-right}}</span>
                </button>
            </div>
            <div id="layoutError" role="alert"></div>
        </div>
    </section>
    <div class="startup" role="status" aria-label="Loading BetterIncognito">
        <svg viewBox="0 0 21 24" aria-hidden="true"><use href="#brandMark"/></svg>
        BetterIncognito
        <div class="startup-track" aria-hidden="true"></div>
    </div>
    <script>
        // Install the fallback before the external editor loader can block or fail.
        const layoutPicker = document.getElementById('layoutPicker');
        const chooseOnLaunch = /*choose-layout*/false;
        const finishStartup = (() => {
            const splash = document.querySelector('.startup');
            const motion = matchMedia('(prefers-reduced-motion: reduce)');
            const started = performance.now();
            let finishing = false;
            function finish() {
                if (finishing) return;
                finishing = true;
                clearTimeout(deadline);
                const delay = motion.matches ? 0 : Math.max(0, 650 - (performance.now() - started));
                setTimeout(() => {
                    if (chooseOnLaunch) {
                        document.body.classList.add('choosing');
                        document.querySelector('.main-background').inert = true;
                        layoutPicker.hidden = false;
                    }
                    document.body.classList.remove('starting');
                    document.dispatchEvent(new Event('startupfinished'));
                    splash.classList.add('leaving');
                    setTimeout(() => splash.remove(), motion.matches ? 0 : 240);
                }, delay);
            }
            const deadline = setTimeout(finish, 6000);
            return finish;
        })();
    </script>
    <div id="top-left-handle" class="handle"></div>
    <div id="top-right-handle" class="handle"></div>
    <div id="bottom-left-handle" class="handle"></div>
    <div id="bottom-right-handle" class="handle"></div>
    <div id="left-handle" class="handle"></div>
    <div id="right-handle" class="handle"></div>
    <div id="top-handle" class="handle"></div>
    <div id="bottom-handle" class="handle"></div>
    <div class="drag">
        <div class="left-drag-bar">
            
            <svg width="21" height="24" viewBox="0 0 21 24" aria-hidden="true">
                <g id="brandMark">
                    <path fill="#969696" d="M2 1h10a6 6 0 0 1 0 12H2z"/>
                    <path fill="currentColor" d="M2 1l14 10a6.5 6.5 0 0 1-4 12H2l13-10L2 4z"/>
                    <path fill="var(--muted, #b6b6b6)" d="M2 5l10 7-10 8z"/>
                </g>
            </svg>
            <h2>BetterIncognito</h2>
            <div class="seperator"></div>
            <span id="version_app">v3</span>
        </div>
        <div class="top-island">
            <div class="top-navigation">
            <button type="button" class="icon-container capsule" aria-label="Editor">{{lucide:code-xml}}<span><span>Editor</span></span></button>
            <button type="button" class="icon-container capsule" aria-label="Cloud Scripts">{{lucide:cloud}}<span><span>Cloud Scripts</span></span></button>
            <button type="button" class="icon-container capsule" aria-label="Settings">{{lucide:settings}}<span><span>Settings</span></span></button>
            </div>
        </div>
        <div class="window-controls">
            <button type="button" class="window-button" id="minimize" aria-label="Minimize" title="Minimize">{{lucide:minus}}</button>
            <button type="button" class="window-button" id="maximize" aria-label="Maximize" title="Maximize">{{lucide:square}}{{lucide:copy}}</button>
            <button type="button" class="window-button" id="close" aria-label="Close" title="Close">{{lucide:x}}</button>
        </div>
    </div>
    <div class="settings-background view-inactive" inert aria-hidden="true">
        <div class="settings-page">
            <div class="settings-rail">
                <h2 class="page-title">Settings</h2>
                <nav aria-label="Settings sections">
                    <button type="button" aria-controls="windowPanel" aria-pressed="true">Window</button>
                    <button type="button" aria-controls="editorPanel" aria-pressed="false">Editor</button>
                    <button type="button" aria-controls="effectsPanel" aria-pressed="false">Effects</button>
                    <button type="button" aria-controls="themePanel" aria-pressed="false">Themes <small>Beta</small></button>
                </nav>
                <button type="button" class="settings-option-button-1 layout-switch" id="switchLayout">Use Old UI</button>
                <button type="button" id="resetEditorSettings" class="settings-option-button-1">{{lucide:rotate-ccw}}Reset preferences</button>
            </div>
            <section id="windowPanel" class="settings-section">
                <h3 class="settings-section-title">{{lucide:app-window}}Window</h3>
                <div class="settings-card">
                    <div class="setting-option">
                        <div class="settings-option-info">
                            <span class="settings-title">Always on top</span>
                            <span class="settings-description">Keep this window above other apps.</span>
                        </div>
                        <button type="button" class="settings-option-button-2" data-action="topMost" aria-label="Always on top"></button>
                    </div>
                    <div class="setting-option">
                        <div class="settings-option-info">
                            <span class="settings-title">Lock window size</span>
                            <span class="settings-description">Prevent resizing from the edges.</span>
                        </div>
                        <button type="button" class="settings-option-button-2" data-action="lockSize" aria-label="Lock Window Size"></button>
                    </div>
                    <div class="setting-option">
                        <div class="settings-option-info">
                            <span class="settings-title">Reduce animations</span>
                            <span class="settings-description">Limit motion in the interface.</span>
                        </div>
                        <button type="button" class="settings-option-button-2" data-action="reduceAnimations" aria-label="Reduce Animations"></button>
                    </div>
                </div>
            </section>
            <section id="editorPanel" class="settings-section" hidden>
                <h3 class="settings-section-title">{{lucide:square-code}}Editor</h3>
                <div class="settings-card">
                    <div class="setting-option">
                        <div class="settings-option-info">
                            <span class="settings-title">Show console</span>
                            <span class="settings-description">Display the output panel below the editor.</span>
                        </div>
                        <button type="button" class="settings-option-button-2" id="consoleToggle" data-action="console" aria-label="Show console"></button>
                    </div>
                    <div class="setting-option">
                        <div class="settings-option-info">
                            <span class="settings-title">Blur script</span>
                            <span class="settings-description">Hide code in every tab. File names and console output stay visible.</span>
                        </div>
                        <button type="button" id="blurScript" class="settings-option-button-2" aria-label="Blur script"></button>
                    </div>
                    <div class="setting-option">
                        <div class="settings-option-info">
                            <span class="settings-title">Font size</span>
                            <span class="settings-description">10 to 28 pixels</span>
                        </div>
                        <div class="settings-option-slider">
                            <input type="range" id="fontSizeSlider" class="settings-option-button-3" min="10" max="28" step="1" value="14" aria-label="Font Size">
                            <span class="slider-value">14px</span>
                        </div>
                    </div>
                    <div class="setting-option">
                        <div class="settings-option-info">
                            <span class="settings-title">Auto-completion</span>
                            <span class="settings-description">Suggest code as you type.</span>
                        </div>
                        <button type="button" class="settings-option-button-2" data-setting="luaSuggestions" aria-label="Auto-Completion"></button>
                    </div>
                    <div class="setting-option">
                        <div class="settings-option-info">
                            <span class="settings-title">Minimap</span>
                            <span class="settings-description">Show a preview beside your code.</span>
                        </div>
                        <button type="button" class="settings-option-button-2" data-setting="minimap" aria-label="Minimap"></button>
                    </div>
                    <div class="setting-option">
                        <div class="settings-option-info">
                            <span class="settings-title">Smooth cursor</span>
                            <span class="settings-description">Animate cursor movement.</span>
                        </div>
                        <button type="button" class="settings-option-button-2" data-setting="smoothCursor" aria-label="Smooth Cursor"></button>
                    </div>
                    <div class="setting-option">
                        <div class="settings-option-info">
                            <span class="settings-title">Smooth scrolling</span>
                            <span class="settings-description">Ease between scroll positions.</span>
                        </div>
                        <button type="button" class="settings-option-button-2" data-setting="smoothScroll" aria-label="Smooth scrolling"></button>
                    </div>
                </div>
            </section>
            <section class="settings-section" id="effectsPanel" hidden>
                <h3 class="settings-section-title">{{lucide:sparkles}}Seasonal effects</h3>
                <div class="season-picker" aria-label="Preview a season">
                    <button type="button">Christmas</button>
                    <button type="button">Halloween</button>
                    <button type="button">Easter</button>
                </div>
                <div id="seasonPreview" aria-hidden="true"></div>
                <div class="setting-option">
                    <div class="settings-option-info">
                        <span class="settings-title" id="seasonLabel"></span>
                        <span class="settings-description" id="seasonDescription"></span>
                    </div>
                    <button type="button" class="settings-option-button-2" id="seasonEnabled" aria-labelledby="seasonLabel"></button>
                </div>
                <label class="season-control">Speed
                    <input type="range" id="seasonSpeed" min="25" max="200" step="5">
                    <output for="seasonSpeed"></output>
                </label>
                <label class="season-control">Density
                    <input type="range" id="seasonDensity" min="5" max="100" step="5">
                    <output for="seasonDensity"></output>
                </label>
            </section>
            <section class="settings-section" id="themePanel" hidden>
                <div class="theme-tools">
                    <h3 class="settings-section-title">{{lucide:palette}}Themes <small>Beta</small></h3>
                    <button id="themeUndo">Revert</button>
                    <button id="themeSave">Apply</button>
                </div>
                <nav class="theme-tabs" aria-label="Theme tools">
                    <button aria-controls="themeLibrary" aria-pressed="true">Library</button>
                    <button aria-controls="themeFields" aria-pressed="false">Colors</button>
                    <button aria-controls="themeImage" aria-pressed="false">Image</button>
                    <button id="themeImport">Import JSON</button>
                    <button id="themeExport">Export JSON</button>
                </nav>
                <div class="theme-preview" aria-label="Theme preview">
                    <div><span>1</span> <b>local</b> name = <i>"Hello"</i><br><span>2</span> <em>print</em>(name) <u>-- Preview</u></div>
                    <strong>Button</strong>
                </div>
                <div id="themeLibrary" class="theme-scroll">
                    <h4>Presets</h4>
                    <div id="presetList"></div>
                    <h4>My themes</h4>
                    <div id="savedList"></div>
                </div>
                <div id="themeFields" aria-label="Theme colors" hidden></div>
                <div id="themeImage" class="theme-scroll" hidden>
                    <div class="image-actions">
                        <button id="chooseImage">Choose image</button>
                        <button id="removeImage">Remove</button>
                        <span>PNG, JPEG or WebP · up to 10 MB</span>
                    </div>
                    <label class="image-actions">Dimming
                        <input type="range" id="imageDim" min="0" max="100" value="70">
                        <output id="dimValue" for="imageDim">70%</output>
                    </label>
                    <p>Images are stored locally and included in exported JSON.</p>
                </div>
                <div class="theme-footer">
                    <input type="text" id="themeName" placeholder="Theme name" maxlength="40" aria-label="Theme name">
                    <button id="themeCopy">Save as</button>
                </div>
                <input id="imageFile" type="file" accept="image/png,image/jpeg,image/webp" hidden>
                <input id="themeFile" type="file" accept=".json,application/json" hidden>

            </section>
        </div>
    </div>

    <div class="hub-background view-inactive" inert aria-hidden="true">
        <div class="hub-toolbar">
            <h2 class="page-title">Cloud Scripts</h2>
            <label class="hub-query">
                {{lucide:search}}
                <input type="text" id="hubSearch" class="hub-search" placeholder="Search scripts or games..." maxlength="80" aria-label="Search cloud scripts">
            </label>
            <div id="hubProviderDropdown" class="ui-dropdown"></div>
            <div id="hubSortDropdown" class="ui-dropdown align-right"></div>
        </div>
        <div id="hubGrid" class="hub-grid"></div>
        <div class="hub-pagination" id="hubPagination">
            <button type="button" id="hubPrevPage" class="hub-page-btn hub-page-nav" aria-label="Previous page">Prev</button>
            <div class="hub-page-numbers" id="hubPageNumbers"></div>
            <button type="button" id="hubNextPage" class="hub-page-btn hub-page-nav" aria-label="Next page">Next</button>
        </div>
    </div>

    <div class="main-background" aria-hidden="false">
        <div class="left-container" id="explorer" hidden>
            <div class="left-container-handle"></div>
            <div class="bottom-left-container">
                <div class="folder-section">
                    <div class="folder-header" data-folder="scripts">
                        {{lucide:folder}}
                        <span>Scripts</span>
                        {{lucide:chevron-right folder-arrow collapse-icon rotated}}
                    </div>
                    <div class="files-container-wrapper">
                        <div class="files-container scripts-files"></div>
                    </div>
                </div>
                <div class="folder-section">
                    <div class="folder-header" data-folder="workspace">
                        {{lucide:folder}}
                        <span>Workspace</span>
                        {{lucide:chevron-right folder-arrow collapse-icon rotated}}
                    </div>
                    <div class="files-container-wrapper">
                        <div class="files-container workspace-files"></div>
                    </div>
                </div>
            </div>
        </div>
        <div class="main-container">
            <div class="tabs-wrapper">
                <button type="button" class="capsule" id="filesToggle" aria-label="Files" aria-controls="explorer" aria-expanded="false">{{lucide:folder}}<span><span>Files</span></span></button>
                <div class="tabs-gradient-wrapper">
                    <div class="tabs-container"></div>
                </div>
                <button type="button" class="capsule" id="newTab" aria-label="New tab">{{lucide:plus}}<span><span>New tab</span></span></button>
                <button type="button" id="quickBlur" class="capsule" aria-label="Blur script">
                    {{lucide:eye}}{{lucide:eye-off}}<span><span>Blur script</span></span>
                </button>
                <button type="button" class="capsule editor-action" id="execute" aria-label="Execute">{{lucide:play}}<span><span>Execute</span></span></button>
            </div>
            <div class="editor-container"></div>
            <!--console-panel-->
            <div class="actions">
                <div class="action-buttons">
                    <button type="button" class="capsule editor-action" id="clear" aria-label="Clear">{{lucide:eraser}}<span><span>Clear</span></span></button>
                    <button type="button" id="openEditorFile" class="capsule editor-action" aria-label="Open file">
                        {{lucide:file-input}}
                        <span><span>Open file</span></span>
                    </button>
                    <button type="button" id="saveEditorFile" class="capsule editor-action" aria-label="Save file">
                        {{lucide:save}}
                        <span><span>Save file</span></span>
                    </button>
                    <button type="button" class="capsule" id="console" aria-controls="consolePanel" aria-expanded="false" aria-label="Console">{{lucide:square-terminal}}<span><span>Console</span></span></button>
                </div>
                <div class="status-holder">
                    <button type="button" class="capsule" id="attach" aria-label="Attach">{{lucide:plug}}<span><span>Attach</span></span></button>
                    <div class="holder" role="status">
                        <div class="status"></div>
                        <span id="statusText" class="status-label">Status</span>
                    </div>
                </div>
            </div>
        </div>
    </div>
    <script src="monaco/loader.js"></script>
    <script>
        function makeIcon(markup) {
            const template = document.createElement('template');
            template.innerHTML = markup;
            return template.content.firstElementChild;
        }

        const versionLabel = document.querySelector('#version_app')
        const editorContainer = document.querySelector('.editor-container');
        const tabsContainer = document.querySelector('.tabs-container');
        const newTabButton = document.getElementById('newTab');
        const attachButton = document.getElementById('attach');
        const executeButton = document.getElementById('execute');
        const dragRegion = document.querySelector('.drag')
        const statusDiv = document.querySelector('.status');
        const statusText = document.getElementById('statusText');
        let injecting = false;

        function setStatus(kind) {
            if (statusDiv) statusDiv.className = 'status' + (kind ? ' ' + kind : '');
            if (statusText) statusText.textContent = originalUI ? 'Status' : kind === 'on' ? 'Attached' : kind === 'busy' ? 'Connecting…' : 'Disconnected';
        }

        function refreshStatus() {
            if (statusRequestPending) return Promise.resolve();
            statusRequestPending = true;
            return pywebview.api.GetStatus().then(response => {
                const result = JSON.parse(response);
                injectionState = result.attached;
                if (result.attached) {
                    setStatus('on');
                } else {
                    setStatus('');
                }
            }).catch(error => {
                console.error('Error fetching status:', error);
            }).finally(() => {
                statusRequestPending = false;
            });
        }

        setInterval(() => {
            if (!injecting && !document.hidden) refreshStatus();
        }, 3000);
        const minimize = document.querySelector('#minimize')
        const closeButton = document.querySelector('#close');
        const folderHeaders = document.querySelectorAll('.folder-header');
        const consoleButton = document.getElementById('console');
        const leftContainer = document.querySelector('.left-container');
        const resizeHandle = document.querySelector('.left-container-handle');
        const topIsland = document.querySelectorAll('.top-navigation > .icon-container')

        const settingsType2Buttons = document.querySelectorAll('.settings-option-button-2:not(#seasonEnabled, #blurScript)');
        const fontSizeSlider = document.getElementById('fontSizeSlider');
        const resetEditorSettingsButton = document.getElementById('resetEditorSettings');
        const editorSettingDefaults = { luaSuggestions: true, minimap: true, smoothCursor: true, smoothScroll: true, fontSize: 14 };
        let editorSuggestionsEnabled = editorSettingDefaults.luaSuggestions;

        function setToggleVisual(button, enabled) {
            button.setAttribute('data-enabled', String(enabled));
            button.setAttribute('aria-pressed', String(enabled));
            button.classList.toggle('on', enabled);
        }

        const mainBackground = document.querySelector('.main-background');
        const settingsBackground = document.querySelector('.settings-background');
        const hubBackground = document.querySelector('.hub-background');
        let activeNavigationView = 0;
const autocompleteData = Object.create(null);
const autocompleteMeta = Object.create(null);
const autocompleteEnums = Object.create(null);
const autocompleteGlobals = new Map();
const autocompleteSet = new Map();
const autocompleteServices = new Map();
const autocompleteClassDocs = Object.create(null);
const luaKeywords = 'and break continue do else elseif end for function if in local not or repeat return then until while'.split(' ');
const luaConstants = 'true false nil'.split(' ');
const completionSnippets = [
    { label: 'function', kind: 'snippet', detail: 'Function declaration', insertText: 'function ${1:name}()\n\t$0\nend' },
    { label: 'local function', kind: 'snippet', detail: 'Local function', insertText: 'local function ${1:name}()\n\t$0\nend' },
    { label: 'if', kind: 'keyword', detail: 'If statement', insertText: 'if ${1:condition} then\n\t$0\nend' },
    { label: 'if else', kind: 'keyword', detail: 'If/else statement', insertText: 'if ${1:condition} then\n\t$0\nelse\n\t\nend' },
    { label: 'for', kind: 'keyword', detail: 'Numeric for loop', insertText: 'for ${1:var} = ${2:start}, ${3:end}, ${4:step} do\n\t$0\nend' },
    { label: 'for in', kind: 'keyword', detail: 'Generic for loop', insertText: 'for ${1:key}, ${2:value} in pairs(${3:table}) do\n\t$0\nend' },
    { label: 'while', kind: 'keyword', detail: 'While loop', insertText: 'while ${1:condition} do\n\t$0\nend' },
    { label: 'repeat', kind: 'keyword', detail: 'Repeat loop', insertText: 'repeat\n\t$0\nuntil ${1:condition}' },
    { label: 'do', kind: 'keyword', detail: 'Do block', insertText: 'do\n\t$0\nend' },
    { label: 'local', kind: 'keyword', detail: 'Local variable', insertText: 'local ${1:name} = ${0:value}' },
    { label: 'return', kind: 'keyword', detail: 'Return statement', insertText: 'return ${0}' }
];
const snippetLabels = new Set(completionSnippets.map(snippet => snippet.label));
const builtinGlobalFunctions = 'print warn error assert require type typeof tostring tonumber pairs ipairs next pcall xpcall select unpack rawget rawset rawequal rawlen getmetatable setmetatable getfenv setfenv loadstring newproxy collectgarbage wait delay spawn tick time elapsedTime settings UserSettings gcinfo printidentity version stats'.split(' ');
const builtinGlobalNames = 'game workspace script plugin shared _G _VERSION Enum Instance Vector2 Vector3 Vector2int16 Vector3int16 CFrame Color3 BrickColor UDim UDim2 Ray Random TweenInfo NumberRange NumberSequence NumberSequenceKeypoint ColorSequence ColorSequenceKeypoint Rect Region3 Region3int16 Axes Faces PhysicalProperties RaycastParams OverlapParams PathWaypoint DateTime Font SharedTable DockWidgetPluginGuiInfo FloatCurveKey CatalogSearchParams task math string table coroutine os debug utf8 bit32'.split(' ');
const builtinVariableNames = new Set('game workspace script plugin shared _G _VERSION'.split(' '));
const builtinModuleNames = new Set('task math string table coroutine os debug utf8 bit32'.split(' '));
const builtinPreferredServices = 'Players Workspace Lighting ReplicatedStorage ReplicatedFirst ServerScriptService ServerStorage StarterGui StarterPack StarterPlayer Teams Debris SoundService TweenService RunService UserInputService ContextActionService GuiService HttpService DataStoreService MemoryStoreService MessagingService MarketplaceService TeleportService CollectionService PhysicsService PathfindingService LocalizationService TextChatService TextService Chat ProximityPromptService PolicyService BadgeService GamePassService InsertService AssetService AvatarEditorService GroupService SocialService UserService HapticService VRService VoiceChatService VirtualUser ContentProvider KeyframeSequenceProvider Selection Stats CoreGui CaptureService ChangeHistoryService StudioService ScriptEditorService MaterialService LogService ExperienceService MatchmakingService WebSocketService'.split(' ');
const builtinServiceNames = new Set([
    ...builtinPreferredServices,
    ...'AccountService AnimationClipProvider AvatarCreationService CacheableContentProvider ContentProvider CoreGui CorePackages Debris Geometry KeyframeSequenceProvider Lighting Players ReplicatedFirst ReplicatedStorage ScriptContext Selection ServerStorage StarterGui StarterPack StarterPlayer Stats Teams UserGameSettings VirtualUser Workspace'.split(' ')
]);
const preferredServiceOrder = new Map(builtinPreferredServices.map((name, index) => [name, index]));
const dataModelServiceMembers = 'Players Workspace Lighting Teams Debris ReplicatedStorage ReplicatedFirst ServerScriptService ServerStorage StarterGui StarterPack StarterPlayer SoundService Chat TextChatService LocalizationService PathfindingService CollectionService PhysicsService TweenService RunService UserInputService ContextActionService GuiService HttpService DataStoreService MarketplaceService TeleportService MessagingService MemoryStoreService TextService ProximityPromptService'.split(' ');
const characterChildTypes = {
    Humanoid: 'Humanoid',
    HumanoidRootPart: 'BasePart',
    Head: 'BasePart',
    Torso: 'BasePart',
    UpperTorso: 'BasePart',
    LowerTorso: 'BasePart',
    LeftUpperArm: 'BasePart',
    LeftLowerArm: 'BasePart',
    LeftHand: 'BasePart',
    RightUpperArm: 'BasePart',
    RightLowerArm: 'BasePart',
    RightHand: 'BasePart',
    LeftUpperLeg: 'BasePart',
    LeftLowerLeg: 'BasePart',
    LeftFoot: 'BasePart',
    RightUpperLeg: 'BasePart',
    RightLowerLeg: 'BasePart',
    RightFoot: 'BasePart',
    LeftArm: 'BasePart',
    RightArm: 'BasePart',
    LeftLeg: 'BasePart',
    RightLeg: 'BasePart',
    Animate: 'LocalScript',
    Shirt: 'Shirt',
    Pants: 'Pants',
    ShirtGraphic: 'ShirtGraphic',
    BodyColors: 'BodyColors'
};
const builtinLibraries = {
    math: 'abs acos asin atan atan2 ceil clamp cos cosh deg exp floor fmod frexp huge ldexp log log10 max min modf noise pi pow rad random randomseed round sign sin sinh sqrt tan tanh tointeger type ult'.split(' '),
    string: 'byte char find format gmatch gsub len lower match pack packsize rep reverse split sub unpack upper'.split(' '),
    table: 'clear clone concat create find foreach foreachi freeze getn insert isfrozen maxn move pack remove sort unpack'.split(' '),
    task: 'cancel defer delay desynchronize spawn synchronize wait'.split(' '),
    coroutine: 'close create isyieldable resume running status wrap yield'.split(' '),
    os: 'clock date difftime execute exit getenv remove rename setlocale time tmpname'.split(' '),
    debug: 'getconstants getfenv getinfo getlocal getmetatable getproto getprotos getregistry getstack getupvalue gethook info profilebegin profileend setconstant setfenv sethook setlocal setmetatable setstack setupvalue traceback'.split(' '),
    utf8: 'char charpattern codepoint codes graphemes len nfcnormalize nfdnormalize offset'.split(' '),
    bit32: 'arshift band bnot bor btest bxor extract lrotate lshift replace rrotate rshift'.split(' ')
};
const builtinTypes = {
    DataModel: {
        methods: 'BindToClose FindFirstChild FindFirstChildOfClass FindFirstChildWhichIsA GetAttribute GetAttributes GetChildren GetDescendants GetService IsA IsDescendantOf SetAttribute WaitForChild Destroy Clone'.split(' '),
        props: 'Name ClassName Parent PlaceId GameId JobId CreatorId Workspace Players Lighting ReplicatedStorage ReplicatedFirst ServerScriptService ServerStorage StarterGui StarterPack StarterPlayer SoundService TweenService RunService UserInputService HttpService DataStoreService MarketplaceService TeleportService Chat TextChatService Debris CollectionService PhysicsService PathfindingService LocalizationService VirtualUser'.split(' ')
    },
    Workspace: {
        methods: 'FindFirstChild FindFirstChildOfClass GetChildren GetDescendants WaitForChild Raycast GetPartBoundsInBox GetPartBoundsInRadius GetPartsInPart Destroy Clone IsA'.split(' '),
        props: 'CurrentCamera Gravity FallenPartsDestroyHeight FilteringEnabled StreamingEnabled Terrain Name Parent ClassName'.split(' ')
    },
    Script: {
        methods: 'FindFirstChild FindFirstChildOfClass GetChildren GetDescendants WaitForChild Destroy Clone IsA'.split(' '),
        props: 'Source Enabled Disabled Name Parent ClassName'.split(' ')
    },
    Plugin: {
        methods: 'GetMouse SetSetting GetSetting CreateToolbar CreateDockWidgetGui'.split(' '),
        props: []
    },
    Instance: {
        methods: 'new fromExisting FindFirstChild FindFirstChildOfClass FindFirstChildWhichIsA GetAttribute GetAttributes GetChildren GetDescendants IsA IsDescendantOf WaitForChild Destroy Clone'.split(' '),
        props: 'Name ClassName Parent Archivable'.split(' ')
    },
    Vector3: {
        methods: 'new FromNormalId FromAxis Dot Cross Lerp'.split(' '),
        props: 'X Y Z Magnitude Unit Zero One'.split(' ')
    },
    Vector2: {
        methods: 'new Dot Cross Lerp'.split(' '),
        props: 'X Y Magnitude Unit Zero One'.split(' ')
    },
    CFrame: {
        methods: 'new fromEulerAnglesXYZ fromEulerAnglesYXZ Angles lookAt fromAxisAngle fromMatrix Lerp ToWorldSpace ToObjectSpace Inverse'.split(' '),
        props: 'Position Rotation X Y Z LookVector RightVector UpVector'.split(' ')
    },
    Color3: {
        methods: 'new fromRGB fromHSV fromHex toHSV ToHSV'.split(' '),
        props: 'R G B'.split(' ')
    },
    UDim: {
        methods: 'new'.split(' '),
        props: 'Scale Offset'.split(' ')
    },
    UDim2: {
        methods: 'new fromScale fromOffset'.split(' '),
        props: 'X Y Width Height'.split(' ')
    },
    Ray: { methods: 'new'.split(' '), props: 'Origin Direction'.split(' ') },
    Random: { methods: 'new NextNumber NextInteger NextUnitVector Shuffle Clone'.split(' '), props: [] },
    TweenInfo: { methods: 'new'.split(' '), props: 'Time EasingStyle EasingDirection RepeatCount Reverses DelayTime'.split(' ') },
    BrickColor: { methods: 'new random White Gray Black Red Blue Green Yellow'.split(' '), props: 'Name Number Color'.split(' ') }
};
const globalTypeAliases = { game: 'DataModel', workspace: 'Workspace', script: 'Script', plugin: 'Plugin' };
const builtinClassParents = {
    PVInstance: 'Instance',
    BasePart: 'PVInstance',
    Part: 'BasePart',
    FormFactorPart: 'BasePart',
    MeshPart: 'BasePart',
    WedgePart: 'BasePart',
    CornerWedgePart: 'BasePart',
    TrussPart: 'BasePart',
    VehicleSeat: 'BasePart',
    Seat: 'Part',
    SpawnLocation: 'Part',
    UnionOperation: 'Part',
    Model: 'PVInstance',
    Workspace: 'Model',
    WorldModel: 'Model',
    GuiBase2d: 'Instance',
    LayerCollector: 'GuiBase2d',
    ScreenGui: 'LayerCollector',
    BillboardGui: 'LayerCollector',
    SurfaceGui: 'LayerCollector',
    GuiObject: 'GuiBase2d',
    Frame: 'GuiObject',
    TextLabel: 'GuiObject',
    TextButton: 'GuiObject',
    ImageLabel: 'GuiObject',
    ImageButton: 'GuiObject',
    TextBox: 'GuiObject',
    ScrollingFrame: 'GuiObject',
    CanvasGroup: 'GuiObject',
    ViewportFrame: 'GuiObject',
    ValueBase: 'Instance',
    IntValue: 'ValueBase',
    StringValue: 'ValueBase',
    BoolValue: 'ValueBase',
    NumberValue: 'ValueBase',
    ObjectValue: 'ValueBase',
    CFrameValue: 'ValueBase',
    Vector3Value: 'ValueBase',
    BrickColorValue: 'ValueBase',
    Color3Value: 'ValueBase',
    LuaSourceContainer: 'Instance',
    BaseScript: 'LuaSourceContainer',
    Script: 'BaseScript',
    LocalScript: 'BaseScript',
    ModuleScript: 'LuaSourceContainer',
    UIComponent: 'Instance',
    UICorner: 'UIComponent',
    UIStroke: 'UIComponent',
    UIGradient: 'UIComponent',
    UIPadding: 'UIComponent',
    UIListLayout: 'UIComponent',
    UIGridLayout: 'UIComponent',
    UIScale: 'UIComponent',
    UIAspectRatioConstraint: 'UIComponent'
};

const apiMemberTypes = {"parents":{"Instance":"Object","Accoutrement":"Instance","Accessory":"Accoutrement","Hat":"Accoutrement","AdPortal":"Instance","AdService":"Instance","AdvancedDragger":"Instance","AnalyticsService":"Instance","Animation":"Instance","AnimationClip":"Instance","CurveAnimation":"AnimationClip","KeyframeSequence":"AnimationClip","AnimationClipProvider":"Instance","AnimationController":"Instance","AnimationFromVideoCreatorService":"Instance","AnimationFromVideoCreatorStudioService":"Instance","AnimationRigData":"Instance","AnimationStreamTrack":"Instance","AnimationTrack":"Instance","Animator":"Instance","AppUpdateService":"Instance","AssetCounterService":"Instance","AssetDeliveryProxy":"Instance","AssetImportService":"Instance","AssetManagerService":"Instance","AssetPatchSettings":"Instance","AssetService":"Instance","Atmosphere":"Instance","Attachment":"Instance","Bone":"Attachment","AudioAnalyzer":"Instance","AudioChorus":"Instance","AudioCompressor":"Instance","AudioDeviceInput":"Instance","AudioDeviceOutput":"Instance","AudioDistortion":"Instance","AudioEcho":"Instance","AudioEmitter":"Instance","AudioEqualizer":"Instance","AudioFader":"Instance","AudioFlanger":"Instance","AudioListener":"Instance","AudioPitchShifter":"Instance","AudioPlayer":"Instance","AudioReverb":"Instance","AudioSearchParams":"Instance","AvatarChatService":"Instance","AvatarEditorService":"Instance","AvatarImportService":"Instance","Backpack":"Instance","BadgeService":"Instance","BaseImportData":"Instance","AnimationImportData":"BaseImportData","FacsImportData":"BaseImportData","GroupImportData":"BaseImportData","JointImportData":"BaseImportData","MaterialImportData":"BaseImportData","MeshImportData":"BaseImportData","RootImportData":"BaseImportData","BasePlayerGui":"Instance","CoreGui":"BasePlayerGui","PlayerGui":"BasePlayerGui","StarterGui":"BasePlayerGui","RemoteEvent":"BaseRemoteEvent","BaseWrap":"Instance","WrapLayer":"BaseWrap","WrapTarget":"BaseWrap","Beam":"Instance","BindableEvent":"Instance","BindableFunction":"Instance","BodyMover":"Instance","BodyAngularVelocity":"BodyMover","BodyForce":"BodyMover","BodyGyro":"BodyMover","BodyPosition":"BodyMover","BodyThrust":"BodyMover","BodyVelocity":"BodyMover","RocketPropulsion":"BodyMover","Breakpoint":"Instance","BrowserService":"Instance","CacheableContentProvider":"Instance","HSRDataContentProvider":"CacheableContentProvider","MeshContentProvider":"CacheableContentProvider","SolidModelContentProvider":"CacheableContentProvider","CalloutService":"Instance","CaptureService":"Instance","ChangeHistoryService":"Instance","CharacterAppearance":"Instance","BodyColors":"CharacterAppearance","CharacterMesh":"CharacterAppearance","Clothing":"CharacterAppearance","Pants":"Clothing","Shirt":"Clothing","ShirtGraphic":"CharacterAppearance","Skin":"CharacterAppearance","Chat":"Instance","ClickDetector":"Instance","DragDetector":"ClickDetector","Clouds":"Instance","ClusterPacketCache":"Instance","Collaborator":"Instance","CollaboratorsService":"Instance","CollectionService":"Instance","Configuration":"Instance","ConfigureServerService":"Instance","Constraint":"Instance","AlignOrientation":"Constraint","AlignPosition":"Constraint","AngularVelocity":"Constraint","BallSocketConstraint":"Constraint","HingeConstraint":"Constraint","LineForce":"Constraint","LinearVelocity":"Constraint","PlaneConstraint":"Constraint","Plane":"PlaneConstraint","RigidConstraint":"Constraint","RodConstraint":"Constraint","RopeConstraint":"Constraint","SlidingBallConstraint":"Constraint","CylindricalConstraint":"SlidingBallConstraint","PrismaticConstraint":"SlidingBallConstraint","SpringConstraint":"Constraint","Torque":"Constraint","TorsionSpringConstraint":"Constraint","UniversalConstraint":"Constraint","VectorForce":"Constraint","ContentProvider":"Instance","ContextActionService":"Instance","Controller":"Instance","HumanoidController":"Controller","SkateboardController":"Controller","VehicleController":"Controller","ControllerBase":"Instance","AirController":"ControllerBase","ClimbController":"ControllerBase","GroundController":"ControllerBase","SwimController":"ControllerBase","ControllerManager":"Instance","ControllerService":"Instance","CookiesService":"Instance","CorePackages":"Instance","CoreScriptDebuggingManagerHelper":"Instance","CoreScriptSyncService":"Instance","CrossDMScriptChangeListener":"Instance","CustomEvent":"Instance","CustomEventReceiver":"Instance","DataModelMesh":"Instance","BevelMesh":"DataModelMesh","BlockMesh":"BevelMesh","CylinderMesh":"BevelMesh","FileMesh":"DataModelMesh","SpecialMesh":"FileMesh","DataModelSession":"Instance","DataStoreIncrementOptions":"Instance","DataStoreInfo":"Instance","DataStoreKey":"Instance","DataStoreKeyInfo":"Instance","DataStoreObjectVersionInfo":"Instance","DataStoreOptions":"Instance","DataStoreService":"Instance","DataStoreSetOptions":"Instance","Debris":"Instance","DebugSettings":"Instance","DebuggablePluginWatcher":"Instance","DebuggerBreakpoint":"Instance","DebuggerConnection":"Instance","LocalDebuggerConnection":"DebuggerConnection","DebuggerConnectionManager":"Instance","DebuggerLuaResponse":"Instance","DebuggerManager":"Instance","DebuggerUIService":"Instance","DebuggerVariable":"Instance","DebuggerWatch":"Instance","DeviceIdService":"Instance","Dialog":"Instance","DialogChoice":"Instance","DraftsService":"Instance","Dragger":"Instance","DraggerService":"Instance","EulerRotationCurve":"Instance","EventIngestService":"Instance","ExperienceAuthService":"Instance","ExperienceInviteOptions":"Instance","ExperienceNotificationService":"Instance","Explosion":"Instance","FaceAnimatorService":"Instance","FaceControls":"Instance","FaceInstance":"Instance","Decal":"FaceInstance","Texture":"Decal","FacialAnimationRecordingService":"Instance","FacialAnimationStreamingServiceStats":"Instance","FacialAnimationStreamingServiceV2":"Instance","FacialAnimationStreamingSubsessionStats":"Instance","Feature":"Instance","Hole":"Feature","MotorFeature":"Feature","File":"Instance","Fire":"Instance","FlagStandService":"Instance","FloatCurve":"Instance","FlyweightService":"Instance","CSGDictionaryService":"FlyweightService","NonReplicatedCSGDictionaryService":"FlyweightService","Folder":"Instance","ForceField":"Instance","FriendService":"Instance","FunctionalTest":"Instance","GamePassService":"Instance","GameSettings":"Instance","GamepadService":"Instance","Geometry":"Instance","GeometryService":"Instance","GetTextBoundsParams":"Instance","GlobalDataStore":"Instance","DataStore":"GlobalDataStore","OrderedDataStore":"GlobalDataStore","GroupService":"Instance","GuiBase":"Instance","GuiBase2d":"GuiBase","GuiObject":"GuiBase2d","CanvasGroup":"GuiObject","Frame":"GuiObject","GuiButton":"GuiObject","ImageButton":"GuiButton","TextButton":"GuiButton","GuiLabel":"GuiObject","ImageLabel":"GuiLabel","TextLabel":"GuiLabel","ScrollingFrame":"GuiObject","TextBox":"GuiObject","VideoFrame":"GuiObject","ViewportFrame":"GuiObject","LayerCollector":"GuiBase2d","BillboardGui":"LayerCollector","PluginGui":"LayerCollector","DockWidgetPluginGui":"PluginGui","QWidgetPluginGui":"PluginGui","ScreenGui":"LayerCollector","GuiMain":"ScreenGui","SurfaceGuiBase":"LayerCollector","AdGui":"SurfaceGuiBase","SurfaceGui":"SurfaceGuiBase","GuiBase3d":"GuiBase","FloorWire":"GuiBase3d","InstanceAdornment":"GuiBase3d","SelectionBox":"InstanceAdornment","PVAdornment":"GuiBase3d","HandleAdornment":"PVAdornment","BoxHandleAdornment":"HandleAdornment","ConeHandleAdornment":"HandleAdornment","CylinderHandleAdornment":"HandleAdornment","ImageHandleAdornment":"HandleAdornment","LineHandleAdornment":"HandleAdornment","SphereHandleAdornment":"HandleAdornment","WireframeHandleAdornment":"HandleAdornment","ParabolaAdornment":"PVAdornment","SelectionSphere":"PVAdornment","PartAdornment":"GuiBase3d","HandlesBase":"PartAdornment","ArcHandles":"HandlesBase","Handles":"HandlesBase","SurfaceSelection":"PartAdornment","SelectionLasso":"GuiBase3d","SelectionPartLasso":"SelectionLasso","SelectionPointLasso":"SelectionLasso","GuiService":"Instance","GuidRegistryService":"Instance","HapticService":"Instance","HeightmapImporterService":"Instance","HiddenSurfaceRemovalAsset":"Instance","Highlight":"Instance","Hopper":"Instance","HttpRbxApiService":"Instance","HttpRequest":"Instance","HttpService":"Instance","Humanoid":"Instance","HumanoidDescription":"Instance","IKControl":"Instance","ILegacyStudioBridge":"Instance","LegacyStudioBridge":"ILegacyStudioBridge","IXPService":"Instance","AssetImportSession":"ImportSession","IncrementalPatchBuilder":"Instance","InputObject":"Instance","InsertService":"Instance","JointInstance":"Instance","DynamicRotate":"JointInstance","RotateP":"DynamicRotate","RotateV":"DynamicRotate","Glue":"JointInstance","ManualSurfaceJointInstance":"JointInstance","ManualGlue":"ManualSurfaceJointInstance","ManualWeld":"ManualSurfaceJointInstance","Motor":"JointInstance","Motor6D":"Motor","Rotate":"JointInstance","Snap":"JointInstance","VelocityMotor":"JointInstance","Weld":"JointInstance","JointsService":"Instance","KeyboardService":"Instance","Keyframe":"Instance","KeyframeMarker":"Instance","KeyframeSequenceProvider":"Instance","LanguageService":"Instance","Light":"Instance","PointLight":"Light","SpotLight":"Light","SurfaceLight":"Light","Lighting":"Instance","LiveScriptingService":"Instance","LocalStorageService":"Instance","AppStorageService":"LocalStorageService","UserStorageService":"LocalStorageService","LocalizationService":"Instance","LocalizationTable":"Instance","CloudLocalizationTable":"LocalizationTable","LodDataEntity":"Instance","LodDataService":"Instance","LogService":"Instance","LoginService":"Instance","LuaSettings":"Instance","LuaSourceContainer":"Instance","BaseScript":"LuaSourceContainer","CoreScript":"BaseScript","Script":"BaseScript","LocalScript":"Script","ModuleScript":"LuaSourceContainer","LuaWebService":"Instance","LuauScriptAnalyzerService":"Instance","MarkerCurve":"Instance","MarketplaceService":"Instance","MaterialGenerationService":"Instance","MaterialService":"Instance","MaterialVariant":"Instance","MemStorageConnection":"Instance","MemStorageService":"Instance","MemoryStoreHashMap":"Instance","MemoryStoreQueue":"Instance","MemoryStoreService":"Instance","MemoryStoreSortedMap":"Instance","Message":"Instance","Hint":"Message","MessageBusConnection":"Instance","MessageBusService":"Instance","MessagingService":"Instance","MetaBreakpoint":"Instance","MetaBreakpointContext":"Instance","MetaBreakpointManager":"Instance","Mouse":"Instance","PlayerMouse":"Mouse","PluginMouse":"Mouse","MouseService":"Instance","MultipleDocumentInterfaceInstance":"Instance","NetworkMarker":"Instance","NetworkPeer":"Instance","NetworkClient":"NetworkPeer","NetworkServer":"NetworkPeer","NetworkReplicator":"Instance","ClientReplicator":"NetworkReplicator","ServerReplicator":"NetworkReplicator","NetworkSettings":"Instance","NoCollisionConstraint":"Instance","NotificationService":"Instance","OmniRecommendationsService":"Instance","OpenCloudApiV1":"Instance","OpenCloudService":"Instance","PVInstance":"Instance","BasePart":"PVInstance","CornerWedgePart":"BasePart","FormFactorPart":"BasePart","Part":"FormFactorPart","FlagStand":"Part","Platform":"Part","Seat":"Part","SkateboardPlatform":"Part","SpawnLocation":"Part","WedgePart":"FormFactorPart","Terrain":"BasePart","TriangleMeshPart":"BasePart","MeshPart":"TriangleMeshPart","PartOperation":"TriangleMeshPart","IntersectOperation":"PartOperation","NegateOperation":"PartOperation","UnionOperation":"PartOperation","TrussPart":"BasePart","VehicleSeat":"BasePart","Camera":"PVInstance","Model":"PVInstance","Actor":"Model","BackpackItem":"Model","HopperBin":"BackpackItem","Tool":"BackpackItem","Flag":"Tool","Status":"Model","WorldRoot":"Model","Workspace":"WorldRoot","WorldModel":"WorldRoot","PackageLink":"Instance","PackageService":"Instance","PackageUIService":"Instance","Pages":"Instance","AudioPages":"Pages","CatalogPages":"Pages","DataStoreKeyPages":"Pages","DataStoreListingPages":"Pages","DataStorePages":"Pages","DataStoreVersionPages":"Pages","FriendPages":"Pages","InventoryPages":"Pages","OutfitPages":"Pages","StandardPages":"Pages","PartOperationAsset":"Instance","ParticleEmitter":"Instance","PatchBundlerFileWatch":"Instance","PatchMapping":"Instance","Path":"Instance","PathfindingLink":"Instance","PathfindingModifier":"Instance","PathfindingService":"Instance","PausedState":"Instance","PausedStateBreakpoint":"PausedState","PausedStateException":"PausedState","PermissionsService":"Instance","PhysicsService":"Instance","PhysicsSettings":"Instance","PlaceStatsService":"Instance","PlacesService":"Instance","PlatformFriendsService":"Instance","Player":"Instance","PlayerEmulatorService":"Instance","PlayerScripts":"Instance","Players":"Instance","Plugin":"Instance","PluginAction":"Instance","PluginCapabilities":"Instance","PluginDebugService":"Instance","PluginDragEvent":"Instance","PluginGuiService":"Instance","PluginManagementService":"Instance","PluginManager":"Instance","PluginManagerInterface":"Instance","PluginMenu":"Instance","PluginPolicyService":"Instance","PluginToolbar":"Instance","PluginToolbarButton":"Instance","PointsService":"Instance","PolicyService":"Instance","PoseBase":"Instance","NumberPose":"PoseBase","Pose":"PoseBase","PostEffect":"Instance","BloomEffect":"PostEffect","BlurEffect":"PostEffect","ColorCorrectionEffect":"PostEffect","DepthOfFieldEffect":"PostEffect","SunRaysEffect":"PostEffect","ProcessInstancePhysicsService":"Instance","ProximityPrompt":"Instance","ProximityPromptService":"Instance","PublishService":"Instance","RbxAnalyticsService":"Instance","ReflectionMetadata":"Instance","ReflectionMetadataCallbacks":"Instance","ReflectionMetadataClasses":"Instance","ReflectionMetadataEnums":"Instance","ReflectionMetadataEvents":"Instance","ReflectionMetadataFunctions":"Instance","ReflectionMetadataItem":"Instance","ReflectionMetadataClass":"ReflectionMetadataItem","ReflectionMetadataEnum":"ReflectionMetadataItem","ReflectionMetadataEnumItem":"ReflectionMetadataItem","ReflectionMetadataMember":"ReflectionMetadataItem","ReflectionMetadataProperties":"Instance","ReflectionMetadataYieldFunctions":"Instance","RemoteCursorService":"Instance","RemoteDebuggerServer":"Instance","RemoteFunction":"Instance","RenderSettings":"Instance","RenderingTest":"Instance","ReplicatedFirst":"Instance","ReplicatedStorage":"Instance","RobloxPluginGuiService":"Instance","RobloxReplicatedStorage":"Instance","RobloxServerStorage":"Instance","RomarkService":"Instance","RotationCurve":"Instance","RtMessagingService":"Instance","RunService":"Instance","RuntimeScriptService":"Instance","SafetyService":"Instance","ScreenshotHud":"Instance","ScriptBuilder":"Instance","SyncScriptBuilder":"ScriptBuilder","ScriptChangeService":"Instance","ScriptCloneWatcher":"Instance","ScriptCloneWatcherHelper":"Instance","ScriptCommitService":"Instance","ScriptContext":"Instance","ScriptDebugger":"Instance","ScriptDocument":"Instance","ScriptEditorService":"Instance","ScriptRegistrationService":"Instance","ScriptRuntime":"Instance","ScriptService":"Instance","Selection":"Instance","SelectionHighlightManager":"Instance","SensorBase":"Instance","BuoyancySensor":"SensorBase","ControllerSensor":"SensorBase","ControllerPartSensor":"ControllerSensor","ServerScriptService":"Instance","ServerStorage":"Instance","ServiceProvider":"Instance","DataModel":"ServiceProvider","GenericSettings":"ServiceProvider","GlobalSettings":"GenericSettings","UserSettings":"GenericSettings","ServiceVisibilityService":"Instance","SessionService":"Instance","SharedTableRegistry":"Instance","Sky":"Instance","Smoke":"Instance","SmoothVoxelsUpgraderService":"Instance","SocialService":"Instance","Sound":"Instance","SoundEffect":"Instance","ChorusSoundEffect":"SoundEffect","CompressorSoundEffect":"SoundEffect","CustomSoundEffect":"SoundEffect","AssetSoundEffect":"CustomSoundEffect","ChannelSelectorSoundEffect":"CustomSoundEffect","DistortionSoundEffect":"SoundEffect","EchoSoundEffect":"SoundEffect","EqualizerSoundEffect":"SoundEffect","FlangeSoundEffect":"SoundEffect","PitchShiftSoundEffect":"SoundEffect","ReverbSoundEffect":"SoundEffect","TremoloSoundEffect":"SoundEffect","SoundGroup":"Instance","SoundService":"Instance","Sparkles":"Instance","SpawnerService":"Instance","StackFrame":"Instance","StandalonePluginScripts":"Instance","StarterGear":"Instance","StarterPack":"Instance","StarterPlayer":"Instance","StarterPlayerScripts":"Instance","StarterCharacterScripts":"StarterPlayerScripts","Stats":"Instance","StatsItem":"Instance","RunningAverageItemDouble":"StatsItem","RunningAverageItemInt":"StatsItem","RunningAverageTimeIntervalItem":"StatsItem","TotalCountTimeIntervalItem":"StatsItem","StopWatchReporter":"Instance","Studio":"Instance","StudioAssetService":"Instance","StudioCallout":"Instance","StudioData":"Instance","StudioDeviceEmulatorService":"Instance","StudioObjectBase":"Instance","StudioWidget":"StudioObjectBase","StudioPublishService":"Instance","StudioScriptDebugEventListener":"Instance","StudioSdkService":"Instance","StudioService":"Instance","StudioTheme":"Instance","StyleBase":"Instance","StyleRule":"StyleBase","StyleSheet":"StyleBase","StyleDerive":"Instance","StyleLink":"Instance","StylingService":"Instance","SurfaceAppearance":"Instance","TaskScheduler":"Instance","Team":"Instance","TeamCreateData":"Instance","TeamCreatePublishService":"Instance","TeamCreateService":"Instance","Teams":"Instance","TeleportAsyncResult":"Instance","TeleportOptions":"Instance","TeleportService":"Instance","TemporaryCageMeshProvider":"Instance","TemporaryScriptService":"Instance","TerrainDetail":"Instance","TerrainRegion":"Instance","TestService":"Instance","TextBoxService":"Instance","TextChannel":"Instance","TextChatCommand":"Instance","TextChatConfigurations":"Instance","BubbleChatConfiguration":"TextChatConfigurations","ChatInputBarConfiguration":"TextChatConfigurations","ChatWindowConfiguration":"TextChatConfigurations","TextChatMessage":"Instance","TextChatMessageProperties":"Instance","BubbleChatMessageProperties":"TextChatMessageProperties","TextChatService":"Instance","TextFilterResult":"Instance","TextFilterTranslatedResult":"Instance","TextService":"Instance","TextSource":"Instance","ThirdPartyUserService":"Instance","ThreadState":"Instance","TimerService":"Instance","ToastNotificationService":"Instance","TouchInputService":"Instance","TouchTransmitter":"Instance","TracerService":"Instance","TrackerLodController":"Instance","TrackerStreamAnimation":"Instance","Trail":"Instance","Translator":"Instance","TutorialService":"Instance","TweenBase":"Instance","Tween":"TweenBase","TweenService":"Instance","UGCAvatarService":"Instance","UGCValidationService":"Instance","UIBase":"Instance","UIComponent":"UIBase","UIConstraint":"UIComponent","UIAspectRatioConstraint":"UIConstraint","UISizeConstraint":"UIConstraint","UITextSizeConstraint":"UIConstraint","UICorner":"UIComponent","UIGradient":"UIComponent","UILayout":"UIComponent","UIGridStyleLayout":"UILayout","UIGridLayout":"UIGridStyleLayout","UIListLayout":"UIGridStyleLayout","UIPageLayout":"UIGridStyleLayout","UITableLayout":"UIGridStyleLayout","UIPadding":"UIComponent","UIScale":"UIComponent","UIStroke":"UIComponent","UnvalidatedAssetService":"Instance","UserGameSettings":"Instance","UserInputService":"Instance","UserService":"Instance","VRService":"Instance","VRStatusService":"Instance","ValueBase":"Instance","BinaryStringValue":"ValueBase","BoolValue":"ValueBase","BrickColorValue":"ValueBase","CFrameValue":"ValueBase","Color3Value":"ValueBase","DoubleConstrainedValue":"ValueBase","IntConstrainedValue":"ValueBase","IntValue":"ValueBase","NumberValue":"ValueBase","ObjectValue":"ValueBase","RayValue":"ValueBase","StringValue":"ValueBase","Vector3Value":"ValueBase","Vector3Curve":"Instance","VersionControlService":"Instance","VideoCaptureService":"Instance","VideoService":"Instance","VirtualInputManager":"Instance","VirtualUser":"Instance","VisibilityCheckDispatcher":"Instance","Visit":"Instance","VoiceChatService":"Instance","WeldConstraint":"Instance","Wire":"Instance","Object":"<<<ROOT>>>","BaseRemoteEvent":"Instance","ImportSession":"Instance"},"properties":{"Instance.Parent":"Instance","Accoutrement.AttachmentForward":"Vector3","Accoutrement.AttachmentPoint":"CFrame","Accoutrement.AttachmentPos":"Vector3","Accoutrement.AttachmentRight":"Vector3","Accoutrement.AttachmentUp":"Vector3","AnimationStreamTrack.Animation":"TrackerStreamAnimation","AnimationTrack.Animation":"Animation","Animator.RootMotion":"CFrame","Atmosphere.Color":"Color3","Atmosphere.Decay":"Color3","Attachment.Axis":"Vector3","Attachment.CFrame":"CFrame","Attachment.Orientation":"Vector3","Attachment.Position":"Vector3","Attachment.Rotation":"Vector3","Attachment.SecondaryAxis":"Vector3","Attachment.WorldAxis":"Vector3","Attachment.WorldCFrame":"CFrame","Attachment.WorldOrientation":"Vector3","Attachment.WorldPosition":"Vector3","Attachment.WorldRotation":"Vector3","Attachment.WorldSecondaryAxis":"Vector3","Bone.Transform":"CFrame","Bone.TransformedCFrame":"CFrame","Bone.TransformedWorldCFrame":"CFrame","AudioDeviceInput.Player":"Player","AudioDeviceOutput.Player":"Player","AudioEmitter.DistanceAttenuationBounds":"NumberRange","AudioEmitter.PositionInstance":"Instance","AudioEqualizer.MidRange":"NumberRange","AudioListener.PositionInstance":"Instance","AudioPlayer.LoopRegion":"NumberRange","AudioPlayer.PlaybackRegion":"NumberRange","MeshImportData.Dimensions":"Vector3","RootImportData.FileDimensions":"Vector3","CoreGui.SelectionImageObject":"GuiObject","PlayerGui.SelectionImageObject":"GuiObject","StarterGui.StudioDefaultStyleSheet":"StyleSheet","StarterGui.StudioInsertWidgetLayerCollectorAutoLinkStyleSheet":"StyleSheet","BaseWrap.CageOrigin":"CFrame","BaseWrap.CageOriginWorld":"CFrame","BaseWrap.ImportOrigin":"CFrame","BaseWrap.ImportOriginWorld":"CFrame","WrapLayer.BindOffset":"CFrame","WrapLayer.Color":"Color3","WrapLayer.MaxSize":"Vector3","WrapLayer.Offset":"Vector3","WrapLayer.ReferenceOrigin":"CFrame","WrapLayer.ReferenceOriginWorld":"CFrame","WrapTarget.Color":"Color3","Beam.Attachment0":"Attachment","Beam.Attachment1":"Attachment","Beam.Color":"ColorSequence","Beam.Transparency":"NumberSequence","BodyAngularVelocity.AngularVelocity":"Vector3","BodyAngularVelocity.MaxTorque":"Vector3","BodyAngularVelocity.angularvelocity":"Vector3","BodyAngularVelocity.maxTorque":"Vector3","BodyForce.Force":"Vector3","BodyForce.force":"Vector3","BodyGyro.CFrame":"CFrame","BodyGyro.MaxTorque":"Vector3","BodyGyro.cframe":"CFrame","BodyGyro.maxTorque":"Vector3","BodyPosition.MaxForce":"Vector3","BodyPosition.Position":"Vector3","BodyPosition.maxForce":"Vector3","BodyPosition.position":"Vector3","BodyThrust.Force":"Vector3","BodyThrust.Location":"Vector3","BodyThrust.force":"Vector3","BodyThrust.location":"Vector3","BodyVelocity.MaxForce":"Vector3","BodyVelocity.Velocity":"Vector3","BodyVelocity.maxForce":"Vector3","BodyVelocity.velocity":"Vector3","RocketPropulsion.MaxTorque":"Vector3","RocketPropulsion.Target":"BasePart","RocketPropulsion.TargetOffset":"Vector3","BodyColors.HeadColor":"BrickColor","BodyColors.HeadColor3":"Color3","BodyColors.LeftArmColor":"BrickColor","BodyColors.LeftArmColor3":"Color3","BodyColors.LeftLegColor":"BrickColor","BodyColors.LeftLegColor3":"Color3","BodyColors.RightArmColor":"BrickColor","BodyColors.RightArmColor3":"Color3","BodyColors.RightLegColor":"BrickColor","BodyColors.RightLegColor3":"Color3","BodyColors.TorsoColor":"BrickColor","BodyColors.TorsoColor3":"Color3","Clothing.Color3":"Color3","ShirtGraphic.Color3":"Color3","Skin.SkinColor":"BrickColor","DragDetector.Axis":"Vector3","DragDetector.DragFrame":"CFrame","DragDetector.MaxDragTranslation":"Vector3","DragDetector.MinDragTranslation":"Vector3","DragDetector.Orientation":"Vector3","DragDetector.ReferenceInstance":"Instance","DragDetector.SecondaryAxis":"Vector3","DragDetector.WorldAxis":"Vector3","DragDetector.WorldSecondaryAxis":"Vector3","Clouds.Color":"Color3","Collaborator.CFrame":"CFrame","Collaborator.CollaboratorColor3":"Color3","Constraint.Attachment0":"Attachment","Constraint.Attachment1":"Attachment","Constraint.Color":"BrickColor","AlignOrientation.CFrame":"CFrame","AlignOrientation.LookAtPosition":"Vector3","AlignOrientation.PrimaryAxis":"Vector3","AlignOrientation.SecondaryAxis":"Vector3","AlignPosition.MaxAxesForce":"Vector3","AlignPosition.Position":"Vector3","AngularVelocity.AngularVelocity":"Vector3","LinearVelocity.LineDirection":"Vector3","LinearVelocity.MaxAxesForce":"Vector3","LinearVelocity.MaxPlanarAxesForce":"Vector2","LinearVelocity.PlaneVelocity":"Vector2","LinearVelocity.PrimaryTangentAxis":"Vector3","LinearVelocity.SecondaryTangentAxis":"Vector3","LinearVelocity.VectorVelocity":"Vector3","CylindricalConstraint.WorldRotationAxis":"Vector3","Torque.Torque":"Vector3","VectorForce.Force":"Vector3","AirController.LinearImpulse":"Vector3","ControllerManager.ActiveController":"ControllerBase","ControllerManager.ClimbSensor":"ControllerSensor","ControllerManager.FacingDirection":"Vector3","ControllerManager.GroundSensor":"ControllerSensor","ControllerManager.MovingDirection":"Vector3","ControllerManager.RootPart":"BasePart","ControllerManager.UpDirection":"Vector3","CustomEventReceiver.Source":"Instance","DataModelMesh.Offset":"Vector3","DataModelMesh.Scale":"Vector3","DataModelMesh.VertexColor":"Vector3","Dialog.TriggerOffset":"Vector3","DraggerService.GeometrySnapColor":"Color3","Explosion.Position":"Vector3","Decal.Color3":"Color3","Decal.EmissiveTint":"Color3","Decal.UVOffset":"Vector2","Decal.UVScale":"Vector2","Fire.Color":"Color3","Fire.SecondaryColor":"Color3","Folder.IconTint":"Color3","GetTextBoundsParams.Font":"Font","GuiBase2d.AbsolutePosition":"Vector2","GuiBase2d.AbsoluteSize":"Vector2","GuiBase2d.ClippedRect":"Rect","GuiBase2d.RawRect2D":"Rect","GuiBase2d.RootLocalizationTable":"LocalizationTable","GuiObject.AnchorPoint":"Vector2","GuiObject.BackgroundColor":"BrickColor","GuiObject.BackgroundColor3":"Color3","GuiObject.BorderColor":"BrickColor","GuiObject.BorderColor3":"Color3","GuiObject.NextSelectionDown":"GuiObject","GuiObject.NextSelectionLeft":"GuiObject","GuiObject.NextSelectionRight":"GuiObject","GuiObject.NextSelectionUp":"GuiObject","GuiObject.Position":"UDim2","GuiObject.SelectionImageObject":"GuiObject","GuiObject.SelectionRect2D":"Rect","GuiObject.Size":"UDim2","CanvasGroup.GroupColor3":"Color3","ImageButton.ContentImageSize":"Vector2","ImageButton.ImageColor3":"Color3","ImageButton.ImageRectOffset":"Vector2","ImageButton.ImageRectSize":"Vector2","ImageButton.SliceCenter":"Rect","ImageButton.TileSize":"UDim2","TextButton.FontFace":"Font","TextButton.TextBounds":"Vector2","TextButton.TextColor":"BrickColor","TextButton.TextColor3":"Color3","TextButton.TextStrokeColor3":"Color3","ImageLabel.ContentImageSize":"Vector2","ImageLabel.ImageColor3":"Color3","ImageLabel.ImageRectOffset":"Vector2","ImageLabel.ImageRectSize":"Vector2","ImageLabel.SliceCenter":"Rect","ImageLabel.TileSize":"UDim2","TextLabel.FontFace":"Font","TextLabel.TextBounds":"Vector2","TextLabel.TextColor":"BrickColor","TextLabel.TextColor3":"Color3","TextLabel.TextStrokeColor3":"Color3","ScrollingFrame.AbsoluteCanvasSize":"Vector2","ScrollingFrame.AbsoluteWindowSize":"Vector2","ScrollingFrame.CanvasPosition":"Vector2","ScrollingFrame.CanvasSize":"UDim2","ScrollingFrame.HorizontalBarRect":"Rect","ScrollingFrame.MaxCanvasPosition":"Vector2","ScrollingFrame.ScrollBarImageColor3":"Color3","ScrollingFrame.ScrollVelocity":"Vector2","ScrollingFrame.VerticalBarRect":"Rect","TextBox.FontFace":"Font","TextBox.PlaceholderColor3":"Color3","TextBox.TextBounds":"Vector2","TextBox.TextColor":"BrickColor","TextBox.TextColor3":"Color3","TextBox.TextStrokeColor3":"Color3","VideoFrame.Resolution":"Vector2","ViewportFrame.Ambient":"Color3","ViewportFrame.CurrentCamera":"Camera","ViewportFrame.ImageColor3":"Color3","ViewportFrame.LightColor":"Color3","ViewportFrame.LightDirection":"Vector3","BillboardGui.Adornee":"Instance","BillboardGui.ExtentsOffset":"Vector3","BillboardGui.ExtentsOffsetWorldSpace":"Vector3","BillboardGui.PlayerToHideFrom":"Instance","BillboardGui.Size":"UDim2","BillboardGui.SizeOffset":"Vector2","BillboardGui.StudsOffset":"Vector3","BillboardGui.StudsOffsetWorldSpace":"Vector3","PluginGui.Plugin":"Plugin","SurfaceGuiBase.Adornee":"Instance","SurfaceGui.CanvasSize":"Vector2","GuiBase3d.Color":"BrickColor","GuiBase3d.Color3":"Color3","FloorWire.From":"BasePart","FloorWire.TextureSize":"Vector2","FloorWire.To":"BasePart","InstanceAdornment.Adornee":"Instance","SelectionBox.SurfaceColor":"BrickColor","SelectionBox.SurfaceColor3":"Color3","PVAdornment.Adornee":"PVInstance","HandleAdornment.CFrame":"CFrame","HandleAdornment.GizmoReference":"Instance","HandleAdornment.SizeRelativeOffset":"Vector3","BoxHandleAdornment.Size":"Vector3","ImageHandleAdornment.Size":"Vector2","WireframeHandleAdornment.Scale":"Vector3","SelectionSphere.SurfaceColor":"BrickColor","SelectionSphere.SurfaceColor3":"Color3","PartAdornment.Adornee":"BasePart","ArcHandles.Axes":"Axes","Handles.Faces":"Faces","SelectionLasso.Humanoid":"Humanoid","SelectionPartLasso.Part":"BasePart","SelectionPointLasso.Point":"Vector3","GuiService.CoreEffectFolder":"Folder","GuiService.CoreGuiFolder":"Folder","GuiService.SelectedCoreObject":"GuiObject","GuiService.SelectedObject":"GuiObject","GuiService.TopbarInset":"Rect","GuiService.ViewportSizeInMM":"Vector2","Highlight.Adornee":"Instance","Highlight.FillColor":"Color3","Highlight.OutlineColor":"Color3","Humanoid.CameraOffset":"Vector3","Humanoid.LeftLeg":"BasePart","Humanoid.MoveDirection":"Vector3","Humanoid.RightLeg":"BasePart","Humanoid.RootPart":"BasePart","Humanoid.SeatPart":"BasePart","Humanoid.TargetPoint":"Vector3","Humanoid.Torso":"BasePart","Humanoid.WalkToPart":"BasePart","Humanoid.WalkToPoint":"Vector3","HumanoidDescription.HeadColor":"Color3","HumanoidDescription.LeftArmColor":"Color3","HumanoidDescription.LeftLegColor":"Color3","HumanoidDescription.RightArmColor":"Color3","HumanoidDescription.RightLegColor":"Color3","HumanoidDescription.TorsoColor":"Color3","IKControl.ChainRoot":"Instance","IKControl.EndEffector":"Instance","IKControl.EndEffectorOffset":"CFrame","IKControl.Offset":"CFrame","IKControl.Pole":"Instance","IKControl.Target":"Instance","InputObject.Delta":"Vector3","InputObject.Position":"Vector3","JointInstance.C0":"CFrame","JointInstance.C1":"CFrame","JointInstance.Part0":"BasePart","JointInstance.Part1":"BasePart","JointInstance.part1":"BasePart","Glue.F0":"Vector3","Glue.F1":"Vector3","Glue.F2":"Vector3","Glue.F3":"Vector3","Motor6D.Transform":"CFrame","VelocityMotor.Hole":"Hole","Light.Color":"Color3","Lighting.Ambient":"Color3","Lighting.ColorShift_Bottom":"Color3","Lighting.ColorShift_Top":"Color3","Lighting.FogColor":"Color3","Lighting.OutdoorAmbient":"Color3","Lighting.ShadowColor":"Color3","LocalizationTable.Root":"Instance","MaterialVariant.CustomPhysicalProperties":"PhysicalProperties","MaterialVariant.EmissiveTint":"Color3","Mouse.Hit":"CFrame","Mouse.Origin":"CFrame","Mouse.Target":"BasePart","Mouse.TargetFilter":"Instance","Mouse.UnitRay":"Ray","Mouse.hit":"CFrame","Mouse.target":"BasePart","MultipleDocumentInterfaceInstance.FocusedDataModelSession":"DataModelSession","NoCollisionConstraint.Part0":"BasePart","NoCollisionConstraint.Part1":"BasePart","PVInstance.Origin":"CFrame","PVInstance.Pivot Offset":"CFrame","BasePart.AssemblyAngularVelocity":"Vector3","BasePart.AssemblyCenterOfMass":"Vector3","BasePart.AssemblyLinearVelocity":"Vector3","BasePart.AssemblyRootPart":"BasePart","BasePart.BrickColor":"BrickColor","BasePart.CFrame":"CFrame","BasePart.CenterOfMass":"Vector3","BasePart.Color":"Color3","BasePart.CurrentPhysicalProperties":"PhysicalProperties","BasePart.CustomPhysicalProperties":"PhysicalProperties","BasePart.ExtentsCFrame":"CFrame","BasePart.ExtentsSize":"Vector3","BasePart.Orientation":"Vector3","BasePart.PivotOffset":"CFrame","BasePart.Position":"Vector3","BasePart.ResizeableFaces":"Faces","BasePart.RotVelocity":"Vector3","BasePart.Rotation":"Vector3","BasePart.Size":"Vector3","BasePart.Velocity":"Vector3","BasePart.brickColor":"BrickColor","FlagStand.TeamColor":"BrickColor","Seat.Occupant":"Humanoid","SkateboardPlatform.Controller":"SkateboardController","SkateboardPlatform.ControllingHumanoid":"Humanoid","SpawnLocation.TeamColor":"BrickColor","Terrain.MaxExtents":"Region3int16","Terrain.WaterColor":"Color3","TriangleMeshPart.MeshSize":"Vector3","TriangleMeshPart.UnscaledCofm":"Vector3","TriangleMeshPart.UnscaledVolInertiaDiags":"Vector3","TriangleMeshPart.UnscaledVolInertiaOffDiags":"Vector3","MeshPart.JointOffset":"Vector3","VehicleSeat.Occupant":"Humanoid","Camera.CFrame":"CFrame","Camera.CameraSubject":"Instance","Camera.CoordinateFrame":"CFrame","Camera.Focus":"CFrame","Camera.ViewportSize":"Vector2","Camera.focus":"CFrame","Model.PrimaryPart":"BasePart","Model.WorldPivot":"CFrame","Tool.Grip":"CFrame","Tool.GripForward":"Vector3","Tool.GripPos":"Vector3","Tool.GripRight":"Vector3","Tool.GripUp":"Vector3","Flag.TeamColor":"BrickColor","WorldRoot.GravityDirection":"Vector3","WorldRoot.WindDirection":"Vector3","Workspace.CurrentCamera":"Camera","Workspace.GlobalWind":"Vector3","Workspace.InsertPoint":"Vector3","Workspace.Terrain":"Terrain","ParticleEmitter.Acceleration":"Vector3","ParticleEmitter.AlphaErosion":"NumberSequence","ParticleEmitter.BaseWarpStrength":"NumberSequence","ParticleEmitter.Color":"ColorSequence","ParticleEmitter.DetailRotSpeed":"NumberRange","ParticleEmitter.DetailRotation":"NumberRange","ParticleEmitter.DetailScrollSpeedX":"NumberSequence","ParticleEmitter.DetailScrollSpeedY":"NumberSequence","ParticleEmitter.DetailSize":"NumberSequence","ParticleEmitter.DetailSquash":"NumberSequence","ParticleEmitter.DetailWarpStrength":"NumberSequence","ParticleEmitter.FlipbookFramerate":"NumberRange","ParticleEmitter.Lifetime":"NumberRange","ParticleEmitter.RotSpeed":"NumberRange","ParticleEmitter.Rotation":"NumberRange","ParticleEmitter.Size":"NumberSequence","ParticleEmitter.Speed":"NumberRange","ParticleEmitter.SpreadAngle":"Vector2","ParticleEmitter.Squash":"NumberSequence","ParticleEmitter.Transparency":"NumberSequence","ParticleEmitter.WarpRotSpeed":"NumberRange","ParticleEmitter.WarpRotation":"NumberRange","ParticleEmitter.WarpScrollSpeedX":"NumberSequence","ParticleEmitter.WarpScrollSpeedY":"NumberSequence","ParticleEmitter.WarpSize":"NumberSequence","ParticleEmitter.WarpSquash":"NumberSequence","PathfindingLink.Attachment0":"Attachment","PathfindingLink.Attachment1":"Attachment","PausedStateBreakpoint.Breakpoint":"Breakpoint","Player.Character":"Model","Player.ReplicationFocus":"Instance","Player.RespawnLocation":"SpawnLocation","Player.Team":"Team","Player.TeamColor":"BrickColor","Players.LocalPlayer":"Player","Players.localPlayer":"Player","Plugin.MultipleDocumentInterfaceInstance":"MultipleDocumentInterfaceInstance","PluginDragEvent.Position":"Vector2","Pose.CFrame":"CFrame","ColorCorrectionEffect.TintColor":"Color3","ProximityPrompt.RootLocalizationTable":"LocalizationTable","ProximityPrompt.UIOffset":"Vector2","RenderingTest.CFrame":"CFrame","RenderingTest.Orientation":"Vector3","RenderingTest.Position":"Vector3","ScreenshotHud.CameraButtonPosition":"UDim2","ScreenshotHud.CloseButtonPosition":"UDim2","ScriptDebugger.Script":"Instance","Selection.ActiveInstance":"Instance","ControllerPartSensor.HitFrame":"CFrame","ControllerPartSensor.HitNormal":"Vector3","ControllerPartSensor.SensedPart":"BasePart","DataModel.RunService":"RunService","DataModel.lighting":"Instance","DataModel.Workspace":"Workspace","DataModel.workspace":"Workspace","Sky.SkyboxOrientation":"Vector3","Smoke.Color":"Color3","Sound.LoopRegion":"NumberRange","Sound.PlaybackRegion":"NumberRange","Sound.SoundGroup":"SoundGroup","CompressorSoundEffect.SideChain":"Instance","SoundService.ListenerCFrame":"CFrame","SoundService.ListenerObject":"Instance","Sparkles.Color":"Color3","Sparkles.SparkleColor":"Color3","StackFrame.Globals":"DebuggerVariable","StackFrame.Locals":"DebuggerVariable","StackFrame.Upvalues":"DebuggerVariable","StarterPlayer.PlaceAvatarRules":"Instance","Studio.Active Color":"Color3","Studio.Active Hover Over Color":"Color3","Studio.Background Color":"Color3","Studio.Bool Color":"Color3","Studio.Bracket Color":"Color3","Studio.Built-in Function Color":"Color3","Studio.Comment Color":"Color3","Studio.Current Line Highlight Color":"Color3","Studio.Debugger Current Line Color":"Color3","Studio.Debugger Error Line Color":"Color3","Studio.Doc View Code Background Color":"Color3","Studio.DraggerActiveColor":"Color3","Studio.DraggerPassiveColor":"Color3","Studio.Error Color":"Color3","Studio.Find Selection Background Color":"Color3","Studio.Function Name Color":"Color3","Studio.HintColor":"Color3","Studio.Hover Over Color":"Color3","Studio.IndentationRulerColor":"Color3","Studio.InformationColor":"Color3","Studio.Keyword Color":"Color3","Studio.Luau Keyword Color":"Color3","Studio.Matching Word Background Color":"Color3","Studio.Menu Item Background Color":"Color3","Studio.Method Color":"Color3","Studio.Number Color":"Color3","Studio.Operator Color":"Color3","Studio.Pivot Snap To Geometry Color":"Color3","Studio.Primary Text Color":"Color3","Studio.Property Color":"Color3","Studio.ReviewableChangeAddedTextColor":"Color3","Studio.ReviewableChangeRemovedTextColor":"Color3","Studio.Ruler Color":"Color3","Studio.ScriptEditorMenuBorderColor":"Color3","Studio.Script Editor Scrollbar Background Color":"Color3","Studio.Script Editor Scrollbar Handle Color":"Color3","Studio.Secondary Text Color":"Color3","Studio.Select Color":"Color3","Studio.Select/Hover Color":"Color3","Studio.Selected Menu Item Background Color":"Color3","Studio.Selected Text Color":"Color3","Studio.Selection Background Color":"Color3","Studio.Selection Color":"Color3","Studio.String Color":"Color3","Studio.\"TODO\" Color":"Color3","Studio.Text Color":"Color3","Studio.Theme":"StudioTheme","Studio.TypeColor":"Color3","Studio.VAxisColor":"Color3","Studio.Warning Color":"Color3","Studio.Whitespace Color":"Color3","Studio.XAxisColor":"Color3","Studio.YAxisColor":"Color3","Studio.ZAxisColor":"Color3","Studio.\"function\" Color":"Color3","Studio.\"local\" Color":"Color3","Studio.\"nil\" Color":"Color3","Studio.\"self\" Color":"Color3","StudioCallout.AnchorPoint":"Vector2","StudioService.ActiveScript":"Instance","StudioService.HoverInstance":"Instance","StyleDerive.StyleSheet":"StyleSheet","StyleLink.StyleSheet":"StyleSheet","SurfaceAppearance.Color":"Color3","SurfaceAppearance.EmissiveTint":"Color3","Team.TeamColor":"BrickColor","TerrainDetail.EmissiveTint":"Color3","TerrainRegion.SizeInCells":"Vector3","TextChannel.DirectChatRequester":"Player","BubbleChatConfiguration.BackgroundColor3":"Color3","BubbleChatConfiguration.FontFace":"Font","BubbleChatConfiguration.LocalPlayerStudsOffset":"Vector3","BubbleChatConfiguration.TextColor3":"Color3","ChatInputBarConfiguration.AbsolutePosition":"Vector2","ChatInputBarConfiguration.AbsolutePositionWrite":"Vector2","ChatInputBarConfiguration.AbsoluteSize":"Vector2","ChatInputBarConfiguration.AbsoluteSizeWrite":"Vector2","ChatInputBarConfiguration.BackgroundColor3":"Color3","ChatInputBarConfiguration.FontFace":"Font","ChatInputBarConfiguration.PlaceholderColor3":"Color3","ChatInputBarConfiguration.TargetTextChannel":"TextChannel","ChatInputBarConfiguration.TextBox":"TextBox","ChatInputBarConfiguration.TextColor3":"Color3","ChatInputBarConfiguration.TextStrokeColor3":"Color3","ChatWindowConfiguration.AbsolutePosition":"Vector2","ChatWindowConfiguration.AbsolutePositionWrite":"Vector2","ChatWindowConfiguration.AbsoluteSize":"Vector2","ChatWindowConfiguration.AbsoluteSizeWrite":"Vector2","ChatWindowConfiguration.BackgroundColor3":"Color3","ChatWindowConfiguration.FontFace":"Font","ChatWindowConfiguration.TextColor3":"Color3","ChatWindowConfiguration.TextStrokeColor3":"Color3","TextChatMessage.BubbleChatMessageProperties":"BubbleChatMessageProperties","TextChatMessage.TextChannel":"TextChannel","TextChatMessage.TextSource":"TextSource","TextChatMessage.Timestamp":"DateTime","BubbleChatMessageProperties.BackgroundColor3":"Color3","BubbleChatMessageProperties.FontFace":"Font","BubbleChatMessageProperties.TextColor3":"Color3","TextFilterTranslatedResult.SourceText":"TextFilterResult","Trail.Attachment0":"Attachment","Trail.Attachment1":"Attachment","Trail.Color":"ColorSequence","Trail.Transparency":"NumberSequence","Trail.WidthScale":"NumberSequence","Tween.Instance":"Instance","Tween.TweenInfo":"TweenInfo","UISizeConstraint.MaxSize":"Vector2","UISizeConstraint.MinSize":"Vector2","UICorner.BottomLeftRadius":"UDim","UICorner.BottomRightRadius":"UDim","UICorner.CornerRadius":"UDim","UICorner.TopLeftRadius":"UDim","UICorner.TopRightRadius":"UDim","UIGradient.Color":"ColorSequence","UIGradient.Offset":"Vector2","UIGradient.Transparency":"NumberSequence","UIGridStyleLayout.AbsoluteContentSize":"Vector2","UIGridLayout.AbsoluteCellCount":"Vector2","UIGridLayout.AbsoluteCellSize":"Vector2","UIGridLayout.CellPadding":"UDim2","UIGridLayout.CellSize":"UDim2","UIListLayout.Padding":"UDim","UIPageLayout.CurrentPage":"GuiObject","UIPageLayout.Padding":"UDim","UITableLayout.Padding":"UDim2","UIPadding.PaddingBottom":"UDim","UIPadding.PaddingLeft":"UDim","UIPadding.PaddingRight":"UDim","UIPadding.PaddingTop":"UDim","UIStroke.BorderOffset":"UDim","UIStroke.Color":"Color3","UserGameSettings.MouseSensitivityFirstPerson":"Vector2","UserGameSettings.MouseSensitivityThirdPerson":"Vector2","UserGameSettings.StartScreenPosition":"Vector2","UserGameSettings.StartScreenSize":"Vector2","UserInputService.BottomBarSize":"Vector2","UserInputService.NavBarSize":"Vector2","UserInputService.OnScreenKeyboardPosition":"Vector2","UserInputService.OnScreenKeyboardSize":"Vector2","UserInputService.RightBarSize":"Vector2","UserInputService.StatusBarSize":"Vector2","UserInputService.UserHeadCFrame":"CFrame","VRService.PointerHitCFrame":"CFrame","BrickColorValue.Value":"BrickColor","CFrameValue.Value":"CFrame","Color3Value.Value":"Color3","ObjectValue.Value":"Instance","RayValue.Value":"Ray","Vector3Value.Value":"Vector3","WeldConstraint.Part0":"BasePart","WeldConstraint.Part1":"BasePart","Wire.SourceInstance":"Instance","Wire.TargetInstance":"Instance"},"returns":{"Instance.Clone":"Instance","Instance.FindFirstAncestor":"Instance","Instance.FindFirstAncestorOfClass":"Instance","Instance.FindFirstAncestorWhichIsA":"Instance","Instance.FindFirstChild":"Instance","Instance.FindFirstChildOfClass":"Instance","Instance.FindFirstChildWhichIsA":"Instance","Instance.FindFirstDescendant":"Instance","Instance.GetActor":"Actor","Instance.GetAttributeChangedSignal":"RBXScriptSignal","Instance.GetStyledPropertyChangedSignal":"RBXScriptSignal","Instance.WaitForChild":"Instance","Instance.clone":"Instance","Instance.findFirstChild":"Instance","AnimationClipProvider.GetAnimatedImageClipsChangedSignal":"RBXScriptSignal","AnimationClipProvider.GetAnimationClip":"AnimationClip","AnimationClipProvider.GetAnimationClipById":"AnimationClip","AnimationClipProvider.GetAnimationClipAsync":"AnimationClip","AnimationClipProvider.GetAnimations":"Instance","AnimationClipProvider.GetAnimationsAsync":"Instance","AnimationClipProvider.ReloadAnimationClipAsync":"AnimationClip","AnimationController.LoadAnimation":"AnimationTrack","AnimationTrack.GetMarkerReachedSignal":"RBXScriptSignal","AnimationTrack.GetTargetInstance":"Instance","Animator.GetTrackByAnimationId":"AnimationTrack","Animator.LoadAnimation":"AnimationTrack","Animator.LoadAnimationCoreScript":"AnimationTrack","Animator.LoadStreamAnimation":"AnimationStreamTrack","Animator.LoadStreamAnimationForSelfieView_deprecated":"AnimationStreamTrack","Animator.LoadStreamAnimationV2":"AnimationStreamTrack","AssetImportService.StartSessionWithPath":"AssetImportSession","AssetImportService.StartSessionWithPathAsync":"AssetImportSession","AssetService.DeserializeInstance":"Instance","AssetService.CreateDecalAsync":"Decal","AssetService.CreateMeshPartAsync":"MeshPart","AssetService.CreateSurfaceAppearanceAsync":"SurfaceAppearance","AssetService.CreateTextureAsync":"Texture","AssetService.GetGamePlacesAsync":"Instance","AssetService.LoadAssetAsync":"Instance","AssetService.SearchAudio":"AudioPages","AssetService.SearchAudioAsync":"AudioPages","Attachment.GetAxis":"Vector3","Attachment.GetSecondaryAxis":"Vector3","AvatarEditorService.CheckApplyDefaultClothing":"HumanoidDescription","AvatarEditorService.CheckApplyDefaultClothingAsync":"HumanoidDescription","AvatarEditorService.ConformToAvatarRules":"HumanoidDescription","AvatarEditorService.ConformToAvatarRulesAsync":"HumanoidDescription","AvatarEditorService.GetBundlesByAssetIdAsync":"CatalogPages","AvatarEditorService.GetInventory":"InventoryPages","AvatarEditorService.GetInventoryAsync":"InventoryPages","AvatarEditorService.GetOutfits":"OutfitPages","AvatarEditorService.GetOutfitsAsync":"OutfitPages","AvatarEditorService.SearchCatalog":"CatalogPages","AvatarEditorService.SearchCatalogAsync":"CatalogPages","AvatarImportService.ImportFBXAnimationFromFilePathUserMayChooseModel":"Instance","AvatarImportService.ImportFBXAnimationUserMayChooseModel":"Instance","AvatarImportService.ImportFbxRigWithoutSceneLoad":"Instance","AvatarImportService.ImportLoadedFBXAnimation":"Instance","AvatarImportService.LoadRigAndDetectType":"Instance","BaseImportData.GetPreview":"Instance","BaseWrap.GetCageOffset":"Vector3","BodyPosition.GetLastForce":"Vector3","BodyPosition.lastForce":"Vector3","BodyVelocity.GetLastForce":"Vector3","BodyVelocity.lastForce":"Vector3","CaptureService.ApplySnapshotEnvironment":"Instance","CaptureService.GetCaptureSizeAsync":"Vector2","DragDetector.AddConstraintFunction":"RBXScriptConnection","DragDetector.GetReferenceFrame":"CFrame","CollectionService.GetInstanceAddedSignal":"RBXScriptSignal","CollectionService.GetInstanceRemovedSignal":"RBXScriptSignal","CollectionService.GetTagAddedSignal":"RBXScriptSignal","CollectionService.GetTagRemovedSignal":"RBXScriptSignal","Constraint.GetDebugAppliedForce":"Vector3","Constraint.GetDebugAppliedTorque":"Vector3","ContentProvider.GetAssetFetchStatusChangedSignal":"RBXScriptSignal","ContextActionService.GetButton":"Instance","DataStoreService.GetDataStore":"DataStore","DataStoreService.GetGlobalDataStore":"DataStore","DataStoreService.GetOrderedDataStore":"OrderedDataStore","DataStoreService.ListDataStoresAsync":"DataStoreListingPages","DebuggerConnection.GetFrameById":"StackFrame","DebuggerConnection.GetThreadById":"ThreadState","DebuggerConnection.GetVariableById":"DebuggerVariable","DebuggerConnectionManager.GetAvailableConnection":"DebuggerConnection","DebuggerConnectionManager.GetConnectionById":"DebuggerConnection","DebuggerManager.AddDebugger":"Instance","DebuggerVariable.GetVariableByIndex":"DebuggerVariable","DebuggerVariable.GetVariableByName":"DebuggerVariable","EulerRotationCurve.GetRotationAtTime":"CFrame","EulerRotationCurve.X":"FloatCurve","EulerRotationCurve.Y":"FloatCurve","EulerRotationCurve.Z":"FloatCurve","FaceAnimatorService.GetTrackerLodController":"TrackerLodController","FaceControls.GetStaticFacialPose":"FaceControls","FacialAnimationStreamingServiceV2.GetStats":"FacialAnimationStreamingServiceStats","FloatCurve.GetKeyAtIndex":"FloatCurveKey","GamepadService.GetGamepadCursorPosition":"Vector2","GeometryService.CreateBasicMeshPart":"MeshPart","GeometryService.BakeToMeshAsync":"MeshPart","GeometryService.SweepPartAsync":"MeshPart","GlobalDataStore.OnUpdate":"RBXScriptConnection","DataStore.ListKeysAsync":"DataStoreKeyPages","DataStore.ListVersionsAsync":"DataStoreVersionPages","OrderedDataStore.GetSortedAsync":"DataStorePages","GroupService.GetAlliesAsync":"StandardPages","GroupService.GetEnemiesAsync":"StandardPages","ScrollingFrame.GetSampledInertialVelocity":"Vector2","ScrollingFrame.GetScrollVelocity":"Vector2","PluginGui.GetRelativeMousePosition":"Vector2","GuiService.GetClosestDialogToPosition":"Instance","GuiService.GetClosestVisibleDialogToPosition":"Dialog","GuiService.GetHardwareSafeViewport":"Vector2","GuiService.GetInsetArea":"Rect","GuiService.GetScreenResolution":"Vector2","HttpService.RequestInternal":"Instance","Humanoid.GetAccessoryHandleScale":"Vector3","Humanoid.GetAppliedDescription":"HumanoidDescription","Humanoid.GetMoveVelocity":"Vector3","Humanoid.GetRelativeVelocityAtFloor":"Vector3","Humanoid.LoadAnimation":"AnimationTrack","Humanoid.loadAnimation":"AnimationTrack","IKControl.GetNodeLocalCFrame":"CFrame","IKControl.GetNodeWorldCFrame":"CFrame","IKControl.GetRawFinalTarget":"CFrame","IKControl.GetSmoothedFinalTarget":"CFrame","AssetImportSession.GetImportTree":"Instance","AssetImportSession.GetPlaceholderInstanceTree":"Instance","AssetImportSession.GetRigVisualization":"Instance","InsertService.LoadLocalAsset":"Instance","InsertService.CreateMeshPartAsync":"MeshPart","InsertService.LoadAsset":"Instance","InsertService.LoadAssetVersion":"Instance","InsertService.LoadAssetWithBytecodeAsync":"Instance","InsertService.loadAsset":"Instance","KeyframeSequenceProvider.GetKeyframeSequence":"Instance","KeyframeSequenceProvider.GetKeyframeSequenceById":"Instance","KeyframeSequenceProvider.GetAnimations":"Instance","KeyframeSequenceProvider.GetAnimationsAsync":"Instance","KeyframeSequenceProvider.GetKeyframeSequenceAsync":"Instance","Lighting.GetMoonDirection":"Vector3","Lighting.GetSunDirection":"Vector3","LocalizationService.GetTranslatorForPlayer":"Instance","LocalizationService.GetTranslatorForLocaleAsync":"Instance","LocalizationService.GetTranslatorForPlayerAsync":"Instance","LocalizationService.PromptUploadCSVToGameTable":"Instance","LocalizationTable.GetTranslator":"Instance","MarketplaceService.BindReceiptHandler":"RBXScriptConnection","MarketplaceService.GetDeveloperProductsAsync":"Instance","MaterialService.GetMaterialOverrideChanged":"RBXScriptSignal","MaterialService.GetMaterialVariant":"MaterialVariant","MemStorageService.Bind":"MemStorageConnection","MemStorageService.BindAndFire":"MemStorageConnection","MemoryStoreService.GetHashMap":"MemoryStoreHashMap","MemoryStoreService.GetQueue":"MemoryStoreQueue","MemoryStoreService.GetSortedMap":"MemoryStoreSortedMap","MessageBusService.Subscribe":"Instance","MessageBusService.SubscribeToProtocolMethodRequest":"Instance","MessageBusService.SubscribeToProtocolMethodResponse":"Instance","MessagingService.SubscribeAsync":"RBXScriptConnection","MetaBreakpointManager.AddBreakpoint":"Instance","MetaBreakpointManager.GetBreakpointById":"MetaBreakpoint","NetworkReplicator.GetPlayer":"Instance","OmniRecommendationsService.MakeRequest":"HttpRequest","OpenCloudService.GetApiV1":"OpenCloudApiV1","PVInstance.GetPivot":"CFrame","BasePart.AngularAccelerationToTorque":"Vector3","BasePart.BindToCollisionSummaries":"RBXScriptConnection","BasePart.GetClosestPointOnSurface":"Vector3","BasePart.GetNetworkOwner":"Instance","BasePart.GetRenderCFrame":"CFrame","BasePart.GetRootPart":"Instance","BasePart.GetVelocityAtPosition":"Vector3","BasePart.TorqueToAngularAcceleration":"Vector3","BasePart.IntersectAsync":"Instance","BasePart.SubtractAsync":"Instance","BasePart.UnionAsync":"Instance","Terrain.CellCenterToWorld":"Vector3","Terrain.CellCornerToWorld":"Vector3","Terrain.CopyRegion":"TerrainRegion","Terrain.GetMaterialColor":"Color3","Terrain.WorldToCell":"Vector3","Terrain.WorldToCellPreferEmpty":"Vector3","Terrain.WorldToCellPreferSolid":"Vector3","Camera.GetRenderCFrame":"CFrame","Camera.ScreenPointToRay":"Ray","Camera.ViewportPointToRay":"Ray","Model.GetExtentsSize":"Vector3","Model.GetModelCFrame":"CFrame","Model.GetModelSize":"Vector3","Model.GetPrimaryPartCFrame":"CFrame","Actor.BindToMessage":"RBXScriptConnection","Actor.BindToMessageParallel":"RBXScriptConnection","PackageService.UpdateAsync":"Instance","PackageUIService.ConvertToPackageAsync":"Instance","PackageUIService.SetPackageVersion":"Instance","PathfindingService.CreatePath":"Path","PathfindingService.ComputeRawPathAsync":"Path","PathfindingService.ComputeSmoothPathAsync":"Path","PathfindingService.FindPathAsync":"Path","Player.GetMouse":"Mouse","Player.GetSeatRequested":"Instance","Player.GetToolRequested":"Instance","Player.LoadInstance":"Instance","Player.loadInstance":"Instance","Players.CreateLocalPlayer":"Player","Players.CreateThumbnailPlayer":"Player","Players.GetPlayerByUserId":"Player","Players.GetPlayerFromCharacter":"Player","Players.playerFromCharacter":"Player","Players.CreateHumanoidModelFromDescription":"Model","Players.CreateHumanoidModelFromDescriptionAsync":"Model","Players.CreateHumanoidModelFromUserId":"Model","Players.CreateHumanoidModelFromUserIdAsync":"Model","Players.GetCharacterAppearanceAsync":"Model","Players.GetFriendsAsync":"FriendPages","Players.GetHumanoidDescriptionFromOutfitId":"HumanoidDescription","Players.GetHumanoidDescriptionFromOutfitIdAsync":"HumanoidDescription","Players.GetHumanoidDescriptionFromUserId":"HumanoidDescription","Players.GetHumanoidDescriptionFromUserIdAsync":"HumanoidDescription","Plugin.CreatePluginAction":"PluginAction","Plugin.CreatePluginMenu":"PluginMenu","Plugin.CreateToolbar":"PluginToolbar","Plugin.GetMouse":"PluginMouse","Plugin.Intersect":"Instance","Plugin.OnInvoke":"Instance","Plugin.OnInvokeSuspendOverride":"Instance","Plugin.OnSetItem":"Instance","Plugin.Union":"Instance","Plugin.CreateDockWidgetPluginGui":"DockWidgetPluginGui","Plugin.CreateDockWidgetPluginGuiAsync":"DockWidgetPluginGui","Plugin.CreateQWidgetPluginGui":"QWidgetPluginGui","Plugin.ImportFbxAnimation":"Instance","Plugin.ImportFbxAnimationAsync":"Instance","Plugin.ImportFbxRig":"Instance","Plugin.ImportFbxRigAsync":"Instance","PluginManager.CreatePlugin":"Instance","PluginManagerInterface.CreatePlugin":"Instance","PluginMenu.AddNewAction":"Instance","PluginMenu.ShowAsync":"Instance","PluginToolbar.CreateButton":"PluginToolbarButton","PluginToolbar.CreatePopupButton":"PluginToolbarButton","RunService.BindToAnimation":"RBXScriptConnection","RunService.BindToAnimationParallel":"RBXScriptConnection","RunService.BindToSimulation":"RBXScriptConnection","RunService.BindToSimulationParallel":"RBXScriptConnection","ScriptDebugger.AddWatch":"Instance","ScriptDebugger.SetBreakpoint":"Instance","ScriptDocument.GetScript":"LuaSourceContainer","ScriptEditorService.FindScriptDocument":"ScriptDocument","ScriptEditorService.GetActiveScriptDocument":"ScriptDocument","ScriptRegistrationService.GetSourceContainerByScriptGuid":"LuaSourceContainer","ScriptService.ResolveModulePath":"Instance","Selection.AddFocusCallback":"RBXScriptConnection","ServiceProvider.FindService":"Instance","ServiceProvider.GetService":"Instance","ServiceProvider.getService":"Instance","ServiceProvider.service":"Instance","SharedTableRegistry.GetSharedTable":"SharedTable","Sound.GetUnderlyingAudioPlayer":"AudioPlayer","StudioAssetService.AutoSetupAvatarAsync":"Instance","StudioAssetService.AutoSetupSerializedAvatarAsync":"Instance","StudioAssetService.RequestAvatarAutosetupAsync":"Instance","StudioAssetService.UploadAndInsertAssetForJobAsync":"Instance","StudioPublishService.RegisterPublishHold":"RBXScriptConnection","StudioSdkService.GetSdk":"Instance","StudioService.PromptImportFile":"Instance","StudioService.PromptImportFileAsync":"Instance","StudioTheme.GetColor":"Color3","TeleportService.GetArrivingTeleportGui":"Instance","TeleportService.TeleportAsync":"Instance","TerrainRegion.ApplyTransformSubregion":"TerrainRegion","TextChannel.DisplaySystemMessage":"TextChatMessage","TextChannel.SendAsync":"TextChatMessage","TextChannel.SendDictatedSpeechAsync":"TextChatMessage","TextChannel.SendInternalAsync":"TextChatMessage","TextChannel.SendPresetAsync":"TextChatMessage","TextChatService.SendDictatedSpeechUniverseChatAsync":"TextChatMessage","TextChatService.SendUniverseChatMessageAsync":"TextChatMessage","TextChatService.SendUniverseChatPresetAsync":"TextChatMessage","TextFilterTranslatedResult.GetTranslationForLocale":"TextFilterResult","TextService.GetTextSize":"Vector2","TextService.FilterAndTranslateStringAsync":"TextFilterTranslatedResult","TextService.FilterStringAsync":"TextFilterResult","TextService.GetTextBoundsAsync":"Vector2","ThreadState.GetFrame":"Instance","TweenService.Create":"Tween","UGCValidationService.GetEditableImageSize":"Vector2","UGCValidationService.GetExpectedTposeRotation":"CFrame","UGCValidationService.GetLayeredClothingPostDeformationSize":"Vector3","UGCValidationService.GetLayeredClothingPostDeformationSizeAsync":"Vector3","UGCValidationService.GetMeshDataBinaryString":"BinaryStringValue","UserInputService.GetDeviceAcceleration":"InputObject","UserInputService.GetDeviceGravity":"InputObject","UserInputService.GetFocusedTextBox":"TextBox","UserInputService.GetMouseDelta":"Vector2","UserInputService.GetMouseLocation":"Vector2","UserInputService.GetUserCFrame":"CFrame","VRService.GetUserCFrame":"CFrame","Vector3Curve.X":"FloatCurve","Vector3Curve.Y":"FloatCurve","Vector3Curve.Z":"FloatCurve"}};
Object.assign(builtinClassParents, apiMemberTypes.parents);

const executorMemberPropertyTypes = Object.create(null);
const executorMemberReturnTypes = Object.create(null);
const executorGlobalFunctions = [
    ['identifyexecutor', 'identifyexecutor()', 'Returns the executor name and version.', '`name: string, version: string`'],
    ['getexecutorname', 'getexecutorname()', 'Returns the executor name.', '`string`'],
    ['getexecutorversion', 'getexecutorversion()', 'Returns the executor version string.', '`string`'],
    ['getgenv', 'getgenv()', 'Returns the shared executor environment table, where values written by one script can be read by another.', '`table`'],
    ['getrenv', 'getrenv()', 'Returns the protected game environment table.', '`table`'],
    ['request', 'request(options)', 'Performs an HTTP request and yields until a response arrives. `options` accepts `Url`/`url`, optional `Method`/`method` (default `"GET"`), `Body`/`body`, `Headers`/`headers`, and `Cookies`/`cookies`. A `Fingerprint` header containing the executor HWID is added when missing. Requests to vulnerable Roblox API endpoints are blocked.', '`{ Success: boolean, Body: string, StatusCode: number, StatusMessage: string, Headers: table }`'],
    ['httprequest', 'httprequest(options)', 'Alias of `request(options)`. Performs an HTTP request and returns the response table.', '`{ Success: boolean, Body: string, StatusCode: number, StatusMessage: string, Headers: table }`'],
    ['http_request', 'http_request(options)', 'Alias of `request(options)`. Performs an HTTP request and returns the response table.', '`{ Success: boolean, Body: string, StatusCode: number, StatusMessage: string, Headers: table }`'],
    ['isrbxactive', 'isrbxactive()', 'Returns `true` while the Roblox window is focused.', '`boolean`'],
    ['isgameactive', 'isgameactive()', 'Alias of `isrbxactive()`. Returns `true` while the Roblox window is focused.', '`boolean`'],
    ['iswindowactive', 'iswindowactive()', 'Alias of `isrbxactive()`. Returns `true` while the Roblox window is focused.', '`boolean`'],
    ['gethwid', 'gethwid()', 'Returns the cached executor hardware identifier.', '`string`'],
    ['HttpGet', 'HttpGet(url, nocache)', 'Downloads the text at `url` and caches the result. Pass `nocache = true` to bypass the cache. Also available as `game:HttpGet`.', '`string`'],
    ['HttpGetAsync', 'HttpGetAsync(url, nocache)', 'Alias of `HttpGet(url, nocache)`. Downloads the text at `url`. Also available as `game:HttpGetAsync`.', '`string`'],
    ['httpget', 'httpget(url, nocache)', 'Alias of `HttpGet(url, nocache)`. Downloads the text at `url`. Also available as `game:httpget`.', '`string`'],
    ['http_get', 'http_get(url, nocache)', 'Alias of `HttpGet(url, nocache)`. Downloads the text at `url`. Also available as `game:http_get`.', '`string`'],
    ['setclipboard', 'setclipboard(text)', 'Replaces the clipboard contents with `text`.'],
    ['toclipboard', 'toclipboard(text)', 'Alias of `setclipboard(text)`. Replaces the clipboard contents with `text`.'],
    ['getclipboard', 'getclipboard()', 'Returns the current clipboard text.', '`string`'],
    ['getscriptbytecode', 'getscriptbytecode(target)', 'Returns the raw compiled bytecode for a script instance, or `nil` when it is unavailable.', '`string?`'],
    ['dumpstring', 'dumpstring(target)', 'Alias of `getscriptbytecode(target)`. Returns raw compiled bytecode or `nil`.', '`string?`'],
    ['getscripthash', 'getscripthash(target)', 'Returns the SHA-384 hex digest of the script bytecode, or `nil` when bytecode is unavailable.', '`string?`'],
    ['decompile', 'decompile(script)', 'Requests a decompilation of the script bytecode from `api.lua.expert` and returns the source, or `nil` on failure.', '`string?`'],
    ['messagebox', 'messagebox(text, caption, kind)', 'Shows a native message box and yields until the user responds. `kind` selects the icon: `1` Error, `2` Question, `3` Warning, `4` Information.', '`number`'],
    ['queue_on_teleport', 'queue_on_teleport(source)', 'Queues `source` to run automatically after the next teleport.'],
    ['queueonteleport', 'queueonteleport(source)', 'Alias of `queue_on_teleport(source)`. Queues a script to run after the next teleport.'],
    ['clear_queue_on_teleport', 'clear_queue_on_teleport()', 'Clears all scripts queued for execution after teleport.'],
    ['clearqueueonteleport', 'clearqueueonteleport()', 'Alias of `clear_queue_on_teleport()`. Clears the teleport queue.'],
    ['clearteleportqueue', 'clearteleportqueue()', 'Alias of `clear_queue_on_teleport()`. Clears the teleport queue.'],
    ['clear_teleport_queue', 'clear_teleport_queue()', 'Alias of `clear_queue_on_teleport()`. Clears the teleport queue.'],
    ['readfile', 'readfile(path)', 'Reads a file from the workspace folder and returns its contents.', '`string`'],
    ['writefile', 'writefile(path, data)', 'Writes `data` to a file in the workspace folder. Unsafe paths and blocked file extensions are rejected.'],
    ['appendfile', 'appendfile(path, data)', 'Appends `data` to a file in the workspace folder. Unsafe paths and blocked file extensions are rejected.'],
    ['isfile', 'isfile(path)', 'Returns `true` if `path` is an existing file.', '`boolean`'],
    ['isfolder', 'isfolder(path)', 'Returns `true` if `path` is an existing folder.', '`boolean`'],
    ['makefolder', 'makefolder(path)', 'Creates a folder in the workspace directory.'],
    ['delfile', 'delfile(path)', 'Deletes a file from the workspace directory.'],
    ['delfolder', 'delfolder(path)', 'Deletes a folder from the workspace directory.'],
    ['listfiles', 'listfiles(path, recursive)', 'Returns a table of file and folder paths inside `path`. Pass `recursive = true` to include nested entries.', '`string[]`'],
    ['getcustomasset', 'getcustomasset(path)', 'Copies a workspace file into the executor asset folder and returns its `rbxasset://betterincognito/` URI.', '`string`'],
    ['loadfile', 'loadfile(path)', 'Reads and compiles a Lua file without executing it.', '`function?, string?`'],
    ['dofile', 'dofile(path)', 'Reads, compiles, and executes a Lua file, returning the chunk results.'],
    ['renamefile', 'renamefile(oldpath, newpath)', 'Renames a file in the workspace directory.'],
    ['movefile', 'movefile(oldpath, newpath)', 'Moves or replaces a file in the workspace directory.'],
    ['loadstring', 'loadstring(source, chunkname)', 'Compiles `source` into a callable chunk using the executor loader.', '`function?, string?`'],
    ['iscclosure', 'iscclosure(fn)', 'Returns `true` if `fn` is a C closure.', '`boolean`'],
    ['islclosure', 'islclosure(fn)', 'Returns `true` if `fn` is a Lua closure.', '`boolean`'],
    ['require', 'require(target)', 'Requires a ModuleScript through the executor protected module loader.'],
    ['getinstances', 'getinstances()', 'Returns a table containing every instance in the game, including unparented instances.', '`Instance[]`'],
    ['getnilinstances', 'getnilinstances()', 'Returns a table of unparented instances whose `Parent` is `nil`.', '`Instance[]`'],
    ['getscripts', 'getscripts(includeCore)', 'Returns a table of scripts in the game. Pass `true` to include scripts under `CoreGui` and `CorePackages`.', '`Instance[]`'],
    ['getmodules', 'getmodules(includeCore)', 'Returns a table of `ModuleScript` instances. Pass `true` to include core modules.', '`Instance[]`'],
    ['getloadedmodules', 'getloadedmodules(includeCore)', 'Returns a table of `ModuleScript` instances that are currently loaded. Pass `true` to include core modules.', '`Instance[]`'],
    ['getrunningscripts', 'getrunningscripts(includeCore)', 'Returns a table of scripts that are currently running. Pass `true` to include core scripts.', '`Instance[]`'],
    ['gethui', 'gethui()', 'Returns the executor hidden GUI parent folder under `CoreGui`.', '`Instance`'],
    ['get_hidden_gui', 'get_hidden_gui()', 'Alias of `gethui()`. Returns the executor hidden GUI parent folder.', '`Instance`'],
    ['Stats', 'Stats()', 'Returns the protected `Stats` service proxy.', '`Instance`'],
    ['stats', 'stats()', 'Returns the protected `Stats` service proxy.', '`Instance`'],
    ['settings', 'settings()', 'Returns the protected `UserSettings` service proxy.', '`Instance`'],
    ['UserSettings', 'UserSettings()', 'Returns the protected `UserSettings` service proxy.', '`Instance`'],
    ['isrenderobj', 'isrenderobj(obj)', 'Returns `true` when `obj` is a live `Drawing` object.', '`boolean`'],
    ['cleardrawcache', 'cleardrawcache()', 'Removes every active `Drawing` object.'],
    ['getrenderproperty', 'getrenderproperty(obj, prop)', 'Returns a property value from a `Drawing` object.'],
    ['setrenderproperty', 'setrenderproperty(obj, prop, value)', 'Sets a property on a `Drawing` object.'],
    ['base64encode', 'base64encode(data)', 'Encodes `data` as a standard base64 string.', '`string`'],
    ['base64_encode', 'base64_encode(data)', 'Alias of `base64encode(data)`. Encodes `data` as a standard base64 string.', '`string`'],
    ['base64decode', 'base64decode(data)', 'Decodes a base64 string back into raw bytes.', '`string`'],
    ['base64_decode', 'base64_decode(data)', 'Alias of `base64decode(data)`. Decodes a base64 string back into raw bytes.', '`string`'],
    ['lz4compress', 'lz4compress(data)', 'Compresses `data` with LZ4. Input is limited to 10 MiB.', '`string`'],
    ['lz4decompress', 'lz4decompress(data, size)', 'Decompresses LZ4 data and validates the result length. `size` is the expected uncompressed size in bytes (maximum 10 MiB).', '`string`'],
    ['cryptencrypt', 'cryptencrypt(key, vector, mode, padding, data)', 'Legacy AES helper: encrypts base64 `data` and returns base64 ciphertext plus the base64 IV when the mode uses one.', '`string, string?`'],
    ['cryptdecrypt', 'cryptdecrypt(key, vector, mode, padding, data)', 'Legacy AES helper: decrypts base64 `data` and returns the raw plaintext.', '`string`'],
    ['rconsolecreate', 'rconsolecreate()', 'Creates the executor console window.'],
    ['rconsoledestroy', 'rconsoledestroy()', 'Destroys the executor console window.'],
    ['rconsoleshow', 'rconsoleshow()', 'Shows the executor console window.'],
    ['rconsolehide', 'rconsolehide()', 'Hides the executor console window.'],
    ['rconsolehidden', 'rconsolehidden()', 'Returns `true` if the executor console is hidden.', '`boolean`'],
    ['rconsoleprint', 'rconsoleprint(text)', 'Writes `text` to the executor console.'],
    ['rconsoleinfo', 'rconsoleinfo(text)', 'Writes `text` to the executor console as an info message.'],
    ['rconsolewarn', 'rconsolewarn(text)', 'Writes `text` to the executor console as a warning.'],
    ['rconsoleerr', 'rconsoleerr(text)', 'Writes `text` to the executor console as an error.'],
    ['rconsolesettitle', 'rconsolesettitle(title)', 'Sets the executor console window title.'],
    ['rconsolename', 'rconsolename(title)', 'Alias of `rconsolesettitle(title)`. Sets the console window title.'],
    ['rconsoleclear', 'rconsoleclear()', 'Clears the executor console output.'],
    ['rconsoleinput', 'rconsoleinput()', 'Waits for and returns a line of input from the executor console, yielding until input is submitted.', '`string`'],
    ['consoleinput', 'consoleinput()', 'Alias of `rconsoleinput()`. Waits for and returns console input.', '`string`'],
    ['consolecreate', 'consolecreate()', 'Alias of `rconsolecreate()`. Creates the executor console.'],
    ['consoledestroy', 'consoledestroy()', 'Alias of `rconsoledestroy()`. Destroys the executor console.'],
    ['consoleshow', 'consoleshow()', 'Alias of `rconsoleshow()`. Shows the executor console.'],
    ['consolehide', 'consolehide()', 'Alias of `rconsolehide()`. Hides the executor console.'],
    ['consolehidden', 'consolehidden()', 'Alias of `rconsolehidden()`. Returns `true` if the console is hidden.', '`boolean`'],
    ['consoleprint', 'consoleprint(text)', 'Alias of `rconsoleprint(text)`. Writes text to the executor console.'],
    ['consoleinfo', 'consoleinfo(text)', 'Alias of `rconsoleinfo(text)`. Writes an info message to the console.'],
    ['consolewarn', 'consolewarn(text)', 'Alias of `rconsolewarn(text)`. Writes a warning to the console.'],
    ['consoleerr', 'consoleerr(text)', 'Alias of `rconsoleerr(text)`. Writes an error to the console.'],
    ['rconsoleerror', 'rconsoleerror(text)', 'Alias of `rconsoleerr(text)`. Writes `text` to the executor console as an error.'],
    ['consoleerror', 'consoleerror(text)', 'Alias of `rconsoleerr(text)`. Writes `text` to the executor console as an error.'],
    ['consolesettitle', 'consolesettitle(title)', 'Alias of `rconsolesettitle(title)`. Sets the console window title.'],
    ['consoleclear', 'consoleclear()', 'Alias of `rconsoleclear()`. Clears the console output.'],
    ['fireclickdetector', 'fireclickdetector(clickdetector, distance, eventName)', 'Fires a `ClickDetector` event. `distance` defaults to `0`, `eventName` defaults to `"MouseClick"`, and valid events are `MouseClick`, `RightMouseClick`, `MouseHoverEnter`, and `MouseHoverLeave`.'],
    ['fire_click_detector', 'fire_click_detector(clickdetector, distance, eventName)', 'Alias of `fireclickdetector(...)`. Fires a `ClickDetector` event.'],
    ['fireproximityprompt', 'fireproximityprompt(prompt)', 'Triggers a `ProximityPrompt` natively for the local player.'],
    ['firetouchinterest', 'firetouchinterest(part1, part2, toggle)', 'Fires or ends a touch between two `BasePart` instances natively. Pass `false`/`0` for `Touched` or `true`/`1` for `TouchEnded`.'],
    ['compareinstances', 'compareinstances(instance1, instance2)', 'Returns `true` when both arguments reference the same `Instance`.', '`boolean`'],
    ['getgc', 'getgc(includetables)', 'Returns a table of all objects currently tracked by the garbage collector. Pass `true` for `includetables` to also include tables; the returned table holds weak values.', '`table`'],
    ['getconstant', 'getconstant(fn, index)', 'Returns the constant at `index` from a Lua function\'s prototype or a `ProtoProxy`.', '`any`'],
    ['getconstants', 'getconstants(fn)', 'Returns a table containing the constants used by a Lua function\'s prototype or a `ProtoProxy`.', '`table`'],
    ['setconstant', 'setconstant(fn, index, value)', 'Replaces the constant at `index` in a Lua function\'s prototype or a `ProtoProxy`.', '`boolean`'],
    ['getupvalue', 'getupvalue(fn, index)', 'Returns the value of the upvalue at `index` from a Lua function. Returns `nil` for an inactive `ProtoProxy`.', '`any?`'],
    ['getupvalues', 'getupvalues(fn)', 'Returns a table of upvalue values for a Lua function. Returns an empty table for an inactive `ProtoProxy`.', '`table`'],
    ['setupvalue', 'setupvalue(fn, index, value)', 'Sets the upvalue at `index` on a Lua function to `value`.'],
    ['getstack', 'getstack(level, index)', 'Returns a snapshot of the stack values at `level`, or the single value at `index`. Accepts `(thread, level, index)` to inspect another thread.', '`any`'],
    ['setstack', 'setstack(level, index, value)', 'Sets the stack value at `index` for `level` to `value`. Accepts `(thread, level, index, value)` to modify another thread.', '`boolean`'],
    ['getproto', 'getproto(fn, index, activated)', 'Returns the nested prototype at `index` as a `ProtoProxy`. When `activated` is `true`, returns a table of activated functions captured up the prototype chain.', '`ProtoProxy | table`'],
    ['getprotos', 'getprotos(fn)', 'Returns a table of nested `ProtoProxy` objects defined by a Lua function.', '`table`'],
    ['getinfo', 'getinfo(target, options)', 'Returns a table describing a function, `ProtoProxy`, or stack level. `options` is a string of flags from `sSlnuaf` and defaults to `"slnuaf"`.', '`table?`']
];

function addGlobalName(name, kind, detail, doc, merge) {
    if (!name) return;
    let normalizedKind = kind || 'variable';
    if (builtinModuleNames.has(name)) normalizedKind = 'module';
    else if (builtinVariableNames.has(name)) normalizedKind = 'variable';
    const existing = autocompleteGlobals.get(name);
    if (!existing) {
        autocompleteGlobals.set(name, { kind: normalizedKind, detail: detail || name, doc: doc || '' });
        return;
    }
    if (!merge) return;
    if (kind) existing.kind = normalizedKind;
    if (detail) existing.detail = detail;
    if (doc) existing.doc = doc;
}

function addMemberName(typeName, member, callable, detail, doc) {
    if (!typeName || !member) return;
    let set = autocompleteSet.get(typeName);
    if (!set) {
        set = new Set();
        autocompleteSet.set(typeName, set);
        autocompleteData[typeName] = [];
    }
    if (!set.has(member)) {
        set.add(member);
        autocompleteData[typeName].push(member);
    }
    const key = typeName + '.' + member;
    const existing = autocompleteMeta[key];
    if (!existing) {
        autocompleteMeta[key] = { callable: Boolean(callable), detail: detail || typeName, doc: doc || '' };
        return;
    }
    if (callable) existing.callable = true;
    if (detail && detail !== typeName) existing.detail = detail;
    if (doc && (!existing.doc || doc.length > existing.doc.length)) existing.doc = doc;
}

function mergeMemberSet(target, source) {
    const members = autocompleteData[source] || [];
    for (const member of members) {
        const meta = autocompleteMeta[source + '.' + member];
        addMemberName(target, member, meta && meta.callable, meta ? meta.detail : source, meta ? meta.doc : '');
    }
}

function inheritClassMembers(name, stack) {
    const parent = builtinClassParents[name];
    if (!parent) return;
    const active = stack || new Set();
    if (active.has(name)) return;
    active.add(name);
    inheritClassMembers(parent, active);
    if (autocompleteSet.has(parent)) mergeMemberSet(name, parent);
    active.delete(name);
}

function cleanDocumentation(value) {
    return String(value || '')
        .replace(/<[^>]*>/g, ' ')
        .replace(/&nbsp;/g, ' ')
        .replace(/&lt;/g, '<')
        .replace(/&gt;/g, '>')
        .replace(/&amp;/g, '&')
        .replace(/\s+/g, ' ')
        .trim();
}

function apiDocumentation(apiData, reference) {
    if (!reference) return '';
    const entry = typeof reference === 'string' ? apiData[reference] : null;
    return entry ? cleanDocumentation(entry.documentation) : '';
}

function isSignalEntry(entry) {
    if (!entry || typeof entry !== 'object' || !entry.keys || typeof entry.keys !== 'object') return false;
    return Boolean(entry.keys.Connect || entry.keys.Wait || entry.keys.Once);
}

function describeEntry(typeName, memberName, entry, apiData, options) {
    if (!entry || typeof entry !== 'object') return null;
    const opts = options || {};
    const overloads = entry.overloads && typeof entry.overloads === 'object' ? Object.keys(entry.overloads) : [];
    const params = Array.isArray(entry.params) ? entry.params : [];
    const returns = Array.isArray(entry.returns) ? entry.returns : [];
    const callable = overloads.length > 0 || params.length > 0 || returns.length > 0;
    const signal = !callable && isSignalEntry(entry);
    const isGlobal = Boolean(opts.global);
    const owner = opts.owner || typeName || '';
    const separator = opts.separator || '.';
    let paramText = '';
    if (overloads.length) {
        paramText = overloads.length === 1 ? overloads[0].split(' -> ')[0] : '(...)';
    } else if (callable) {
        const names = params.map(param => param && param.name).filter(Boolean);
        const shown = (!isGlobal && names[0] === 'self') ? names.slice(1) : names;
        paramText = '(' + shown.map(name => name === 'params' ? '...' : name).join(', ') + ')';
    }
    const callSignature = callable ? memberName + paramText : memberName;
    const fullSignature = callable
        ? (owner && !isGlobal ? owner + separator + callSignature : callSignature)
        : (owner && !isGlobal ? owner + '.' + memberName : memberName);
    const detail = callable ? callSignature : signal ? 'RBXScriptSignal' : 'property';
    const lines = ['```lua', fullSignature, '```'];
    if (signal) lines.push('', 'RBXScriptSignal event');
    const description = cleanDocumentation(entry.documentation);
    if (description) lines.push('', description);
    const paramLines = [];
    for (const param of params) {
        if (!param || !param.name || param.name === 'self') continue;
        const pdoc = apiDocumentation(apiData, param.documentation);
        if (pdoc) paramLines.push('- `' + param.name + '`: ' + pdoc);
    }
    if (paramLines.length) lines.push('', '**Parameters**', '', ...paramLines);
    const returnLines = returns.map(reference => apiDocumentation(apiData, reference)).filter(Boolean);
    if (returnLines.length) lines.push('', '**Returns**', '', ...returnLines.map(text => '- ' + text));
    if (overloads.length) {
        lines.push('', '**Overloads**', '');
        for (const overload of overloads) lines.push('- `' + memberName + overload + '`');
    }
    if (entry.learn_more_link) lines.push('', '[Documentation](' + entry.learn_more_link + ')');
    return { callable: callable, detail: detail, doc: lines.join('\n') };
}

function describeGlobalDoc(name, entry) {
    const lines = ['```lua', name, '```'];
    const description = cleanDocumentation(entry.documentation);
    if (description) lines.push('', description);
    if (entry.learn_more_link) lines.push('', '[Documentation](' + entry.learn_more_link + ')');
    return lines.join('\n');
}

function addServiceName(name, doc, link) {
    if (!name) return;
    const existing = autocompleteServices.get(name);
    if (!existing) {
        autocompleteServices.set(name, { doc: doc || '', link: link || '' });
        return;
    }
    if (doc && doc.length > (existing.doc || '').length) existing.doc = doc;
    if (link) existing.link = link;
}

function serviceDocumentation(name, info) {
    const lines = ['```lua', 'game:GetService("' + name + '")', '```'];
    if (info && info.doc) lines.push('', info.doc);
    if (info && info.link) lines.push('', '[Documentation](' + info.link + ')');
    return lines.join('\n');
}

function classDocumentation(name, codeSample) {
    const info = autocompleteClassDocs[name];
    const lines = ['```lua', codeSample || name, '```'];
    if (info && info.doc) lines.push('', info.doc);
    if (info && info.link) lines.push('', '[Documentation](' + info.link + ')');
    return lines.join('\n');
}

function addDataModelServiceMembers() {
    for (const name of dataModelServiceMembers) {
        addMemberName('DataModel', name, false, 'service', serviceDocumentation(name, autocompleteServices.get(name)));
    }
}

function builtinGlobalClassDoc(name, sourceClass, sample, summary) {
    const info = autocompleteClassDocs[sourceClass];
    const lines = ['```lua', sample || name, '```'];
    if (summary) lines.push('', summary);
    if (info && info.doc) lines.push('', info.doc);
    if (info && info.link) lines.push('', '[Documentation](' + info.link + ')');
    return lines.join('\n');
}

function applyBuiltinGlobalDocs() {
    addGlobalName('game', 'variable', 'DataModel',
        builtinGlobalClassDoc('game', 'DataModel', 'game', "Global reference to the game's `DataModel`, the root of Roblox's instance hierarchy and parent of all services."), true);
    addGlobalName('workspace', 'variable', 'Workspace',
        builtinGlobalClassDoc('workspace', 'Workspace', 'workspace', 'Global reference to the `Workspace` service, which contains all 3D objects in the game.'), true);
    addGlobalName('script', 'variable', 'Script',
        builtinGlobalClassDoc('script', 'Script', 'script', 'Reference to the running `Script` instance (such as a `Script`, `LocalScript`, or `ModuleScript`).'), true);
    addGlobalName('plugin', 'variable', 'Plugin',
        builtinGlobalClassDoc('plugin', 'Plugin', 'plugin', 'Reference to the `Plugin` instance when this code is running in a plugin context.'), true);
    addGlobalName('shared', 'variable', 'table', ['```lua', 'shared', '```', '', 'Global table shared between scripts in the same context.'].join('\n'), true);
    addGlobalName('_G', 'variable', 'table', ['```lua', '_G', '```', '', 'Global environment table for the current Lua state.'].join('\n'), true);
    addGlobalName('_VERSION', 'variable', 'string', ['```lua', '_VERSION', '```', '', 'String containing the current Lua version.'].join('\n'), true);
    addGlobalName('Enum', 'module', 'Enum', ['```lua', 'Enum', '```', '', 'Global table containing Roblox enums, for example `Enum.KeyCode.E`.'].join('\n'), true);
}

function addApiMembers(typeName, keysMap, apiData, separator) {
    if (!keysMap || typeof keysMap !== 'object') return;
    for (const [member, reference] of Object.entries(keysMap)) {
        const entry = typeof reference === 'string' ? apiData[reference] : null;
        const info = describeEntry(typeName, member, entry, apiData, { owner: typeName, separator: separator || '.' });
        if (info) addMemberName(typeName, member, info.callable, info.detail, info.doc);
        else addMemberName(typeName, member, false, 'property', '');
    }
}

function loadAutocompleteData(apiData) {
    if (!apiData || typeof apiData !== 'object') return;
    const instanceClasses = new Set();
    for (const key of Object.keys(apiData)) {
        const entry = apiData[key];
        if (!entry || typeof entry !== 'object') continue;
        let match = key.match(/^@luau\/global\/([^./]+)$/);
        if (match) {
            const name = match[1];
            if (entry.keys) {
                addGlobalName(name, 'module', 'library', describeGlobalDoc(name, entry), true);
                addApiMembers(name, entry.keys, apiData, '.');
            } else {
                const info = describeEntry('', name, entry, apiData, { global: true });
                addGlobalName(name, 'function', info && info.callable ? info.detail : name + '(...)', info ? info.doc : '', true);
            }
            continue;
        }
        match = key.match(/^@roblox\/global\/([^./]+)$/);
        if (match) {
            const name = match[1];
            if (entry.keys) {
                const isLibrary = builtinModuleNames.has(name);
                addGlobalName(name, isLibrary ? 'module' : 'class', isLibrary ? 'library' : 'datatype', describeGlobalDoc(name, entry), true);
                addApiMembers(name, entry.keys, apiData, '.');
                autocompleteClassDocs[name] = {
                    doc: cleanDocumentation(entry.documentation),
                    link: entry.learn_more_link || ''
                };
            } else {
                const info = describeEntry('', name, entry, apiData, { global: true });
                addGlobalName(name, 'function', info && info.callable ? info.detail : name + '(...)', info ? info.doc : '', true);
            }
            continue;
        }
        match = key.match(/^@roblox\/globaltype\/([^./]+)$/);
        if (match) {
            const className = match[1];
            if (entry.keys) {
                addApiMembers(className, entry.keys, apiData, ':');
                autocompleteClassDocs[className] = {
                    doc: cleanDocumentation(entry.documentation),
                    link: entry.learn_more_link || ''
                };
            }
            if (String(entry.learn_more_link || '').includes('/classes/')) instanceClasses.add(className);
            if (className.endsWith('Service') || builtinServiceNames.has(className)) {
                addServiceName(className, cleanDocumentation(entry.documentation), entry.learn_more_link || '');
            }
            continue;
        }
        match = key.match(/^@roblox\/enum\/([^./]+)$/);
        if (match) {
            const name = match[1];
            const items = entry.keys || {};
            if (!autocompleteEnums[name]) autocompleteEnums[name] = [];
            for (const [item, reference] of Object.entries(items)) {
                if (!autocompleteEnums[name].includes(item)) autocompleteEnums[name].push(item);
                const itemEntry = typeof reference === 'string' ? apiData[reference] : null;
                const itemDescription = itemEntry ? cleanDocumentation(itemEntry.documentation) : '';
                const itemDoc = ['```lua', 'Enum.' + name + '.' + item, '```'];
                if (itemDescription) itemDoc.push('', itemDescription);
                if (itemEntry && itemEntry.learn_more_link) itemDoc.push('', '[Documentation](' + itemEntry.learn_more_link + ')');
                autocompleteMeta['Enum.' + name + '.' + item] = {
                    callable: false,
                    detail: 'Enum.' + name,
                    doc: itemDoc.join('\n')
                };
            }
        }
    }
    if (autocompleteSet.has('Instance')) {
        for (const className of instanceClasses) {
            if (className !== 'Instance') mergeMemberSet(className, 'Instance');
        }
    }
    for (const className of autocompleteSet.keys()) inheritClassMembers(className);
    addDataModelServiceMembers();
    applyBuiltinGlobalDocs();
    seedExecutorCompletions();
}

function executorDoc(signature, summary, returns) {
    const lines = ['```lua', signature, '```'];
    if (summary) lines.push('', summary);
    if (returns) lines.push('', '**Returns**', '', '- ' + returns);
    return lines.join('\n');
}

function registerExecutorLibrary(name, typeName, detail, summary) {
    const existing = autocompleteGlobals.get(name);
    if (!existing || !existing.doc) {
        addGlobalName(name, 'module', detail, executorDoc(detail, summary), true);
    }
    if (typeName && typeName !== name) globalTypeAliases[name] = typeName;
}

function registerExecutorMember(typeName, name, signature, summary, options) {
    const opts = options || {};
    const callable = opts.callable !== false;
    const detail = opts.detail || signature;
    const doc = executorDoc(signature, summary, opts.returns);
    addMemberName(typeName, name, callable, detail, doc);
    if (opts.propertyType) executorMemberPropertyTypes[typeName + '.' + name] = opts.propertyType;
    if (opts.returnType) executorMemberReturnTypes[typeName + '.' + name] = opts.returnType;
}

function seedExecutorCompletions() {
    for (const [name, signature, summary, returns] of executorGlobalFunctions) {
        const existing = autocompleteGlobals.get(name);
        if (existing && existing.doc) continue;
        addGlobalName(name, 'function', signature, executorDoc(signature, summary, returns), true);
    }

    registerExecutorLibrary('base64', 'base64', 'base64', 'Base64 encoding and decoding helpers.');
    registerExecutorMember('base64', 'encode', 'base64.encode(data)', 'Encodes `data` as a standard base64 string.', { returns: '`string`' });
    registerExecutorMember('base64', 'decode', 'base64.decode(data)', 'Decodes a base64 string back into raw bytes.', { returns: '`string`' });

    registerExecutorLibrary('crypt', 'crypt', 'crypt', 'Hashing, HMAC, random bytes, AES, base64, and LZ4 helpers.');
    registerExecutorMember('crypt', 'base64encode', 'crypt.base64encode(data)', 'Encodes `data` as a standard base64 string.', { returns: '`string`' });
    registerExecutorMember('crypt', 'base64decode', 'crypt.base64decode(data)', 'Decodes a base64 string back into raw bytes.', { returns: '`string`' });
    registerExecutorMember('crypt', 'base64_encode', 'crypt.base64_encode(data)', 'Alias of `crypt.base64encode(data)`. Encodes `data` as base64.', { returns: '`string`' });
    registerExecutorMember('crypt', 'base64_decode', 'crypt.base64_decode(data)', 'Alias of `crypt.base64decode(data)`. Decodes a base64 string.', { returns: '`string`' });
    registerExecutorMember('crypt', 'base64', 'crypt.base64', 'Table containing `encode` and `decode` base64 helpers.', { callable: false, detail: 'crypt.base64', propertyType: 'crypt.base64' });
    registerExecutorMember('crypt.base64', 'encode', 'crypt.base64.encode(data)', 'Encodes `data` as a standard base64 string.', { returns: '`string`' });
    registerExecutorMember('crypt.base64', 'decode', 'crypt.base64.decode(data)', 'Decodes a base64 string back into raw bytes.', { returns: '`string`' });
    registerExecutorMember('crypt', 'hash', 'crypt.hash(data, algorithm)', 'Hashes `data` and returns a lowercase hex digest. Supported algorithms: `md5`, `sha1`, `sha224`, `sha256`, `sha384`, `sha512`, `sha3_224`, `sha3_256`, `sha3_384`, `sha3_512`, and `keccak256`.', { returns: '`string`' });
    registerExecutorMember('crypt', 'hmac', 'crypt.hmac(key, message, algorithm)', 'Computes an HMAC over `message` with `key` using the selected hash algorithm and returns the base64-encoded digest.', { returns: '`string`' });
    registerExecutorMember('crypt', 'random', 'crypt.random(size)', 'Returns `size` cryptographically random raw bytes (maximum 1 MiB).', { returns: '`string`' });
    registerExecutorMember('crypt', 'generatebytes', 'crypt.generatebytes(size)', 'Returns `size` random bytes encoded as base64.', { returns: '`string`' });
    registerExecutorMember('crypt', 'generatekey', 'crypt.generatekey()', 'Returns 32 random bytes encoded as base64.', { returns: '`string`' });
    registerExecutorMember('crypt', 'generateblocksize', 'crypt.generateblocksize(algorithm)', 'Returns the hash block size in bytes for `algorithm`.', { returns: '`number`' });
    registerExecutorMember('crypt', 'encrypt', 'crypt.encrypt(data, key, vector, mode)', 'Encrypts `data` with AES and returns base64 ciphertext plus the base64 IV when the mode uses one. Key is 16, 24, or 32 bytes (raw or base64); `mode` defaults to CBC and supports ECB, CBC, CFB, OFB, and CTR.', { returns: '`string, string?`' });
    registerExecutorMember('crypt', 'decrypt', 'crypt.decrypt(data, key, vector, mode)', 'Decrypts AES data using the same key and mode options as `crypt.encrypt` and returns the raw plaintext.', { returns: '`string`' });
    registerExecutorMember('crypt', 'lz4compress', 'crypt.lz4compress(data)', 'Compresses `data` with LZ4.', { returns: '`string`' });
    registerExecutorMember('crypt', 'lz4decompress', 'crypt.lz4decompress(data, size)', 'Decompresses LZ4 data to the expected `size` in bytes.', { returns: '`string`' });
    registerExecutorMember('crypt', 'l4zcompress', 'crypt.l4zcompress(data)', 'Alias of `crypt.lz4compress(data)`. Compresses `data` with LZ4.', { returns: '`string`' });
    registerExecutorMember('crypt', 'l4zdecompress', 'crypt.l4zdecompress(data, size)', 'Alias of `crypt.lz4decompress(data, size)`. Decompresses LZ4 data.', { returns: '`string`' });
    registerExecutorMember('crypt', 'lz4', 'crypt.lz4', 'Table containing `compress` and `decompress` LZ4 helpers.', { callable: false, detail: 'crypt.lz4', propertyType: 'crypt.lz4' });
    registerExecutorMember('crypt.lz4', 'compress', 'crypt.lz4.compress(data)', 'Compresses `data` with LZ4.', { returns: '`string`' });
    registerExecutorMember('crypt.lz4', 'decompress', 'crypt.lz4.decompress(data, size)', 'Decompresses LZ4 data to the expected `size` in bytes.', { returns: '`string`' });

    registerExecutorLibrary('http', 'http', 'http', 'HTTP helper library.');
    registerExecutorMember('http', 'request', 'http.request(options)', 'Alias of `request(options)`. Performs an HTTP request and returns the response table.', { returns: '`{ Success, Body, StatusCode, StatusMessage, Headers }`' });
    registerExecutorLibrary('debug', 'debug', 'debug', 'Luau debug inspection and prototype manipulation library.');
    registerExecutorMember('debug', 'info', 'debug.info(target, options)', 'Returns the requested information about a function, `ProtoProxy`, or stack level. `options` is a string of flags from `slnaf`, and the selected values are returned directly. Also accepts `(thread, level, options)`.', { returns: '`...any`' });
    registerExecutorMember('debug', 'getinfo', 'debug.getinfo(target, options)', 'Returns a table describing a function, `ProtoProxy`, or stack level. `options` is a string of flags from `sSlnuaf` and defaults to `"slnuaf"`.', { returns: '`table?`' });
    registerExecutorMember('debug', 'getupvalues', 'debug.getupvalues(fn)', 'Returns a table of upvalue values for a Lua function. Returns an empty table for an inactive `ProtoProxy`.', { returns: '`table`' });
    registerExecutorMember('debug', 'getconstants', 'debug.getconstants(fn)', 'Returns a table containing the constants used by a Lua function\'s prototype or a `ProtoProxy`.', { returns: '`table`' });
    registerExecutorMember('debug', 'getproto', 'debug.getproto(fn, index, activated)', 'Returns the nested prototype at `index` as a `ProtoProxy`. When `activated` is `true`, returns a table of activated functions captured up the prototype chain.', { returns: '`ProtoProxy | table`' });
    registerExecutorMember('debug', 'getprotos', 'debug.getprotos(fn)', 'Returns a table of nested `ProtoProxy` objects defined by a Lua function.', { returns: '`table`' });
    registerExecutorMember('debug', 'getupvalue', 'debug.getupvalue(fn, index)', 'Returns the value of the upvalue at `index` from a Lua function. Returns `nil` for an inactive `ProtoProxy`.', { returns: '`any?`' });
    registerExecutorMember('debug', 'setupvalue', 'debug.setupvalue(fn, index, value)', 'Sets the upvalue at `index` on a Lua function to `value`.');
    registerExecutorMember('debug', 'getconstant', 'debug.getconstant(fn, index)', 'Returns the constant at `index` from a Lua function\'s prototype or a `ProtoProxy`.', { returns: '`any`' });
    registerExecutorMember('debug', 'setconstant', 'debug.setconstant(fn, index, value)', 'Replaces the constant at `index` in a Lua function\'s prototype or a `ProtoProxy`.', { returns: '`boolean`' });
    registerExecutorMember('debug', 'getstack', 'debug.getstack(level, index)', 'Returns a snapshot of the stack values at `level`, or the single value at `index`. Accepts `(thread, level, index)` to inspect another thread.', { returns: '`any`' });
    registerExecutorMember('debug', 'setstack', 'debug.setstack(level, index, value)', 'Sets the stack value at `index` for `level` to `value`. Accepts `(thread, level, index, value)` to modify another thread.', { returns: '`boolean`' });


    registerExecutorLibrary('Drawing', 'Drawing', 'Drawing', 'Executor drawing library backed by Roblox GUI objects.');
    registerExecutorMember('Drawing', 'new', 'Drawing.new(drawingType)', 'Creates a drawing object. Valid types are `Line`, `Square`, `Rectangle`, `Circle`, `Text`, `Image`, `Triangle`, and `Quad`.', { returns: '`DrawingObject`', returnType: 'DrawingObject' });
    registerExecutorMember('Drawing', 'Fonts', 'Drawing.Fonts', 'Font presets for `Text` drawings: `UI = 0`, `System = 1`, `Plex = 2`, `Monospace = 3`.', { callable: false, detail: 'Drawing.Fonts', propertyType: 'Drawing.Fonts' });
    registerExecutorMember('Drawing.Fonts', 'UI', 'Drawing.Fonts.UI', 'UI font preset (`0`).', { callable: false, detail: '`0`' });
    registerExecutorMember('Drawing.Fonts', 'System', 'Drawing.Fonts.System', 'System font preset (`1`).', { callable: false, detail: '`1`' });
    registerExecutorMember('Drawing.Fonts', 'Plex', 'Drawing.Fonts.Plex', 'Plex font preset (`2`).', { callable: false, detail: '`2`' });
    registerExecutorMember('Drawing.Fonts', 'Monospace', 'Drawing.Fonts.Monospace', 'Monospace font preset (`3`).', { callable: false, detail: '`3`' });
    const drawingProperties = [
        ['Visible', 'boolean', 'Controls whether the drawing is rendered.'],
        ['Color', 'Color3', 'Primary drawing color.'],
        ['Transparency', 'number', 'Transparency from `0` (opaque) to `1` (invisible).'],
        ['ZIndex', 'number', 'Render order relative to other GUI objects.'],
        ['From', 'Vector2', 'Line start point.'],
        ['To', 'Vector2', 'Line end point.'],
        ['Thickness', 'number', 'Stroke thickness for Line, Square, Rectangle, Circle, Triangle, and Quad drawings.'],
        ['Size', 'Vector2 | number', 'Vector2 dimensions for Square, Rectangle, and Image; text size number for Text drawings.'],
        ['Position', 'Vector2', 'Top-left position for Square, Rectangle, Circle, Text, and Image drawings.'],
        ['Filled', 'boolean', 'Whether Square, Rectangle, Circle, Triangle, or Quad drawings are filled.'],
        ['Radius', 'number', 'Circle radius in pixels.'],
        ['NumSides', 'number', 'Number of polygon sides used to approximate a Circle (default `64`).'],
        ['PointA', 'Vector2', 'First point for Triangle and Quad drawings.'],
        ['PointB', 'Vector2', 'Second point for Triangle and Quad drawings.'],
        ['PointC', 'Vector2', 'Third point for Triangle and Quad drawings.'],
        ['PointD', 'Vector2', 'Fourth point for Quad drawings.'],
        ['Text', 'string', 'Text content for Text drawings.'],
        ['Center', 'boolean', 'Centers text horizontally around `Position`.'],
        ['Outline', 'boolean', 'Draws a stroke around Text drawings.'],
        ['OutlineColor', 'Color3', 'Text stroke color.'],
        ['Font', 'number', 'Font preset index from `Drawing.Fonts`.'],
        ['TextBounds', 'Vector2', 'Read-only measured text bounds for Text drawings.'],
        ['Data', 'string', 'Image asset URI or content string for Image drawings.'],
        ['Rounding', 'number', 'Corner rounding in pixels for Image drawings.']
    ];
    for (const [name, detail, summary] of drawingProperties) {
        registerExecutorMember('DrawingObject', name, 'drawing.' + name, summary, { callable: false, detail: detail });
    }
    registerExecutorMember('DrawingObject', 'Remove', 'drawing:Remove()', 'Destroys the underlying GUI object and removes the drawing from the cache.');
    registerExecutorMember('DrawingObject', 'Destroy', 'drawing:Destroy()', 'Alias of `drawing:Remove()`. Destroys the drawing object.');

    registerExecutorLibrary('MessageBox', 'MessageBox', 'MessageBox', 'Custom message box builder.');
    registerExecutorMember('MessageBox', 'new', 'MessageBox.new(options)', 'Creates a custom dialog. `options` accepts `Title`, `Text`, `Buttons` (table of labels), `Duration`, `Yield`, `Icon` (preset name or number), and `Callback`.', { returns: '`MessageBoxDialog`', returnType: 'MessageBoxDialog' });
    registerExecutorMember('MessageBox', 'Icons', 'MessageBox.Icons', 'Icon presets: `Error = 1`, `Question = 2`, `Warning = 3`, `Information = 4`.', { callable: false, detail: 'MessageBox.Icons', propertyType: 'MessageBox.Icons' });
    registerExecutorMember('MessageBox.Icons', 'Error', 'MessageBox.Icons.Error', 'Error icon preset (`1`).', { callable: false, detail: '`1`' });
    registerExecutorMember('MessageBox.Icons', 'Question', 'MessageBox.Icons.Question', 'Question icon preset (`2`).', { callable: false, detail: '`2`' });
    registerExecutorMember('MessageBox.Icons', 'Warning', 'MessageBox.Icons.Warning', 'Warning icon preset (`3`).', { callable: false, detail: '`3`' });
    registerExecutorMember('MessageBox.Icons', 'Information', 'MessageBox.Icons.Information', 'Information icon preset (`4`).', { callable: false, detail: '`4`' });
    registerExecutorMember('MessageBoxDialog', 'Show', 'dialog:Show()', 'Shows the dialog. Yields until the user responds unless `Yield = false` was passed.');
    registerExecutorMember('MessageBoxDialog', 'Close', 'dialog:Close()', 'Closes the dialog if it is currently open.');
    registerExecutorMember('MessageBoxDialog', 'Destroy', 'dialog:Destroy()', 'Alias of `dialog:Close()`.');
    registerExecutorMember('MessageBoxDialog', 'OnChoice', 'dialog:OnChoice(fn)', 'Registers a callback invoked with the selected button label.');

    registerExecutorLibrary('Regex', 'Regex', 'Regex', 'Regular expression helpers backed by the executor bridge.');
    registerExecutorMember('Regex', 'new', 'Regex.new(pattern)', 'Compiles a regular expression pattern and returns a `RegexPattern`.', { returns: '`RegexPattern`', returnType: 'RegexPattern' });
    registerExecutorMember('Regex', 'Escape', 'Regex.Escape(text)', 'Escapes regular expression metacharacters in `text`.', { returns: '`string`' });
    registerExecutorMember('RegexPattern', 'pattern', 'regex.pattern', 'The original pattern string.', { callable: false, detail: 'string' });
    registerExecutorMember('RegexPattern', 'Match', 'regex:Match(text)', 'Matches the pattern against `text`. Returns `nil` when there is no match, otherwise a table containing `Captures`.', { returns: '`{ Captures: table }?`' });
    registerExecutorMember('RegexPattern', 'Replace', 'regex:Replace(text, replacement)', 'Replaces every match of the pattern in `text` with `replacement`.', { returns: '`string`' });

    registerExecutorLibrary('WebSocket', 'WebSocket', 'WebSocket', 'WebSocket client library.');
    registerExecutorLibrary('websocket', 'WebSocket', 'WebSocket', 'Alias of `WebSocket`. WebSocket client library.');
    registerExecutorMember('WebSocket', 'connect', 'WebSocket.connect(url)', 'Opens a WebSocket connection to `url`. Call with dot syntax (`WebSocket.connect(url)`).', { returns: '`WebSocketConnection`', returnType: 'WebSocketConnection' });
    registerExecutorMember('WebSocket', 'Connect', 'WebSocket.Connect(url)', 'Alias of `WebSocket.connect(url)`. Opens a WebSocket connection.', { returns: '`WebSocketConnection`', returnType: 'WebSocketConnection' });
    registerExecutorMember('WebSocketConnection', 'Id', 'connection.Id', 'Bridge identifier for the active WebSocket connection.', { callable: false, detail: 'string' });
    registerExecutorMember('WebSocketConnection', 'OnMessage', 'connection.OnMessage', 'Signal fired with each received message string.', { callable: false, detail: 'WebSocketSignal', propertyType: 'WebSocketSignal' });
    registerExecutorMember('WebSocketConnection', 'OnClose', 'connection.OnClose', 'Signal fired when the connection closes.', { callable: false, detail: 'WebSocketSignal', propertyType: 'WebSocketSignal' });
    registerExecutorMember('WebSocketConnection', 'OnError', 'connection.OnError', 'Signal fired with an error message when the connection fails.', { callable: false, detail: 'WebSocketSignal', propertyType: 'WebSocketSignal' });
    registerExecutorMember('WebSocketConnection', 'Send', 'connection:Send(data)', 'Sends `data` as a text frame.');
    registerExecutorMember('WebSocketConnection', 'Close', 'connection:Close()', 'Closes the WebSocket connection and disconnects it from the poll loop.');
    registerExecutorMember('WebSocketSignal', 'Connect', 'signal:Connect(callback)', 'Connects `callback` to the signal and returns a subscription.', { returns: '`WebSocketSubscription`', returnType: 'WebSocketSubscription' });
    registerExecutorMember('WebSocketSignal', 'Once', 'signal:Once(callback)', 'Connects `callback` for the next event only and returns a subscription.', { returns: '`WebSocketSubscription`', returnType: 'WebSocketSubscription' });
    registerExecutorMember('WebSocketSignal', 'Wait', 'signal:Wait()', 'Yields until the next event fires and returns the event arguments.', { returns: '`...any`' });
    registerExecutorMember('WebSocketSignal', 'Fire', 'signal:Fire(...)', 'Fires the signal with the given arguments, resuming waiting threads and invoking connected callbacks.');
    registerExecutorMember('WebSocketSubscription', 'Disconnect', 'subscription:Disconnect()', 'Disconnects the callback from the signal.');

    const dataModelExecutorMembers = [
        ['HttpGet', 'game:HttpGet(url, nocache)', 'Downloads the text at `url`, caching unless `nocache = true`.', '`string`'],
        ['HttpGetAsync', 'game:HttpGetAsync(url, nocache)', 'Alias of `game:HttpGet(url, nocache)`. Downloads text from `url`.', '`string`'],
        ['httpget', 'game:httpget(url, nocache)', 'Alias of `game:HttpGet(url, nocache)`. Downloads text from `url`.', '`string`'],
        ['http_get', 'game:http_get(url, nocache)', 'Alias of `game:HttpGet(url, nocache)`. Downloads text from `url`.', '`string`'],
        ['HttpPost', 'game:HttpPost(url, body, contenttype)', 'Sends an HTTP POST with `body` and returns the response body. Optional `contenttype` sets the `Content-Type` header.', '`string`'],
        ['HttpPostAsync', 'game:HttpPostAsync(url, body, contenttype)', 'Alias of `game:HttpPost(url, body, contenttype)`. Returns the response body.', '`string`'],
        ['FindService', 'game:FindService(serviceName)', 'Returns a protected proxy for the named service if it exists, or `nil`.', '`Instance?`'],
        ['Service', 'game:Service(serviceName)', 'Returns a protected proxy for the named service. Equivalent to `game:GetService(serviceName)`.', '`Instance`']
    ];
    for (const [name, signature, summary, returns] of dataModelExecutorMembers) {
        addMemberName('DataModel', name, true, signature, executorDoc(signature, summary, returns));
    }
}

function seedBuiltinCompletions() {
    for (const keyword of luaKeywords) addGlobalName(keyword, 'keyword', 'Lua keyword');
    for (const constant of luaConstants) addGlobalName(constant, 'constant', 'Lua constant');
    for (const name of builtinGlobalFunctions) addGlobalName(name, 'function', name + '(...)');
    for (const name of builtinGlobalNames) {
        if (builtinModuleNames.has(name)) addGlobalName(name, 'module', 'library');
        else if (builtinVariableNames.has(name)) addGlobalName(name, 'variable', 'global');
        else addGlobalName(name, 'class', 'datatype');
    }
    for (const [name, members] of Object.entries(builtinLibraries)) {
        addGlobalName(name, 'module', 'library');
        for (const member of members) addMemberName(name, member, true, member + '(...)');
    }
    for (const [name, spec] of Object.entries(builtinTypes)) {
        for (const member of spec.methods || []) addMemberName(name, member, true, member + '(...)');
        for (const member of spec.props || []) addMemberName(name, member, false, 'property');
    }
    addGlobalName('Enum', 'module', 'Roblox enums', '', true);
    for (const name of builtinServiceNames) addServiceName(name, '', '');
    addDataModelServiceMembers();
    addMemberName('RBXScriptSignal', 'Connect', true, 'Connect(callback)',
        '```lua\nRBXScriptSignal:Connect(callback)\n```\n\nConnects the given function to the event and returns an `RBXScriptConnection`.');
    addMemberName('RBXScriptSignal', 'Once', true, 'Once(callback)',
        '```lua\nRBXScriptSignal:Once(callback)\n```\n\nConnects the given function to the event so it runs only the next time the event fires, then disconnects automatically.');
    addMemberName('RBXScriptSignal', 'ConnectParallel', true, 'ConnectParallel(callback)',
        '```lua\nRBXScriptSignal:ConnectParallel(callback)\n```\n\nConnects the given function to run in parallel when the event fires.');
    addMemberName('RBXScriptSignal', 'Wait', true, 'Wait()',
        '```lua\nRBXScriptSignal:Wait()\n```\n\nYields the current thread until the event fires and returns the arguments passed by the event.');
    addMemberName('RBXScriptConnection', 'Disconnect', true, 'Disconnect()',
        '```lua\nRBXScriptConnection:Disconnect()\n```\n\nDisconnects the connection so the callback is no longer called.');
    addMemberName('RBXScriptConnection', 'Connected', false, 'property',
        '```lua\nRBXScriptConnection.Connected\n```\n\nWhether the connection is still connected.');
    addGlobalName('RBXScriptSignal', 'class', 'RBXScriptSignal',
        '```lua\nRBXScriptSignal\n```\n\nAn event signal that can be connected to and waited on with `Connect`, `Once`, `ConnectParallel`, and `Wait`.', true);
    addGlobalName('RBXScriptConnection', 'class', 'RBXScriptConnection',
        '```lua\nRBXScriptConnection\n```\n\nA connection returned by `RBXScriptSignal:Connect` that can be disconnected.', true);
    addMemberName('DataModel', 'GetService', true, 'GetService(serviceName)',
        '```lua\nDataModel:GetService(serviceName)\n```\n\nReturns the service instance associated with the given service name.');
    addMemberName('Workspace', 'Raycast', true, 'Raycast(origin, direction, params)',
        '```lua\nWorkspace:Raycast(origin, direction, params)\n```\n\nCasts a ray from the given origin in the given direction and returns the first intersection.');
    addMemberName('Model', 'GetPivot', true, 'GetPivot()',
        '```lua\nModel:GetPivot()\n```\n\nReturns the pivot CFrame of the Model.');
    addMemberName('Model', 'PivotTo', true, 'PivotTo(targetCFrame)',
        '```lua\nModel:PivotTo(targetCFrame)\n```\n\nMoves the Model so its pivot is at the given CFrame.');
    applyBuiltinGlobalDocs();
    seedExecutorCompletions();
}
seedBuiltinCompletions();

function stripExpressionComment(expression) {
    let quote = '';
    for (let index = 0; index < expression.length; index++) {
        const char = expression[index];
        if (quote) {
            if (char === '\\') { index++; continue; }
            if (char === quote) quote = '';
            continue;
        }
        if (char === '"' || char === "'") { quote = char; continue; }
        if (char === '-' && expression[index + 1] === '-') return expression.slice(0, index);
    }
    return expression;
}

function splitChainSegments(expression) {
    const segments = [];
    let current = '';
    let parens = 0;
    let brackets = 0;
    let braces = 0;
    let quote = '';
    const push = () => {
        const text = current.trim();
        if (text) segments.push(text);
        current = '';
    };
    for (let index = 0; index < expression.length; index++) {
        const char = expression[index];
        if (quote) {
            current += char;
            if (char === '\\') {
                if (index + 1 < expression.length) current += expression[++index];
            } else if (char === quote) {
                quote = '';
            }
            continue;
        }
        if (char === '"' || char === "'") {
            quote = char;
            current += char;
            continue;
        }
        if (char === '(') { parens++; current += char; continue; }
        if (char === ')') { parens = Math.max(0, parens - 1); current += char; continue; }
        if (char === '[') { brackets++; current += char; continue; }
        if (char === ']') { brackets = Math.max(0, brackets - 1); current += char; continue; }
        if (char === '{') { braces++; current += char; continue; }
        if (char === '}') { braces = Math.max(0, braces - 1); current += char; continue; }
        if ((char === '.' || char === ':') && parens === 0 && brackets === 0 && braces === 0) {
            if (char === '.' && (expression[index - 1] === '.' || expression[index + 1] === '.')) {
                current += char;
                continue;
            }
            push();
            continue;
        }
        current += char;
    }
    push();
    return segments;
}

function parseChainSegment(segment) {
    const text = String(segment || '').trim();
    if (!text) return null;
    const bracketMatch = text.match(/^\[\s*(["'])([^"']+)\1\s*\]$/);
    if (bracketMatch) return { member: bracketMatch[2], call: false, args: '' };
    const match = text.match(/^([A-Za-z_][A-Za-z0-9_]*)(?:\s*\(([\s\S]*)\))?$/);
    if (!match) return null;
    return { member: match[1], call: match[2] !== undefined, args: match[2] || '' };
}

function firstStringArgument(args) {
    const match = String(args || '').match(/^\s*(["'])([A-Za-z0-9_]+)\1/);
    return match ? match[2] : null;
}

function inheritedMemberType(table, typeName, member) {
    if (!table || !typeName || !member) return null;
    const visited = new Set();
    let current = typeName;
    while (current && !visited.has(current)) {
        visited.add(current);
        const found = table[current + '.' + member];
        if (found) return found;
        current = builtinClassParents[current];
    }
    return null;
}

function memberPropertyType(typeName, member) {
    if (!typeName || !member) return null;
    const memberMeta = autocompleteMeta[typeName + '.' + member];
    if (memberMeta && (memberMeta.detail === 'RBXScriptSignal' || memberMeta.detail === 'WebSocketSignal')) return memberMeta.detail;
    const executorType = executorMemberPropertyTypes[typeName + '.' + member];
    if (executorType) return executorType;
    if (typeName === 'Model' && characterChildTypes[member]) return characterChildTypes[member];
    if (typeName === 'DataModel') {
        if (member === 'Workspace' || member === 'workspace') return 'Workspace';
        if (autocompleteServices.has(member)) return member;
        const lower = member.toLowerCase();
        if (lower === 'lighting' && autocompleteServices.has('Lighting')) return 'Lighting';
        if (lower === 'players' && autocompleteServices.has('Players')) return 'Players';
    }
    if (typeName === 'Players' && (member === 'LocalPlayer' || member === 'localPlayer')) return 'Player';
    return inheritedMemberType(apiMemberTypes.properties, typeName, member);
}

function memberReturnType(typeName, member) {
    if (!typeName || !member) return null;
    const executorType = executorMemberReturnTypes[typeName + '.' + member];
    if (executorType) return executorType;
    if (typeName === 'RBXScriptSignal' && (member === 'Connect' || member === 'Once' || member === 'ConnectParallel')) {
        return 'RBXScriptConnection';
    }
    return inheritedMemberType(apiMemberTypes.returns, typeName, member);
}

function resolveExpressionType(expression, model, source, depth, active) {
    const cleaned = stripExpressionComment(String(expression || '')).trim();
    if (!cleaned) return null;
    const segments = splitChainSegments(cleaned);
    if (!segments.length) return null;
    const first = parseChainSegment(segments[0]);
    if (!first) return null;
    let current = resolveIdentifierType(first.member, model, source, depth || 0, active);
    if (!current) return null;
    for (let index = 1; index < segments.length; index++) {
        const segment = parseChainSegment(segments[index]);
        if (!segment) return null;
        if (segment.call) {
            const argument = firstStringArgument(segment.args);
            if ((current === 'DataModel' || current === 'Workspace' || current === 'ServiceProvider') &&
                (segment.member === 'GetService' || segment.member === 'FindService') && argument) {
                current = argument;
            } else if (current === 'Instance' && segment.member === 'new' && argument) {
                current = argument;
            } else {
                current = memberReturnType(current, segment.member);
            }
        } else {
            current = memberPropertyType(current, segment.member);
        }
        if (!current) return null;
    }
    return current;
}

function resolveIdentifierType(name, model, source, depth, active) {
    if (!name) return null;
    if (name === 'Enum') return 'Enum';
    if (globalTypeAliases[name]) return globalTypeAliases[name];
    if (autocompleteSet.has(name)) return name;
    if (!model || depth > 6) return null;
    const activeNames = active || new Set();
    if (activeNames.has(name)) return null;
    const code = source || model.getValue();
    const escaped = name.replace(/[.*+?^${}()|[\]\\]/g, '\\$&');
    activeNames.add(name);
    let resolved = null;
    const annotation = code.match(new RegExp("local\\s+" + escaped + "\\s*:\\s*([A-Za-z_][A-Za-z0-9_]*)"));
    if (annotation && (autocompleteSet.has(annotation[1]) || annotation[1] === 'Enum')) {
        resolved = annotation[1];
    }
    if (!resolved) {
        const pattern = new RegExp("(?:^|[^A-Za-z0-9_.:])" + escaped + "\\s*=(?!=)\\s*([^\\n;]+)", "g");
        let match;
        let lastValue = '';
        while ((match = pattern.exec(code)) !== null) {
            lastValue = match[1];
            if (pattern.lastIndex === match.index) pattern.lastIndex++;
        }
        if (lastValue) {
            resolved = resolveExpressionType(lastValue.trim(), model, code, depth + 1, activeNames);
        }
    }
    if (!resolved) {
        const lowerName = name.toLowerCase();
        if (lowerName === 'character' && autocompleteSet.has('Model')) resolved = 'Model';
        else if (lowerName === 'humanoid' && autocompleteSet.has('Humanoid')) resolved = 'Humanoid';
    }
    activeNames.delete(name);
    return resolved;
}

function resolveCompletionType(base, model) {
    return resolveIdentifierType(base, model, model ? model.getValue() : '', 0, new Set());
}

function expressionIsCharacter(expression, model, source, depth, active) {
    const cleaned = stripExpressionComment(String(expression || '')).trim();
    if (!cleaned || (depth || 0) > 4) return false;
    const segments = splitChainSegments(cleaned);
    if (!segments.length) return false;
    const last = parseChainSegment(segments[segments.length - 1]);
    if (!last) return false;
    if (!last.call && last.member === 'Character' && segments.length > 1) return true;
    if (segments.length === 1) {
        if (last.member.toLowerCase() === 'character') return true;
        if (!model) return false;
        const code = source || model.getValue();
        const escaped = last.member.replace(/[.*+?^${}()|[\]\\]/g, '\\$&');
        const pattern = new RegExp("(?:^|[^A-Za-z0-9_.:])" + escaped + "\\s*=(?!=)\\s*([^\\n;]+)", "g");
        let match;
        let lastValue = '';
        while ((match = pattern.exec(code)) !== null) {
            lastValue = match[1];
            if (pattern.lastIndex === match.index) pattern.lastIndex++;
        }
        if (lastValue) {
            return expressionIsCharacter(lastValue.trim(), model, code, (depth || 0) + 1, active);
        }
    }
    return false;
}

function splitLuaList(text) {
    const parts = [];
    let current = '';
    let quote = '';
    let parens = 0;
    let brackets = 0;
    let braces = 0;
    for (let index = 0; index < text.length; index++) {
        const char = text[index];
        if (quote) {
            current += char;
            if (char === '\\') {
                if (index + 1 < text.length) current += text[++index];
            } else if (char === quote) {
                quote = '';
            }
            continue;
        }
        if (char === '"' || char === "'") { quote = char; current += char; continue; }
        if (char === '(') parens++;
        else if (char === ')') parens = Math.max(0, parens - 1);
        else if (char === '[') brackets++;
        else if (char === ']') brackets = Math.max(0, brackets - 1);
        else if (char === '{') braces++;
        else if (char === '}') braces = Math.max(0, braces - 1);
        if (char === ',' && parens === 0 && brackets === 0 && braces === 0) {
            parts.push(current.trim());
            current = '';
        } else {
            current += char;
        }
    }
    if (current.trim() || parts.length) parts.push(current.trim());
    return parts;
}

function stripLuaLineComment(line) {
    let quote = '';
    for (let index = 0; index < line.length; index++) {
        const char = line[index];
        if (quote) {
            if (char === '\\') { index++; continue; }
            if (char === quote) quote = '';
            continue;
        }
        if (char === '"' || char === "'") { quote = char; continue; }
        if (char === '-' && line[index + 1] === '-') return line.slice(0, index);
    }
    return line;
}

function findTopLevelEquals(text) {
    let quote = '';
    let parens = 0;
    let brackets = 0;
    let braces = 0;
    for (let index = 0; index < text.length; index++) {
        const char = text[index];
        if (quote) {
            if (char === '\\') { index++; continue; }
            if (char === quote) quote = '';
            continue;
        }
        if (char === '"' || char === "'") { quote = char; continue; }
        if (char === '(') parens++;
        else if (char === ')') parens = Math.max(0, parens - 1);
        else if (char === '[') brackets++;
        else if (char === ']') brackets = Math.max(0, brackets - 1);
        else if (char === '{') braces++;
        else if (char === '}') braces = Math.max(0, braces - 1);
        if (char === '=' && parens === 0 && brackets === 0 && braces === 0 && text[index - 1] !== '=' && text[index + 1] !== '=') return index;
    }
    return -1;
}

function luaTokens(source) {
    const tokens = [];
    let index = 0;
    while (index < source.length) {
        const char = source[index];
        if (char === '-' && source[index + 1] === '-') {
            const longComment = source.slice(index).match(/^--\[(=*)\[/);
            if (longComment) {
                const endMarker = ']' + longComment[1] + ']';
                const endIndex = source.indexOf(endMarker, index + longComment[0].length);
                index = endIndex === -1 ? source.length : endIndex + endMarker.length;
            } else {
                const nextLine = source.indexOf('\n', index);
                index = nextLine === -1 ? source.length : nextLine + 1;
            }
            continue;
        }
        if (char === '"' || char === "'") {
            const quote = char;
            index++;
            while (index < source.length) {
                const inner = source[index];
                if (inner === '\\') { index += 2; continue; }
                if (inner === quote) { index++; break; }
                if (inner === '\n') break;
                index++;
            }
            continue;
        }
        if (char === '[' && source[index + 1] === '[') {
            const endIndex = source.indexOf(']]', index + 2);
            index = endIndex === -1 ? source.length : endIndex + 2;
            continue;
        }
        if (/[A-Za-z_]/.test(char)) {
            let end = index + 1;
            while (end < source.length && /[A-Za-z0-9_]/.test(source[end])) end++;
            tokens.push({ word: source.slice(index, end), start: index, end: end });
            index = end;
            continue;
        }
        index++;
    }
    return tokens;
}

function functionBlockPreview(source, startIndex, signatureEnd) {
    const body = source.slice(signatureEnd);
    const tokens = luaTokens(body);
    const stack = ['function'];
    let pendingLoopDo = 0;
    let endIndex = source.length;
    for (const token of tokens) {
        const word = token.word;
        if (word === 'function') stack.push('function');
        else if (word === 'if') stack.push('if');
        else if (word === 'for' || word === 'while') { stack.push('loop'); pendingLoopDo++; }
        else if (word === 'do') {
            if (pendingLoopDo > 0) pendingLoopDo--;
            else stack.push('do');
        } else if (word === 'repeat') stack.push('repeat');
        else if (word === 'until') {
            if (stack[stack.length - 1] === 'repeat') stack.pop();
        } else if (word === 'end') {
            if (stack.length <= 1) {
                endIndex = signatureEnd + token.end;
                break;
            }
            stack.pop();
        }
    }
    return source.slice(startIndex, endIndex).trim();
}

function truncatePreview(text, limit) {
    const value = String(text || '').replace(/\s+$/, '');
    return value.length > limit ? value.slice(0, limit - 3) + '...' : value;
}

function literalKind(value) {
    const text = String(value || '').trim();
    if (!text) return '';
    if ((text[0] === '"' && text[text.length - 1] === '"') || (text[0] === "'" && text[text.length - 1] === "'") ||
        text.startsWith('[[') || text.startsWith('[=')) return 'string';
    if (/^-?\d+(?:\.\d+)?$/.test(text)) return 'number';
    if (text === 'true' || text === 'false') return 'boolean';
    if (text === 'nil') return 'nil';
    if (text.startsWith('{') && text.endsWith('}')) return 'table';
    if (text.startsWith('function')) return 'function';
    return 'expression';
}

function collectLocalSymbols(source) {
    const symbols = new Map();
    const text = String(source || '');
    const lines = text.split('\n');
    const lineOffsets = [];
    let offset = 0;
    for (const line of lines) {
        lineOffsets.push(offset);
        offset += line.length + 1;
    }
    const add = (name, kind, detail, doc) => {
        if (!name || !/^[A-Za-z_][A-Za-z0-9_]*$/.test(name)) return null;
        let symbol = symbols.get(name);
        if (!symbol) {
            symbol = { name: name, kind: kind, detail: detail, doc: doc || '' };
            symbols.set(name, symbol);
        }
        return symbol;
    };
    const addParams = (params, lineNumber) => {
        for (const raw of splitLuaList(params || '')) {
            const param = raw.trim().replace(/^\.\.\./, '').split(':')[0].trim();
            if (!param || param === 'self') continue;
            const symbol = add(param, 'variable', 'parameter', '');
            if (symbol && !symbol.doc) {
                symbol.doc = ['```lua', param, '```', '', 'Parameter - line ' + lineNumber].join('\n');
            }
        }
    };
    const displayText = value => truncatePreview(String(value || '').trim().replace(/\s+/g, ' '), 96).replace(/`/g, "'");
    const codePreview = (preview) => {
        const previewLines = preview.split('\n');
        if (previewLines.length <= 12) return preview;
        return previewLines.slice(0, 10).join('\n') + '\n    -- ...\n' + previewLines[previewLines.length - 1];
    };
    for (let lineIndex = 0; lineIndex < lines.length; lineIndex++) {
        const rawLine = lines[lineIndex];
        const stripped = stripLuaLineComment(rawLine);
        const line = stripped.trim();
        if (!line) continue;
        const lineNumber = lineIndex + 1;
        const localFunctionMatch = rawLine.match(/^\s*local\s+function\s+([A-Za-z_][A-Za-z0-9_]*)\s*\(([^)]*)\)/);
        if (localFunctionMatch) {
            const name = localFunctionMatch[1];
            const params = localFunctionMatch[2].trim();
            const signatureEnd = lineOffsets[lineIndex] + localFunctionMatch[0].length;
            const preview = codePreview(functionBlockPreview(text, lineOffsets[lineIndex], signatureEnd));
            const paramList = splitLuaList(params).map(p => p.trim().split(':')[0].trim()).filter(p => p && p !== 'self');
            const docLines = ['```lua', preview, '```', '', 'Local function - line ' + lineNumber];
            if (paramList.length) {
                docLines.push('', '**Parameters**', '');
                for (const param of paramList) docLines.push('- `' + param + '`');
            } else {
                docLines.push('', 'No parameters.');
            }
            const symbol = add(name, 'function', params ? 'local function(' + params + ')' : 'local function', docLines.join('\n'));
            if (symbol) symbol.detail = params ? 'local function(' + params + ')' : 'local function';
            addParams(params, lineNumber);
            continue;
        }
        const globalFunctionMatch = rawLine.match(/^\s*function\s+([A-Za-z_][A-Za-z0-9_]*)\s*\(([^)]*)\)/);
        if (globalFunctionMatch) {
            const name = globalFunctionMatch[1];
            const params = globalFunctionMatch[2].trim();
            const signatureEnd = lineOffsets[lineIndex] + globalFunctionMatch[0].length;
            const preview = codePreview(functionBlockPreview(text, lineOffsets[lineIndex], signatureEnd));
            const paramList = splitLuaList(params).map(p => p.trim().split(':')[0].trim()).filter(p => p && p !== 'self');
            const docLines = ['```lua', preview, '```', '', 'Global function - line ' + lineNumber];
            if (paramList.length) {
                docLines.push('', '**Parameters**', '');
                for (const param of paramList) docLines.push('- `' + param + '`');
            } else {
                docLines.push('', 'No parameters.');
            }
            add(name, 'function', params ? 'function(' + params + ')' : 'function', docLines.join('\n'));
            addParams(params, lineNumber);
            continue;
        }
        const localMatch = line.match(/^local\s+(?!function\b)(.+)$/);
        if (localMatch) {
            const declaration = localMatch[1];
            const equalsIndex = findTopLevelEquals(declaration);
            const namesPart = equalsIndex === -1 ? declaration : declaration.slice(0, equalsIndex);
            const valuesPart = equalsIndex === -1 ? '' : declaration.slice(equalsIndex + 1);
            const names = splitLuaList(namesPart);
            const values = valuesPart ? splitLuaList(valuesPart) : [];
            const declarationLine = truncatePreview(line, 160);
            names.forEach((rawName, index) => {
                const typeSplit = rawName.split(':');
                const name = typeSplit[0].trim();
                const typeName = typeSplit.slice(1).join(':').trim();
                const value = (values[index] || '').trim();
                const docLines = ['```lua', declarationLine, '```', '', 'Local variable - line ' + lineNumber];
                if (typeName) docLines.push('', 'Type: `' + typeName + '`');
                if (value) {
                    docLines.push('', 'Currently set to `' + displayText(value) + '` (' + literalKind(value) + ')');
                } else {
                    docLines.push('', 'Currently unset.');
                }
                const symbol = add(name, 'variable', 'local variable', docLines.join('\n'));
                if (symbol) {
                    if (value) symbol.value = displayText(value);
                    if (typeName) symbol.typeName = typeName;
                }
            });
            continue;
        }
        const loopMatch = line.match(/^for\s+([A-Za-z_][A-Za-z0-9_]*(?:\s*,\s*[A-Za-z_][A-Za-z0-9_]*)*)\s+(?:=|in\b)/);
        if (loopMatch) {
            for (const raw of splitLuaList(loopMatch[1])) {
                const name = raw.trim();
                add(name, 'variable', 'loop variable', ['```lua', line, '```', '', 'Loop variable - line ' + lineNumber].join('\n'));
            }
        }
    }
    for (let lineIndex = 0; lineIndex < lines.length; lineIndex++) {
        const stripped = stripLuaLineComment(lines[lineIndex]).trim();
        const match = stripped.match(/^([A-Za-z_][A-Za-z0-9_]*)\s*=(?!=)\s*(.+)$/);
        if (!match) continue;
        const symbol = symbols.get(match[1]);
        if (!symbol || symbol.detail !== 'local variable') continue;
        const value = match[2].trim();
        if (!value) continue;
        symbol.value = displayText(value);
        if (!symbol.reassigned) {
            symbol.doc = symbol.doc.replace('Currently set to ', 'Initial value: ').replace('Currently unset.', 'Declared without a value.');
            symbol.reassigned = true;
        }
        symbol.doc += '\n\nReassigned to `' + displayText(value) + '` (' + literalKind(value) + ', line ' + (lineIndex + 1) + ')';
    }
    return symbols;
}

function trimChainPrefix(prefix) {
    const text = String(prefix || '');
    const cuts = [];
    const stack = [];
    let index = 0;
    while (index < text.length) {
        const char = text[index];
        if (char === '"' || char === "'") {
            const quote = char;
            index++;
            while (index < text.length) {
                if (text[index] === '\\') { index += 2; continue; }
                if (text[index] === quote) { index++; break; }
                index++;
            }
            continue;
        }
        if (char === '-' && text[index + 1] === '-') break;
        if (char === '(' || char === '[' || char === '{') {
            stack.push({ index: index });
            index++;
            continue;
        }
        if (char === ')' || char === ']' || char === '}') {
            if (stack.length) stack.pop();
            index++;
            continue;
        }
        if (char === '=' || char === ',' || char === ';') {
            if (char === '=' && (text[index - 1] === '=' || text[index + 1] === '=')) { index++; continue; }
            cuts.push({ index: index + 1, depth: stack.length });
            index++;
            continue;
        }
        if (/[A-Za-z_]/.test(char)) {
            let end = index + 1;
            while (end < text.length && /[A-Za-z0-9_]/.test(text[end])) end++;
            const word = text.slice(index, end);
            if (stack.length === 0 && (word === 'return' || word === 'and' || word === 'or' || word === 'not' || word === 'then' || word === 'do')) {
                cuts.push({ index: end, depth: 0 });
            }
            index = end;
            continue;
        }
        index++;
    }
    let cut = 0;
    if (stack.length) {
        cut = stack[stack.length - 1].index + 1;
        for (const candidate of cuts) {
            if (candidate.depth >= stack.length && candidate.index > cut) cut = candidate.index;
        }
    } else {
        for (const candidate of cuts) {
            if (candidate.depth === 0 && candidate.index > cut) cut = candidate.index;
        }
    }
    return text.slice(cut).trim();
}

function expressionBeforeCursor(lineText) {
    if (!lineText) return null;
    const text = String(lineText).replace(/\s+$/, '');
    if (!text) return null;
    let dotIndex = -1;
    const last = text[text.length - 1];
    if (last === '.' || last === ':') {
        dotIndex = text.length - 1;
        if (last === '.' && (text[dotIndex - 1] === '.' || text[dotIndex - 2] === '.')) return null;
    } else {
        const wordMatch = text.match(/[A-Za-z0-9_]+$/);
        if (!wordMatch) return null;
        const before = text.slice(0, text.length - wordMatch[0].length);
        if (before.endsWith('.') || before.endsWith(':')) dotIndex = before.length - 1;
        else return null;
        if (text[dotIndex - 1] === '.') return null;
    }
    const expression = trimChainPrefix(text.slice(0, dotIndex).trim());
    return expression || null;
}
        const handles = ['top-left', 'top-right', 'bottom-left', 'bottom-right', 'left', 'right', 'top', 'bottom'];

        const orgDuration = {};
        let editors = {};
        const editorFiles = {};
        const editorKeys = {};
        const editorViews = {};
        const editorSubscriptions = {};
        const editorSaveStates = {};
        const closingTabs = new Set();
        const tabElements = {};
        let currentEditorId = 0;
        let activeEditorId = null;
        let activeTabElement = null;
        let sharedEditor = null;
        let editorWidth = 0;
        let editorHeight = 0;
        let resolveEditorReady;
        const editorReady = new Promise(resolve => { resolveEditorReady = resolve; });
        let injectionState = false;
        let resizeState = false;
        let tabsDirty = false;
        let tabsRevision = 0;
        let tabsSaving = false;
        let statusRequestPending = false;
        let workspaceFetching = false;
        let workspaceRefreshQueued = false;
        let scriptsFetching = false;
        let scriptsRefreshQueued = false;
        let windowResizeFrame = null;
        let sidebarResizeFrame = null;
        let sidebarResizeX = 0;
        let sidebarLeft = 0;
        let reduceMotion = false;

        // Only known color roles reach CSS or Monaco. Store overrides so future defaults still apply.
        const themeGroups = {
            Interface: {
                shell: ['Window', '#303030'], surface: ['Background', '#242424'],
                card: ['Cards', '#2b2b2b'], sidebar: ['File panel', '#282828'],
                text: ['Text', '#e2e2e2'], muted: ['Secondary text', '#b6b6b6'],
                popup: ['Menus & popups', '#303030'], line: ['Borders', '#454545']
            },
            Controls: {
                button: ['Buttons', '#383838'], hover: ['Hover', '#454545'],
                accent: ['Primary button', '#e2e2e2'], accentText: ['Button text', '#242424'],
                active: ['Active tabs', '#454545'], selection: ['Selection', '#264f78']
            },
            Editor: {
                editor: ['Editor background', '#242424'], code: ['Code text', '#b0c4de'],
                numbers: ['Line numbers', '#858585'], cursor: ['Cursor', '#aeafad'],
                currentLine: ['Current line', '#292929'], console: ['Console', '#242424']
            },
            Syntax: {
                keyword: ['Keywords', '#c586c0'], string: ['Strings', '#ce9178'],
                comment: ['Comments', '#608b4e'], number: ['Numbers', '#b5cea8'],
                functionName: ['Functions', '#dcdcaa'], global: ['Globals', '#569cd6'],
                types: ['Types', '#4ec9b0'], parameter: ['Parameters', '#9cdcfe'],
                constants: ['Constants', '#4fc1ff'], operators: ['Operators', '#b0c4de']
            },
            Alerts: {
                success: ['Success', '#7dffa8'], warning: ['Warning', '#ffc251'], error: ['Error', '#ff7777']
            }
        };
        const editorColors = {
            'editor.background':'editor', 'editor.foreground':'code', 'editor.lineHighlightBackground':'currentLine',
            'editor.selectionBackground':'selection', 'editorCursor.foreground':'cursor',
            'editorLineNumber.foreground':'numbers', 'editorLineNumber.activeForeground':'text',
            'editorWidget.background':'popup', 'editorWidget.border':'line', 'editorWidget.foreground':'text',
            'editorSuggestWidget.background':'popup', 'editorSuggestWidget.border':'line',
            'editorSuggestWidget.foreground':'text', 'editorSuggestWidget.selectedBackground':'active',
            'editorHoverWidget.background':'popup', 'editorHoverWidget.foreground':'text',
            'menu.background':'popup', 'menu.foreground':'text', 'menu.selectionBackground':'hover',
            'menu.selectionForeground':'text', 'menu.separatorBackground':'line', 'menu.border':'line',
            'input.background':'surface', 'input.foreground':'text', 'focusBorder':'muted'
        };
        const syntaxColors = {
            C586C0:'keyword', CE9178:'string', '608B4E':'comment', B5CEA8:'number', DCDCAA:'functionName',
            '569CD6':'global', '4EC9B0':'types', '9CDCFE':'parameter', '4FC1FF':'constants', B0C4DE:'operators'
        };
        const palette = {};
        const defaults = {};
        const colorFields = new Map();
        const themeFields = document.getElementById('themeFields');
        const themeSave = document.getElementById('themeSave');
        const themeUndo = document.getElementById('themeUndo');
        let updateEditorTheme = () => {};
        let themeFrame = 0;
        function scheduleEditorTheme() {
            if (themeFrame) return;
            themeFrame = requestAnimationFrame(() => {
                themeFrame = 0;
                updateEditorTheme();
            });
        }
        let appliedTheme = {name: 'Dark', colors: initialColors, image: '', dim: 70};
        let imageData = '';
        let dimming = 70;
        let libraryNames = [];
        let loadingLibrary = true;
        let selectedCopy = null;
        let savingColors = false;
        const validColor = value => /^#[0-9a-f]{6}$/i.test(value);

        document.querySelectorAll('.settings-rail nav button').forEach(button => {
            const panel = document.getElementById(button.getAttribute('aria-controls'));
            button.prepend(panel.querySelector('h3 svg').cloneNode(true));
            button.addEventListener('click', () => {
                document.querySelectorAll('.settings-rail nav button').forEach(item =>
                    item.setAttribute('aria-pressed', String(item === button)));
                document.querySelectorAll('.settings-section').forEach(item => item.hidden = item !== panel);
                resetEditorSettingsButton.hidden = panel.id === 'themePanel';
                if (panel === effectsPanel) selectSeason(editorSeason || previewSeason);
                else refreshSeason();
            });
        });

        const themeName = document.getElementById('themeName');
        const themeCopy = document.getElementById('themeCopy');
        const themeExport = document.getElementById('themeExport');
        const imageDim = document.getElementById('imageDim');
        const removeImage = document.getElementById('removeImage');
        const themeFile = document.getElementById('themeFile');
        const imageFile = document.getElementById('imageFile');
        const themePanel = document.getElementById('themePanel');

        function updateThemeActions() {
            const changed = imageData !== appliedTheme.image || dimming !== appliedTheme.dim ||
                Object.keys(palette).some(key => palette[key] !== (appliedTheme.colors[key] || defaults[key]));
            const busy = savingColors || loadingLibrary;
            const invalid = !!themeFields.querySelector('[aria-invalid=true]');
            themeUndo.disabled = busy || (!changed && themeName.value === appliedTheme.name);
            themeSave.disabled = busy || invalid || !changed;
            themeCopy.disabled = busy || invalid || !themeName.value.trim();
            themeExport.disabled = busy || invalid;
            imageDim.disabled = removeImage.disabled = !imageData;
            const matches = colors => Object.keys(palette).every(key =>
                palette[key] === (colors[key] || defaults[key]).toLowerCase());
            const selected = selectedCopy && selectedCopy.image === imageData &&
                selectedCopy.dim === dimming && matches(selectedCopy.colors);
            for (const item of themePanel.querySelectorAll('[data-preset], [data-copy]')) {
                const isCurrent = item.dataset.preset
                    ? !selected && !imageData && matches(presets[item.dataset.preset])
                    : !!selected && item.dataset.copy === selectedCopy.name;
                item.dataset.selected = String(isCurrent);
                item.setAttribute('aria-pressed', String(isCurrent));
            }
        }

        function isLight(hex) {
            const [r, g, b] = hex.slice(1).match(/../g).map(channel => parseInt(channel, 16));
            return (r * 299 + g * 587 + b * 114) >= 150000;
        }
        function setColor(key, value) {
            if (key === 'shell') document.documentElement.style.setProperty('--scheme', isLight(value) ? 'light' : 'dark');
            palette[key] = value;
            document.documentElement.style.setProperty('--' + key, value);
        }

        function applyColors(colors) {
            for (const [key, {picker, hex}] of colorFields) {
                const value = validColor(colors[key]) ? colors[key].toLowerCase() : defaults[key];
                setColor(key, value);
                picker.value = hex.value = value;
                hex.removeAttribute('aria-invalid');
            }
            updateEditorTheme();
            updateThemeActions();
        }

        for (const [group, entries] of Object.entries(themeGroups)) {
            const heading = document.createElement('h4');
            heading.textContent = group;
            const grid = document.createElement('div');
            grid.className = 'swatches';
            themeFields.append(heading, grid);
            for (const [key, [label, fallback]] of Object.entries(entries)) {
                defaults[key] = fallback;
                const field = document.createElement('div');
                field.className = 'swatch';
                const picker = document.createElement('input');
                picker.type = 'color';
                picker.setAttribute('aria-label', label);
                const hex = document.createElement('input');
                hex.type = 'text';
                hex.maxLength = 7;
                hex.spellcheck = false;
                hex.setAttribute('aria-label', label + ' hex');
                hex.title = 'Six-digit hex color, e.g. #303030';
                colorFields.set(key, { picker, hex });
                function preview(value) {
                    if (!validColor(value)) {
                        hex.setAttribute('aria-invalid', 'true');
                    } else {
                        hex.removeAttribute('aria-invalid');
                        picker.value = value;
                        setColor(key, value.toLowerCase());
                        if (Object.values(editorColors).includes(key) || Object.values(syntaxColors).includes(key)) {
                            scheduleEditorTheme();
                        }
                    }
                    updateThemeActions();
                }
                picker.addEventListener('input', () => preview(hex.value = picker.value));
                hex.addEventListener('input', () => preview(hex.value));
                hex.addEventListener('blur', () => {
                    hex.value = palette[key];
                    hex.removeAttribute('aria-invalid');
                    updateThemeActions();
                });
                field.append(picker, label, hex);
                grid.appendChild(field);
            }
        }
        function makePreset(colors) {
            return {
                sidebar: colors.surface, popup: colors.card, line: colors.button, console: colors.editor,
                currentLine: colors.shell, selection: colors.active, cursor: colors.accent,
                numbers: colors.muted, code: colors.text, comment: colors.muted,
                functionName: colors.accent, operators: colors.text, ...colors
            };
        }
        const presets = {
            Dark: {},
            Christmas: makePreset({
                shell:'#12372e', surface:'#0c281f', card:'#1b4237', editor:'#0b211c',
                text:'#fff9ec', muted:'#c6dccf', button:'#31574b', active:'#9b263f', hover:'#426859',
                accent:'#ffda81', accentText:'#361b10', keyword:'#ff8894', string:'#96e7ae',
                number:'#ffd49b', global:'#8cdce1', types:'#a3efc1', parameter:'#ffcacc',
                constants:'#ffe3a1', comment:'#93bca6', success:'#88edaa', warning:'#ffcf6a', error:'#ff9297'
            }),
            Light: makePreset({
                shell:'#eef0f4', surface:'#ffffff', card:'#f3f5f8', editor:'#ffffff',
                text:'#202531', muted:'#535e70', button:'#dfe4ec', active:'#cdd9ed', hover:'#d8dfeb',
                accent:'#274fa8', accentText:'#ffffff', keyword:'#87349b', string:'#9c4218',
                number:'#006852', global:'#1453a3', types:'#076659', parameter:'#305b87',
                constants:'#1057a2', comment:'#526d56', success:'#116a42', warning:'#854900', error:'#b3273d'
            }),
            Halloween: makePreset({
                shell:'#281e32', surface:'#17121e', card:'#34253f', editor:'#120f17',
                text:'#fff1dc', muted:'#d4bfdc', button:'#493653', active:'#633b80', hover:'#573f67',
                accent:'#ff9a38', accentText:'#241307', keyword:'#cf99ff', string:'#b4ed78',
                number:'#ffcf68', global:'#ffab59', types:'#95dfbc', parameter:'#efcaff',
                constants:'#ff9676', comment:'#a493b5', success:'#b4ed78', warning:'#ffcd60', error:'#ff8484'
            }),
            Easter: makePreset({
                shell:'#eee6fb', surface:'#fffdf6', card:'#faf6ff', editor:'#fffef9',
                text:'#392e4b', muted:'#635376', button:'#e6daf7', active:'#bce9d5', hover:'#ffe5a8',
                accent:'#7341a1', accentText:'#ffffff', keyword:'#a03269', string:'#237053',
                number:'#86501a', global:'#455aa4', types:'#156861', parameter:'#714091',
                constants:'#944827', comment:'#586858', success:'#176945', warning:'#874c00', error:'#ad264b'
            }),
            Terminal: makePreset({
                shell:'#0d160f', surface:'#070c08', card:'#142119', editor:'#050906',
                text:'#d5fada', muted:'#98cba3', button:'#203c28', active:'#255634', hover:'#294931',
                accent:'#77fb87', accentText:'#06120a', keyword:'#7dff93', string:'#d2f79a',
                number:'#e4e990', global:'#67e2ab', types:'#90e8bf', parameter:'#bcf7ca',
                constants:'#d3ffa0', comment:'#81ae89', success:'#71ff82', warning:'#f2d370', error:'#ff9283'
            })
        };

        const seasons = {Christmas: 'Snow', Halloween: 'Bats', Easter: 'Petals'};
        const seasonPrefs = /*season-settings*/{};
        const effectsPanel = document.getElementById('effectsPanel');
        const seasonPreview = document.getElementById('seasonPreview');
        const seasonEnabled = document.getElementById('seasonEnabled');
        const seasonSpeed = document.getElementById('seasonSpeed');
        const seasonDensity = document.getElementById('seasonDensity');
        const motionPreference = matchMedia('(prefers-reduced-motion: reduce)');
        let editorSeason = null;
        let previewSeason = 'Christmas';
        let seasonSave = Promise.resolve();

        function saveSeasonSettings() {
            const data = JSON.parse(JSON.stringify(seasonPrefs));
            seasonSave = seasonSave.then(() => window.pywebview.api.SaveSeasonSettings(data))
                .catch(() => notify('error', 'Could not save seasonal effects.'));
        }

        // One canvas moves between the editor and the settings preview.
        const seasonLayer = document.createElement('canvas');
        seasonLayer.className = 'season-layer';
        seasonLayer.setAttribute('aria-hidden','true');
        const brush = seasonLayer.getContext('2d');
        let seasonFrame = 0;
        let lastDraw = 0;
        let seasonTime = 0;
        let runningSeason = null;
        const particles = Array.from({length: 180}, () => ({
            x: Math.random(), y: Math.random(), depth: Math.random(),
            phase: Math.random() * Math.PI * 2
        }));

        function drawParticle(kind, t, phase) {
            if (kind === 'Christmas') {
                brush.fillStyle = '#fffdf3';
                brush.beginPath();
                brush.arc(0, 0, 2.1, 0, Math.PI * 2);
                brush.fill();
                if (phase > 4.5) {
                    brush.strokeStyle = '#fffdf3';
                    brush.lineWidth = 1;
                    brush.beginPath();
                    for (let i = 0; i < 3; i++) {
                        brush.moveTo(-5, 0);
                        brush.lineTo(5, 0);
                        brush.rotate(Math.PI / 3);
                    }
                    brush.stroke();
                }
            } else if (kind === 'Halloween') {
                const lift = Math.sin(t * 9 + phase) * 7;
                brush.fillStyle = phase > 3 ? '#b88ad6' : '#f49a49';
                brush.beginPath();
                brush.moveTo(0, 5);
                for (const side of [-1, 1]) {
                    brush.moveTo(0, 5);
                    brush.quadraticCurveTo(4 * side, -1, 8 * side, 3);
                    brush.quadraticCurveTo(10 * side, -2, 15 * side, lift - 5);
                    brush.quadraticCurveTo(9 * side, lift - 7, 3 * side, -2);
                    brush.lineTo(2 * side, -6);
                    brush.lineTo(0, -3);
                    brush.closePath();
                }
                brush.fill();
            } else {
                brush.rotate(phase + t * .85);
                brush.scale(.65 + .35 * Math.sin(t * 2 + phase), 1);
                brush.fillStyle = ['#df6899', '#a57ad6', '#ecac4f'][Math.floor(phase) % 3];
                brush.beginPath();
                brush.moveTo(0, 8);
                brush.bezierCurveTo(-10, 1, -4, -11, 0, -5);
                brush.bezierCurveTo(4, -11, 10, 1, 0, 8);
                brush.fill();
            }
        }

        function drawSeason(now) {
            seasonFrame = requestAnimationFrame(drawSeason);
            if (now - lastDraw < 32) return;
            const prefs = seasonPrefs[runningSeason];
            seasonTime += Math.min(now - lastDraw, 100) * prefs.speed / 100000;
            lastDraw = now;
            const w = seasonLayer.clientWidth, h = seasonLayer.clientHeight;
            const ratio = Math.min(devicePixelRatio, 1.5);
            const width = Math.round(w * ratio), height = Math.round(h * ratio);
            if (seasonLayer.width !== width || seasonLayer.height !== height) {
                seasonLayer.width = width;
                seasonLayer.height = height;
                brush.setTransform(ratio, 0, 0, ratio, 0, 0);
            }
            brush.clearRect(0, 0, w, h);
            const bats = runningSeason === 'Halloween';
            const area = Math.max(90000, w * h);
            const spacing = bats ? 14000 : runningSeason === 'Easter' ? 5000 : 2200;
            const count = Math.min(particles.length, Math.ceil(area * prefs.density / (100 * spacing)));
            for (let i = 0; i < count; i++) {
                const p = particles[i];
                const t = seasonTime * (.55 + p.depth * .75);
                const drift = Math.sin(t * 1.1 + p.phase) * 19;
                const x = bats ? (p.x * (w + 56) + t * 72) % (w + 56) - 28 : p.x * w + drift;
                const y = bats ? 15 + p.y * (h - 30) + drift * .7 : (p.y * (h + 32) + t * 30) % (h + 32) - 16;
                const size = .5 + p.depth * .7;
                brush.save();
                brush.translate(x, y);
                brush.scale(size, size);
                brush.globalAlpha = .42 + p.depth * .52;
                drawParticle(runningSeason, t, p.phase);
                brush.restore();
            }
        }

        function refreshSeason() {
            const preview = activeNavigationView === 2 && !effectsPanel.hidden;
            const kind = preview ? previewSeason : activeNavigationView === 0 ? editorSeason : null;
            const paused = reduceMotion || motionPreference.matches;
            const allowed = kind && !originalUI && !document.hidden && layoutPicker.hidden &&
                !document.body.classList.contains('starting') && !paused && seasonPrefs[kind].enabled;
            if (preview) {
                document.getElementById('seasonDescription').textContent = paused
                    ? 'Paused while reduced motion is on.'
                    : 'Appears behind your code with the ' + previewSeason + ' theme.';
            }
            cancelAnimationFrame(seasonFrame);
            editorContainer.classList.toggle('has-season', !!allowed && !preview);
            runningSeason = allowed ? kind : null;
            if (!allowed) {
                seasonLayer.remove();
                return;
            }
            (preview ? seasonPreview : editorContainer).prepend(seasonLayer);
            lastDraw = 0;
            seasonFrame = requestAnimationFrame(drawSeason);
        }

        function selectSeason(name) {
            previewSeason = name;
            const prefs = seasonPrefs[name];
            for (const button of effectsPanel.querySelectorAll('.season-picker button')) {
                button.setAttribute('aria-pressed', String(button.textContent === name));
            }
            document.getElementById('seasonLabel').textContent = seasons[name];
            seasonPreview.style.backgroundColor = presets[name].editor;
            setToggleVisual(seasonEnabled, prefs.enabled);
            for (const [slider, key] of [[seasonSpeed,'speed'], [seasonDensity,'density']]) {
                slider.value = prefs[key];
                slider.nextElementSibling.value = prefs[key] + '%';
                slider.disabled = !prefs.enabled;
            }
            refreshSeason();
        }
        function resetSeasonSettings() {
            for (const name of Object.keys(seasons)) {
                seasonPrefs[name] = {enabled:true, speed:100, density:45};
            }
        }
        if (!seasonPrefs.Christmas) resetSeasonSettings();
        effectsPanel.querySelectorAll('.season-picker button').forEach(button =>
            button.addEventListener('click', () => selectSeason(button.textContent)));
        seasonEnabled.addEventListener('click', () => {
            const prefs = seasonPrefs[previewSeason];
            prefs.enabled = !prefs.enabled;
            selectSeason(previewSeason);
            saveSeasonSettings();
        });
        for (const [slider, key] of [[seasonSpeed,'speed'], [seasonDensity,'density']]) {
            slider.addEventListener('input', () => {
                seasonPrefs[previewSeason][key] = Number(slider.value);
                slider.nextElementSibling.value = slider.value + '%';
            });
            slider.addEventListener('change', saveSeasonSettings);
        }
        document.addEventListener('visibilitychange', refreshSeason);
        motionPreference.addEventListener('change', refreshSeason);
        document.addEventListener('startupfinished', refreshSeason);

        function pickThemePage(id) {
            for (const button of themePanel.querySelectorAll('.theme-tabs [aria-controls]')) {
                const target = button.getAttribute('aria-controls');
                button.setAttribute('aria-pressed', String(target === id));
                document.getElementById(target).hidden = target !== id;
            }
            themePanel.querySelector('.theme-preview').hidden = id === 'themeLibrary';
        }
        for (const tab of themePanel.querySelectorAll('.theme-tabs [aria-controls]')) {
            tab.addEventListener('click', () => pickThemePage(tab.getAttribute('aria-controls')));
        }
        pickThemePage('themeLibrary');

        function displayImage(image, dim) {
            imageData = image;
            dimming = dim;
            imageDim.value = dim;
            document.getElementById('dimValue').value = dim + '%';
            const root = document.documentElement;
            root.classList.toggle('with-wallpaper', !!image);
            if (image) root.style.setProperty('--wallpaper', 'url("' + image + '")');
            else root.style.removeProperty('--wallpaper');
            root.style.setProperty('--image-opacity', String(1 - dim / 100));
        }
        function previewEntry(entry, fromLibrary = false) {
            selectedCopy = fromLibrary ? entry : null;
            editorSeason = Object.keys(seasons).find(name => name === entry.name ||
                Object.entries(presets[name]).every(([key, color]) => entry.colors[key] === color)) || null;
            refreshSeason();
            themeName.value = entry.name;
            displayImage(entry.image || '', entry.dim ?? 70);
            applyColors(entry.colors);
        }
        function currentEntry() {
            return { version: 1, name: themeName.value.trim() || 'My theme',
                colors: {...palette}, image: imageData, dim: dimming };
        }
        function presetButton(name, colors) {
            const button = document.createElement('button');
            const dots = document.createElement('span');
            dots.className = 'preset-dots';
            for (const key of ['shell','active','accent']) {
                const dot = document.createElement('i');
                dot.style.background = colors[key] || defaults[key];
                dots.appendChild(dot);
            }
            button.dataset.preset = name;
            button.append(dots, name, makeIcon('{{lucide:check}}'));
            button.addEventListener('click', () => previewEntry({name, colors}));
            return button;
        }
        for (const [name, colors] of Object.entries(presets)) {
            document.getElementById('presetList').appendChild(presetButton(name, colors));
        }

        async function themeTask(action, message) {
            if (savingColors || loadingLibrary) return;
            savingColors = true;
            themePanel.inert = true;
            updateThemeActions();
            try {
                await action();
            } catch (error) {
                console.error('Theme action failed', error);
                notify('error', message);
            } finally {
                savingColors = false;
                themePanel.inert = false;
                updateThemeActions();
            }
        }
        function drawLibrary() {
            const list = document.getElementById('savedList');
            list.textContent = libraryNames.length ? '' : 'Name your theme below and choose Save as to keep a copy.';
            for (const name of libraryNames) {
                const row = document.createElement('div');
                row.className = 'library-row';
                const load = document.createElement('button');
                load.append(name, makeIcon('{{lucide:check}}'));
                load.dataset.copy = name;
                load.addEventListener('click', () => themeTask(async () => {
                    previewEntry(await window.pywebview.api.GetTheme(name), true);
                }, 'Could not open this theme.'));
                const remove = document.createElement('button');
                remove.textContent = 'Delete';
                remove.setAttribute('aria-label', 'Delete ' + name);
                remove.addEventListener('click', async () => {
                    const choice = await showFileConfirmation('Delete “' + name + '”?',
                        'This removes the saved copy. Your applied theme will stay in place.',
                        [{value:'cancel',label:'Cancel'}, {value:'delete',label:'Delete'}]);
                    if (choice !== 'delete') return;
                    themeTask(async () => {
                        await window.pywebview.api.DeleteTheme(name);
                        if (selectedCopy?.name === name) selectedCopy = null;
                        libraryNames = libraryNames.filter(item => item !== name);
                        drawLibrary();
                    }, 'Could not delete the saved theme.');
                });
                row.append(load, remove);
                list.appendChild(row);
            }
        }
        themeName.addEventListener('input', updateThemeActions);
        themeUndo.addEventListener('click', () => previewEntry(appliedTheme));
        themeSave.addEventListener('click', () => themeTask(async () => {
            const entry = currentEntry();
            await window.pywebview.api.SaveTheme(entry);
            appliedTheme = entry;
            themeName.value = entry.name;
            notify('success', 'Theme applied.');
        }, 'Could not apply the theme. Your preview is still available.'));
        themeCopy.addEventListener('click', () => themeTask(async () => {
            const entry = currentEntry();
            const result = await window.pywebview.api.SaveTheme(entry, true);
            if (result === 'exists') {
                const choice = await showFileConfirmation('Replace “' + entry.name + '”?',
                    'The previous colors and background in this saved copy will be replaced.',
                    [{value:'cancel',label:'Cancel'}, {value:'overwrite',label:'Replace'}]);
                if (choice !== 'overwrite') return;
                await window.pywebview.api.SaveTheme(entry, true, true);
            }
            selectedCopy = entry;
            libraryNames = (await window.pywebview.api.GetTheme()).names;
            drawLibrary();
            notify('success', 'Saved to My themes. Choose Apply to use this theme on startup.');
        }, 'Could not save this copy. Check the theme name and try again.'));
        themeExport.addEventListener('click', () => themeTask(async () => {
            const result = await window.pywebview.api.ExportTheme(currentEntry());
            if (result === 'exists') notify('warning', 'That file already exists. Choose a new filename.');
            if (result === 'saved') notify('success', 'Theme exported.');
        }, 'Could not export the theme. Try another folder.'));

        async function checkImage(url) {
            const image = new Image();
            image.src = url;
            await image.decode();
            if (!image.naturalWidth || image.naturalWidth * image.naturalHeight > 40000000) throw Error('Image dimensions');
            return image;
        }
        async function readBackground(file) {
            if (file.size > 10 * 1024 * 1024 || !['image/png','image/jpeg','image/webp'].includes(file.type)) {
                throw Error('Image format or size');
            }
            const url = URL.createObjectURL(file);
            try {
                const image = await checkImage(url);
                const canvas = document.createElement('canvas');
                const scale = Math.min(1, 1920 / image.naturalWidth, 1080 / image.naturalHeight);
                canvas.width = Math.max(1, Math.round(image.naturalWidth * scale));
                canvas.height = Math.max(1, Math.round(image.naturalHeight * scale));
                canvas.getContext('2d').drawImage(image, 0, 0, canvas.width, canvas.height);
                const data = canvas.toDataURL('image/webp', .88);
                return data.length <= 4194304 ? data : canvas.toDataURL('image/jpeg', .82);
            } finally {
                URL.revokeObjectURL(url);
            }
        }
        async function importEntry(file) {
            if (file.size > 5 * 1024 * 1024) throw Error('File too large');
            const data = JSON.parse(await file.text());
            if (!data || typeof data !== 'object' || Array.isArray(data)) throw Error('Invalid theme');
            const entry = 'colors' in data ? data : {colors:data};
            const name = entry.name ?? file.name.replace(/\.json$/i, '').slice(0, 40);
            if (typeof name !== 'string' || !name.trim() || name.length > 40 || (entry.version ?? 1) !== 1 ||
                !entry.colors || typeof entry.colors !== 'object' || Array.isArray(entry.colors)) throw Error('Invalid theme fields');
            for (const [key, value] of Object.entries(entry.colors)) {
                if (!colorFields.has(key) || typeof value !== 'string' || !validColor(value)) throw Error('Invalid theme color');
            }
            const dim = entry.dim ?? 70;
            const image = entry.image ?? '';
            if (!Number.isInteger(dim) || dim < 0 || dim > 100 || typeof image !== 'string') throw Error('Invalid background');
            if (image) {
                if (image.length > 4194304 || !/^data:image\/(png|jpeg|webp);base64,[a-zA-Z0-9+/]+={0,2}$/.test(image)) {
                    throw Error('Expected embedded image');
                }
                const bytes = atob(image.slice(image.indexOf(',') + 1, image.indexOf(',') + 17));
                const format = image.slice(11, image.indexOf(';'));
                const signatures = {png:'\x89PNG\r\n\x1a\n', jpeg:'\xff\xd8\xff', webp:'RIFF'};
                if (!bytes.startsWith(signatures[format]) || (format === 'webp' && bytes.slice(8) !== 'WEBP')) {
                    throw Error('Image format mismatch');
                }
                await checkImage(image);
            }
            return {name:name.trim(), colors:entry.colors, image, dim};
        }
        document.getElementById('themeImport').addEventListener('click', () => themeFile.click());
        themeFile.addEventListener('change', () => {
            const file = themeFile.files[0];
            themeFile.value = '';
            if (file) themeTask(async () => {
                previewEntry(await importEntry(file));
                pickThemePage('themeLibrary');
                notify('success', 'Imported for preview. Choose Save as to keep a copy.');
            }, 'Choose a valid theme JSON file under 5 MB.');
        });
        document.getElementById('chooseImage').addEventListener('click', () => imageFile.click());
        imageFile.addEventListener('change', () => {
            const file = imageFile.files[0];
            imageFile.value = '';
            if (file) themeTask(async () => {
                displayImage(await readBackground(file), dimming);
                updateEditorTheme();
            }, 'Choose a PNG, JPEG or WebP image up to 10 MB and 40 megapixels.');
        });
        imageDim.addEventListener('input', () => {
            dimming = Number(imageDim.value);
            document.getElementById('dimValue').value = dimming + '%';
            document.documentElement.style.setProperty('--image-opacity', String(1 - dimming / 100));
            updateThemeActions();
        });
        removeImage.addEventListener('click', () => {
            displayImage('', 70);
            updateEditorTheme();
            updateThemeActions();
        });

        previewEntry(appliedTheme);
        drawLibrary();
        themePanel.inert = true;
        window.addEventListener('pywebviewready', async () => {
            try {
                const library = await window.pywebview.api.GetTheme();
                appliedTheme = library.active;
                // Only migrate the former built-in palette, leaving library copies untouched.
                if (appliedTheme.name === 'Capsule' && !appliedTheme.image &&
                    Object.keys(defaults).every(key => (appliedTheme.colors[key] ?? defaults[key]) === defaults[key])) {
                    appliedTheme.name = 'Dark';
                }
                libraryNames = library.names;
                previewEntry(appliedTheme);
                drawLibrary();
            } catch (error) {
                notify('error', 'Could not load saved themes.');
            } finally {
                loadingLibrary = false;
                themePanel.inert = false;
                updateThemeActions();
            }
        });

require.config({ paths: { 'vs': new URL('monaco', document.baseURI).href.replace(/\/$/, '') } });

require(['vs/editor/editor.main'], function() {
    const baseTheme = {
        base: 'vs-dark',
        inherit: true,
        rules: [
            { "token": "keyword", "foreground": "C586C0" },
            { "token": "constants", "foreground": "4FC1FF" },
            { "token": "global", "foreground": "569CD6" },
            { "token": "operator", "foreground": "B0C4DE" },
            { "token": "variable.language.self", "foreground": "4EC9B0" },
            { "token": "comment", "foreground": "608B4E" },
            { "token": "string", "foreground": "CE9178" },
            { "token": "number", "foreground": "B5CEA8" },
            { "token": "number.float", "foreground": "B5CEA8" },
            { "token": "number.hex", "foreground": "B5CEA8" },
            { "token": "number.binary", "foreground": "B5CEA8" },
            { "token": "delimiter", "foreground": "569CD6" },
            { "token": "delimiter.bracket", "foreground": "569CD6" },
            { "token": "delimiter.array", "foreground": "569CD6" },
            { "token": "delimiter.parenthesis", "foreground": "569CD6" },
            { "token": "operator.special", "foreground": "007ACC" },
            { "token": "variable.parameter.function", "foreground": "9CDCFE" },
            { "token": "entity.name.function", "foreground": "DCDCAA" },
            { "token": "support.function", "foreground": "569CD6" },
            { "token": "support.type", "foreground": "4EC9B0" },
            { "token": "function.call", "foreground": "DCDCAA" },
            { "token": "class.name", "foreground": "4EC9B0" },
            { "token": "type.annotation", "foreground": "569CD6" },
            { "token": "template.literal", "foreground": "CE9178" },
            { "token": "modifier", "foreground": "B0C4DE" },
            { "token": "annotation", "foreground": "FFA500" },
            { "token": "variable.other.constant", "foreground": "B0C4DE" },
            { "token": "variable.property", "foreground": "9CDCFE" },
            { "token": "variable.other.enummember.lua", "foreground": "4EC9B0" },
            { "token": "support.function.library", "foreground": "569CD6" },
            { "token": "keyword.control.export", "foreground": "C586C0" },
            { "token": "storage.type", "foreground": "C586C0" },
            { "token": "entity.name.type.alias", "foreground": "4EC9B0" },
            { "token": "punctuation.definition.typeparameters", "foreground": "569CD6" },
            { "token": "punctuation.definition.block", "foreground": "569CD6" },
            { "token": "punctuation.separator.table", "foreground": "569CD6" },
            { "token": "punctuation.definition.parameters", "foreground": "569CD6" },
            { "token": "variable.parameter.variadic", "foreground": "B0C4DE" },
            { "token": "keyword.operator.type.annotation", "foreground": "B0C4DE" },
            { "token": "operator.type", "foreground": "FF0000" },
            { "token": "punctuation", "foreground": "569CD6" },
            { "token": "error", "foreground": "FF0000" },
            { "token": "", "foreground": "B0C4DE" }
        ],
        colors: {
            'editor.background': '#242424',
            'editor.lineHighlightBackground': '#292929',
        }
    };
    updateEditorTheme = () => {
        if (originalUI) {
            monaco.editor.defineTheme('pysploit', {...baseTheme, colors: {'editor.background':'#292929'}});
            return;
        }
        const colors = {...baseTheme.colors};
        for (const [key, name] of Object.entries(editorColors)) colors[key] = palette[name];
        colors['scrollbarSlider.background'] = palette.muted + '70';
        colors['scrollbarSlider.hoverBackground'] = palette.muted + 'A0';
        colors['scrollbarSlider.activeBackground'] = palette.muted + 'C0';
        colors['scrollbar.shadow'] = '#00000000';
        colors['editorOverviewRuler.border'] = '#00000000';
        colors['editorOverviewRuler.background'] = palette.editor;
        colors['minimap.background'] = palette.editor;
        colors['minimapSlider.background'] = '#00000000';
        colors['minimapSlider.hoverBackground'] = palette.muted + '18';
        colors['minimapSlider.activeBackground'] = palette.muted + '30';
        if (imageData) {
            colors['minimap.background'] = palette.editor;
            colors['editorGutter.background'] = '#00000000';
            colors['editor.lineHighlightBackground'] = palette.currentLine + '88';
        }
        const rules = baseTheme.rules.map(rule => {
            const name = rule.token === "" ? "code" : syntaxColors[rule.foreground];
            return name ? {...rule, foreground: palette[name].slice(1)} : rule;
        });
        monaco.editor.defineTheme('pysploit', {...baseTheme, base: isLight(palette.editor) ? 'vs' : 'vs-dark', colors, rules});
    };
    updateEditorTheme();
    monaco.languages.register({
        id: 'lua',
        extensions: ['.lua'],
        aliases: ['Lua', 'lua'],
    });

    monaco.languages.registerCompletionItemProvider('lua', {
        triggerCharacters: ['.', ':', '"', "'"],
        provideCompletionItems: function(model, position) {
            const word = model.getWordUntilPosition(position);
            const range = {
                startLineNumber: position.lineNumber,
                endLineNumber: position.lineNumber,
                startColumn: word.startColumn,
                endColumn: word.endColumn
            };
            const lineText = model.getValueInRange({
                startLineNumber: position.lineNumber,
                startColumn: 1,
                endLineNumber: position.lineNumber,
                endColumn: position.column
            });
            const typedPrefix = (word.word || '').toLowerCase();
            const suggestions = [];
            const seen = new Set();
            const kinds = monaco.languages.CompletionItemKind;
            const kindMap = {
                keyword: kinds.Keyword,
                constant: kinds.Constant,
                function: kinds.Function,
                method: kinds.Method,
                module: kinds.Module,
                class: kinds.Class,
                variable: kinds.Variable,
                property: kinds.Property,
                event: kinds.Event,
                enum: kinds.Enum,
                enumMember: kinds.EnumMember,
                snippet: kinds.Snippet,
                text: kinds.Text
            };
            const kindFor = name => kindMap[name] || kinds.Text;

            function addSuggestion(label, kind, options) {
                const extra = options || {};
                const insertText = extra.insertText || label;
                const key = label + '|' + kind + '|' + insertText;
                if (seen.has(key)) return;
                seen.add(key);
                const item = {
                    label: label,
                    kind: kind,
                    insertText: insertText,
                    range: range
                };
                if (extra.snippet) {
                    item.insertTextRules = monaco.languages.CompletionItemInsertTextRule.InsertAsSnippet;
                }
                if (extra.detail) item.detail = extra.detail;
                if (extra.documentation) {
                    item.documentation = typeof extra.documentation === 'string'
                        ? { value: extra.documentation }
                        : extra.documentation;
                }
                if (extra.sortText) item.sortText = extra.sortText;
                suggestions.push(item);
            }

            function addMembers(typeName) {
                if (typeName === 'Enum') {
                    for (const name of Object.keys(autocompleteEnums)) {
                        addSuggestion(name, kindFor('enum'), { detail: 'Roblox enum' });
                    }
                    return;
                }
                const enumItems = autocompleteEnums[typeName];
                if (enumItems) {
                    for (const item of enumItems) {
                        const meta = autocompleteMeta['Enum.' + typeName + '.' + item];
                        addSuggestion(item, kindFor('enumMember'), {
                            detail: meta ? meta.detail : 'Enum.' + typeName,
                            documentation: meta && meta.doc
                        });
                    }
                    return;
                }
                const members = autocompleteData[typeName] || [];
                for (const member of members) {
                    const meta = autocompleteMeta[typeName + '.' + member];
                    const callable = meta && meta.callable;
                    const isSignal = Boolean(meta && !callable && (meta.detail === 'RBXScriptSignal' || meta.detail === 'WebSocketSignal'));
                    addSuggestion(member, kindFor(isSignal ? 'event' : callable ? 'method' : 'property'), {
                        detail: meta ? meta.detail : typeName,
                        documentation: meta && meta.doc,
                        sortText: (callable ? '1' : '2') + member.toLowerCase()
                    });
                }
            }

            const enumItemMatch = lineText.match(/\bEnum\s*\.\s*([A-Za-z_][A-Za-z0-9_]*)\s*\.\s*[A-Za-z0-9_]*$/);
            if (enumItemMatch) {
                addMembers(enumItemMatch[1]);
                return { suggestions: suggestions };
            }
            if (/\bEnum\s*\.\s*[A-Za-z0-9_]*$/.test(lineText)) {
                addMembers('Enum');
                return { suggestions: suggestions };
            }
            const serviceArgMatch = lineText.match(/(?:^|[^A-Za-z0-9_])GetService\s*\(\s*(["'])([A-Za-z0-9_]*)$/);
            if (serviceArgMatch) {
                const servicePrefix = (serviceArgMatch[2] || '').toLowerCase();
                const serviceNames = Array.from(autocompleteServices.keys()).sort((a, b) => {
                    const aOrder = preferredServiceOrder.has(a) ? preferredServiceOrder.get(a) : 10000;
                    const bOrder = preferredServiceOrder.has(b) ? preferredServiceOrder.get(b) : 10000;
                    return aOrder - bOrder || a.localeCompare(b);
                });
                for (const name of serviceNames) {
                    if (servicePrefix && !name.toLowerCase().startsWith(servicePrefix)) continue;
                    const info = autocompleteServices.get(name);
                    const order = preferredServiceOrder.has(name) ? preferredServiceOrder.get(name) : 10000;
                    addSuggestion(name, kindFor('class'), {
                        detail: 'Roblox service',
                        documentation: serviceDocumentation(name, info),
                        sortText: (order < 10000 ? '0' : '1') + String(order).padStart(4, '0') + name.toLowerCase()
                    });
                }
                return { suggestions: suggestions };
            }
            let openQuote = '';
            for (let index = 0; index < lineText.length; index++) {
                const char = lineText[index];
                if (openQuote) {
                    if (char === '\\') { index++; continue; }
                    if (char === openQuote) openQuote = '';
                } else if (char === '"' || char === "'") {
                    openQuote = char;
                } else if (char === '-' && lineText[index + 1] === '-') {
                    break;
                }
            }
            if (openQuote) return { suggestions: suggestions };
            const chainExpression = expressionBeforeCursor(lineText);
            if (chainExpression) {
                const source = model.getValueInRange({
                    startLineNumber: 1,
                    startColumn: 1,
                    endLineNumber: position.lineNumber,
                    endColumn: position.column
                });
                const typeName = resolveExpressionType(chainExpression, model, source, 0, new Set());
                if (typeName) addMembers(typeName);
                if (typeName === 'Model' && expressionIsCharacter(chainExpression, model, source, 0, new Set())) {
                    for (const [name, childType] of Object.entries(characterChildTypes)) {
                        addSuggestion(name, kindFor('property'), {
                            detail: childType,
                            documentation: classDocumentation(childType, 'character.' + name),
                            sortText: '0' + name.toLowerCase()
                        });
                    }
                }
                return { suggestions: suggestions };
            }

            const localSource = model.getValueInRange({
                startLineNumber: 1,
                startColumn: 1,
                endLineNumber: position.lineNumber,
                endColumn: position.column
            });
            for (const symbol of collectLocalSymbols(localSource).values()) {
                if (typedPrefix && !symbol.name.toLowerCase().startsWith(typedPrefix)) continue;
                addSuggestion(symbol.name, kindFor(symbol.kind), {
                    detail: symbol.detail,
                    documentation: symbol.doc,
                    sortText: '0' + symbol.name.toLowerCase()
                });
            }

            for (const keyword of luaKeywords) {
                if (snippetLabels.has(keyword)) continue;
                addSuggestion(keyword, kindFor('keyword'), {
                    detail: 'Lua keyword',
                    sortText: '2' + keyword
                });
            }
            for (const constant of luaConstants) {
                addSuggestion(constant, kindFor('constant'), {
                    detail: 'Lua constant',
                    sortText: '2' + constant
                });
            }
            for (const snippet of completionSnippets) {
                addSuggestion(snippet.label, kindFor(snippet.kind), {
                    insertText: snippet.insertText,
                    snippet: true,
                    detail: snippet.detail,
                    sortText: '3' + snippet.label
                });
            }
            for (const [name, info] of autocompleteGlobals) {
                const matchesPrefix = typedPrefix && name.toLowerCase().startsWith(typedPrefix);
                addSuggestion(name, kindFor(info.kind), {
                    detail: info.detail,
                    documentation: info.doc,
                    sortText: (matchesPrefix ? '0' : '1') + name.toLowerCase()
                });
            }
            return { suggestions: suggestions };
        }
    });
    monaco.languages.registerHoverProvider('lua', {
        provideHover: function(model, position) {
            const word = model.getWordAtPosition(position);
            if (!word) return null;
            const lineBefore = model.getValueInRange({
                startLineNumber: position.lineNumber,
                startColumn: 1,
                endLineNumber: position.lineNumber,
                endColumn: word.startColumn
            });
            let meta = null;
            const enumMatch = lineBefore.match(/\bEnum\s*\.\s*([A-Za-z_][A-Za-z0-9_]*)\s*\.\s*$/);
            if (enumMatch) {
                meta = autocompleteMeta['Enum.' + enumMatch[1] + '.' + word.word];
            } else {
                const chainExpression = expressionBeforeCursor(lineBefore);
                let typeName = null;
                if (chainExpression) {
                    const source = model.getValueInRange({
                        startLineNumber: 1,
                        startColumn: 1,
                        endLineNumber: position.lineNumber,
                        endColumn: word.startColumn
                    });
                    typeName = resolveExpressionType(chainExpression, model, source, 0, new Set());
                }
                if (typeName) {
                    meta = autocompleteMeta[typeName + '.' + word.word];
                } else if (!chainExpression) {
                    const info = autocompleteGlobals.get(word.word);
                    if (info && info.doc) meta = info;
                }
            }
            if (!meta || !meta.doc) return null;
            return {
                range: new monaco.Range(position.lineNumber, word.startColumn, position.lineNumber, word.endColumn),
                contents: [{ value: meta.doc }]
            };
        }
    });
    monaco.languages.setMonarchTokensProvider('lua', {
        keywords: 'and break continue do else elseif end for function if in local not or repeat return then until while next'.split(' '),
        constants: 'true false nil'.split(' '),
        brackets: [
            { token: 'delimiter.bracket', open: '{', close: '}' },
            { token: 'delimiter.array', open: '[', close: ']' },
            { token: 'delimiter.parenthesis', open: '(', close: ')' },
        ],
        globals: [
            'print', 'error', 'warn', 'require', 'game', 'assert',

            'rawset', 'rawget', 'rawequal',

            'getupvalue', 'debug.getupvalue',
            'getconstant', 'debug.getconstant',
            'setstack', 'debug.setstack',
            'getproto', 'debug.getproto',
            'getstack', 'debug.getstack',
            'getfunctionname', 'debug.getfunctionname',
            'profilebegin', 'debug.profilebegin',
            'getprotos', 'debug.getprotos',
            'traceback', 'debug.traceback',
            'getconstants', 'debug.getconstants',
            'getinfo', 'debug.getinfo',
            'setupvalue', 'debug.setupvalue',
            'setconstant', 'debug.setconstant',
            'profileend', 'debug.profileend',
            'getupvalues', 'debug.getupvalues',

            'table',
            'pack', 'table.pack',
            'move', 'table.move',
            'insert', 'table.insert',
            'getn', 'table.getn',
            'foreachi', 'table.foreachi',
            'maxn', 'table.maxn',
            'foreach', 'table.foreach',
            'concat', 'table.concat',
            'unpack', 'table.unpack',
            'find', 'table.find',
            'create', 'table.create',
            'sort', 'table.sort',
            'remove', 'table.remove',

            'bit32',
            'bit32.band',
            'bit32.extract',
            'bit32.bor',
            'bit32.bnot',
            'bit32.arshift',
            'bit32.rshift',
            'bit32.rrotate',
            'bit32.replace',
            'bit32.lshift',
            'bit32.lrotate',
            'bit32.btest',
            'bit32.bxor',

            'math',
            'math.log',
            'math.ldexp',
            'math.rad',
            'math.cosh',
            'math.random',
            'math.frexp',
            'math.tanh',
            'math.floor',
            'math.max',
            'math.sqrt',
            'math.modf',
            'math.huge',
            'math.pow',
            'math.atan',
            'math.tan',
            'math.cos',
            'math.sign',
            'math.clamp',
            'math.log10',
            'math.noise',
            'math.acos',
            'math.abs',
            'math.pi',
            'math.sinh',
            'math.asin',
            'math.min',
            'math.deg',
            'math.fmod',
            'math.randomseed',
            'math.atan2',
            'math.ceil',
            'math.sin',
            'math.exp',

            'string',
            'string.sub',
            'string.split',
            'string.upper',
            'string.len',
            'string.find',
            'string.match',
            'string.char',
            'string.rep',
            'string.gmatch',
            'string.reverse',
            'string.byte',
            'string.format',
            'string.gsub',
            'string.lower',
            ...executorGlobalFunctions.map(entry => entry[0]),
            'Drawing', 'MessageBox', 'Regex', 'WebSocket', 'websocket', 'http', 'base64', 'crypt',

        ],
        operators: [
            '+', '-', '*', '/', '%', '^', '#', '=',
            '..', '...', '+=', '-=', '*=', '/=', '..='
        ],
        special_operators: [
            '==', '~=', '<=', '>=', '<', '>', '->'
        ],

        symbols: /[=><!~?:&|+\-*\/\^%\#\.]+/,
        escapes: /\\(?:[abfnrtv\\"']|x[0-9A-Fa-f]{1,4}|u[0-9A-Fa-f]{4}|U[0-9A-Fa-f]{8})/,
        tokenizer: {
            root: [
                [/(?=(function)(\s+[a-zA-Z_][a-zA-Z0-9_]*[\.:][a-zA-Z_][a-zA-Z0-9_]*)(\<.+\>)(\())/, '', '@function_decl'],
                [/(?=(function)(\s+[a-zA-Z_][a-zA-Z0-9_]*[\.:][a-zA-Z_][a-zA-Z0-9_]*\s*)(\())/, '', '@function_decl'],
                [/(?=(function)(\s+[a-zA-Z_][a-zA-Z0-9_]*)(\<.+\>)(\())/, '', '@function_decl'],
                [/(?=(function)(\s+[a-zA-Z_][a-zA-Z0-9_]*\s*)(\())/, '', '@function_decl'],
                [/(?=(function)(\s+[a-zA-Z_][a-zA-Z0-9_]*\s*)(\())/, '', '@function_decl'],
                [/(?=(function)(\())/, '', '@function_decl'],

                [/(?<![^.]\.|:)\b(self)\b/, 'variable.language.self'],
                [/(?<![^.]\.|:)\b(workspace|game|script|plugin|shared|_G|_VERSION|math\.(pi|huge))\b|(?<![.])\.{3}(?!\.)/, 'constant.language'],
                [/(?<![^.]\.|:)\b(assert|collectgarbage|error|getfenv|getmetatable|ipairs|loadstring|next|pairs|pcall|print|rawequal|rawget|rawset|require|select|setfenv|setmetatable|tonumber|tostring|type|unpack|xpcall|typeof|wait|delay|settings|elapsedTime|tick|time|warn|spawn|newproxy|UserSettings)\b(?=\s*(?:[({\"']|\[\[))/, 'support.function'],
                [/(?<![^.]\.|:)\b(coroutine\.(create|resume|running|status|wrap|yield|isyieldable)|string\.(byte|char|dump|find|format|gmatch|gsub|len|lower|match|rep|reverse|sub|upper|split|packsize|pack|unpack)|table\.(concat|insert|maxn|remove|sort|create|find|foreach|foreachi|getn|move|pack|unpack|clear)|math\.(abs|acos|asin|atan2?|ceil|cosh?|deg|exp|floor|fmod|frexp|ldexp|log|log10|max|min|modf|pow|rad|random|randomseed|tointeger|type|ult|noise|clamp|sign|sinh?|sqrt|tanh?|round)|io\.(close|flush|input|lines|open|output|popen|read|tmpfile|type|write)|os\.(clock|date|difftime|execute|exit|getenv|remove|rename|setlocale|time|tmpname)|package\.(cpath|loaded|loadlib|path|preload|seeall)|debug\.(debug|[gs]etfenv|[gs]ethook|getinfo|[gs]etlocal|[gs]etmetatable|getregistry|[gs]etupvalue|traceback|profileend|profilebegin)|utf8\.(char|codes|codepoint|len|offset|graphemes|charpattern|nfcnormalize|nfdnormalize)|bit32\.(arshift|band|bnot|bor|btest|bxor|extract|lrotate|lshift|replace|rrotate|rshift))\b(?=\s*(?:[({\"']|\[\[))/, 'support.function.library'],
                [/\b(Axes|BrickColor|CFrame|Color3|ColorSequence|ColorSequenceKeypoint|DateTime|DockWidgetPluginGuiInfo|Faces|Instance|NumberRange|NumberSequence|NumberSequenceKeypoint|PathWaypoint|PhysicalProperties|Random|Ray|RaycastParams|Rect|Region3|Region3int16|TweenInfo|UDim|UDim2|Vector2|Vector2int16|Vector3|Vector3int16|Drawing|PD|task)\b/, 'support.type'],
                [/\b(local)\b/, 'keyword.local'],
                [/\b(and|break|continue|do|else|elseif|end|for|function|if|in|local|not|or|repeat|return|then|until|while|next)\b/, 'keyword'],

                [/\b([a-zA-Z_][a-zA-Z0-9_]*)\b(?=\s*(?:[({\"']|\[\[))/, 'entity.name.function'],
                [/\b([A-Z_][A-Z0-9_]*)\b/, 'variable.other.constant'],

                [/(Enum)(\.)(\w*)(\.)(\w*)/, ['variable.other.enummember.lua', '', 'variable.other.enummember.lua', '', 'variable.other.enummember.lua']],
                [/(Enum)(\.)(\w*)/, ['variable.other.enummember.lua', '', 'variable.other.enummember.lua']],

                [/(?=\b(export|type)\b\s*[a-zA-Z_])/, '', '@type_decl'],

                [/[a-zA-Z_]\w*/, {
                    cases: {
                        '@keywords': { token: 'keyword.$0' },
                        '@constants': { token: 'constants.$0' },
                        '@globals': { token: 'global' },
                        '@default': 'identifier'
                    }
                }],

                { include: '@whitespace' },

                [/(?=(\.+[a-zA-Z_][a-zA-Z0-9_]*))(?!(\.+[a-zA-Z_][a-zA-Z0-9_]*)\()/, '', '@index'],


                [/\[([=]*)\[/, 'delimiter.longstring', '@longstring.$1'],
                [/[{}()\[\]]/, '@brackets'],
                [/@symbols/, {
                    cases: {
                        '@operators': 'operator',
                        '@special_operators': 'operator.special',
                        '@default': ''
                    }
                }],
                [/\d*\.\d+([eE][\-+]?\d+)?/, 'number.float'],
                [/0[xX][0-9a-fA-F_]*[0-9a-fA-F]/, 'number.hex'],
                [/0[bB][0-9a-fA-F_]*[0-9a-fA-F]/, 'number.binary'],
                [/\d+?/, 'number'],

                [/[;,.]/, 'delimiter'],

                [/"([^"\\]|\\.)*$/, 'string.invalid'],
                [/'([^'\\]|\\.)*$/, 'string.invalid'],
                [/"/, 'string.delimeter', '@string."'],
                [/'/, 'string.delimeter', '@string.\''],
            ],


            index: [
                [/\.[^a-zA-Z_]/, '', '@pop'],
                [/[a-zA-Z_][a-zA-Z0-9_]*/, 'variable.property', '@pop'],
            ],

            type_decl: [
                [/\s*export\s+/, 'keyword.control.export'],
                [/\s*type\s+/, 'storage.type'],
                [/\b[a-zA-Z_][a-zA-Z0-9_]*\b\s*/, 'entity.name.type.alias'],
                [/\</, 'punctuation.definition.typeparameters', '@type_group'],
                [/\s*=\s*{/, '@rematch', '@table_type_elements_popall'],
                [/./, '', '@pop'],
            ],
            table_type_elements_popall: [
                [/(\s*=\s*)({)/, ['keyword.operator', 'punctuation.definition.block']],

                [/"([^"\\]|\\.)*$/, 'string.invalid'],
                [/'([^'\\]|\\.)*$/, 'string.invalid'],
                [/"/, 'string.delimeter', '@string."'],
                [/'/, 'string.delimeter', '@string.\''],

                [/[\[\]]/, 'punctuation.definition.block'],
                [/[a-zA-Z_][a-zA-Z0-9_]*/, 'variable.object.property'],
                [/{/, 'punctuation.definition.block', '@table_type_elements'],

                [/: |\?: /, 'keyword.operator.typedef.annotation', '@type_name'],
                [/[,\;]/, 'punctuation.separator.table'],

                [/}/, 'punctuation.definition.block', '@popall'],
                { include: '@whitespace' },
            ],
            table_type_elements: [
                [/"([^"\\]|\\.)*$/, 'string.invalid'],
                [/'([^'\\]|\\.)*$/, 'string.invalid'],
                [/"/, 'string.delimeter', '@string."'],
                [/'/, 'string.delimeter', '@string.\''],

                [/[\[\]]/, 'punctuation.definition.block'],
                [/[a-zA-Z_][a-zA-Z0-9_]*/, 'variable.object.property'],
                [/[\<\>]/, 'punctuation.definition.typeparameters'],
                [/{/, 'punctuation.definition.block', '@table_type_elements'],

                [/: |\?: /, 'keyword.operator.typedef.annotation', '@type_name'],
                [/[,\;]/, 'punctuation.separator.table'],

                [/}/, 'punctuation.definition.block', '@pop'],
                { include: '@whitespace' },
            ],


            function_decl: [
                [/function/, 'keyword.control'],
                [/(\s+[a-zA-Z_][a-zA-Z0-9_]*)([\.:])([a-zA-Z_][a-zA-Z0-9_]*\s*)/, ['entity.name.function', 'punctuation.separator.parameter', 'entity.name.function']],
                [/\s+[a-zA-Z_][a-zA-Z0-9_]*\s*/, 'entity.name.function'],
                [/\</, 'punctuation.definition.typeparameters', '@type_group'],
                [/\(/, 'punctuation.definition.parameters', '@function_params'],
                [/\)/, 'punctuation.definition.parameters', '@pop'],
            ],
            type_operators: [
                [/(\~|\-\>)/, 'operator.type'],
                [/[&|?]/, 'punctuation.definition.parameters'],
                [/\.\.\./, 'variable.parameter.variadic'],
            ],
            type_group: [
                [/[([]/, 'punctuation.definition.parameters', '@type_group'],
                [/[{]/, 'punctuation.definition.block', '@table_type_elements'],
                [/[\<]/, 'punctuation.definition.typeparameters', '@type_group'],
                [/[a-zA-Z_][a-zA-Z0-9_]*/, 'support.type'],
                { include: '@type_operators' },
                [/,/, 'punctuation'],
                [/[>]/, 'punctuation.definition.typeparameters', '@pop'],
                [/[)\]}]/, 'punctuation.definition.parameters', '@pop'],
            ],
            type_name: [
                [/\[,/, 'punctuation.definition.parameters', '@pop'],
                [/(\(|\[[^\,])/, 'punctuation.definition.parameters', '@type_group'],
                [/[{]/, 'punctuation.definition.block', '@table_type_elements'],
                [/[a-zA-Z_][a-zA-Z0-9_]*/, 'support.type'],
                [/[\<\>]/, 'punctuation.definition.typeparameters'],
                { include: '@type_operators' },
                [/(?=[)\]},;])/, 'punctuation.definition.parameters', '@pop'],
            ],
            function_params: [
                [/[([\]]/, 'punctuation.definition.parameters'],
                [/\.\.\./, 'variable.parameter.variadic'],
                [/[a-zA-Z_][a-zA-Z0-9_]*/, 'variable.parameter.function'],
                [/: |\?: /, 'keyword.operator.type.annotation', '@type_name'],
                [/,/, 'punctuation.separator.arguments'],
                [/(?=\))/, '', '@pop'],
            ],

            whitespace: [
                [/[ \t\r\n]+/, ''],
                [/--\[([=]*)\[/, 'comment', '@comment.$1'],
                [/--.*$/, 'comment'],
            ],
            comment: [
                [/(?=(\@\w+)((\[\w+\])?\s*)[\{])/, '', '@comment_highlight'],
                [/(\@)(\w+\s*)/, ['operator', 'comment.highlight.descriptor']],
                [/\t+\# \w.+/, 'comment.highlight.title'],
                [/\]([=]*)\]/, {
                    cases: {
                        '$1==$S2': { token: 'comment', next: '@pop' },
                        '@default': 'comment'
                    }
                }],
                [/./, 'comment'],
            ],
            comment_highlight: [
                [/(\@)(\w+\s*)/, ['operator', 'comment.highlight.descriptor']],
                [/(\[)(\w+)(\]\s*)/, ['comment.delimiter.modifier', 'comment.highlight.modifier', 'comment.delimiter.modifier']],
                [/\{/, 'punctuation.definition.parameters', '@type_group'],
                [/(([^\t]| )[a-z][a-zA-Z0-9_]*)/, 'comment.highlight.name', '@pop'],
                [/./, '@rematch', '@pop'],
            ],
            longstring: [
                [/[^\]]+/, 'longstring'],
                [/\]([=]*)\]/, {
                    cases: {
                        '$1==$S2': { token: 'delimiter.longstring', next: '@pop' },
                        '@default': 'delimiter.longstring'
                    }
                }],
                [/./, 'longstring']
            ],
            string: [
                [/[^\\"']+/, 'string'],
                [/@escapes/, 'string.escape'],
                [/\\./, 'string.escape.invalid'],
                [/["']/, {
                    cases: {
                        '$#==$S2': { token: 'string.delimeter', next: '@pop' },
                        '@default': 'string'
                    }
                }]
            ],
        }
    });

    monaco.languages.setLanguageConfiguration('lua', {
        comments: {
            lineComment: '--',
            blockComment: ['--[[', ']]']
        },
        brackets: [
            ['{', '}'],
            ['[', ']'],
            ['(', ')']
        ],
        autoClosingPairs: [
            { open: '(', close: ')' },
            { open: '[', close: ']' },
            { open: '{', close: '}' },
            { open: '"', close: '"', notIn: ['string'] },
            { open: "'", close: "'", notIn: ['string'] },
            { open: 'function', close: 'end' },
            { open: 'do', close: 'end' },
            { open: 'if', close: 'end' },
            { open: 'repeat', close: 'until' }
        ],
        surroundingPairs: [
            { open: '{', close: '}' },
            { open: '[', close: ']' },
            { open: '(', close: ')' },
            { open: '"', close: '"' },
            { open: '\'', close: '\'' }
        ],
        folding: {
            markers: {
                start: new RegExp("^\\s*//\\s*(?:(?:#?region\\b)|(?:<editor-fold\\b))"),
                end: new RegExp("^\\s*//\\s*(?:(?:#?endregion\\b)|(?:</editor-fold>))")
            }
        }
    });
    newTabButton.addEventListener('click', () => createTab());
    resolveEditorReady();
});


        function markTabsDirty() {
            tabsDirty = true;
            tabsRevision++;
        }

        function revealTab(tab) {
            if (!tab) return;
            const left = tab.offsetLeft;
            const right = left + tab.offsetWidth;
            const viewportLeft = tabsContainer.scrollLeft;
            const viewportWidth = tabsContainer.clientWidth;
            if (left - 4 < viewportLeft) {
                tabsContainer.scrollLeft = Math.max(0, left - 4);
            } else if (right + 4 > viewportLeft + viewportWidth) {
                tabsContainer.scrollLeft = right + 4 - viewportWidth;
            }
        }

        function isTabUnsaved(editorId) {
            const model = editors[editorId];
            const state = editorSaveStates[editorId];
            return !!model && (!state || state.version === null || model.getAlternativeVersionId() !== state.version);
        }

        function updateTabUnsaved(editorId) {
            const tab = tabElements[editorId];
            const state = editorSaveStates[editorId];
            if (!tab || !state) return;
            const dirty = isTabUnsaved(editorId);
            state.dirty = dirty;
            tab.classList.toggle('unsaved', dirty);
            const name = tab.querySelector('span').textContent;
            tab.title = name + (dirty ? ' — Unsaved changes' : '');
            tab.setAttribute('aria-label', name + (dirty ? ', unsaved changes' : ''));
        }

        function tabFileName(root, name) {
            return root === 'scripts' ? name.replace(/\.lua$/, '') : name;
        }

        function associatedTabIds(root, name) {
            const normalized = tabFileName(root, name);
            return Object.keys(editorFiles).filter(id => {
                const info = editorFiles[id];
                return info.associated && info.root === root && info.name === normalized;
            });
        }

        function createTab(fileName, fileContent, source, saved = !!fileName, restoreDuplicate = false) {
            if (typeof monaco === 'undefined') {
                return editorReady.then(() => createTab(fileName, fileContent, source, saved, restoreDuplicate));
            }
            const root = typeof source === 'string' && source.startsWith('local:') ? source :
                source === 'workspace' ? 'workspace' : 'scripts';
            const associated = typeof fileName === 'string' && fileName.length > 0;
            const displayName = associated ? tabFileName(root, fileName) : 'Untitled Tab';
            if (associated && !restoreDuplicate) {
                const existingId = editorKeys[root + ':' + displayName];
                if (existingId && editors.hasOwnProperty(existingId)) {
                    switchTab(existingId);
                    return existingId;
                }
            }
            const editorId = 'editor-' + (++currentEditorId);

            const tab = document.createElement('div');
            tab.setAttribute('data-editor-id', editorId);
            tab.className = 'tab';
            tab.innerHTML = `
                {{lucide:file-code}}
                <span></span>
                {{lucide:x close-tab}}
            `;
            tab.querySelector('span').textContent = displayName;
            tabsContainer.appendChild(tab);
            tabElements[editorId] = tab;

            if (!sharedEditor) {
                sharedEditor = monaco.editor.create(editorContainer, {
                    model: null,
                    fontSize: Number(fontSizeSlider.value),
                    theme: 'pysploit',
                    useShadowDOM: false,
                    smoothScrolling: true,
                    cursorBlinking: "smooth",
                    cursorSmoothCaretAnimation: true,
                    dimension: { width: editorContainer.clientWidth, height: editorContainer.clientHeight },
                    scrollBeyondLastLine: true,
                    hideCursorInOverviewRuler: true,
                    overviewRulerBorder: false,
                    overviewRulerLanes: 0,
                    scrollBeyondLastColumn: 0,
                    scrollbar: {
                        vertical: 'hidden',
                        horizontal: 'hidden',
                        verticalScrollbarSize: 0,
                        horizontalScrollbarSize: 0,
                        verticalSliderSize: 0,
                        horizontalSliderSize: 0,
                        useShadows: false,
                        alwaysConsumeMouseWheel: false
                    },
                    padding: { top: 10, bottom: 10 },
                    minimap: { enabled: true, showSlider: 'always' },
                    quickSuggestions: editorSuggestionsEnabled,
                    suggestOnTriggerCharacters: editorSuggestionsEnabled,
                    wordBasedSuggestions: editorSuggestionsEnabled,
                    acceptSuggestionOnEnter: editorSuggestionsEnabled ? 'on' : 'off',
                    tabCompletion: editorSuggestionsEnabled ? 'on' : 'off',
                    snippetSuggestions: 'top'
                });
                registerEditorActions(sharedEditor);
                keepSuggestionDetailsAligned(sharedEditor);
            }
            const model = monaco.editor.createModel(
                typeof fileContent === 'string' ? fileContent : `print("BetterIncognito-V3 On Top!")`,
                'lua'
            );
            editors[editorId] = model;
            editorFiles[editorId] = { name: displayName, root: root, associated: associated };
            if (associated) editorKeys[root + ':' + displayName] = editorId;
            editorSaveStates[editorId] = { version: associated && saved ? model.getAlternativeVersionId() : null };
            editorSubscriptions[editorId] = model.onDidChangeContent(() => {
                markTabsDirty();
                updateTabUnsaved(editorId);
            });
            updateTabUnsaved(editorId);
            markTabsDirty();

            tab.addEventListener('click', () => switchTab(editorId));
            tab.querySelector('.close-tab').addEventListener('click', (e) => {
                e.stopPropagation();
                requestCloseTab(editorId, tab);
            });

            switchTab(editorId);
            return editorId;
        }

        function switchTab(editorId) {
            const nextModel = editors[editorId];
            if (!nextModel || !sharedEditor) {
                console.log(`Editor ID ${editorId} does not exist.`);
                return;
            }
            if (activeEditorId === editorId) return;
            if (activeEditorId !== null && editors[activeEditorId]) {
                editorViews[activeEditorId] = sharedEditor.saveViewState();
            }
            if (activeTabElement !== tabElements[editorId]) {
                if (activeTabElement) activeTabElement.classList.remove('active');
                const nextTab = tabElements[editorId];
                if (nextTab) {
                    nextTab.classList.add('active');
                    activeTabElement = nextTab;
                }
            }

            sharedEditor.setModel(nextModel);
            if (editorViews[editorId]) sharedEditor.restoreViewState(editorViews[editorId]);
            activeEditorId = editorId;
            revealTab(tabElements[editorId]);
            layoutActiveEditor();
        }

        function deleteTab(editorId, tab) {
            const editorInstance = editors[editorId];
            if (!editorInstance) {
                tab.remove();
                return;
            }
            const fileInfo = editorFiles[editorId];
            if (fileInfo) {
                const key = fileInfo.root + ':' + fileInfo.name;
                const ownedKey = fileInfo.associated && editorKeys[key] === editorId;
                if (ownedKey) {
                    delete editorKeys[key];
                }
                delete editorFiles[editorId];
                if (ownedKey) {
                    const replacement = associatedTabIds(fileInfo.root, fileInfo.name)[0];
                    if (replacement) editorKeys[key] = replacement;
                }
            }

            const wasActive = activeEditorId === editorId;
            const nextTab = tab.nextElementSibling || tab.previousElementSibling;
            if (wasActive) sharedEditor.setModel(null);
            if (editorSubscriptions[editorId]) editorSubscriptions[editorId].dispose();
            editorInstance.dispose();
            delete editors[editorId];
            delete editorViews[editorId];
            delete editorSubscriptions[editorId];
            delete editorSaveStates[editorId];
            delete tabElements[editorId];
            tab.remove();
            if (activeEditorId === editorId) activeEditorId = null;
            if (activeTabElement === tab) activeTabElement = null;
            markTabsDirty();

            if (Object.keys(editors).length === 0) {
                createTab();
                sharedEditor.focus();
            } else if (wasActive) {
                switchTab(nextTab ? nextTab.getAttribute('data-editor-id') : Object.keys(editors)[0]);
            }
        }

        function toggleWindowResize(arg) {
            resizeState = arg;
        }

        async function requestCloseTab(editorId, tab = tabElements[editorId]) {
            const model = editors[editorId];
            if (!model || !tab || closingTabs.has(editorId)) return false;
            closingTabs.add(editorId);
            try {
                if (isTabUnsaved(editorId)) {
                    switchTab(editorId);
                    const name = tab.querySelector('span').textContent;
                    const choice = await confirmUnsavedTab(name);
                    if (choice === 'cancel') return false;
                    if (choice === 'save') {
                        if (!await saveTab(editorId)) return false;
                        if (editors[editorId] !== model) return false;
                        if (isTabUnsaved(editorId)) {
                            notify('info', 'There are newer unsaved changes. The tab was kept open.');
                            return false;
                        }
                    } else if (choice !== 'discard') {
                        return false;
                    }
                }
                if (editors[editorId] !== model) return false;
                deleteTab(editorId, tab);
                return true;
            } finally {
                closingTabs.delete(editorId);
            }
        }

        let closingOthers = false;

        async function closeOtherTabs(editorId) {
            if (closingOthers || !editors[editorId]) return false;
            closingOthers = true;
            try {
                for (const id of Object.keys(editors)) {
                    if (id === editorId || !editors[id]) continue;
                    if (!await requestCloseTab(id, tabElements[id])) return false;
                }
                switchTab(editorId);
                return true;
            } finally {
                closingOthers = false;
            }
        }

        function cycleTabs(direction) {
            const ids = Object.keys(editors);
            if (ids.length < 2) return;
            const current = ids.indexOf(activeEditorId);
            const next = ((current < 0 ? 0 : current) + direction + ids.length) % ids.length;
            switchTab(ids[next]);
        }

        const fileSaveQueues = new Map();
        let fileSavePipeline = Promise.resolve();
        const deletingFiles = new Set();
        const pendingFileRoots = new Set();
        let activeFileInput = null;
        let fileContextMenu = null;
        let fileContextOrigin = null;
        let activeFileConfirmation = null;

        function refreshFileSource(root, force = false) {
            pendingFileRoots.delete(root);
            if (root === 'workspace') {
                if (force) workspaceSignature = null;
                return fetchWorkspace();
            }
            if (force) scriptsSignature = '';
            return fetchScripts();
        }

        function bindSavedTab(editorId, model, root, diskName, content, version) {
            if (editors[editorId] !== model) return;
            const previous = editorFiles[editorId];
            const name = tabFileName(root, diskName);
            const oldKey = previous.root + ':' + previous.name;
            if (previous.associated && editorKeys[oldKey] === editorId) delete editorKeys[oldKey];
            editorFiles[editorId] = { name: name, root: root, associated: true };
            if (previous.associated && (previous.name !== name || previous.root !== root)) {
                const replacement = associatedTabIds(previous.root, previous.name)[0];
                if (replacement) editorKeys[oldKey] = replacement;
            }
            editorKeys[root + ':' + name] = editorId;
            const tab = tabElements[editorId];
            tab.querySelector('span').textContent = name;
            editorSaveStates[editorId].version = version;
            editorSaveStates[editorId].dirty = undefined;
            updateTabUnsaved(editorId);
            for (const otherId of associatedTabIds(root, name)) {
                if (otherId === editorId) continue;
                const other = editors[otherId];
                editorSaveStates[otherId].version = other.getValue() === content ? other.getAlternativeVersionId() : null;
                updateTabUnsaved(otherId);
            }
            markTabsDirty();
        }

        const openEditorButton = document.getElementById('openEditorFile');
        const saveEditorButton = document.getElementById('saveEditorFile');

        async function openEditorFile() {
            if (openEditorButton.disabled) return;
            openEditorButton.disabled = true;
            try {
                await editorReady;
                const file = await pywebview.api.OpenEditorFile();
                if (file) createTab(file.name, file.content, file.root, true);
            } catch (error) {
                notify('error', 'Could not open file. Choose a UTF-8 Lua, Luau or text file.');
            } finally {
                openEditorButton.disabled = false;
            }
        }
        openEditorButton.addEventListener('click', openEditorFile);
        saveEditorButton.addEventListener('click', () => saveTab());

        async function saveTab(editorId = activeEditorId, quiet = false) {
            const model = editors[editorId];
            if (!model) return false;
            model.pushStackElement();
            const content = model.getValue();
            const version = model.getAlternativeVersionId();
            const task = fileSavePipeline.catch(() => {}).then(async () => {
                if (editors[editorId] !== model) return null;
                const info = editorFiles[editorId];
                if (info.root.startsWith('local:') || (!info.associated && !originalUI)) {
                    const name = info.associated ? info.name : 'Untitled.lua';
                    let result = await pywebview.api.SaveEditorFile(info.root, name, content);
                    if (!result) return null;
                    if (result.status === 'conflict') {
                        const choice = await confirmSaveConflict(result.name);
                        if (choice === 'cancel') return null;
                        result = await pywebview.api.SaveEditorFile(result.root, result.name, content, choice);
                    }
                    if (result.status !== 'saved') throw Error('File not saved');
                    bindSavedTab(editorId, model, result.root, result.name, content, version);
                    return result;
                }
                const diskName = info.root === 'scripts' && !/\.(lua|luau|txt)$/.test(info.name) ? info.name + '.lua' : info.name;
                if (deletingFiles.has(info.root + ':' + diskName)) return null;
                const sharedTarget = associatedTabIds(info.root, info.name).some(id => id !== editorId);
                const mode = info.associated && !sharedTarget ? 'update' : 'create';
                let result = JSON.parse(await pywebview.api.SaveTabFile(info.name, content, info.root, mode));
                if (result.status === 'conflict') {
                    const choice = await confirmSaveConflict(result.name);
                    if (choice === 'cancel') return null;
                    if (deletingFiles.has(info.root + ':' + diskName)) return null;
                    result = JSON.parse(await pywebview.api.SaveTabFile(info.name, content, info.root, choice));
                }
                if (result.status !== 'saved') throw new Error('The file was not saved');
                bindSavedTab(editorId, model, info.root, result.name, content, version);
                return { name: result.name, root: info.root };
            });
            fileSavePipeline = task;
            fileSaveQueues.set(editorId, task);
            try {
                const result = await task;
                if (!result) return false;
                if (!quiet) {
                    notify('success', `Saved ${result.name}.`);
                    if (!result.root.startsWith('local:')) refreshFileSource(result.root);
                }
                return true;
            } catch (error) {
                console.error('Error saving file:', error);
                notify('error', "Couldn't save your file. Please try again.");
                return false;
            } finally {
                if (fileSaveQueues.get(editorId) === task) fileSaveQueues.delete(editorId);
            }
        }

        async function saveAllTabs() {
            const ids = Object.keys(editors);
            if (!ids.length) return false;
            try {
                for (const id of ids) {
                    if (!await saveTab(id, true)) return false;
                }
                if (Object.keys(editors).some(isTabUnsaved)) {
                    notify('info', 'Some tabs still have unsaved changes.');
                    return false;
                }
                notify('success', 'Saved all open files.');
                return true;
            } finally {
                fetchScripts();
                fetchWorkspace();
            }
        }

        function showFileConfirmation(titleText, descriptionText, choices) {
            if (activeFileConfirmation) return Promise.resolve('cancel');
            closeFileContextMenu();
            return new Promise(resolve => {
                const origin = document.activeElement;
                const dialog = document.createElement('dialog');
                dialog.className = 'file-confirm-dialog';
                dialog.setAttribute('role', 'alertdialog');
                dialog.setAttribute('aria-labelledby', 'file-confirm-title');
                dialog.setAttribute('aria-describedby', 'file-confirm-description');
                const body = document.createElement('div');
                body.className = 'file-confirm-body';
                const title = document.createElement('h2');
                title.id = 'file-confirm-title';
                title.className = 'file-confirm-title';
                title.textContent = titleText;
                const description = document.createElement('p');
                description.id = 'file-confirm-description';
                description.className = 'file-confirm-description';
                description.textContent = descriptionText;
                body.appendChild(menuIcon(choices.some(choice => choice.value === "delete") ? "Delete" : "Save"));
                body.appendChild(title);
                body.appendChild(description);
                const actions = document.createElement('div');
                actions.className = 'file-confirm-actions';
                const buttons = choices.map(choice => {
                    const button = document.createElement('button');
                    button.type = 'button';
                    button.className = 'file-confirm-' + choice.value;
                    button.textContent = choice.label;
                    actions.appendChild(button);
                    return button;
                });
                dialog.appendChild(body);
                dialog.appendChild(actions);
                let settled = false;
                const finish = accepted => {
                    if (settled) return;
                    settled = true;
                    activeFileConfirmation = null;
                    if (dialog.open) dialog.close();
                    dialog.remove();
                    if (origin && origin.isConnected) origin.focus({ preventScroll: true });
                    resolve(accepted);
                };
                activeFileConfirmation = { cancel: () => finish('cancel') };
                buttons.forEach((button, index) => {
                    button.addEventListener('click', () => finish(choices[index].value));
                });
                dialog.addEventListener('cancel', event => {
                    event.preventDefault();
                    finish('cancel');
                });
                dialog.addEventListener('close', () => finish('cancel'));
                dialog.addEventListener('click', event => {
                    if (event.target !== dialog) return;
                    const bounds = dialog.getBoundingClientRect();
                    if (event.clientX < bounds.left || event.clientX > bounds.right ||
                        event.clientY < bounds.top || event.clientY > bounds.bottom) finish('cancel');
                });
                document.body.appendChild(dialog);
                try {
                    dialog.showModal();
                    buttons[0].focus({ preventScroll: true });
                } catch (error) {
                    console.error('Error opening confirmation:', error);
                    finish('cancel');
                    notify('error', "Couldn't open the confirmation. No action was taken.");
                }
            });
        }

        function confirmDeleteFile(name) {
            return showFileConfirmation(
                `Delete "${name}"?`,
                'This permanently removes the file and closes its open tab.',
                [{ value: 'cancel', label: 'Cancel' }, { value: 'delete', label: 'Delete' }]
            ).then(choice => choice === 'delete');
        }

        function confirmSaveConflict(name) {
            return showFileConfirmation(
                `"${name}" already exists`,
                'Overwrite the existing file, or keep both using a numbered filename?',
                [{ value: 'cancel', label: 'Cancel' }, { value: 'unique', label: 'Keep Both' }, { value: 'overwrite', label: 'Overwrite' }]
            );
        }

        function confirmUnsavedTab(name) {
            return showFileConfirmation(
                `Save changes to "${name}"?`,
                'This tab has unsaved changes. Save them before closing, or discard them.',
                [{ value: 'cancel', label: 'Cancel' }, { value: 'discard', label: 'Discard' }, { value: 'save', label: 'Save' }]
            );
        }

        async function deleteStoredFile(file, root) {
            const key = root + ':' + file.name;
            if (deletingFiles.has(key)) return false;
            deletingFiles.add(key);
            const name = root === 'scripts' ? file.name.replace(/\.lua$/, '') : file.name;
            try {
                if (!await confirmDeleteFile(file.name)) return false;
                await fileSavePipeline.catch(() => {});
                await pywebview.api.DeleteStoredFile(file.name, root);
                for (const currentId of associatedTabIds(root, name)) {
                    if (tabElements[currentId]) deleteTab(currentId, tabElements[currentId]);
                }
                refreshFileSource(root, true);
                notify('success', `Deleted ${file.name}.`);
                return true;
            } catch (error) {
                console.error('Error deleting file:', error);
                refreshFileSource(root, true);
                notify('error', "Couldn't delete that file. It may be in use or already removed.");
                return false;
            } finally {
                deletingFiles.delete(key);
            }
        }

        function renameAssociatedTabs(root, oldDiskName, newDiskName) {
            const oldName = tabFileName(root, oldDiskName);
            const newName = tabFileName(root, newDiskName);
            const oldKey = root + ':' + oldName;
            const newKey = root + ':' + newName;
            const matches = Object.keys(editorFiles).filter(id => {
                const info = editorFiles[id];
                return info.associated && info.root === root && info.name === oldName;
            });
            if (matches.includes(editorKeys[oldKey])) delete editorKeys[oldKey];
            for (const id of matches) {
                editorFiles[id].name = newName;
                const tab = tabElements[id];
                if (tab) tab.querySelector('span').textContent = newName;
                updateTabUnsaved(id);
            }
            const others = associatedTabIds(root, newName);
            const preferred = matches.includes(activeEditorId) ? activeEditorId : (others[0] || null);
            if (preferred) editorKeys[newKey] = preferred;
            else delete editorKeys[newKey];
            markTabsDirty();
        }

        async function duplicateStoredFile(file, root) {
            try {
                const createdName = await pywebview.api.DuplicateStoredFile(file.name, root);
                refreshFileSource(root, true);
                notify('success', `Created ${createdName}.`);
                return true;
            } catch (error) {
                console.error('Error duplicating file:', error);
                notify('error', "Couldn't duplicate that file. Please try again.");
                return false;
            }
        }

        async function revealStoredFile(fileName, root) {
            try {
                await pywebview.api.RevealStoredFile(fileName || '', root);
            } catch (error) {
                console.error('Error opening Explorer:', error);
                notify('error', "Couldn't open that location in Explorer.");
            }
        }

        function beginRenameFile(file, root) {
            if (activeFileInput && activeFileInput.isConnected) {
                activeFileInput.focus();
                return;
            }
            const container = document.querySelector(root === 'workspace' ? '.workspace-files' : '.scripts-files');
            if (!container) return;
            const fileDiv = Array.from(container.querySelectorAll('.file')).find(row =>
                row.title === file.name || (row.querySelector('.file-name') && row.querySelector('.file-name').textContent === file.name)
            );
            const labelSpan = fileDiv && fileDiv.querySelector('.file-name');
            if (!fileDiv || !labelSpan) {
                notify('info', 'That file is no longer in the list.');
                return;
            }
            const input = document.createElement('input');
            input.type = 'text';
            input.className = 'file-name-input';
            input.value = file.name;
            input.setAttribute('aria-label', 'Rename file; Enter to confirm, Escape to cancel');
            labelSpan.replaceWith(input);
            activeFileInput = input;

            const slash = Math.max(input.value.lastIndexOf('/'), input.value.lastIndexOf('\\'));
            const dot = input.value.lastIndexOf('.');
            let mode = 'editing';

            const restore = () => {
                if (input.parentNode) input.replaceWith(labelSpan);
                if (activeFileInput === input) activeFileInput = null;
            };
            const cancel = () => {
                if (mode !== 'editing') return;
                mode = 'closed';
                restore();
                refreshFileSource(root, true);
            };
            const commit = async () => {
                if (mode !== 'editing') return;
                const nextName = input.value.trim();
                if (!nextName || nextName === file.name) {
                    cancel();
                    return;
                }
                mode = 'committing';
                input.disabled = true;
                try {
                    const renamed = await pywebview.api.RenameStoredFile(file.name, nextName, root);
                    mode = 'closed';
                    renameAssociatedTabs(root, file.name, renamed);
                    restore();
                    labelSpan.textContent = renamed;
                    fileDiv.title = renamed;
                    refreshFileSource(root, true);
                    notify('success', `Renamed to ${renamed}.`);
                } catch (error) {
                    console.error('Error renaming file:', error);
                    if (mode !== 'committing') return;
                    mode = 'editing';
                    input.disabled = false;
                    input.focus();
                    if (input.select) input.select();
                    notify('error', "Couldn't rename that file. Check the name and make sure it doesn't already exist.");
                }
            };

            input.addEventListener('blur', () => {
                if (mode === 'editing') commit();
            });
            input.addEventListener('keydown', event => {
                if (event.isComposing || event.repeat) return;
                if (event.key === 'Escape') {
                    event.preventDefault();
                    event.stopPropagation();
                    cancel();
                    if (sharedEditor) sharedEditor.focus();
                } else if (event.key === 'Enter') {
                    event.preventDefault();
                    event.stopPropagation();
                    commit();
                }
            });
            input.focus();
            const selectStart = slash >= 0 ? slash + 1 : 0;
            const rangeEnd = dot > selectStart ? dot : input.value.length;
            if (input.setSelectionRange) input.setSelectionRange(selectStart, rangeEnd);
        }

        function onFilesChanged(root) {
            if (root !== 'scripts' && root !== 'workspace') return;
            pendingFileRoots.add(root);
            flushFileChanges();
        }

        function flushFileChanges() {
            if (document.hidden || activeNavigationView !== 0) return;
            for (const root of Array.from(pendingFileRoots)) {
                if (!document.querySelector(`.${root}-files .file-name-input`)) refreshFileSource(root);
            }
        }

function keepSuggestionDetailsAligned(editor) {
    const root = editor.getContainerDomNode();
    if (!root) return;
    let frame = 0;
    const guardWheel = (node) => {
        if (!node || node.dataset.suggestionWheelGuarded === 'true') return;
        node.dataset.suggestionWheelGuarded = 'true';
        node.addEventListener('wheel', (event) => {
            event.stopPropagation();
            event.preventDefault();
        }, { passive: false });
    };
    const guardWidgets = () => {
        for (const selector of ['.suggest-widget', '.suggest-details-container']) {
            for (const node of root.querySelectorAll(selector)) guardWheel(node);
        }
    };
    const fixedContainingBlock = (element) => {
        for (let node = element.parentElement; node && node !== document.documentElement; node = node.parentElement) {
            const style = getComputedStyle(node);
            const contain = style.contain || '';
            const willChange = style.willChange || '';
            if (style.transform !== 'none' || style.perspective !== 'none' || style.filter !== 'none' ||
                style.backdropFilter !== 'none' || style.contentVisibility === 'auto' || style.contentVisibility === 'hidden' ||
                /(^|\s)(layout|paint|strict|content)(\s|$)/.test(contain) ||
                /(transform|perspective|filter|backdrop-filter|contain)/.test(willChange)) {
                return node;
            }
        }
        return null;
    };
    const align = () => {
        frame = 0;
        const widget = root.querySelector('.suggest-widget');
        const container = root.querySelector('.suggest-details-container');
        const details = container ? container.querySelector('.suggest-details') : null;
        if (!widget || !container || !details || details.classList.contains('no-docs')) return;
        const widgetBox = widget.getBoundingClientRect();
        const detailsBox = container.getBoundingClientRect();
        if (widgetBox.width <= 0 || widgetBox.height <= 0 || detailsBox.width <= 0 || detailsBox.height <= 0) return;
        const viewportWidth = document.documentElement.clientWidth || window.innerWidth;
        const viewportHeight = document.documentElement.clientHeight || window.innerHeight;
        const gap = 6;
        const edge = 8;
        const preferredWidth = 330;
        const rightSpace = viewportWidth - widgetBox.right - gap - edge;
        const leftSpace = widgetBox.left - gap - edge;
        let left;
        let width;
        if (rightSpace >= preferredWidth) {
            left = widgetBox.right + gap;
            width = preferredWidth;
        } else if (leftSpace >= preferredWidth) {
            width = preferredWidth;
            left = widgetBox.left - gap - width;
        } else if (rightSpace >= leftSpace) {
            width = Math.max(160, Math.min(preferredWidth, rightSpace));
            left = widgetBox.right + gap;
        } else {
            width = Math.max(160, Math.min(preferredWidth, leftSpace));
            left = widgetBox.left - gap - width;
        }
        const viewportLeft = Math.max(edge, Math.min(left, viewportWidth - edge - width));
        const viewportTop = Math.max(edge, Math.min(widgetBox.top, viewportHeight - edge - detailsBox.height));
        const block = fixedContainingBlock(container);
        let originLeft = 0;
        let originTop = 0;
        if (block) {
            const blockBox = block.getBoundingClientRect();
            originLeft = blockBox.left + block.clientLeft;
            originTop = blockBox.top + block.clientTop;
        }
        const next = {
            left: Math.round(viewportLeft - originLeft) + 'px',
            top: Math.round(viewportTop - originTop) + 'px',
            width: Math.round(width) + 'px'
        };
        for (const [property, value] of Object.entries(next)) {
            if (container.style.getPropertyValue(property) !== value || container.style.getPropertyPriority(property) !== 'important') {
                container.style.setProperty(property, value, 'important');
            }
        }
    };
    const schedule = () => {
        guardWidgets();
        if (frame) return;
        frame = requestAnimationFrame(align);
    };
    const observer = new MutationObserver(schedule);
    observer.observe(root, { subtree: true, childList: true, attributes: true, attributeFilter: ['style', 'class'] });
    guardWidgets();
    window.addEventListener('resize', schedule);
    editor.onDidScrollChange(schedule);
    editor.onDidLayoutChange(schedule);
}

        function registerEditorActions(editor) {
            editor.addAction({
                id: 'betterincognito.save',
                label: 'Save File',
                keybindings: [monaco.KeyMod.CtrlCmd | monaco.KeyCode.KeyS],
                contextMenuGroupId: '9_file',
                contextMenuOrder: 1,
                run: () => saveTab()
            });
            editor.addAction({
                id: 'betterincognito.saveAll',
                label: 'Save All Files',
                keybindings: [monaco.KeyMod.CtrlCmd | monaco.KeyMod.Shift | monaco.KeyCode.KeyS],
                contextMenuGroupId: '9_file',
                contextMenuOrder: 2,
                run: () => saveAllTabs()
            });
        }

        function beginNewFile(root = 'scripts') {
            if (activeFileInput && activeFileInput.isConnected) {
                activeFileInput.focus();
                return;
            }
            const header = document.querySelector(`.folder-header[data-folder="${root}"]`);
            const container = document.querySelector(root === 'workspace' ? '.workspace-files' : '.scripts-files');
            if (!header || !container) return;
            const wrapper = header.parentElement.querySelector('.files-container-wrapper');
            if (wrapper.classList.contains('collapsed')) toggleFolder(header);
            const empty = container.querySelector('.files-empty');
            if (empty) empty.remove();
            const row = document.createElement('div');
            row.className = 'file-wrapper';
            const file = document.createElement('div');
            file.className = 'file';
            const input = document.createElement('input');
            input.className = 'file-name-input';
            input.placeholder = root === 'workspace' ? 'Filename or folder/file.lua' : 'New script.lua';
            input.setAttribute('aria-label', 'New filename; Enter to create, Escape to cancel');
            activeFileInput = input;
            file.appendChild(input);
            row.appendChild(file);
            container.prepend(row);
            let creating = false;
            const cancel = () => {
                if (creating) return;
                row.remove();
                if (activeFileInput === input) activeFileInput = null;
                refreshFileSource(root, true);
            };
            input.addEventListener('blur', cancel);
            input.addEventListener('keydown', async event => {
                if (event.isComposing) return;
                if (event.key === 'Escape') {
                    event.preventDefault();
                    event.stopPropagation();
                    cancel();
                    return;
                }
                if (event.key !== 'Enter' || creating) return;
                event.preventDefault();
                event.stopPropagation();
                let name = input.value.trim();
                if (!name) return;
                if (!/\.[^/\\]+$/.test(name)) name += '.lua';
                creating = true;
                input.disabled = true;
                try {
                    const content = root === 'workspace'
                        ? await pywebview.api.CreateWorkspaceFile(name)
                        : await pywebview.api.CreateScriptFile(name);
                    row.remove();
                    activeFileInput = null;
                    await editorReady;
                    createTab(root === 'scripts' ? name.replace(/\.lua$/, '') : name, content, root);
                    refreshFileSource(root, true);
                    sharedEditor.focus();
                } catch (error) {
                    console.error('Error creating file:', error);
                    creating = false;
                    input.disabled = false;
                    input.setAttribute('aria-invalid', 'true');
                    input.focus();
                    notify('error', "Couldn't create that file. Check the name and make sure it doesn't already exist.");
                }
            });
            input.focus();
        }

        function closeFileContextMenu(restoreFocus = false) {
            if (!fileContextMenu) return;
            fileContextMenu.remove();
            fileContextMenu = null;
            const origin = fileContextOrigin;
            fileContextOrigin = null;
            if (restoreFocus && origin && origin.isConnected) origin.focus({ preventScroll: true });
        }

        const menuIcons = {
            Save: '{{lucide:save}}',
            'Save All': '{{lucide:save-all}}',
            Rename: '{{lucide:pencil}}',
            Duplicate: '{{lucide:copy}}',
            Delete: '{{lucide:trash-2}}',
            'Close Tab': '{{lucide:x}}',
            'Close Other Tabs': '{{lucide:panel-top-close}}',
            'New Tab': '{{lucide:plus}}',
            'New Script': '{{lucide:file-plus}}',
            'New File': '{{lucide:file-plus}}',
            'Reveal in Explorer': '{{lucide:folder-search}}',
            'Open Folder in Explorer': '{{lucide:folder-open}}',
            Open: '{{lucide:file-input}}',
            success: '{{lucide:circle-check}}',
            warning: '{{lucide:triangle-alert}}',
            error: '{{lucide:circle-x}}',
            info: '{{lucide:info}}'
        };
        function menuIcon(label) {
            return makeIcon(menuIcons[label] || menuIcons.info);
        }

        function showFileContextMenu(event, items) {
            event.preventDefault();
            event.stopPropagation();
            closeFileContextMenu();
            fileContextOrigin = document.activeElement;
            const menu = document.createElement('div');
            menu.className = 'file-context-menu';
            menu.setAttribute('role', 'menu');
            menu.setAttribute('aria-label', 'File actions');
            for (const item of items) {
                const button = document.createElement(item.separator ? 'div' : 'button');
                if (item.separator) {
                    button.className = 'context-separator';
                    button.setAttribute('role', 'separator');
                } else {
                    button.type = 'button';
                    button.className = 'context-item' + (item.danger ? ' danger' : '');
                    button.setAttribute('role', 'menuitem');
                    button.disabled = item.disabled === true;
                    const label = document.createElement('span');
                    label.textContent = item.label;
                    button.append(menuIcon(item.label), label);
                    if (item.shortcut) {
                        const shortcut = document.createElement('span');
                        shortcut.className = 'context-shortcut';
                        shortcut.textContent = item.shortcut;
                        button.appendChild(shortcut);
                    }
                    button.addEventListener('click', () => {
                        closeFileContextMenu(true);
                        return Promise.resolve().then(item.run).catch(error => {
                            console.error('File action failed:', error);
                            notify('error', "Couldn't complete that action. Please try again.");
                        });
                    });
                }
                menu.appendChild(button);
            }
            fileContextMenu = menu;
            document.body.appendChild(menu);
            const x = event.clientX || 8;
            const y = event.clientY || 38;
            const bounds = menu.getBoundingClientRect();
            menu.style.left = `${Math.max(8, Math.min(x, window.innerWidth - bounds.width - 8))}px`;
            menu.style.top = `${Math.max(8, Math.min(y, window.innerHeight - bounds.height - 8))}px`;
            const buttons = Array.from(menu.querySelectorAll('button:not(:disabled)'));
            if (buttons[0]) buttons[0].focus({ preventScroll: true });
            menu.addEventListener('contextmenu', e => e.preventDefault());
            menu.addEventListener('keydown', e => {
                const index = buttons.indexOf(document.activeElement);
                let next = null;
                if (e.key === 'ArrowDown') next = (index + 1) % buttons.length;
                if (e.key === 'ArrowUp') next = (index - 1 + buttons.length) % buttons.length;
                if (e.key === 'Home') next = 0;
                if (e.key === 'End') next = buttons.length - 1;
                if (e.key === 'Escape') closeFileContextMenu(true);
                if (next !== null && buttons[next]) buttons[next].focus();
                if (next !== null || e.key === 'Escape') {
                    e.preventDefault();
                    e.stopPropagation();
                }
                if (e.key === 'Tab') closeFileContextMenu(true);
            });
        }

        function handleFileShortcut(event) {
            if (!layoutPicker.hidden) return false;
            if (activeNavigationView !== 0 || !(event.ctrlKey || event.metaKey) || event.altKey) return false;
            const key = event.key.toLowerCase();
            const cycling = key === 'tab' || key === 'pagedown' || key === 'pageup';
            if (!cycling && key !== 'o' && key !== 's' && key !== 'n' && key !== 'w') return false;
            if ((key === 'w' || key === 'pagedown') && event.shiftKey) return false;
            if (key === 'pageup' && !event.shiftKey) return false;
            event.preventDefault();
            event.stopPropagation();
            if (activeFileConfirmation || (activeFileInput && event.target === activeFileInput)) return true;
            if (event.repeat && !cycling) return true;
            closeFileContextMenu();
            if (cycling) {
                cycleTabs((key === 'pageup' || (key === 'tab' && event.shiftKey)) ? -1 : 1);
            } else if (key === 'o') {
                openEditorFile();
            } else if (key === 's') {
                if (event.shiftKey) saveAllTabs();
                else saveTab();
            } else if (key === 'w') {
                requestCloseTab(activeEditorId);
            } else {
                createTab();
            }
            return true;
        }

        document.addEventListener('keydown', handleFileShortcut, true);
        document.addEventListener('pointerdown', event => {
            if (fileContextMenu && !fileContextMenu.contains(event.target)) closeFileContextMenu();
        }, true);
        window.addEventListener('blur', () => closeFileContextMenu());
        window.addEventListener('resize', () => closeFileContextMenu());
        document.addEventListener('scroll', event => {
            if (fileContextMenu && !fileContextMenu.contains(event.target)) closeFileContextMenu();
        }, true);

        tabsContainer.addEventListener('contextmenu', event => {
            const tab = event.target.closest('.tab');
            const id = tab ? tab.getAttribute('data-editor-id') : activeEditorId;
            const items = [
                { label: 'New Tab', shortcut: 'Ctrl+N', run: () => createTab() },
                { separator: true },
                { label: 'Save', shortcut: 'Ctrl+S', disabled: !editors[id], run: () => saveTab(id) },
                { label: 'Save All', shortcut: 'Ctrl+Shift+S', disabled: !Object.keys(editors).length, run: () => saveAllTabs() }
            ];
            if (tab) {
                items.push(
                    { separator: true },
                    { label: 'Close Tab', shortcut: 'Ctrl+W', run: () => requestCloseTab(id, tab) },
                    { label: 'Close Other Tabs', disabled: Object.keys(editors).length < 2, run: () => closeOtherTabs(id) }
                );
            }
            showFileContextMenu(event, items);
        });

        tabsContainer.addEventListener('mousedown', event => {
            if (event.button === 1 && event.target.closest('.tab')) event.preventDefault();
        });

        tabsContainer.addEventListener('auxclick', event => {
            if (event.button !== 1) return;
            const tab = event.target.closest('.tab');
            if (!tab) return;
            event.preventDefault();
            const id = tab.getAttribute('data-editor-id');
            requestCloseTab(id, tab);
        });

        tabsContainer.addEventListener('wheel', event => {
            if (event.ctrlKey || tabsContainer.scrollWidth <= tabsContainer.clientWidth) return;
            const delta = Math.abs(event.deltaX) > Math.abs(event.deltaY) ? event.deltaX : event.deltaY;
            if (!delta) return;
            event.preventDefault();
            tabsContainer.scrollLeft += delta;
        }, { passive: false });

        function explorerRootAt(event) {
            const section = event.target.closest('.folder-section');
            if (section) return section.querySelector('.folder-header').dataset.folder;
            let root = 'scripts';
            folderHeaders.forEach(header => {
                const bounds = header.getBoundingClientRect();
                if (bounds.height > 0 && event.clientY >= bounds.top) root = header.dataset.folder;
            });
            return root;
        }

        leftContainer.addEventListener('contextmenu', event => {
            const root = explorerRootAt(event);
            const container = event.target.closest('.files-container');
            const row = event.target.closest('.file');
            const data = container && fileContainers.get(container);
            const file = data && row && data.get(row);
            const name = file && tabFileName(root, file.name);
            const id = file && editorKeys[root + ':' + name];
            const items = [];
            if (file) {
                items.push(
                    { label: 'Open', disabled: !!file.binary, run: () => openStoredFile(file, root) },
                    { label: 'Save', shortcut: 'Ctrl+S', disabled: !editors[id], run: () => saveTab(id) },
                    { separator: true },
                    { label: 'Rename', run: () => beginRenameFile(file, root) },
                    { label: 'Duplicate', run: () => duplicateStoredFile(file, root) },
                    { label: 'Reveal in Explorer', run: () => revealStoredFile(file.name, root) },
                    { separator: true },
                    { label: 'Delete', danger: true, run: () => deleteStoredFile(file, root) },
                    { separator: true }
                );
            }
            items.push({ label: root === 'workspace' ? 'New File' : 'New Script', run: () => beginNewFile(root) });
            if (root !== 'workspace') {
                items.push({ label: 'New Tab', shortcut: 'Ctrl+N', run: () => createTab() });
            }
            items.push({ label: 'Open Folder in Explorer', run: () => revealStoredFile('', root) });
            items.push(
                { separator: true },
                { label: 'Save All', shortcut: 'Ctrl+Shift+S', disabled: !Object.keys(editors).length, run: () => saveAllTabs() }
            );
            showFileContextMenu(event, items);
        });

        const fileContainers = new WeakMap();

        function openStoredFile(file, source) {
            if (source === 'workspace' && file.binary) {
                notify('info', "This file can't be opened in the editor.");
                return;
            }
            const name = source === 'scripts' ? file.name.replace(/\.lua$/, '') : file.name;
            createTab(name, file.content, source);
        }

        function bindFileContainer(container, source) {
            let fileData = fileContainers.get(container);
            if (fileData) return fileData;
            fileData = new WeakMap();
            fileContainers.set(container, fileData);
            container.addEventListener('click', function(event) {
                const target = event.target;
                const fileDiv = target && target.closest ? target.closest('.file') : null;
                if (!fileDiv || !container.contains(fileDiv)) return;
                const fileObj = fileData.get(fileDiv);
                if (!fileObj) return;
                openStoredFile(fileObj, source);
            });
            return fileData;
        }

        function renderFiles(filesArray, container, source) {
            if (!container || container.querySelector('.file-name-input')) return false;
            const fileData = bindFileContainer(container, source);
            container.innerHTML = '';
            if (filesArray.length === 0) {
                const empty = document.createElement('div');
                empty.className = 'files-empty';
                empty.textContent = source === 'workspace' ? 'No workspace files' : 'No scripts yet';
                container.appendChild(empty);
                return true;
            }
            const fragment = document.createDocumentFragment();
            filesArray.forEach(fileObj => {
                const fileWrapper = document.createElement('div');
                fileWrapper.className = 'file-wrapper';

                const fileDiv = document.createElement('div');
                fileDiv.className = 'file';
                fileDiv.title = fileObj.name;
                fileData.set(fileDiv, fileObj);

                const icon = document.createElement('span');
                icon.innerHTML = '{{lucide:file-code}}';
                fileDiv.appendChild(icon);

                const textNode = document.createElement('span');
                textNode.className = 'file-name';
                textNode.textContent = fileObj.name;
                fileDiv.appendChild(textNode);

                fileWrapper.appendChild(fileDiv);
                fragment.appendChild(fileWrapper);
            });
            container.appendChild(fragment);
            return true;
        }

        let scriptsSignature = '';

        function fetchScripts() {
            if (document.querySelector('.scripts-files .file-name-input')) return Promise.resolve();
            if (scriptsFetching) {
                scriptsRefreshQueued = true;
                return Promise.resolve();
            }
            scriptsFetching = true;
            return pywebview.api.FetchStoredScripts().then(files => {
                if (files === scriptsSignature) return;
                if (renderFiles(JSON.parse(files), document.querySelector('.scripts-files'), 'scripts') !== false) {
                    scriptsSignature = files;
                }
            }).catch(error => {
                console.error('Error fetching scripts:', error);
            }).finally(() => {
                scriptsFetching = false;
                if (scriptsRefreshQueued) {
                    scriptsRefreshQueued = false;
                    fetchScripts();
                }
            });
        }

        let workspaceSignature = null;

        function fetchWorkspace() {
            if (document.querySelector('.workspace-files .file-name-input')) return Promise.resolve();
            if (workspaceFetching) {
                workspaceRefreshQueued = true;
                return Promise.resolve();
            }
            workspaceFetching = true;
            return pywebview.api.FetchWorkspaceFiles(workspaceSignature).then(response => {
                const result = JSON.parse(response);
                if (result.files === null) return;
                if (renderFiles(result.files, document.querySelector('.workspace-files'), 'workspace') !== false) {
                    workspaceSignature = result.signature;
                }
            }).catch(error => {
                console.error('Error fetching workspace files:', error);
            }).finally(() => {
                workspaceFetching = false;
                if (workspaceRefreshQueued) {
                    workspaceRefreshQueued = false;
                    fetchWorkspace();
                }
            });
        }

        function setActiveNavigation(activeDiv) {
            topIsland.forEach(div => {
                div.classList.toggle('active', div === activeDiv);
                div.setAttribute('aria-pressed', String(div === activeDiv));
            });
        }

        function setNavigationView(index) {
            const views = [mainBackground, hubBackground, settingsBackground];
            if (index < 0 || index >= views.length || index === activeNavigationView) return;
            activeNavigationView = index;
            refreshSeason();
            setActiveNavigation(topIsland[index]);
            customDropdownInstances.forEach(instance => instance.close(false));
            views.forEach((view, i) => {
                const active = i === index;
                view.classList.toggle('view-inactive', !active);
                view.inert = !active;
                view.setAttribute('aria-hidden', String(!active));
            });
            if (index === 0) {
                layoutActiveEditor();
                flushFileChanges();
            } else if (index === 1) {
                onHubViewShown();
            }
        }

        const firstIcon = topIsland[0];
        setActiveNavigation(firstIcon);

        topIsland.forEach((div, index) => {
            div.addEventListener('click', () => setNavigationView(index));
        });

        const customDropdownInstances = new Set();

        function createCustomDropdown(root, config) {
            const options = config.options || [];
            let currentValue = config.value;
            let isOpen = false;
            let highlightIndex = Math.max(0, options.findIndex(o => o.value === currentValue));

            root.classList.add('ui-dropdown');

            const trigger = document.createElement('button');
            trigger.type = 'button';
            trigger.className = 'ui-dropdown-trigger';
            trigger.setAttribute('aria-haspopup', 'listbox');
            trigger.setAttribute('aria-expanded', 'false');
            if (config.ariaLabel) trigger.setAttribute('aria-label', config.ariaLabel);

            const label = document.createElement('span');
            label.className = 'ui-dropdown-label';
            const chevron = makeIcon('{{lucide:chevron-right ui-dropdown-chevron}}');

            trigger.appendChild(label);
            trigger.appendChild(chevron);

            const menu = document.createElement('div');
            menu.className = 'ui-dropdown-menu';
            menu.setAttribute('role', 'listbox');
            if (config.ariaLabel) menu.setAttribute('aria-label', config.ariaLabel);

            const optionButtons = options.map((option, index) => {
                const btn = document.createElement('button');
                btn.type = 'button';
                btn.className = 'ui-dropdown-option';
                btn.id = `${root.id || 'dropdown'}-option-${index}`;
                btn.setAttribute('role', 'option');
                btn.textContent = option.label;
                btn.tabIndex = -1;
                btn.addEventListener('click', event => {
                    event.stopPropagation();
                    chooseOption(index);
                });
                btn.addEventListener('mouseenter', () => {
                    if (isOpen) setHighlight(index);
                });
                menu.appendChild(btn);
                return btn;
            });

            root.appendChild(trigger);
            root.appendChild(menu);

            function renderSelection() {
                const selected = options.find(o => o.value === currentValue) || options[0];
                label.textContent = selected ? selected.label : '';
                optionButtons.forEach((btn, index) => {
                    const active = options[index].value === currentValue;
                    btn.classList.toggle('selected', active);
                    btn.setAttribute('aria-selected', String(active));
                });
            }

            function setHighlight(index) {
                if (!options.length) return;
                highlightIndex = ((index % options.length) + options.length) % options.length;
                optionButtons.forEach((btn, i) => btn.classList.toggle('highlighted', i === highlightIndex));
                trigger.setAttribute('aria-activedescendant', optionButtons[highlightIndex].id);
            }

            function onDocPointerDown(event) {
                if (!root.contains(event.target)) closeMenu(false);
            }

            function openMenu(index) {
                if (isOpen) return;
                customDropdownInstances.forEach(instance => {
                    if (instance !== api) instance.close(false);
                });
                isOpen = true;
                root.classList.add('open');
                trigger.setAttribute('aria-expanded', 'true');
                const selectedIndex = typeof index === 'number' ? index : options.findIndex(o => o.value === currentValue);
                setHighlight(selectedIndex >= 0 ? selectedIndex : 0);
                document.addEventListener('pointerdown', onDocPointerDown, true);
            }

            function closeMenu(returnFocus = false) {
                if (!isOpen) return;
                isOpen = false;
                root.classList.remove('open');
                trigger.setAttribute('aria-expanded', 'false');
                trigger.removeAttribute('aria-activedescendant');
                optionButtons.forEach(btn => btn.classList.remove('highlighted'));
                document.removeEventListener('pointerdown', onDocPointerDown, true);
                if (returnFocus) trigger.focus({ preventScroll: true });
            }

            function chooseOption(index) {
                const option = options[index];
                if (!option) return;
                const changed = option.value !== currentValue;
                currentValue = option.value;
                renderSelection();
                closeMenu(true);
                if (changed && typeof config.onChange === 'function') config.onChange(currentValue);
            }

            trigger.addEventListener('click', () => {
                if (isOpen) closeMenu(false);
                else openMenu();
            });

            trigger.addEventListener('keydown', event => {
                if (!isOpen) {
                    if (event.key === 'ArrowDown' || event.key === 'ArrowUp' || event.key === 'Enter' || event.key === ' ') {
                        event.preventDefault();
                        event.stopPropagation();
                        openMenu();
                    }
                    return;
                }
                if (event.key === 'ArrowDown' || event.key === 'ArrowUp' || event.key === 'Home' || event.key === 'End' ||
                    event.key === 'Enter' || event.key === ' ' || event.key === 'Escape' || event.key === 'Tab') {
                    event.stopPropagation();
                }
                switch (event.key) {
                    case 'ArrowDown':
                        event.preventDefault();
                        setHighlight(highlightIndex + 1);
                        break;
                    case 'ArrowUp':
                        event.preventDefault();
                        setHighlight(highlightIndex - 1);
                        break;
                    case 'Home':
                        event.preventDefault();
                        setHighlight(0);
                        break;
                    case 'End':
                        event.preventDefault();
                        setHighlight(options.length - 1);
                        break;
                    case 'Enter':
                    case ' ':
                        event.preventDefault();
                        chooseOption(highlightIndex);
                        break;
                    case 'Escape':
                        event.preventDefault();
                        closeMenu(true);
                        break;
                    case 'Tab':
                        closeMenu(false);
                        break;
                }
            });

            renderSelection();
            const api = {
                open: openMenu,
                close: closeMenu,
                get value() { return currentValue; },
                set(value) {
                    if (options.some(o => o.value === value)) {
                        currentValue = value;
                        renderSelection();
                    }
                }
            };
            customDropdownInstances.add(api);
            return api;
        }

        const hubGrid = document.getElementById('hubGrid');
        const hubSearchInput = document.getElementById('hubSearch');
        const hubPagination = document.getElementById('hubPagination');
        const hubPageNumbers = document.getElementById('hubPageNumbers');
        const hubPrevPage = document.getElementById('hubPrevPage');
        const hubNextPage = document.getElementById('hubNextPage');

        const hubState = {
            provider: 'scriptblox',
            query: '',
            sort: 'recent',
            page: 1,
            totalPages: 1,
            items: [],
            hasMore: false,
            loading: false,
            loadedOnce: false,
            error: '',
            requestId: 0,
            pageCache: new Map(),
            viewCache: new Map()
        };

        const hubProviderDropdown = createCustomDropdown(document.getElementById('hubProviderDropdown'), {
            ariaLabel: 'Provider',
            value: hubState.provider,
            options: [
                { value: 'scriptblox', label: 'Script Blox' },
                { value: 'robloxscripts', label: 'Roblox Scripts' }
            ],
            onChange: nextProvider => selectHubProvider(nextProvider)
        });
        const hubSortDropdown = createCustomDropdown(document.getElementById('hubSortDropdown'), {
            ariaLabel: 'Sort scripts',
            value: hubState.sort,
            options: [
                { value: 'recent', label: 'Recent' },
                { value: 'popular', label: 'Popular' }
            ],
            onChange: nextSort => {
                if (hubSearchTimer) {
                    clearTimeout(hubSearchTimer);
                    hubSearchTimer = null;
                }
                hubState.sort = nextSort;
                hubState.query = hubSearchInput.value.trim().slice(0, 80);
                loadHubScripts(1);
            }
        });

        function hubCacheGet(map, key) {
            const entry = map.get(key);
            if (!entry) return null;
            if (Date.now() - entry.time > 45000) {
                map.delete(key);
                return null;
            }
            return entry.data;
        }

        function hubCacheSet(map, key, data) {
            if (map.size >= 40) map.delete(map.keys().next().value);
            map.set(key, { time: Date.now(), data });
        }

        function hubViewKey() {
            return `${hubState.provider}|${hubState.query.toLowerCase()}|${hubState.sort}`;
        }

        function saveHubView() {
            if (!hubState.items.length) return;
            hubCacheSet(hubState.viewCache, hubViewKey(), {
                items: hubState.items,
                page: hubState.page,
                totalPages: hubState.totalPages,
                hasMore: hubState.hasMore
            });
        }

        function hubPageTokens() {
            const page = hubState.page;
            const last = Math.max(1, hubState.totalPages);
            const set = new Set([1, last]);
            for (let i = page - 2; i <= page + 2; i++) {
                if (i >= 1 && i <= last) set.add(i);
            }
            const nums = [...set].sort((a, b) => a - b);
            const tokens = [];
            for (let i = 0; i < nums.length; i++) {
                if (i > 0 && nums[i] - nums[i - 1] > 1) tokens.push('ellipsis');
                tokens.push(nums[i]);
            }
            return tokens;
        }

        function updateHubChrome() {
            const hasNext = hubState.hasMore || hubState.page < hubState.totalPages;
            hubPagination.hidden = hubState.items.length === 0 && !hubState.loading;
            hubPrevPage.disabled = hubState.loading || hubState.page <= 1;
            hubNextPage.disabled = hubState.loading || !hasNext;
            hubPageNumbers.textContent = '';
            for (const token of hubPageTokens()) {
                if (token === 'ellipsis') {
                    const span = document.createElement('span');
                    span.className = 'hub-page-ellipsis';
                    span.textContent = '\u2026';
                    hubPageNumbers.appendChild(span);
                } else {
                    const btn = document.createElement('button');
                    btn.type = 'button';
                    btn.className = 'hub-page-btn hub-page-num' + (token === hubState.page ? ' active' : '');
                    btn.textContent = String(token);
                    if (token === hubState.page) btn.setAttribute('aria-current', 'page');
                    btn.disabled = hubState.loading;
                    btn.addEventListener('click', () => {
                        if (!hubState.loading && token !== hubState.page) loadHubScripts(token);
                    });
                    hubPageNumbers.appendChild(btn);
                }
            }
        }

        function showHubMessage(text, withRetry) {
            hubGrid.textContent = '';
            const box = document.createElement('div');
            box.className = 'hub-status-box';
            const label = document.createElement('span');
            label.textContent = text;
            box.appendChild(label);
            if (withRetry) {
                const retry = document.createElement('button');
                retry.type = 'button';
                retry.className = 'hub-action-btn';
                retry.textContent = 'Try again';
                retry.addEventListener('click', () => loadHubScripts(hubState.page || 1, true));
                box.appendChild(retry);
            }
            hubGrid.appendChild(box);
        }

        function buildHubCard(item) {
            const card = document.createElement('div');
            card.className = 'hub-card';

            const media = document.createElement('div');
            media.className = 'hub-card-media';
            const fallback = document.createElement('div');
            fallback.className = 'hub-card-fallback';
            fallback.innerHTML = '{{lucide:cloud}}';
            media.appendChild(fallback);
            if (typeof item.image === 'string' && /^https?:\/\//i.test(item.image)) {
                const img = document.createElement('img');
                img.loading = 'lazy';
                img.decoding = 'async';
                img.referrerPolicy = 'no-referrer';
                img.alt = '';
                img.addEventListener('error', () => img.remove());
                img.src = item.image;
                media.appendChild(img);
            }
            card.appendChild(media);

            const body = document.createElement('div');
            body.className = 'hub-card-body';
            const title = document.createElement('div');
            title.className = 'hub-card-title';
            title.textContent = item.title;
            body.appendChild(title);

            const tags = document.createElement('div');
            tags.className = 'hub-card-tags';
            const addTag = (text, extraClass) => {
                if (!text) return;
                const tag = document.createElement('span');
                tag.className = 'hub-tag' + (extraClass ? ' ' + extraClass : '');
                tag.textContent = text;
                tag.title = text;
                tags.appendChild(tag);
            };
            addTag(item.gameName);
            addTag(item.badge, (item.badge === 'Key' || item.badge === 'Paid') ? 'key' : '');
            addTag(item.viewsText);
            if (tags.children.length) body.appendChild(tags);

            const desc = document.createElement('div');
            desc.className = 'hub-card-desc';
            desc.textContent = item.description || item.gameName || 'Community script';
            body.appendChild(desc);

            const actions = document.createElement('div');
            actions.className = 'hub-card-actions';
            const openBtn = document.createElement('button');
            openBtn.type = 'button';
            openBtn.className = 'hub-card-btn';
            openBtn.textContent = 'Open';
            const execBtn = document.createElement('button');
            execBtn.type = 'button';
            execBtn.className = 'hub-card-btn primary';
            execBtn.textContent = 'Execute';
            openBtn.addEventListener('click', () => handleHubOpen(item, openBtn, execBtn));
            execBtn.addEventListener('click', () => handleHubExecute(item, openBtn, execBtn));
            actions.appendChild(openBtn);
            actions.appendChild(execBtn);
            body.appendChild(actions);

            card.appendChild(body);
            return card;
        }

        function renderHubList() {
            hubGrid.classList.toggle('loading', hubState.loading && hubState.items.length > 0);
            if (!hubState.items.length) {
                if (hubState.loading) showHubMessage('Loading scripts...', false);
                else if (hubState.error) showHubMessage(hubState.error, true);
                else showHubMessage('No scripts found. Try a different search or provider.', false);
                return;
            }
            if (hubState.loading) return;
            hubGrid.textContent = '';
            const fragment = document.createDocumentFragment();
            for (const item of hubState.items) fragment.appendChild(buildHubCard(item));
            hubGrid.appendChild(fragment);
        }

        async function loadHubScripts(page = 1, force = false) {
            if (typeof pywebview === 'undefined' || !pywebview.api) return;
            page = Math.max(1, Math.floor(Number(page) || 1));
            const viewKey = hubViewKey();
            const cached = !force ? hubCacheGet(hubState.pageCache, `${viewKey}|${page}`) : null;
            const reqId = ++hubState.requestId;
            if (cached) {
                hubState.loading = false;
                hubState.error = '';
                hubState.page = cached.page || page;
                hubState.items = cached.items;
                hubState.hasMore = cached.hasMore;
                hubState.totalPages = cached.totalPages || hubState.page;
                hubState.loadedOnce = true;
                updateHubChrome();
                renderHubList();
                hubGrid.scrollTop = 0;
                saveHubView();
                return;
            }
            hubState.loading = true;
            hubState.error = '';
            if (!hubState.items.length) hubState.page = page;
            updateHubChrome();
            renderHubList();
            try {
                const raw = await pywebview.api.FetchHubScripts(hubState.provider, hubState.query, page, hubState.sort);
                const result = typeof raw === 'string' ? JSON.parse(raw) : raw;
                if (reqId !== hubState.requestId) return;
                if (!result || !result.success) throw new Error((result && result.message) || "Couldn't load scripts.");
                const items = Array.isArray(result.items) ? result.items : [];
                const totalPages = Math.max(1, Number(result.totalPages) || (result.hasMore ? page + 1 : page));
                hubCacheSet(hubState.pageCache, `${viewKey}|${page}`, { items, hasMore: !!result.hasMore, totalPages, page: result.page || page });
                hubState.items = items;
                hubState.hasMore = !!result.hasMore;
                hubState.totalPages = totalPages;
                hubState.page = result.page || page;
                hubState.loadedOnce = true;
                hubGrid.scrollTop = 0;
            } catch (error) {
                if (reqId !== hubState.requestId) return;
                hubState.error = String((error && error.message) || "Couldn't load scripts. Check your connection and try again.");
                hubState.items = [];
            } finally {
                if (reqId === hubState.requestId) {
                    hubState.loading = false;
                    updateHubChrome();
                    renderHubList();
                    if (!hubState.error) saveHubView();
                }
            }
        }

        function onHubViewShown() {
            updateHubChrome();
            if (!hubState.loadedOnce && !hubState.loading) loadHubScripts(1);
        }

        function selectHubProvider(nextProvider) {
            if (!nextProvider || nextProvider === hubState.provider) return;
            if (hubSearchTimer) {
                clearTimeout(hubSearchTimer);
                hubSearchTimer = null;
            }
            saveHubView();
            hubState.provider = nextProvider;
            hubState.query = hubSearchInput.value.trim().slice(0, 80);
            hubState.page = 1;
            hubState.totalPages = 1;
            hubState.error = '';
            hubState.items = [];
            hubState.hasMore = false;
            const saved = hubCacheGet(hubState.viewCache, hubViewKey());
            if (saved) {
                hubState.requestId++;
                hubState.loading = false;
                hubState.items = saved.items;
                hubState.page = saved.page;
                hubState.totalPages = saved.totalPages || saved.page;
                hubState.hasMore = saved.hasMore;
                hubState.loadedOnce = true;
                updateHubChrome();
                renderHubList();
            } else {
                hubState.loadedOnce = false;
                loadHubScripts(1);
            }
        }

        let hubSearchTimer = null;

        function submitHubSearch(force = false) {
            const nextQuery = hubSearchInput.value.trim().slice(0, 80);
            if (!force && nextQuery === hubState.query) return;
            hubState.query = nextQuery;
            loadHubScripts(1, force);
        }

        hubPrevPage.addEventListener('click', () => {
            if (!hubState.loading && hubState.page > 1) loadHubScripts(hubState.page - 1);
        });
        hubNextPage.addEventListener('click', () => {
            if (!hubState.loading && (hubState.hasMore || hubState.page < hubState.totalPages)) loadHubScripts(hubState.page + 1);
        });
        hubSearchInput.addEventListener('input', () => {
            if (hubSearchTimer) clearTimeout(hubSearchTimer);
            hubSearchTimer = setTimeout(() => {
                hubSearchTimer = null;
                submitHubSearch(false);
            }, 350);
        });
        hubSearchInput.addEventListener('keydown', event => {
            if (event.key === 'Enter' && !event.isComposing) {
                event.preventDefault();
                if (hubSearchTimer) {
                    clearTimeout(hubSearchTimer);
                    hubSearchTimer = null;
                }
                submitHubSearch(true);
            } else if (event.key === 'Escape') {
                if (hubSearchTimer) {
                    clearTimeout(hubSearchTimer);
                    hubSearchTimer = null;
                }
                hubSearchInput.value = '';
                submitHubSearch(true);
            }
        });

        function getHubScriptContent(item) {
            if (item._content) return Promise.resolve(item._content);
            if (!item._contentPromise) {
                item._contentPromise = pywebview.api.FetchHubScriptSource(item.provider, item.slug, item.loader || '')
                    .then(raw => {
                        const result = typeof raw === 'string' ? JSON.parse(raw) : raw;
                        if (!result || !result.success || !result.content) throw new Error((result && result.message) || "Couldn't load this script.");
                        item._content = String(result.content);
                        return item._content;
                    })
                    .catch(error => {
                        item._contentPromise = null;
                        throw error;
                    });
            }
            return item._contentPromise;
        }

        function hubTabLabel(title) {
            const clean = String(title || '').replace(/[<>:"/\\|?*\x00-\x1f]/g, ' ').replace(/\s+/g, ' ').replace(/^[. ]+|[. ]+$/g, '').slice(0, 34).trim();
            return clean || 'Script';
        }

        async function handleHubOpen(item, openBtn, execBtn) {
            if (openBtn.disabled) return;
            openBtn.disabled = true;
            execBtn.disabled = true;
            openBtn.textContent = 'Opening...';
            try {
                const content = await getHubScriptContent(item);
                setNavigationView(0);
                await editorReady;
                let editorId = createTab(undefined, content, 'scripts', false);
                if (editorId && typeof editorId.then === 'function') editorId = await editorId;
                if (editorId && editorFiles[editorId] && tabElements[editorId]) {
                    const tab = tabElements[editorId];
                    const span = tab.querySelector('span');
                    if (span) {
                        const label = hubTabLabel(item.title);
                        editorFiles[editorId].name = label;
                        span.textContent = label;
                        updateTabUnsaved(editorId);
                    }
                    switchTab(editorId);
                }
            } catch (error) {
                console.error('Error opening hub script:', error);
                notify('error', (error && error.message) || "Couldn't open this script.");
            } finally {
                openBtn.disabled = false;
                execBtn.disabled = false;
                openBtn.textContent = 'Open';
            }
        }

        async function handleHubExecute(item, openBtn, execBtn) {
            if (execBtn.disabled) return;
            openBtn.disabled = true;
            execBtn.disabled = true;
            execBtn.textContent = 'Running...';
            try {
                const content = await getHubScriptContent(item);
                const raw = await pywebview.api.ExecuteScript(content);
                const result = typeof raw === 'string' ? JSON.parse(raw) : raw;
                refreshStatus();
                if (result && result.success) {
                    notify('success', 'Script executed.');
                    fetchWorkspace();
                } else if (!result || typeof result.success === 'undefined') {
                    notify('error', "Couldn't run this script. Check that you're attached and try again.");
                }
            } catch (error) {
                refreshStatus();
                console.error('Error executing hub script:', error);
                notify('error', (error && error.message) || "Couldn't run this script. Check your connection and try again.");
            } finally {
                openBtn.disabled = false;
                execBtn.disabled = false;
                execBtn.textContent = 'Execute';
            }
        }

        updateHubChrome();

        window.addEventListener('pywebviewready', function () {
            pywebview.api.FetchAppVersion().then((version) => {
                versionLabel.textContent = `v${version}`
            })

            pywebview.api.WatchFiles().catch(error => {
                console.error('Error starting file watcher:', error);
                notify('error', "Couldn't watch your files. Restart the app to try again.");
            }).finally(() => {
                fetchScripts();
                fetchWorkspace();
            });
            
            setTimeout(() => pywebview.api.FetchIDEData().then((data) => {
                try {
                    loadAutocompleteData(JSON.parse(data));
                } catch (error) {
                    console.error('Error parsing IDE data:', error);
                }
            }).catch((error) => {
                console.error('Error loading IDE data:', error);
            }), 1500);

            
            setInterval(() => {
                if (document.hidden || !tabsDirty || tabsSaving) return;
                const tabsData = Object.keys(editors).map(editorId => {
                    const editor = editors[editorId];
                    const tab = tabElements[editorId];
                    const tabName = tab ? tab.querySelector('span').textContent : editorId;
                    const fileInfo = editorFiles[editorId] || { name: tabName, root: 'scripts' };
                    return { name: tabName, content: editor.getValue(), root: fileInfo.root,
                        fileName: fileInfo.associated ? fileInfo.name : null };
                });
                tabsSaving = true;
                const revision = tabsRevision;
                pywebview.api.SaveTabs(JSON.stringify(tabsData)).then(() => {
                    if (tabsRevision === revision) tabsDirty = false;
                }).catch(error => {
                    console.error('Error saving tabs:', error);
                }).finally(() => {
                    tabsSaving = false;
                });
            }, 5000);

            Promise.all([pywebview.api.LoadTabs(), editorReady]).then(([tabsJson]) => {
                const response = JSON.parse(tabsJson);
                const tabs = response.tabs;

                if (response.count > 0) {
                    tabs.forEach(tab => {
                        createTab(typeof tab.fileName === 'string' ? tab.fileName : undefined, tab.content, tab.root, tab.saved === true, true);
                    });
                    tabsDirty = false;
                    tabsRevision = 0;
                } else {
                    console.log('No saved tabs to load');
                    createTab();
                }
            }).catch(error => {
                console.log('Error loading tabs:', error);
            }).finally(finishStartup);
            
        });


        document.addEventListener('DOMContentLoaded', function() {
            const clearButton = document.getElementById('clear');
            clearButton.addEventListener('click', function() {
                if (activeEditorId !== null && editors.hasOwnProperty(activeEditorId)) {
                    const activeEditor = editors[activeEditorId];
                    console.log(activeEditor)
                    activeEditor.setValue('');
                }
            });

            if (attachButton) {
                attachButton.addEventListener('click', function() {
                    if (injectionState) {
                        notify("info", "Already attached to Roblox.");
                        return;
                    }

                    injecting = true;
                    setStatus('busy');

                    pywebview.api.InitInject().then(response => {
                        const result = JSON.parse(response);
                        injecting = false;
                        if (result.success) {
                            injectionState = true;
                            setStatus('on');
                        } else {
                            injectionState = false;
                            setStatus('');
                        }
                        notify(result.success ? "success" : "error", result.message);
                    }).catch(error => {
                        injecting = false;
                        injectionState = false;
                        setStatus('');
                        notify("error", "Couldn't attach to Roblox. Restart Roblox and try again.");
                    });
                });
            }
                    
            if (executeButton) {
                executeButton.addEventListener('click', function() {
                    const activeEditor = editors[activeEditorId];
                    pywebview.api.ExecuteScript(activeEditor.getValue()).then(() => {
                        refreshStatus();
                        fetchWorkspace();
                    }).catch(() => {
                        refreshStatus();
                        notify("error", "Couldn't run your script. Restart Roblox and try again.");
                    });
                });
            }

        });

        if (minimize) {
            minimize.addEventListener('click', function() {
                pywebview.api.MinimizeWindow()
            });
        }

        if (closeButton) {
            closeButton.addEventListener('click', function() {
                pywebview.api.CloseWindow()
            });
        }

        /*console-script*/

        const folderAnimations = new WeakMap();

        function toggleFolder(header) {
            const section = header.parentElement;
            const wrapper = section.querySelector('.files-container-wrapper');
            if (!wrapper) return;
            const sections = Array.from(section.parentElement.children);
            const positions = sections.map(item => item.getBoundingClientRect().top);
            sections.forEach(item => {
                const animation = folderAnimations.get(item);
                if (animation) animation.cancel();
            });
            const reveal = folderAnimations.get(wrapper);
            if (reveal) reveal.cancel();

            const collapsed = wrapper.classList.toggle('collapsed');
            wrapper.inert = collapsed;
            header.setAttribute('aria-expanded', String(!collapsed));
            const arrow = header.querySelector('.folder-arrow');
            if (arrow) arrow.classList.toggle('rotated', !collapsed);
            if (reduceMotion || window.matchMedia('(prefers-reduced-motion: reduce)').matches) return;

            const offsets = sections.map((item, index) => positions[index] - item.getBoundingClientRect().top);
            sections.forEach((item, index) => {
                if (Math.abs(offsets[index]) < 0.5) return;
                folderAnimations.set(item, item.animate([
                    { transform: `translateY(${offsets[index]}px)` },
                    { transform: 'translateY(0)' }
                ], { duration: 180, easing: 'cubic-bezier(0.2, 0.8, 0.2, 1)' }));
            });
            if (!collapsed) {
                folderAnimations.set(wrapper, wrapper.animate([
                    { opacity: 0, transform: 'translateY(-4px)', clipPath: 'inset(0 0 100% 0)' },
                    { opacity: 1, transform: 'translateY(0)', clipPath: 'inset(0)' }
                ], { duration: 180, easing: 'cubic-bezier(0.2, 0.8, 0.2, 1)' }));
            }
        }

        folderHeaders.forEach(header => {
            header.setAttribute('aria-expanded', 'true');
            header.addEventListener('click', () => toggleFolder(header));
        });

        let activeNotification = null;
        let notificationDismissTimer = null;
        let notificationRemoveTimer = null;
        const notificationKinds = {
            error: true,
            success: true,
            warning: true,
            info: true
        };

        function notify(type, message) {
            const requested = String(type || 'info').toLowerCase();
            const kind = requested === 'warn' ? 'warning' : (notificationKinds[requested] ? requested : 'info');
            const text = String(message ?? '').trim();
            if (!text) return;
            if (text.includes('detached!')) {
                injectionState = false;
            }

            if (notificationDismissTimer) {
                clearTimeout(notificationDismissTimer);
                notificationDismissTimer = null;
            }
            if (notificationRemoveTimer) {
                clearTimeout(notificationRemoveTimer);
                notificationRemoveTimer = null;
            }
            let notification = activeNotification;
            const entering = !notification || !notification.isConnected || notification.classList.contains('hide');
            if (!notification || !notification.isConnected) {
                notification = document.createElement('div');
                notification.className = 'notification';
                notification.setAttribute('role', 'status');
                notification.setAttribute('aria-live', 'polite');
                notification.setAttribute('aria-atomic', 'true');
                const messageElement = document.createElement('div');
                messageElement.className = 'notification-message';
                const symbol = document.createElement('span');
                symbol.className = 'notice-symbol';
                symbol.setAttribute('aria-hidden', 'true');
                notification.append(symbol, messageElement);
                document.body.appendChild(notification);
                activeNotification = notification;
            }
            const messageElement = notification.querySelector('.notification-message');
            if (messageElement.textContent !== text) messageElement.textContent = text;
            Object.keys(notificationKinds).forEach(value => notification.classList.remove(value));
            notification.classList.add(kind);
            notification.querySelector('.notice-symbol').replaceChildren(menuIcon(kind));
            notification.setAttribute('aria-label', kind);
            if (entering) {
                notification.classList.remove('hide');
                notification.classList.add('show');
            }
            const hold = Math.min(7000, Math.max({ success: 2200, info: 3400, warning: 4200, error: 4800 }[kind], text.length * 40));
            notificationDismissTimer = setTimeout(() => {
                notificationDismissTimer = null;
                if (activeNotification !== notification) return;
                notification.classList.remove('show');
                notification.classList.add('hide');
                notificationRemoveTimer = setTimeout(() => {
                    notificationRemoveTimer = null;
                    if (activeNotification !== notification) return;
                    notification.remove();
                    activeNotification = null;
                }, 140);
            }, hold);
        }

        function setAnimDuration(speed) {
            reduceMotion = speed !== 'restore';
            document.documentElement.classList.toggle('reduce-motion', reduceMotion);
            settingsBackground.classList.toggle('reduce-motion', reduceMotion);
            refreshSeason();
            const skipUrls = [
                'https://fonts.googleapis.com/css',
                'https://cdnjs.cloudflare.com',
                '/monaco/'
            ];

            for (let i = 0; i < document.styleSheets.length; i++) {
                const sheet = document.styleSheets[i];

                if (sheet.href && skipUrls.some(url => sheet.href.startsWith(url) || sheet.href.includes(url))) {
                    console.log("Skipping:", sheet.href);
                    continue;
                }

                try {
                    const rules = sheet.cssRules || sheet.rules;
                    for (let j = 0; j < rules.length; j++) {
                        const rule = rules[j];
                        if (rule.type === CSSRule.STYLE_RULE) {
                            const ruleSelector = rule.selectorText;

                            if (rule.style.animationName !== '') {
                                if (!orgDuration[ruleSelector]) {
                                    orgDuration[ruleSelector] = {
                                        animation: rule.style.animationDuration,
                                        transition: rule.style.transitionDuration
                                    };
                                }
                                rule.style.animationDuration = speed === "restore" ? orgDuration[ruleSelector].animation : speed;
                            }

                            if (rule.style.transitionDuration !== '') {
                                if (!orgDuration[ruleSelector]) {
                                    orgDuration[ruleSelector] = {
                                        animation: rule.style.animationDuration,
                                        transition: rule.style.transitionDuration
                                    };
                                }
                                rule.style.transitionDuration = speed === "restore" ? orgDuration[ruleSelector].transition : speed;
                            }
                        }
                    }
                } catch (e) {
                    console.error(sheet.href);
                    continue;
                }
            }
        }

        // Separate from resettable preferences so Reset cannot uncover a shared script.
        const blurSetting = document.getElementById('blurScript');
        const quickBlur = document.getElementById('quickBlur');
        const privacyLines = document.createElement('div');
        privacyLines.className = 'privacy-lines';
        privacyLines.setAttribute('aria-hidden', 'true');
        for (const width of [38, 58, 25, 46, 12, 0, 53, 23, 41, 16, 0, 48, 31, 58, 19, 0, 40, 22]) {
            const line = document.createElement('i');
            line.style.width = width + '%';
            privacyLines.appendChild(line);
        }
        editorContainer.appendChild(privacyLines);
        function showPrivacyState(hidden) {
            document.documentElement.classList.toggle('script-hidden', hidden);
            editorContainer.inert = hidden;
            setToggleVisual(blurSetting, hidden);
            quickBlur.setAttribute('aria-pressed', String(hidden));
            const action = hidden ? 'Show script' : 'Blur script';
            quickBlur.querySelector('span > span').textContent = action;
            quickBlur.title = action;
        }
        showPrivacyState(document.documentElement.classList.contains('script-hidden'));
        async function toggleScriptBlur() {
            const hide = !editorContainer.inert;
            showPrivacyState(hide);
            blurSetting.disabled = quickBlur.disabled = true;
            try {
                await window.pywebview.api.SetScriptBlur(hide);
            } catch (error) {
                notify('warning', 'Blur preference only changed for this session. Check it before sharing after restart.');
            } finally {
                blurSetting.disabled = quickBlur.disabled = false;
            }
        }
        blurSetting.addEventListener('click', toggleScriptBlur);
        quickBlur.addEventListener('click', toggleScriptBlur);

        function applyEditorSetting(key, enabled) {
            if (key === 'luaSuggestions') editorSuggestionsEnabled = enabled;
            if (!sharedEditor) return;
            switch (key) {
                case 'luaSuggestions':
                    sharedEditor.updateOptions({
                        quickSuggestions: enabled,
                        suggestOnTriggerCharacters: enabled,
                        wordBasedSuggestions: enabled,
                        acceptSuggestionOnEnter: enabled ? 'on' : 'off',
                        tabCompletion: enabled ? 'on' : 'off'
                    });
                    break;
                case 'minimap':
                    sharedEditor.updateOptions({ minimap: { enabled, showSlider: 'always' } });
                    break;
                case 'smoothCursor':
                    sharedEditor.updateOptions({ cursorSmoothCaretAnimation: enabled });
                    break;
                case 'smoothScroll':
                    sharedEditor.updateOptions({ smoothScrolling: enabled });
                    break;
            }
        }

        settingsType2Buttons.forEach(button => {
            button.type = 'button';
            const settingKey = button.getAttribute('data-setting');
            setToggleVisual(button, settingKey ? editorSettingDefaults[settingKey] : false);
            button.addEventListener('click', function() {
                const nextState = button.getAttribute('data-enabled') !== 'true';
                setToggleVisual(button, nextState);
                if (settingKey) {
                    applyEditorSetting(settingKey, nextState);
                    return;
                }
                switch (button.getAttribute('data-action')) {
                    case 'topMost':
                        pywebview.api.topMost(nextState ? 'enable' : 'disable');
                        break;
                    case 'lockSize':
                        toggleWindowResize(nextState);
                        break;
                    case 'reduceAnimations':
                        setAnimDuration(nextState ? '0.001s' : 'restore');
                        break;
                    case 'console':
                        window.setConsoleVisible(nextState, true);
                        break;
                }
            });
        });

        if (fontSizeSlider) {
            fontSizeSlider.addEventListener('input', () => {
                fontSizeSlider.dataset.custom = 'true';
                const size = Math.min(28, Math.max(10, Number(fontSizeSlider.value) || editorSettingDefaults.fontSize));
                const valueLabel = fontSizeSlider.parentElement.querySelector('.slider-value');
                if (valueLabel) valueLabel.textContent = `${size}px`;
                if (sharedEditor) sharedEditor.updateOptions({ fontSize: size });
            });
        }

        if (resetEditorSettingsButton) {
            resetEditorSettingsButton.addEventListener('click', () => {
                settingsType2Buttons.forEach(button => {
                    const settingKey = button.getAttribute('data-setting');
                    setToggleVisual(button, settingKey ? editorSettingDefaults[settingKey] : false);
                    if (settingKey) applyEditorSetting(settingKey, editorSettingDefaults[settingKey]);
                });
                if (!originalUI) {
                    resetSeasonSettings();
                    selectSeason(previewSeason);
                    saveSeasonSettings();
                }
                pywebview.api.topMost('disable');
                toggleWindowResize(false);
                setAnimDuration('restore');
                window.setConsoleVisible(false, true);
                if (fontSizeSlider) {
                    delete fontSizeSlider.dataset.custom;
                    fontSizeSlider.value = String(editorSettingDefaults.fontSize);
                    const valueLabel = fontSizeSlider.parentElement.querySelector('.slider-value');
                    if (valueLabel) valueLabel.textContent = `${editorSettingDefaults.fontSize}px`;
                    if (sharedEditor) sharedEditor.updateOptions({ fontSize: editorSettingDefaults.fontSize });
                }
                notify('info', 'Window and editor preferences reset.');
            });
        }

        function layoutActiveEditor() {
            if (!sharedEditor || document.hidden || activeNavigationView !== 0) return;
            const width = editorContainer.clientWidth;
            const height = editorContainer.clientHeight;
            if (!width || !height || (width === editorWidth && height === editorHeight)) return;
            editorWidth = width;
            editorHeight = height;
            sharedEditor.layout({ width, height });
        }

        const editorResizeObserver = new ResizeObserver(() => {
            if (windowResizeFrame) return;
            windowResizeFrame = requestAnimationFrame(() => {
                windowResizeFrame = null;
                layoutActiveEditor();
            });
        });
        editorResizeObserver.observe(editorContainer);
        window.addEventListener('beforeunload', () => {
            if (activeFileConfirmation) activeFileConfirmation.cancel();
            if (notificationDismissTimer) clearTimeout(notificationDismissTimer);
            if (notificationRemoveTimer) clearTimeout(notificationRemoveTimer);
            editorResizeObserver.disconnect();
            if (windowResizeFrame) cancelAnimationFrame(windowResizeFrame);
            if (sharedEditor) {
                sharedEditor.setModel(null);
                sharedEditor.dispose();
            }
            Object.keys(editors).forEach(id => {
                if (editorSubscriptions[id]) editorSubscriptions[id].dispose();
                editors[id].dispose();
            });
        });
        document.addEventListener('visibilitychange', () => {
            if (!document.hidden) {
                layoutActiveEditor();
                flushFileChanges();
            }
        });

        window.addEventListener('resize', function() {
            if (windowResizeFrame) return;
            windowResizeFrame = requestAnimationFrame(() => {
                windowResizeFrame = null;
                layoutActiveEditor();
            });
        });

        const maximizeButton = document.getElementById('maximize');
        function setWindowMaximized(maximized) {
            document.documentElement.classList.toggle('maximized', maximized);
            maximizeButton.title = maximized ? 'Restore' : 'Maximize';
            maximizeButton.setAttribute('aria-label', maximizeButton.title);
        }

        function toggleMaximize() {
            window.pywebview?.api.ToggleMaximize();
        }
        maximizeButton.addEventListener('click', toggleMaximize);

        function isTitleBar(event) {
            return event.button === 0 && !activeFileConfirmation &&
                !event.target.closest('.window-controls, .top-navigation, button, input, textarea, select, a, [role="button"]');
        }
        dragRegion.addEventListener('dblclick', event => {
            if (isTitleBar(event)) toggleMaximize();
        });

        // Let clicks reach WebKit before handing a real drag to the window manager.
        let dragOrigin = null;
        dragRegion.addEventListener('mousedown', event => {
            if (!isTitleBar(event)) return;
            event.preventDefault();
            dragOrigin = { x: event.screenX, y: event.screenY };
        });
        window.addEventListener('mousemove', event => {
            if (!dragOrigin) return;
            if (!(event.buttons & 1)) {
                dragOrigin = null;
                return;
            }
            if (Math.hypot(event.screenX - dragOrigin.x, event.screenY - dragOrigin.y) < 4) return;
            dragOrigin = null;
            window.pywebview?.api.startDrag();
        });
        window.addEventListener('mouseup', () => { dragOrigin = null; });
        window.addEventListener('blur', () => { dragOrigin = null; });
        dragRegion.addEventListener('dragstart', event => event.preventDefault());

        handles.forEach(handle => {
            document.getElementById(`${handle}-handle`).addEventListener('mousedown', function(event) {
                if (event.which === 1 && !resizeState) {
                    event.preventDefault();
                    event.stopPropagation();
                    window.pywebview.api.startResize(handle);
                }
            });
        });

        const filesToggle = document.getElementById('filesToggle');
        const switchLayout = document.getElementById('switchLayout');
        const layoutWidths = new Map();
        function displayLayout(original) {
            layoutWidths.set(originalUI, leftContainer.style.width);
            originalUI = original;
            selectStyles(original);
            leftContainer.style.width = layoutWidths.get(original) || '';
            leftContainer.hidden = !original && filesToggle.getAttribute('aria-expanded') !== 'true';
            const actions = document.querySelector('.action-buttons');
            const indicator = statusDiv.parentElement;
            editorSettingDefaults.fontSize = original ? 14 : 13;
            if (!fontSizeSlider.dataset.custom) {
                fontSizeSlider.value = editorSettingDefaults.fontSize;
                fontSizeSlider.nextElementSibling.textContent = fontSizeSlider.value + 'px';
                sharedEditor?.updateOptions({fontSize: editorSettingDefaults.fontSize});
            }
            const tabBar = document.querySelector('.tabs-wrapper');
            actions.prepend(executeButton);
            if (original) {
                document.querySelector('.actions').prepend(actions);
                tabBar.prepend(filesToggle);
                document.querySelector('.status-holder').append(attachButton, indicator);
            } else {
                tabBar.before(actions);
                actions.append(filesToggle, consoleButton);
                versionLabel.after(indicator);
                dragRegion.querySelector('.window-controls').before(attachButton);
            }
            document.querySelector('.left-drag-bar h2').textContent = original ? 'BETTER INCOGNITO' : 'BetterIncognito';
            document.getElementById('windowPanel').hidden = false;
            document.getElementById('editorPanel').hidden = !original;
            themePanel.hidden = true;
            effectsPanel.hidden = true;
            refreshSeason();
            resetEditorSettingsButton.hidden = false;
            document.querySelectorAll('.settings-rail nav button').forEach((button, i) =>
                button.setAttribute('aria-pressed', String(i === 0)));
            switchLayout.textContent = original ? 'Use New UI' : 'Use Old UI';
            switchLayout.title = switchLayout.textContent;
            document.querySelector('.settings-page').scrollTop = 0;
            setStatus(statusDiv.classList.contains('on') ? 'on' : statusDiv.classList.contains('busy') ? 'busy' : '');
            updateEditorTheme();
            layoutActiveEditor();
        }
        displayLayout(originalUI);
        layoutPicker.addEventListener('click', async event => {
            const choice = event.target.closest('button[data-layout]');
            if (!choice || layoutPicker.inert) return;
            const original = choice.dataset.layout === 'old';
            layoutPicker.inert = true;
            try {
                await window.pywebview.api.SetOriginalUI(original);
                displayLayout(original);
                layoutPicker.hidden = true;
                refreshSeason();
                document.body.classList.remove('choosing');
                mainBackground.inert = false;
                sharedEditor?.focus();
            } catch (error) {
                document.getElementById('layoutError').textContent = 'Could not save your choice. Please try again.';
            } finally {
                layoutPicker.inert = false;
            }
        });
        switchLayout.addEventListener('click', async () => {
            const next = !originalUI;
            switchLayout.disabled = true;
            try {
                await window.pywebview.api.SetOriginalUI(next);
                displayLayout(next);
                notify('success', next ? 'Old UI selected.' : 'New UI selected.');
            } catch (error) {
                notify('error', 'Could not switch the interface. Please try again.');
            } finally {
                switchLayout.disabled = false;
            }
        });
        filesToggle.addEventListener('click', () => {
            leftContainer.hidden = !leftContainer.hidden;
            filesToggle.setAttribute('aria-expanded', String(!leftContainer.hidden));
            layoutActiveEditor();
        });

        function applySidebarResize() {
            sidebarResizeFrame = null;
            const width = Math.max(170, Math.min(sidebarResizeX - sidebarLeft, mainBackground.clientWidth * .4));
            leftContainer.style.width = width + 'px';
        }

        function initResize(e) {
            sidebarLeft = leftContainer.getBoundingClientRect().left;
            sidebarResizeX = e.clientX;
            window.addEventListener('mousemove', startResizing, false);
            window.addEventListener('mouseup', stopResizing, false);
        }

        function startResizing(e) {
            sidebarResizeX = e.clientX;
            if (!sidebarResizeFrame) sidebarResizeFrame = requestAnimationFrame(applySidebarResize);
        }

        function stopResizing(e) {
            window.removeEventListener('mousemove', startResizing, false);
            window.removeEventListener('mouseup', stopResizing, false);
            if (sidebarResizeFrame) {
                cancelAnimationFrame(sidebarResizeFrame);
                sidebarResizeFrame = null;
                sidebarResizeX = e.clientX;
                applySidebarResize();
            }
        }

        resizeHandle.addEventListener('mousedown', initResize, false);
    </script>
</body>
</html>


"""


# pywebview loads an HTML string, so local previews need inline URLs.
def _embed_previews(html):
    from base64 import b64encode
    from pathlib import Path

    for layout in ("old", "new"):
        image = Path(__file__).with_name("previews") / f"{layout}-ui.png"
        data = b64encode(image.read_bytes()).decode("ascii")
        html = html.replace(f"__{layout.upper()}_PREVIEW__", "data:image/png;base64," + data)
    return html


content = _embed_previews(content).replace("<!--console-panel-->", consoleHTML.content)
content = content.replace("/*console-styles*/", consoleHTML.styles).replace("/*console-script*/", consoleHTML.script)
content = lucide_icons.embed(content)
