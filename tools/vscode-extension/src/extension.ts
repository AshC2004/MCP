import * as vscode from 'vscode';
import fetch from 'node-fetch';

export function activate(context: vscode.ExtensionContext) {
    let disposable = vscode.commands.registerCommand('mcp.callTool', async () => {
        const tool = await vscode.window.showInputBox({placeHolder: 'Tool name (e.g. get_sample_data)'});
        if (!tool) { return; }
        const argsText = await vscode.window.showInputBox({placeHolder: 'JSON args (e.g. {"limit":1})'});
        let args = {};
        try { args = argsText ? JSON.parse(argsText) : {}; } catch (e) { vscode.window.showErrorMessage('Invalid JSON'); return; }

        try {
            const res = await fetch('http://127.0.0.1:8000/call-tool', {method: 'POST', headers: {'Content-Type': 'application/json'}, body: JSON.stringify({tool, args})});
            const data = await res.json();
            vscode.window.showInformationMessage('MCP result: ' + JSON.stringify(data));
        } catch (e) {
            vscode.window.showErrorMessage('Adapter call failed: ' + String(e));
        }
    });

    context.subscriptions.push(disposable);
}

export function deactivate() {}
