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
            const cfg = vscode.workspace.getConfiguration('mcp.adapter');
            const baseUrl = (cfg.get<string>('url') || 'http://127.0.0.1:8000').replace(/\/$/, '');
            const token = cfg.get<string>('token') || process.env.MCP_ADAPTER_TOKEN || '';
            const headers: Record<string, string> = {'Content-Type': 'application/json'};
            if (token) { headers['Authorization'] = `Bearer ${token}`; }
            const res = await fetch(`${baseUrl}/call-tool`, {method: 'POST', headers, body: JSON.stringify({tool, args})});
            const data = await res.json();
            vscode.window.showInformationMessage('MCP result: ' + JSON.stringify(data));
        } catch (e) {
            vscode.window.showErrorMessage('Adapter call failed: ' + String(e));
        }
    });

    context.subscriptions.push(disposable);
}

export function deactivate() {}
