const vscode = require('vscode');
const path = require('path');
const fs = require('fs');

function createWebviewPanel(context) {
    const panel = vscode.window.createWebviewPanel(
        'mcpCallTool',
        'MCP: Call Tool',
        vscode.ViewColumn.One,
        { enableScripts: true }
    );

    const htmlPath = path.join(context.extensionPath, 'webview', 'index.html');
    let html = `<!doctype html><html><body><h3>MCP Webview</h3><div id="out"></div><input id="tool" placeholder="tool name"><br><textarea id="args" placeholder='JSON args'></textarea><br><button id="call">Call</button><script>
    const vscodeApi = acquireVsCodeApi();
    document.getElementById('call').addEventListener('click', ()=>{
        let tool = document.getElementById('tool').value;
        let args = {};
        try{ args = JSON.parse(document.getElementById('args').value || '{}'); }catch(e){ document.getElementById('out').innerText = 'Invalid JSON'; return; }
        vscodeApi.postMessage({ command:'call', tool, args });
    });
    window.addEventListener('message', event=>{
        const msg = event.data;
        if(msg.command==='result') document.getElementById('out').innerText = JSON.stringify(msg.result, null, 2);
    });
</script></body></html>`;
    try {
        html = fs.readFileSync(htmlPath, 'utf8');
    } catch (e) {}

    panel.webview.html = html;

    panel.webview.onDidReceiveMessage(async message => {
        if (message.command === 'call') {
            const resp = await callAdapter(message.tool, message.args);
            panel.webview.postMessage({ command: 'result', result: resp });
        }
    });

    return panel;
}

async function callAdapter(tool, args) {
    const fetch = require('node-fetch');
    const cfg = vscode.workspace.getConfiguration('mcp.adapter');
    const baseUrl = (cfg.get('url') || 'http://127.0.0.1:8000').replace(/\/$/, '');
    const token = cfg.get('token') || process.env.MCP_ADAPTER_TOKEN || '';
    const headers = { 'Content-Type': 'application/json' };
    if (token) {
        headers['Authorization'] = `Bearer ${token}`;
    }
    try {
        const res = await fetch(`${baseUrl}/call-tool`, {
            method: 'POST',
            headers,
            body: JSON.stringify({ tool, args })
        });
        return await res.json();
    } catch (e) {
        return { error: String(e) };
    }
}

function activate(context) {
    let disposable = vscode.commands.registerCommand('mcp.callTool', function () {
        createWebviewPanel(context);
    });
    context.subscriptions.push(disposable);
}

function deactivate() {}

module.exports = {
    activate,
    deactivate
};
