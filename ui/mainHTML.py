content=r"""

<!DOCTYPE html>
<html lang="en">
<head>
    <link rel="preconnect" href="https://fonts.googleapis.com">
    <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
    <link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;600;700&display=swap" rel="stylesheet">
    <meta charset="UTF-8">
    <title>BetterIncognito V3 BETA</title>
    <style>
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

        body * {
            transition: width 0.14s ease, height 0.3s ease;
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
            background-color: #282828;
            width: 300px;
            height: 98%;
            margin-top: 32px;
            border-right: 1px solid #454545;
            transition: none;
        }

        .top-left-container {
            margin-top: -10px;
            padding: 3px 20px
        }

        .info-container {
            display: flex;
            align-items: center;
        }

        .info-container > svg {
            margin-top: 7px;
            margin-right: 14px;
            width: 35px;
            height: 35px;
        }

        .info-text > h2 {
            font-size: 16px;
            margin-bottom: 0;
            margin-top: 12px;
        }

        .info-text > span {
            color: #a8a8a8;
            font-size: 12px;
        }
        .spacer {
            flex-grow: 1;
        }

        .filesystem-buttons {
            display: flex;
            background-color: #303030;
            border-radius: 7px;
            margin-top: 15px;
            padding: 9px 13px;
            box-shadow: inset 0 1px 2px 0 rgba(255, 255, 255, 0.08);
        }

        .filesystem-buttons > svg {
            width: 18px;
            height: 18px;
            margin-right: 10px;
            cursor: pointer;
        }

        .undo-buttons {
            display: flex;
            margin-left: 50px;
            gap: 20px;
        }

        .undo-buttons > svg {
            width: 18px;
            height: 18px;
            cursor: pointer;
        }

        .bottom-left-container {
            margin-top: 10px;
            font-weight: 500;
        }

        .folder-header {
            display: flex;
            position: relative;
            align-items: center;
            padding: 10px 29px;
            font-size: 13px;
            gap: 10px;

        }

        .folder-header > svg {
            width: 15px;
            height: 15px;
        }

        .folder-arrow {
            position: absolute;
            right: 30px;
        }
        .collapse-icon, .expland-icon {
            margin-left: auto;
            cursor: pointer;
        }

        .files-container-wrapper {
            position: relative;
            max-height: 250px;
            overflow: hidden;
            overflow-y: scroll;
            padding-bottom: 5px;
            transition: max-height 0.3s ease-in-out;
        }

        .files-container {
            margin-top: 5px;
            overflow-y: scroll;
            overflow-x: hidden;
        }

        .file-wrapper {
            padding-left: 40px;
            width: 100%;
        }

        .file-wrapper:hover {
            background-color: #303030;
        }

        .file {
            display: flex;
            align-items: center;
            width: 100%;
            padding: 9px 4px;
            font-size: 12px;
            cursor: pointer;
        }

        .file > svg {
            width: 15px;
            height: 15px;
            margin-right: 7px;
        }

        .main-container {
            padding: 13px;
            flex-grow: 1;
            overflow: hidden;
            margin-top: 25px;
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

        .action-buttons > div {
            display: flex;
            align-items: center;
            background-color: #303030;
            border-radius: 6px;
            padding: 10px;
            width: 20px;
            height: 20px;
            cursor: pointer;
            box-shadow: inset 0 1px 2px 0 rgba(255, 255, 255, 0.08);
            overflow: hidden;
            white-space: nowrap;
            transition: width 0.2s ease-in-out;
        }

        .action-buttons > div > span {
            visibility: hidden;
            opacity: 0;
            transition: visibility 0s, opacity 0.5s ease;
            padding-left: 6px;
            font-weight: 600;
        }

        .action-buttons > div:hover > span {
            visibility: visible;
            opacity: 1;
        }

        .action-buttons > div > svg {
            width: 20px;
            height: 20px;
        }

        .action-buttons > div:hover {
            background-color: #363636;
            width: 93px;
        }

        .tabs-wrapper, .tabs-gradient-wrapper {
            display: flex;
            align-items: center;
            position: relative;
            justify-content: space-between;
            width: 100%;
            max-width: 100%;
            height: auto;
            overflow: hidden;
        }

        .tabs-gradient-wrapper::after {
            content: '';
            position: absolute;
            top: 0;
            left: 0;
            right: 0;
            bottom: 0;
            background: linear-gradient(to right, #242424 -20px, rgba(0, 0, 0, 0) 40px, rgba(0, 0, 0, 0) calc(100% - 80px), #242424);
            pointer-events: none;
        }
        .tabs-container {
            display: flex;
            width: calc(100% - 10px); 
            align-items: center;
            gap: 6px;
            margin-top: 8px;
            overflow-y: hidden;
            overflow-x: scroll;
            position: relative;
        }

        .tab {
            display: flex;
            align-items: center;
            background-color: #303030;
            padding: 10px;
            border-radius: 7px;
            gap: 4px;
            font-size: 12px;
            font-weight: 600;
            white-space: nowrap;
            justify-content: space-between;
            box-shadow: inset 0 1px 2px 0 rgba(255, 255, 255, 0.08);
            animation: fadeInSlideUp 0.2s ease;
        }

        .tab > svg {
            width: 16px;
            height: 16px;
            flex: none;
        }

        .tab > svg.close-tab {
            margin-left: auto;
            width: 12px;
            height: 12px;
            cursor: pointer;
        }

        .tab:hover {
            background-color: #363636;
        }
        .tab.active {
            border: 1px solid #ffffff;
            background-color: #3b3b3b;
        }

        .editor-container {
            overflow: hidden;
            border-radius: 10px;
            border: 1px solid rgb(65, 63, 63);
            margin-top: 10px;
            height: 100%;
            max-height: calc(100% - 106px);
            width: 100%;
        }

        #newTab {
            padding: 12px;
            background-color: #303030;
            border-radius: 7px;
            cursor: pointer;
            width: 17px;
            height: 17px;
            margin-top: 5px;
            box-shadow: inset 0 1px 2px 0 rgba(255, 255, 255, 0.08);
        }

        #newTab:hover {
            background-color: #363636;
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
        }

        .drag-icon {
            width: 14px;
            height: 14px;
            margin-left: 10px;
        }

        .left-drag-bar {
            display: flex;
            align-items: center;
            gap: 8px;
            font-size: 8px;
        }

        .left-drag-bar > span {
            font-size: 9px;
        }
        .top-island {
            display: flex;
            align-items: center;
            gap: 7px;
            justify-content: center;
            flex-grow: 1;
        }
        .icon-container {
            align-items: center;
            border-radius: 6px;
            padding: 5px;
            width: 15px;
            height: 15px;
            cursor: pointer;
            overflow: hidden;
            white-space: nowrap;
            position: relative;
            transition: all 0.3s ease;
        }

        .icon-container > svg {
            width: 15px;
            height: 15px;
            position: absolute;
            top: 50%;
            left: 50%;
            transform: translate(-50%, -50%);
            transition: width 0.3s ease;
        }

        .icon-container:hover svg {
            width: 17px;
            height: 17px;
            transform-origin: center;
        }

        .underline {
            position: absolute;
            bottom: 0;
            height: 2px;
            background-color: white;
            width: 16px;
            transition: left 0.3s ease, width 0.3s ease;
        }

        .buttons {
            display: flex;
            align-items: center;
            gap: 1px;
            width: 80px;
            height: 100%;
        }
        
        #close > svg, #minimize > svg {
            width: 12px;
            height: 12px;
            margin: 0 5px;
            background-color: transparent;
            color: white;
            border: none;
            cursor: pointer;
        }

        #close, #minimize {
            display: flex;
            justify-content: center;
            align-items: center;
            height: 100%;
            width: 80px;
        }

        #close:hover, #minimize:hover {
            background-color: #3a3a3a;
            color: white;
        }

        #attach > svg {
            width: 20px;
            height: 20px;
        }

        .status-holder {
            display: flex;
            align-items: center;
            justify-content: space-between;
            gap: 4px;
        }

        .action-buttons > div {
            cursor: pointer;
        }   

        .status-holder > div:first-child, .action-buttons > div {
            background-color: #303030;
            border-radius: 6px;
            padding: 10px;
            width: 20px;
            height: 20px;
            box-shadow: inset 0 1px 2px 0 rgba(255, 255, 255, 0.08);
        }

        .status-holder > div:first-child:hover, .action-buttons > div:hover {
            background-color: #363636;
        }

        .status-holder > div:first-child {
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
            min-width: 76px;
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
            border: 1px solid #585858;
            color: white;
            border: 4px;
            background-color: #414141;;
        }

        .notification {
            position: fixed;
            z-index: 9999999999999;
            bottom: -100px;
            left: 50%;
            transform: translateX(-50%) scale(0);
            background-color: #303030;
            color: #e2e2e2;
            padding: 20px 30px;
            border-radius: 50%;
            box-shadow: 0 2px 10px rgba(0,0,0,0.2);
            box-shadow: inset 0 1px 2px 0 rgba(255, 255, 255, 0.08);
            transition: all 0.2s ease;
            width: 0;
            height: 0;
            overflow: hidden;
            text-align: center;
        }

        .notification-title {
            color: #ffffff;
            font-size: 14px;
            margin-bottom: 5px;
            font-weight: bold;
            opacity: 0;
            transform: translateY(-10px);
            transition: opacity 0.3s ease, transform 0.3s ease;
            transition-delay: 0.8s;
        }

        .notification-message {
            color: #d9d9d9;
            font-size: 12px;
            opacity: 0;
            transform: translateY(-10px);
            transition: opacity 0.3s ease, transform 0.3s ease;
            transition-delay: 0.95s;
        }

        .notification.show .notification-title, .notification.show .notification-message {
            opacity: 1;
            transform: translateY(0);
        }

        .notification.show {
            animation: showNotification 0.8s forwards;
        }

        .notification.hide .notification-title,
        .notification.hide .notification-message {
            opacity: 0;
            transform: translateY(-10px);
            transition: opacity 0.3s ease, transform 0.3s ease;
        }
        .loading {
            background: orange;
            animation: pulse 1.5s infinite ease-in-out;
        }

        .files-container-wrapper.collapsed {
            max-height: 0;
        }

        .collapse-icon {
            transition: transform 0.3s ease-in-out;
        }

        .rotated {
            transform: rotate(180deg);
        }

        @keyframes pulse {
            0%, 100% {
                box-shadow: 0 0 0 0 rgba(255, 165, 0, 0.4);
            }
            50% {
                box-shadow: 0 0 0 10px rgba(255, 165, 0, 0);
            }
        }

        @keyframes showNotification {
            0% {
                bottom: 10px;
                width: 0;
                height: 0;
                border-radius: 50%;
                transform: translateX(-50%) scale(0);
            }
            50% {
                bottom: 20px;
                width: 30px;
                height: 30px;
                border-radius: 50%;
                transform: translateX(-50%) scale(1);
            }
            100% {
                bottom: 30px;
                width: 300px;
                height: auto;
                border-radius: 9px;
                transform: translateX(-50%) scale(1);
            }
        }
        @keyframes hideNotification {
            0% {
                bottom: 30px;
                width: 300px;
                height: auto;
                border-radius: 9px;
                transform: translateX(-50%) scale(1);
            }
            50% {
                bottom: 20px;
                width: 30px;
                height: 30px;
                border-radius: 50%;
                transform: translateX(-50%) scale(1);
            }
            100% {
                bottom: -100px;
                width: 0;
                height: 0;
                border-radius: 50%;
                transform: translateX(-50%) scale(0);
            }
        }
        @keyframes slideFadeIn {
            from {
                transform: translate(-50%, -50%) translateY(20px) translateZ(0);
            }
            to {
                transform: translate(-50%, -50%) translateY(0) translateZ(0);
            }
        }

        @keyframes slideFadeOut {
            from {
                transform: translate(-50%, -50%) translateY(0) translateZ(0);
            }
            to {
                transform: translate(-50%, -50%) translateY(20px) translateZ(0);
            }
        }

        @keyframes lightScan {
            0%, 100% { background-position: -100% 0; }
            50% { background-position: 100% 0; }
        }


        @keyframes fadeInSlideUp {
            from {
                opacity: 0;
                transform: translateY(-20px);
            }
            to {
                opacity: 1;
                transform: translateY(0);
            }
        }

        svg.lucide {
            flex: none;
            display: inline-block;
            vertical-align: middle;
        }

        .loadingFade {
            border-radius: 8px;
            background: linear-gradient(to right, #242424 10%, #2d2d2d 50%, #242424 90%);
            background-size: 200% 100%;
            animation: lightScan 2s infinite;
            color: transparent;
        }

        .loadingFade > :not(svg) {
            visibility: hidden;
        }

        .main-background {
            display: flex;
            flex-grow: 1;
            overflow: hidden;
        }

        .settings-background {
            display: none;
            margin-top: 30px;
            width: 100%;
            height: 100%;
            background-color: #242424;
            -webkit-font-smoothing: antialiased;
            -moz-osx-font-smoothing: grayscale; 
            transition: opacity 0.3s ease, transform 0.3s ease;
        }
        
        .settings-container {
            display: flex;
            height: 100%;
            width: 100%;
        }

        .settings-left {
            display: flex;
            flex-direction: column;
            gap: 6px;
            flex: 0 0 200px;
            padding: 17px;
            
        }

        .settings-category {
            display: flex;
            align-items: center;
            gap: 8px;
            background-color: #2c2c2c;
            border-radius: 7px;
            padding: 10px 10px;
            width: 200px;
            border: 1px solid #413f3f;
            cursor: pointer;
            color: #c0c0c0;
        }

        .settings-category:hover {
            background-color: #333333;
            border: 1px solid #525252;
            color: #cecece;
        }

        .settings-category > span {
            font-size: 14px;
        }

        .settings-category > svg {
            width: 17px;
            height: 17px;
        }

        .settings-category.active {
            border: 1px solid #616161;
            background-color: #3a3a3a;
            color: #ffffff;
        }

        #settings-close {
            cursor: pointer;
        }

        .settings-main-wrapper {
            position: relative;
            height: 100%;
            width: 100%;
            max-height: calc(100% - 96px);
            margin-top: 17px;
            margin-right: 17px;
            border-radius: 7px;
            overflow: hidden;
            border: 1px solid #413f3f;
            padding-bottom: 20px;
        }

        .settings-main {
            display: flex;
            flex-direction: column;
            gap: 14px;
            flex: 1;
            background-color: #2c2c2c;
            padding: 17px;
            height: 100%;
            overflow: hidden;
            overflow-y: scroll;
        }

        .gradient-overlay {
            position: absolute;
            left: 0;
            right: 0;
            bottom: 0;
            height: 100%;
            background: linear-gradient(to bottom, #2c2c2c -1%, transparent 5%, transparent 95%, #2c2c2c 100%);
            pointer-events: none;
        }

        .settings-main::-webkit-scrollbar-thumb {
            background-color: #424242;
        }

        .setting-header {
            display: flex;
            gap: 6px;
            margin-left: -2px;
            background-color: #424242;
            border: 1px solid #6d6d6d;
            border-radius: 5px;
            width: 100%;
            max-width: calc(100% - 20px);
            height: 20px;
            padding: 5px 10px;
            align-items: center;
        }

        .setting-header > svg {
            width: 14px;
            height: 14px;
        }
        
        .setting-header > span {
            font-size: 13px;
        }


        .setting-option {
            display: flex;
            align-items: center;
            justify-content: space-between;
        }

        .setting-option-info {
            display: flex;
            flex-direction: column;
        }

        .settings-title {
            display: block;
            font-size: 13px;
            font-weight: 400;
            color: #cecece;
        }

        .settings-description {
            display: block;
            font-size: 9px;
            font-weight: 500;
            color: #8b8888;
            margin-top: 3px;
        }

        .settings-option-button-1 {
            display: flex;
            align-items: center;
            height: 25px;
            border-radius: 4px;
            padding: 12px;
            color: #d8d8d8;
            font-weight: 500;
            font-size: 11px;
            background-color: #424242;
            border: 1px solid #6d6d6d;
            cursor: pointer;
        }

        .settings-option-button-2 {
            width: 25px;
            height: 25px;
            border-radius: 4px;
            background-color: #424242;
            border: 1px solid #6d6d6d;
            cursor: pointer;
        }

        .settings-option-slider {
            display: flex;
            align-items: center;
            gap: 10px;
        }

        .settings-option-button-3 {
            -webkit-appearance: none;
            width: 60px;
            height: 5px;
            background: #424242;
            outline: none;
            opacity: 0.7;
            -webkit-transition: .2s;
            transition: opacity .2s;
            cursor: pointer;
            border-radius: 4px;
        }

        .settings-option-button-3::-webkit-slider-thumb {
            -webkit-appearance: none;
            appearance: none;
            width: 10px;
            height: 10px;
            border-radius: 50%;
            background: #6d6d6d;
            cursor: pointer;
        }

        .slider-value {
            color: #d8d8d8;
            font-weight: 500;
            font-size: 11px;
        }

        .settings-option-button-1:hover, .settings-option-button-2:hover {
            background-color: #4e4e4e;
            border: 1px solid #7a7a7a;
        }

        .settings-option-button-3::-webkit-slider-thumb:hover {
            background-color: #8a8a8a;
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
    </style>
</head>
<body>
    <div id="top-left-handle" class="handle"></div>
    <div id="top-right-handle" class="handle"></div>
    <div id="bottom-left-handle" class="handle"></div>
    <div id="bottom-right-handle" class="handle"></div>
    <div id="left-handle" class="handle"></div>
    <div id="right-handle" class="handle"></div>
    <div id="top-handle" class="handle"></div>
    <div id="bottom-handle" class="handle"></div>
    <div class="drag pywebview-drag-region">
        <div class="left-drag-bar">
            <svg class="lucide lucide-zap drag-icon" xmlns="http://www.w3.org/2000/svg" width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" draggable="false"><path d="M15.914 4a1.5 1.5 0 0 0-2.474-1.561l-9 9A1.5 1.5 0 0 0 5.5 14h4.002a.5.5 0 0 1 .471.666L8.086 20a1.5 1.5 0 0 0 2.475 1.56l9-9A1.5 1.5 0 0 0 18.5 10h-3.997a.5.5 0 0 1-.472-.667z"/></svg>
            <h2>BETTER INCOGNITO</h2>
            <div class="seperator"></div>
            <span> v3</span>
        </div>
        <div class="top-island">
            <div class="loadingFade icon-container"><svg class="lucide lucide-code-xml" xmlns="http://www.w3.org/2000/svg" width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" draggable="false" id="editor"><path d="m18 16 4-4-4-4"/> <path d="m6 8-4 4 4 4"/> <path d="m14.5 4-5 16"/></svg></div>
            <div class="loadingFade icon-container"><svg class="lucide lucide-settings" xmlns="http://www.w3.org/2000/svg" width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" draggable="false" id="settings"><path d="M9.671 4.136a2.34 2.34 0 0 1 4.659 0 2.34 2.34 0 0 0 3.319 1.915 2.34 2.34 0 0 1 2.33 4.033 2.34 2.34 0 0 0 0 3.831 2.34 2.34 0 0 1-2.33 4.033 2.34 2.34 0 0 0-3.319 1.915 2.34 2.34 0 0 1-4.659 0 2.34 2.34 0 0 0-3.32-1.915 2.34 2.34 0 0 1-2.33-4.033 2.34 2.34 0 0 0 0-3.831A2.34 2.34 0 0 1 6.35 6.051a2.34 2.34 0 0 0 3.319-1.915"/> <circle cx="12" cy="12" r="3"/></svg></div>
            <div class="underline loadingFade"></div>
        </div>
        <div class="buttons">
            <div id="minimize"><svg class="lucide lucide-minus" xmlns="http://www.w3.org/2000/svg" width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" draggable="false"><path d="M5 12h14"/></svg></div>
            <div id="close"><svg class="lucide lucide-x" xmlns="http://www.w3.org/2000/svg" width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" draggable="false"><path d="M18 6 6 18"/> <path d="m6 6 12 12"/></svg></div>
        </div>
    </div>
    <div class="settings-background">
        <div class="settings-container">
            <div class="settings-left">
                <div class="settings-category active">
                    <svg class="lucide lucide-sliders-horizontal" xmlns="http://www.w3.org/2000/svg" width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" draggable="false"><path d="M10 5H3"/> <path d="M12 19H3"/> <path d="M14 3v4"/> <path d="M16 17v4"/> <path d="M21 12h-9"/> <path d="M21 19h-5"/> <path d="M21 5h-7"/> <path d="M8 10v4"/> <path d="M8 12H3"/></svg>
                    <span>General</span>
                </div>
                <div class="settings-category">
                    <svg class="lucide lucide-layout-dashboard" xmlns="http://www.w3.org/2000/svg" width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" draggable="false"><rect width="7" height="9" x="3" y="3" rx="1"/> <rect width="7" height="5" x="14" y="3" rx="1"/> <rect width="7" height="9" x="14" y="12" rx="1"/> <rect width="7" height="5" x="3" y="16" rx="1"/></svg>
                    <span>Layout</span>
                </div>
                <div class="settings-category">
                    <svg class="lucide lucide-square-pen" xmlns="http://www.w3.org/2000/svg" width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" draggable="false"><path d="M12 3H5a2 2 0 0 0-2 2v14a2 2 0 0 0 2 2h14a2 2 0 0 0 2-2v-7"/> <path d="M18.375 2.625a1 1 0 0 1 3 3l-9.013 9.014a2 2 0 0 1-.853.505l-2.873.84a.5.5 0 0 1-.62-.62l.84-2.873a2 2 0 0 1 .506-.852z"/></svg>
                    <span>Editor</span>
                </div>
                <div class="settings-category">
                    <svg class="lucide lucide-palette" xmlns="http://www.w3.org/2000/svg" width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" draggable="false" style="margin-top: -2px;"><path d="M12 22a1 1 0 0 1 0-20 10 9 0 0 1 10 9 5 5 0 0 1-5 5h-2.25a1.75 1.75 0 0 0-1.4 2.8l.3.4a1.75 1.75 0 0 1-1.4 2.8z"/> <circle cx="13.5" cy="6.5" r=".5" fill="currentColor"/> <circle cx="17.5" cy="10.5" r=".5" fill="currentColor"/> <circle cx="6.5" cy="12.5" r=".5" fill="currentColor"/> <circle cx="8.5" cy="7.5" r=".5" fill="currentColor"/></svg>
                    <span>Appearance</span>
                </div>
            </div>
            <div class="settings-main-wrapper">
                <div class="settings-main">
                    <div class="setting-header">
                        <svg class="lucide lucide-sliders-horizontal" xmlns="http://www.w3.org/2000/svg" width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" draggable="false"><path d="M10 5H3"/> <path d="M12 19H3"/> <path d="M14 3v4"/> <path d="M16 17v4"/> <path d="M21 12h-9"/> <path d="M21 19h-5"/> <path d="M21 5h-7"/> <path d="M8 10v4"/> <path d="M8 12H3"/></svg>
                        <span>General</span>
                    </div>
                    <div class="setting-option">
                        <div class="settings-option-info">
                            <span class="settings-title">Reset Settings</span>
                            <span class="settings-description">Pressing this button will reset all settings back to defaul and close the application.</span>
                        </div>
                        <button class="settings-option-button-1">Reset</button>
                    </div>
                    <div class="setting-option">
                        <div class="settings-option-info">
                            <span class="settings-title">Show changelog</span>
                            <span class="settings-description">Clicking this will show you the changelog for the lastest version.</span>
                        </div>
                        <button class="settings-option-button-1">Show</button>
                    </div>
                    <div class="setting-header">
                        <svg class="lucide lucide-layout-dashboard" xmlns="http://www.w3.org/2000/svg" width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" draggable="false"><rect width="7" height="9" x="3" y="3" rx="1"/> <rect width="7" height="5" x="14" y="3" rx="1"/> <rect width="7" height="9" x="14" y="12" rx="1"/> <rect width="7" height="5" x="3" y="16" rx="1"/></svg>
                        <span>Layout</span>
                    </div>
                    <div class="setting-option">
                        <div class="settings-option-info">
                            <span class="settings-title">Top Most</span>
                            <span class="settings-description">Pressing this button will keep the BetterIncognito V3 window on top of all other applications.</span>
                        </div>
                        <button class="settings-option-button-2"></button>
                    </div>
                    <div class="setting-option">
                        <div class="settings-option-info">
                            <span class="settings-title">Lock Window Size</span>
                            <span class="settings-description">Clicking this will lock the window to its current size.</span>
                        </div>
                        <button class="settings-option-button-2"></button>
                    </div>
                    <div class="setting-option">
                        <div class="settings-option-info">
                            <span class="settings-title">Reduce Animations</span>
                            <span class="settings-description">Clicking this will disable UI animations.</span>
                        </div>
                        <button class="settings-option-button-2"></button>
                    </div>
                    <div class="setting-header">
                        <svg class="lucide lucide-square-pen" xmlns="http://www.w3.org/2000/svg" width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" draggable="false"><path d="M12 3H5a2 2 0 0 0-2 2v14a2 2 0 0 0 2 2h14a2 2 0 0 0 2-2v-7"/> <path d="M18.375 2.625a1 1 0 0 1 3 3l-9.013 9.014a2 2 0 0 1-.853.505l-2.873.84a.5.5 0 0 1-.62-.62l.84-2.873a2 2 0 0 1 .506-.852z"/></svg>
                        <span>Editor</span>
                    </div>
                    <div class="setting-option">
                        <div class="settings-option-info">
                            <span class="settings-title">Font Size</span>
                            <span class="settings-description">Drag this slider to fine-tune you editor font size.</span>
                        </div>
                        <div class="settings-option-slider">
                            <input type="range" class="settings-option-button-3" min="0" max="100" value="50">
                            <span class="slider-value">12</span>
                        </div>
                    </div>
                    <div class="setting-option">
                        <div class="settings-option-info">
                            <span class="settings-title">Lua Language Server</span>
                            <span class="settings-description">Pressing this will enable/disable auto-completion and type hints.</span>
                        </div>
                        <button class="settings-option-button-2"></button>
                    </div>
                    <div class="setting-option">
                        <div class="settings-option-info">
                            <span class="settings-title">Minimap</span>
                            <span class="settings-description">Pressing this will enable/disable the editor minimap.</span>
                        </div>
                        <button class="settings-option-button-2"></button>
                    </div>
                    <div class="setting-option">
                        <div class="settings-option-info">
                            <span class="settings-title">Smooth Cursor</span>
                            <span class="settings-description">Pressing this will enable/disable smooth cursor movement in the editor.</span>
                        </div>
                        <button class="settings-option-button-2"></button>
                    </div>
                    <div class="setting-option">
                        <div class="settings-option-info">
                            <span class="settings-title">Smooth Scroll</span>
                            <span class="settings-description">Pressing this will enable/disable smooth cursor scrolling in the editor.</span>
                        </div>
                        <button class="settings-option-button-2"></button>
                    </div>
                    <div class="setting-header">
                        <svg class="lucide lucide-palette" xmlns="http://www.w3.org/2000/svg" width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" draggable="false"><path d="M12 22a1 1 0 0 1 0-20 10 9 0 0 1 10 9 5 5 0 0 1-5 5h-2.25a1.75 1.75 0 0 0-1.4 2.8l.3.4a1.75 1.75 0 0 1-1.4 2.8z"/> <circle cx="13.5" cy="6.5" r=".5" fill="currentColor"/> <circle cx="17.5" cy="10.5" r=".5" fill="currentColor"/> <circle cx="6.5" cy="12.5" r=".5" fill="currentColor"/> <circle cx="8.5" cy="7.5" r=".5" fill="currentColor"/></svg>
                        <span>Appearance</span>
                    </div>
                    <div class="setting-option">
                        <div class="settings-option-info">
                            <span class="settings-title">Coming Soon</span>
                            <span class="settings-description">Settings for Appearance are not yet here! Check back later.</span>
                        </div>
                        
                    </div>
                </div>
                <div class="gradient-overlay"></div>
            </div>
        </div>
    </div>

    <div class="main-background">
        <div class="left-container loadingFade">
            <div class="left-container-handle"></div>
            <div class="top-left-container">

                <div class="filesystem-buttons loadingFade">
                    <svg class="lucide lucide-file-plus loadingFade" xmlns="http://www.w3.org/2000/svg" width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" draggable="false" id="newFile"><path d="M6 22a2 2 0 0 1-2-2V4a2 2 0 0 1 2-2h8a2.4 2.4 0 0 1 1.704.706l3.588 3.588A2.4 2.4 0 0 1 20 8v12a2 2 0 0 1-2 2z"/> <path d="M14 2v5a1 1 0 0 0 1 1h5"/> <path d="M9 15h6"/> <path d="M12 18v-6"/></svg>
                    <svg class="lucide lucide-save loadingFade" xmlns="http://www.w3.org/2000/svg" width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" draggable="false" id="saveFile"><path d="M15.2 3a2 2 0 0 1 1.4.6l3.8 3.8a2 2 0 0 1 .6 1.4V19a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2z"/> <path d="M17 21v-7a1 1 0 0 0-1-1H8a1 1 0 0 0-1 1v7"/> <path d="M7 3v4a1 1 0 0 0 1 1h7"/></svg>
                    <svg class="lucide lucide-save-all loadingFade" xmlns="http://www.w3.org/2000/svg" width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" draggable="false" id="saveAll"><path d="M10 2v3a1 1 0 0 0 1 1h5"/> <path d="M18 18v-6a1 1 0 0 0-1-1h-6a1 1 0 0 0-1 1v6"/> <path d="M18 22H4a2 2 0 0 1-2-2V6"/> <path d="M8 18a2 2 0 0 1-2-2V4a2 2 0 0 1 2-2h9.172a2 2 0 0 1 1.414.586l2.828 2.828A2 2 0 0 1 22 6.828V16a2 2 0 0 1-2.01 2z"/></svg>
                    <div class="spacer"></div>
                    <div class="undo-buttons">
                        <svg class="lucide lucide-undo-2" xmlns="http://www.w3.org/2000/svg" width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" draggable="false" id="undo"><path d="M9 14 4 9l5-5"/> <path d="M4 9h10.5a5.5 5.5 0 0 1 5.5 5.5 5.5 5.5 0 0 1-5.5 5.5H11"/></svg>
                        <svg class="lucide lucide-redo-2" xmlns="http://www.w3.org/2000/svg" width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" draggable="false" id="redo"><path d="m15 14 5-5-5-5"/> <path d="M20 9H9.5A5.5 5.5 0 0 0 4 14.5 5.5 5.5 0 0 0 9.5 20H13"/></svg>
                    </div>
                </div>
            </div>
            <div class="bottom-left-container">
                <div class="folder-header">
                    <svg class="lucide lucide-folder" xmlns="http://www.w3.org/2000/svg" width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" draggable="false" id="folder-icon"><path d="M20 20a2 2 0 0 0 2-2V8a2 2 0 0 0-2-2h-7.9a2 2 0 0 1-1.69-.9L9.6 3.9A2 2 0 0 0 7.93 3H4a2 2 0 0 0-2 2v13a2 2 0 0 0 2 2Z"/></svg>
                    <span >scripts</span>
                    <svg class="lucide lucide-chevron-down folder-arrow collapse-icon" xmlns="http://www.w3.org/2000/svg" width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" draggable="false" id="folder-arrow"><path d="m6 9 6 6 6-6"/></svg>
                </div>
                <div class="files-container-wrapper">
                    <div class="files-container loadingFade">
                    </div>
                </div>
            </div>
        </div>
        <div class="main-container">
            <div class="actions">
                <div class="action-buttons">
                    <div id="execute" class="loadingFade"><svg class="lucide lucide-play" xmlns="http://www.w3.org/2000/svg" width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" draggable="false"><path d="M5 5a2 2 0 0 1 3.008-1.728l11.997 6.998a2 2 0 0 1 .003 3.458l-12 7A2 2 0 0 1 5 19z"/></svg><span>Execute</span></div>
                    <div id="clear" class="loadingFade"><svg class="lucide lucide-eraser" xmlns="http://www.w3.org/2000/svg" width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" draggable="false"><path d="M21 21H8a2 2 0 0 1-1.42-.587l-3.994-3.999a2 2 0 0 1 0-2.828l10-10a2 2 0 0 1 2.829 0l5.999 6a2 2 0 0 1 0 2.828L12.834 21"/> <path d="m5.082 11.09 8.828 8.828"/></svg><span>Clear</span></div>
                    <div id="console" class="loadingFade"><svg class="lucide lucide-terminal" xmlns="http://www.w3.org/2000/svg" width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" draggable="false"><path d="M12 19h8"/> <path d="m4 17 6-6-6-6"/></svg><span>Console</span></div>
                </div>
                <div class="status-holder">
                    <div id="attach"  class="loadingFade"><svg class="lucide lucide-plug" xmlns="http://www.w3.org/2000/svg" width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" draggable="false"><path d="M12 22v-5"/> <path d="M15 8V2"/> <path d="M17 8a1 1 0 0 1 1 1v4a4 4 0 0 1-4 4h-4a4 4 0 0 1-4-4V9a1 1 0 0 1 1-1z"/> <path d="M9 8V2"/></svg></div>
                    <div class="holder loadingFade">
                        <span id="statusText" class="status-label">Not attached</span>
                        <div class="status loadingFade"></div>
                    </div>
                </div>
            </div>

            <div class="tabs-wrapper loadingFade">
                <div class="tabs-gradient-wrapper">
                    <div class="tabs-container"></div>
                </div>
                <svg class="lucide lucide-plus loadingFade" xmlns="http://www.w3.org/2000/svg" width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" draggable="false" id="newTab"><path d="M5 12h14"/> <path d="M12 5v14"/></svg>
            </div>
            <div class="editor-container loadingFade">

            </div>
        </div>
    </div>
    <script src="https://cdnjs.cloudflare.com/ajax/libs/monaco-editor/0.33.0/min/vs/loader.js"></script>
    <script>
        // init
        const fileIconSvg = '<svg class="lucide lucide-file" xmlns="http://www.w3.org/2000/svg" width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" draggable="false"><path d="M6 22a2 2 0 0 1-2-2V4a2 2 0 0 1 2-2h8a2.4 2.4 0 0 1 1.704.706l3.588 3.588A2.4 2.4 0 0 1 20 8v12a2 2 0 0 1-2 2z"/> <path d="M14 2v5a1 1 0 0 0 1 1h5"/></svg>';

        async function handleLoadingFade() {
            document.querySelectorAll('.loadingFade').forEach(element => {
                element.classList.remove('loadingFade');
            });
        
        }

        handleLoadingFade()

        // start
        
        const versionLabel = document.querySelector('#version_app')
        const editorContainer = document.querySelector('.editor-container');
        const tabsContainer = document.querySelector('.tabs-container');
        const newTabButton = document.getElementById('newTab');
        const attachButton = document.getElementById('attach');
        const executeButton = document.getElementById('execute');
        const dragRegion = document.querySelector('.drag')
        const newFile = document.querySelector('#newFile')
        const saveFile = document.querySelector('#saveFile')
        const saveAll = document.querySelector('#saveAll')
        const undoButton = document.querySelector('#undo')
        const redoButton = document.querySelector('#redo')
        const statusDiv = document.querySelector('.status');
        const statusText = document.getElementById('statusText');
        let injecting = false;

        function setStatus(kind, text) {
            if (statusDiv) statusDiv.className = 'status' + (kind ? ' ' + kind : '');
            if (statusText) statusText.textContent = text;
        }

        function refreshStatus() {
            return pywebview.api.GetStatus().then(response => {
                const result = JSON.parse(response);
                injectionState = result.attached;
                if (result.attached) {
                    setStatus('on', 'Attached');
                } else {
                    setStatus('', 'Not attached');
                }
            });
        }

        setInterval(() => {
            if (!injecting) refreshStatus();
        }, 3000);
        const minimize = document.querySelector('#minimize')
        const closeButton = document.querySelector('#close');
        const folderArrow = document.getElementById('folder-arrow');
        const filesContainer = document.querySelector('.files-container-wrapper');
        const consoleButton = document.getElementById('console');
        const leftContainer = document.querySelector('.left-container');
        const resizeHandle = document.querySelector('.left-container-handle');
        const infoContainer = document.querySelector('.info-container');
        const fileSystemButtons = document.querySelector('.top-left-container .filesystem-buttons');
        const folderHeader = document.querySelector('.folder-header');
        const fileWrapper = document.querySelector('.files-container-wrapper');
        const underline = document.querySelector('.underline');
        const topIsland = document.querySelectorAll('.top-island > div')

        const settingsContainer = document.querySelector('.settings-main');
        const settingHeaders = document.querySelectorAll('.setting-header');
        const settingCategories = document.querySelectorAll('.settings-category');
        const settingsButton = document.getElementById('settings');
        const settingsType2Buttons = document.querySelectorAll('.settings-option-button-2');

        const mainBackground = document.querySelector('.main-background');
        const settingsBackground = document.querySelector('.settings-background');
        const autocompleteData = {};
        const handles = ['top-left', 'top-right', 'bottom-left', 'bottom-right', 'left', 'right', 'top', 'bottom'];

        const orgDuration= {};
        let editors = {};
        let currentEditorId = 0;
        let activeEditorId = null;
        let injectionState = false;
        let currentWidth = 300;
        let resizeState = false;
        let currentIndex = 0;

        require.config({ paths: { 'vs': 'https://cdnjs.cloudflare.com/ajax/libs/monaco-editor/0.33.0/min/vs' }});

        require(['vs/editor/editor.main'], function() {
            monaco.editor.defineTheme('pysploit', {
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
                    'editor.background': '#292929',
                }
            });
            monaco.languages.register({
                id: 'lua',
                extensions: ['.lua'],
                aliases: ['Lua', 'lua'],
            });

            monaco.languages.registerCompletionItemProvider('lua', {
                provideCompletionItems: function(model, position) {
                    const word = model.getWordUntilPosition(position);
                    const range = {
                        startLineNumber: position.lineNumber,
                        endLineNumber: position.lineNumber,
                        startColumn: word.startColumn,
                        endColumn: word.endColumn
                    };

                    const suggestions = [
                        {
                            label: 'function',
                            kind: monaco.languages.CompletionItemKind.Function,
                            insertText: 'function ${1:name}()\n\t$0\nend',
                            insertTextRules: monaco.languages.CompletionItemInsertTextRule.InsertAsSnippet,
                            range: range
                        },
                        {
                            label: 'do',
                            kind: monaco.languages.CompletionItemKind.Keyword,
                            insertText: 'do\n\t$0\nend',
                            insertTextRules: monaco.languages.CompletionItemInsertTextRule.InsertAsSnippet,
                            range: range
                        },
                        {
                            label: 'local function',
                            kind: monaco.languages.CompletionItemKind.Function,
                            insertText: 'local function ${1:name}()\n\t$0\nend',
                            insertTextRules: monaco.languages.CompletionItemInsertTextRule.InsertAsSnippet,
                            range: range
                        },
                        {
                            label: 'if',
                            kind: monaco.languages.CompletionItemKind.Keyword,
                            insertText: 'if ${1:condition} then\n\t$0\nend',
                            insertTextRules: monaco.languages.CompletionItemInsertTextRule.InsertAsSnippet,
                            range: range
                        },
                        {
                            label: 'while',
                            kind: monaco.languages.CompletionItemKind.Keyword,
                            insertText: 'while ${1:condition} do\n\t$0\nend',
                            insertTextRules: monaco.languages.CompletionItemInsertTextRule.InsertAsSnippet,
                            range: range
                        },
                        {
                            label: 'repeat',
                            kind: monaco.languages.CompletionItemKind.Keyword,
                            insertText: 'repeat\n\t$0\nuntil ${1:condition}',
                            insertTextRules: monaco.languages.CompletionItemInsertTextRule.InsertAsSnippet,
                            range: range
                        },
                        {
                            label: 'for',
                            kind: monaco.languages.CompletionItemKind.Keyword,
                            insertText: 'for ${1:var} = ${2:start}, ${3:end}, ${4:step} do\n\t$0\nend',
                            insertTextRules: monaco.languages.CompletionItemInsertTextRule.InsertAsSnippet,
                            range: range
                        },
                        {
                            label: 'for in',
                            kind: monaco.languages.CompletionItemKind.Keyword,
                            insertText: 'for ${1:key}, ${2:value} in pairs(${3:table}) do\n\t$0\nend',
                            insertTextRules: monaco.languages.CompletionItemInsertTextRule.InsertAsSnippet,
                            range: range
                        }
                    ];

                    const lineTextUntilPosition = model.getValueInRange({
                        startLineNumber: position.lineNumber,
                        startColumn: 1,
                        endLineNumber: position.lineNumber,
                        endColumn: position.column
                    });

                    const match = lineTextUntilPosition.match(/(\w+)\.(\w*)$/);
                    if (match) {
                        const className = match[1];
                        const memberPrefix = match[2].toLowerCase();
                        const members = autocompleteData[className] || [];

                        members.filter(member => memberPrefix === "" || member.toLowerCase().startsWith(memberPrefix))
                            .forEach(member => {
                                suggestions.push({
                                    label: member,
                                    kind: monaco.languages.CompletionItemKind.Method,
                                    insertText: member,
                                    range: range
                                });
                            });
                    } else {
                        const classPrefix = word.word.toLowerCase();
                        Object.keys(autocompleteData).filter(name => name.toLowerCase().startsWith(classPrefix))
                            .forEach(name => {
                                suggestions.push({
                                    label: name,
                                    kind: monaco.languages.CompletionItemKind.Class,
                                    insertText: name,
                                    range: range
                                });
                            });
                    }

                    return { suggestions: suggestions };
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

                ],
                operators: [
                    '+', '-', '*', '/', '%', '^', '#', '=',
                    //';', ':', ',', '.', '..', '...', '+=', '-=', '*=', '/=', '..='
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

                        //[/(\bexport\b\s+)(?=(\btype\b\s+)([\w_]+)(<.+>)?(\s*=))/, 'keyword.control.export'],
                        //[/(\btype\b\s+)([\w_]+)(<.+>)(\s*=)/, ['storage.type', 'support.type.alias', '', '']],
                        //[/(\btype\b\s+)([\w_]+)(\s*=)/, ['storage.type', 'support.type.alias', '']],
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

                        //[/(,)(\s*)([a-zA-Z_]\w*)(\s*)(:)(?!:)/, ['delimiter', '', 'key', '', 'delimiter']],
                        //[/({)(\s*)([a-zA-Z_]\w*)(\s*)(:)(?!:)/, ['@brackets', '', 'key', '', 'delimiter']],

                        [/\[([=]*)\[/, 'delimiter.longstring', '@longstring.$1'],
                        [/[{}()\[\]]/, '@brackets'],
                        //[/\.\./, 'operator'],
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
                        [/[{]/, 'punctuation.definition.block', '@table_type_elements'], // { exclusive for type tables
                        [/[\<]/, 'punctuation.definition.typeparameters', '@type_group'],
                        [/[a-zA-Z_][a-zA-Z0-9_]*/, 'support.type'],
                        //[/\.\.\./, 'variable.parameter.variadic'],
                        //[/[&|?]/, 'punctuation.definition.parameters'],
                        { include: '@type_operators' },
                        [/,/, 'punctuation'],
                        [/[>]/, 'punctuation.definition.typeparameters', '@pop'],
                        [/[)\]}]/, 'punctuation.definition.parameters', '@pop'],
                    ],
                    type_name: [
                        [/\[,/, 'punctuation.definition.parameters', '@pop'],
                        [/(\(|\[[^\,])/, 'punctuation.definition.parameters', '@type_group'],
                        //[/[\<]/, 'punctuation.definition.typeparameters', '@type_group'],
                        [/[{]/, 'punctuation.definition.block', '@table_type_elements'], // { exclusive for type tables
                        [/[a-zA-Z_][a-zA-Z0-9_]*/, 'support.type'],
                        //[/\.\.\./, 'variable.parameter.variadic'],
                        //[/[&|?]/, 'punctuation.definition.parameters'],
                        [/[\<\>]/, 'punctuation.definition.typeparameters'],
                        //[/->/, 'operator.returns'],
                        //[/[>]/, 'punctuation.definition.typeparameters', '@pop'],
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
        });


        function createTab(fileName, fileContent) {
            const existingNames = Array.from(document.querySelectorAll('.tab span')).map(span => span.textContent.trim());
            let counter = 1;
            let uniqueName = fileName || `Tab ${counter}`;
            
            while (existingNames.includes(uniqueName)) {
                counter++;
                uniqueName = `Tab ${counter}`;
            }

            const editorId = uniqueName;
            const tab = document.createElement('div');
            tab.setAttribute('data-editor-id', editorId);
            tab.className = 'tab';
            tab.innerHTML = `
                <svg class="lucide lucide-file" xmlns="http://www.w3.org/2000/svg" width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" draggable="false"><path d="M6 22a2 2 0 0 1-2-2V4a2 2 0 0 1 2-2h8a2.4 2.4 0 0 1 1.704.706l3.588 3.588A2.4 2.4 0 0 1 20 8v12a2 2 0 0 1-2 2z"/> <path d="M14 2v5a1 1 0 0 0 1 1h5"/></svg>
                <span>${fileName || `${uniqueName}`}</span>
                <svg class="lucide lucide-x close-tab" xmlns="http://www.w3.org/2000/svg" width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" draggable="false" data-editor-id="${editorId}"><path d="M18 6 6 18"/> <path d="m6 6 12 12"/></svg>
            `;
            tabsContainer.appendChild(tab);

            const editorDiv = document.createElement('div');
            editorDiv.style.width = "100%";
            editorDiv.style.height = "100%";
            editorContainer.appendChild(editorDiv);

            const editor = monaco.editor.create(editorDiv, {
                value: fileContent || `print("BETTER INCOGNITO V3 ON TOP!!")`,
                language: 'lua',
                theme: 'pysploit',
                smoothScrolling: true,
                cursorBlinking: "smooth",
                cursorSmoothCaretAnimation: true,
                minimap: { enabled: true } 
            });
            editors[editorId] = editor;
            editorDiv.style.display = 'none';

            tab.addEventListener('click', () => switchTab(editorId));
            tab.querySelector('.close-tab').addEventListener('click', (e) => {
                e.stopPropagation();
                deleteTab(editorId, tab);
            });

            switchTab(editorId);
            tab.scrollIntoView({ behavior: 'smooth', block: 'nearest', inline: 'nearest' });
        }

        function switchTab(editorId) {
            const tabs = document.querySelectorAll('.tab');
            tabs.forEach(tab => {
                if (tab.getAttribute('data-editor-id') === editorId) {
                    tab.classList.add('active');
                } else {
                    tab.classList.remove('active');
                }
            });

            Object.keys(editors).forEach(id => {
                const editorInstance = editors[id];
                const editorDomNode = editorInstance.getContainerDomNode();
                if (editorDomNode) {
                    editorDomNode.style.display = 'none';
                }
            });

            const activeEditor = editors[editorId];
            if (activeEditor) {
                const activeEditorDomNode = activeEditor.getContainerDomNode();
                if (activeEditorDomNode) {
                    activeEditorDomNode.style.display = 'block';
                    activeEditor.layout();
                }
                activeEditorId = editorId;
            } else {
                console.log(`Editor ID ${editorId} does not exist.`);
            }
        }

        function deleteTab(editorId, tab) {
            editors[editorId].dispose();

            const editorContainerDiv = editors[editorId].getContainerDomNode();
            if (editorContainerDiv && editorContainerDiv.parentNode) {
                editorContainerDiv.parentNode.removeChild(editorContainerDiv);
            }
            delete editors[editorId];
            tab.remove();

            if (Object.keys(editors).length === 0) {
                editorContainer.innerHTML = '';
                activeEditorId = null;
            } else {
                switchTab(Object.keys(editors)[0]);
            }
        }

        function toggleWindowResize(arg) {
            resizeState = arg;
        }

        function fetchScripts() {
            pywebview.api.FetchStoredScripts().then(files => {
                const filesArray = JSON.parse(files);
                const container = document.querySelector('.files-container');
                container.innerHTML = '';
                filesArray.forEach(fileObj => {
                    const fileWrapper = document.createElement('div');
                    fileWrapper.className = 'file-wrapper';

                    const fileDiv = document.createElement('div');
                    fileDiv.className = 'file';

                    fileDiv.insertAdjacentHTML('beforeend', fileIconSvg);

                    const textNode = document.createTextNode(fileObj.name);
                    fileDiv.appendChild(textNode);

                    fileWrapper.appendChild(fileDiv);
                    container.appendChild(fileWrapper);

                    fileDiv.addEventListener('click', () => {
                        let fileName = fileObj.name;
                        fileName = fileName.replace(/\.lua$/, '');

                        if (!editors.hasOwnProperty(fileName)) {
                            createTab(fileName, fileObj.content);
                        } else {
                            switchTab(fileName);
                        }
                    });
                });
            });
        }

        function updateUnderline(activeDiv) {
            underline.style.width = `${activeDiv.clientWidth}px`;
            underline.style.left = `${activeDiv.offsetLeft}px`;
        }

        const firstIcon = topIsland[0];
        updateUnderline(firstIcon);

        topIsland.forEach((div, index) => {
            div.addEventListener('click', function() {
                currentIndex = index;
                updateUnderline(this);

                setTimeout(() => {
                    underline.style.width = `${this.clientWidth}px`;
                }, 150);

                if (index === 0) {
                    mainBackground.style.display = 'flex';
                    settingsBackground.style.display = 'none';
                } else if (index === 1) {
                    mainBackground.style.display = 'none';
                    settingsBackground.style.display = 'flex';
                }
            });
        });

        window.addEventListener('pywebviewready', function () {
            pywebview.api.FetchAppVersion().then((version) => {
                versionLabel.innerHTML = `v${version}`
            })

            fetchScripts();
            
            setTimeout(() => pywebview.api.FetchIDEData().then((data) => {
                const apiData = JSON.parse(data);

                Object.keys(apiData).forEach(key => {
                    const match = key.match(/@roblox\/(globaltype|global)\/([^\.]+)/);
                    if (match) {
                        const type = match[1];
                        const className = match[2];
                        if (!autocompleteData[className]) {
                            autocompleteData[className] = [];
                        }
                        if (type === 'global') {

                            const members = apiData[key].keys || {};
                            autocompleteData[className].push(...Object.keys(members));
                        }
                    }
                });
            }), 1500);

            
            setInterval(() => {
                const tabsData = [];
                document.querySelectorAll('.tab').forEach(tab => {
                    const editorId = tab.getAttribute('data-editor-id');
                    const editor = editors[editorId];
                    const content = editor.getValue();
                    const tabName = tab.querySelector('span').textContent;
                    tabsData.push({ name: tabName, content: content });
                });

                pywebview.api.SaveTabs(JSON.stringify(tabsData));
            }, 5000);

            pywebview.api.LoadTabs().then((tabsJson) => {
                const response = JSON.parse(tabsJson);
                const tabs = response.tabs;

                if (response.count > 0) {
                    tabs.forEach(tab => {
                        createTab(tab.name, tab.content);
                    });
                } else {
                    console.log('No saved tabs to load');
                    createTab('Tab 1', 'print("BETTER INCOGNITO V3 ON TOP!!")')
                }
            }).catch(error => {
                console.log('Error loading tabs:', error);
            });
            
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
                        showNotification("Already attached!", "BetterIncognito V3");
                        return;
                    }

                    injecting = true;
                    setStatus('busy', 'Attaching...');

                    pywebview.api.InitInject().then(response => {
                        const result = JSON.parse(response);
                        injecting = false;
                        if (result.message == "Successfully attached!") {
                            injectionState = true;
                            setStatus('on', 'Attached');
                        } else {
                            injectionState = false;
                            setStatus('', 'Not attached');
                        }
                        showNotification(result.message, "BetterIncognito V3");
                    }).catch(error => {
                        injecting = false;
                        injectionState = false;
                        setStatus('', 'Not attached');
                        showNotification("Failed to attach due to an error.", "BetterIncognito V3");
                    });
                });
            }
                    
            if (executeButton) {
                executeButton.addEventListener('click', function() {
                    const activeEditor = editors[activeEditorId];
                    pywebview.api.ExecuteScript(activeEditor.getValue()).then(() => refreshStatus());
                });
            }

            if (newFile) {
                newFile.addEventListener('click', function() {
                    const container = document.querySelector('.files-container');
                    const fileWrapper = document.createElement('div');
                    fileWrapper.className = 'file-wrapper';

                    const fileDiv = document.createElement('div');
                    fileDiv.className = 'file';

                    fileDiv.insertAdjacentHTML('beforeend', fileIconSvg);

                    const input = document.createElement('input');
                    input.type = 'text';
                    input.placeholder = '';
                    input.className = 'file-name-input';
                    fileDiv.appendChild(input);
                    input.focus()

                    fileWrapper.appendChild(fileDiv);
                    container.appendChild(fileWrapper);

                    function finalizeFile(fileName) {
                        const ffName = fileName + '.lua';
                        if (!editors.hasOwnProperty(ffName)) {
                            createTab(ffName);
                        } else {
                            switchTab(ffName);
                        }
                        pywebview.api.CreateScriptFile(ffName)
                        input.replaceWith(document.createTextNode(ffName));

                    }

                    input.addEventListener('blur', function() {
                        const fileName = input.value.trim();
                        if (fileName) {
                            finalizeFile(fileName);
                        } else {
                            fileWrapper.remove();
                        }
                    });

                    input.addEventListener('keypress', function(event) {
                        if (event.key === 'Enter') {
                            const fileName = input.value.trim();
                            if (fileName) {
                                finalizeFile(fileName);
                            } else {
                                fileWrapper.remove();
                            }
                        }
                    });
                });
            }
        });

        if (saveFile) {
            saveFile.addEventListener('click', function() {
                if (activeEditorId !== null && editors.hasOwnProperty(activeEditorId)) {
                    const activeEditor = editors[activeEditorId];
                    const content = activeEditor.getValue();
                    const fileName = activeEditorId;

                    pywebview.api.SaveScriptFile(fileName, content)
                        .then(() => {
                            console.log('File saved successfully');
                        })
                        .catch(error => {
                            console.error('Error saving file:', error);
                        });
                } else {
                    console.log('No active editor to save');
                }
                setTimeout(() => {
                    fetchScripts();
                }, 2000);
            });
        }

        if (saveAll) {
            saveAll.addEventListener('click', function() {
                const filesToSave = [];
                Object.keys(editors).forEach(editorId => {
                    const editor = editors[editorId];
                    const content = editor.getValue();
                    filesToSave.push({ fileName: editorId, content: content });
                });

                pywebview.api.SaveAllScripts(filesToSave)
                    .then(() => {
                        console.log('All files saved successfully');
                    })
                    .catch(error => {
                        console.error('Error saving files:', error);
                    });

                setTimeout(() => {
                    fetchScripts();
                }, 2000);
            });
        }

        if (undoButton) {
            undoButton.addEventListener('click', function() {
                if (activeEditorId !== null && editors.hasOwnProperty(activeEditorId)) {
                    const activeEditor = editors[activeEditorId];
                    activeEditor.trigger('keyboard', 'undo', null);
                } else {
                    console.log('No active editor to undo');
                }
            });
        }

        if (redoButton) {
            redoButton.addEventListener('click', function() {
                if (activeEditorId !== null && editors.hasOwnProperty(activeEditorId)) {
                    const activeEditor = editors[activeEditorId];
                    activeEditor.trigger('keyboard', 'redo', null);
                } else {
                    console.log('No active editor to redo');
                }
            });
        }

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

        if (consoleButton) {
            consoleButton.addEventListener('click', function() {
                pywebview.api.ConsoleWindow().then(() => {
                    if (consoleButton.style.border === '1px solid white') {
                        consoleButton.style.border = 'none';
                    } else {
                        consoleButton.style.border = '1px solid white';
                    }
                });
            });
        }

        folderArrow.addEventListener('click', function() {
            if (filesContainer.classList.contains('collapsed')) {
                filesContainer.classList.remove('collapsed');
                folderArrow.classList.remove('rotated');

                filesContainer.style.maxHeight = '250px';
            } else {
                filesContainer.classList.add('collapsed');
                folderArrow.classList.add('rotated');
                filesContainer.style.maxHeight = null;
            }
        });

        function showNotification(message, title) {
            if (message.includes('detached!')) {
                injectionState = false;
            }

            const notification = document.createElement('div');
            notification.className = 'notification';

            const titleElement = document.createElement('div');
            titleElement.className = 'notification-title';
            titleElement.textContent = title || 'BetterIncognito V3';

            const messageElement = document.createElement('div');
            messageElement.className = 'notification-message';
            messageElement.textContent = message;

            notification.appendChild(titleElement);
            notification.appendChild(messageElement);
            document.body.appendChild(notification);

            setTimeout(() => {
                notification.classList.add('show');
            }, 10);

            setTimeout(() => {
                notification.classList.add('hide');
                setTimeout(() => {
                    notification.classList.remove('show');
                    notification.style.animation = 'hideNotification 0.8s forwards';
                    setTimeout(() => document.body.removeChild(notification), 800);
                }, 300);
            }, 3000);
        }

        function handleCategoryInteract() {
            if (this instanceof Element) { 
                const cIndex = Array.from(settingCategories).indexOf(this);
                const cHeader = settingHeaders[cIndex];

                if (cHeader) {
                    const hTop = cHeader.getBoundingClientRect().top;
                    const cTop = settingsContainer.getBoundingClientRect().top;
                    const sTarget = settingsContainer.scrollTop + hTop - cTop - 10;

                    settingsContainer.scrollTo({
                        top: sTarget,
                        behavior: 'smooth'
                    });
                }
            }

            let chIndex = -1;
            let minDisTop = Infinity;

            settingHeaders.forEach((header, index) => {
                const rect = header.getBoundingClientRect();
                const topDis = rect.top - settingsContainer.getBoundingClientRect().top;

                if (topDis > 0 && topDis < minDisTop) {
                    minDisTop = topDis;
                    chIndex = index;
                }
            });

            settingCategories.forEach((category, index) => {
                if (index === chIndex) {
                    category.classList.add('active');
                } else {
                    category.classList.remove('active');
                }
            });
        }

        function setAnimDuration(speed) {
            const skipUrls = [
                'https://fonts.googleapis.com/css',
                'https://cdnjs.cloudflare.com'
            ];

            for (let i = 0; i < document.styleSheets.length; i++) {
                const sheet = document.styleSheets[i];

                if (skipUrls.some(url => sheet.href && sheet.href.startsWith(url))) {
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

        settingCategories.forEach(category => {
            category.addEventListener('click', handleCategoryInteract);
        });

        settingsContainer.addEventListener('scroll', handleCategoryInteract);
        
        settingsButton.addEventListener('click', function() {
            settingsBackground.style.display = 'block';
            settingsBackground.style.opacity = 1;
        });
        
        // for type 2 buttons
        settingsType2Buttons.forEach(button => {
            button.addEventListener('click', function() {
                const settingOption = button.closest('.setting-option');
                const settingTitle = settingOption.querySelector('.settings-title').textContent.trim();
                const currentState = button.getAttribute('data-enabled') === 'true';

                button.setAttribute('data-enabled', `${!currentState}`);
                button.style.backgroundColor = currentState ? '' : '#B2EC5D'; 

                switch (settingTitle) {
                    // General
                    case 'Top Most':
                        if (currentState) {
                            pywebview.api.topMost("disable")
                        } else {
                            pywebview.api.topMost("enable")
                        }
                        break;
                    case 'Lock Window Size':
                        if (currentState) {
                            toggleWindowResize(false);
                        } else {
                            toggleWindowResize(true);
                        }
                        break;
                    case 'Reduce Animations':
                        if (currentState) {
                            console.log("restoring")
                            setAnimDuration("restore");
                        } else {
                            console.log("removng")
                            setAnimDuration("0.001s");
                        }
                        break;

                        
                    // Layout
                    case 'Lua Language Server':
                        if (currentState) {
                            // disabled
                        } else {
                            // enabled
                        }
                        break;
                    case 'Minimap':
                        Object.keys(editors).forEach(editorId => {
                            const editor = editors[editorId];
                            if (editor) {
                                editor.updateOptions({
                                    minimap: { enabled: !currentState }
                                });
                            }
                        });
                        break;
                    case 'Smooth Cursor':
                        if (currentState) {
                            // disabled
                        } else {
                            // enabled
                        }
                        break;
                    case 'Smooth Scroll':
                        if (currentState) {
                            // disabled
                        } else {
                            // enabled
                        }
                        break;
                    default:
                        console.log('No action for:', settingTitle);
                }
            });
        });

        window.addEventListener('resize', function() {
            const activeDiv = topIsland[currentIndex];
            updateUnderline(activeDiv);

            Object.keys(editors).forEach(function(editorId) {
                if (editors[editorId]) {
                    editors[editorId].layout();
                }
            });
        });

        (function() {
            var initialX = 0;
            var initialY = 0;

            function onMouseMove(ev) {
                var x = ev.screenX - initialX;
                var y = ev.screenY - initialY;
                pywebview._bridge.call('pywebviewMoveWindow', [x, y], 'move');
            }

            function onMouseUp() {
                window.removeEventListener('mousemove', onMouseMove);
                window.removeEventListener('mouseup', onMouseUp);
            }

            function onMouseDown(ev) {
                initialX = ev.clientX;
                initialY = ev.clientY;
                window.addEventListener('mouseup', onMouseUp);
                window.addEventListener('mousemove', onMouseMove);
            }

            document.querySelectorAll('#minimize, #close, .top-island > div').forEach(el => el.addEventListener('mousedown', ev => ev.stopPropagation()));

            dragRegion.addEventListener('mousedown', onMouseDown);
        })();

        handles.forEach(handle => {
            document.getElementById(`${handle}-handle`).addEventListener('mousedown', function(event) {
                console.log(resizeState)
                if (event.which === 1 && !resizeState) { 
                    window.pywebview.api.startResize(handle);
                }
            });
        });

        function initResize(e) {
            currentWidth = parseInt(leftContainer.style.width, 10) || leftContainer.offsetWidth;
            window.addEventListener('mousemove', startResizing, false);
            window.addEventListener('mouseup', stopResizing, false);
        }

        function startResizing(e) {
            const newWidth = e.clientX - leftContainer.getBoundingClientRect().left;
            if (newWidth > 270) {
                leftContainer.style.width = newWidth + 'px';
                currentWidth = newWidth;
                leftContainer.style.overflow = 'visible';
            }  else if (newWidth > 130) {
                leftContainer.style.width = '270px';
                currentWidth = 270;
                leftContainer.style.overflow = 'visible';
                if (infoContainer && fileSystemButtons && folderHeader && fileWrapper) {
                    infoContainer.querySelectorAll('h2, span').forEach(element => {
                        element.style.display = 'flex';
                    });
                    fileSystemButtons.style.display = 'flex';
                    folderHeader.style.display = 'flex';
                    fileWrapper.style.display = 'flex';
                } else {
                    console.log("Visible Error");
                }
            } else if (newWidth < 130) {
                leftContainer.style.width = '94px';
                currentWidth = 94;
                leftContainer.style.overflow = 'hidden';
                if (infoContainer && fileSystemButtons && folderHeader && fileWrapper) {
                    infoContainer.querySelectorAll('h2, span').forEach(element => {
                        element.style.display = 'none';
                    });
                    fileSystemButtons.style.display = 'none';
                    folderHeader.style.display = 'none';
                    fileWrapper.style.display = 'none';
                } else {
                    console.log("None Error");
                }
            }
            Object.keys(editors).forEach(function(editorId) {
                if (editors[editorId]) {
                    editors[editorId].layout();
                }
            });
        }

        function stopResizing(e) {
            window.removeEventListener('mousemove', startResizing, false);
            window.removeEventListener('mouseup', stopResizing, false);
        }

        resizeHandle.addEventListener('mousedown', initResize, false);
    </script>
</body>
</html>


"""
