// Required stuff
const path = require("path");
const vscode = require("vscode");
const cp = require("child_process");

const {
    LanguageClient,
    StreamInfo
} = require("vscode-languageclient/node");


// vscode calls this method once when the extension is activated
function activate(context) {
    const serverScript = path.join(
        context.extensionPath, // context.extensionPath is the path provided by vscode its the folder where our extension is currently
        //basically path to server
        "..",
        "server",
        "server.py"
    );

    //this function is called by language client when its ready to start 
    const serverOptions = () => {
        const serverProcess = cp.spawn("python", [serverScript]); // spawns python server.py (serverScript) as child process
        return Promise.resolve({
            reader: serverProcess.stdout,
            writer: serverProcess.stdin
        }); //returns streamInfo object 
    };

    const clientOptions = {
        documentSelector: [{ scheme: "file", language: "python" }], // tells the client to only activate for files that are on disk not unsaved virual and untitled ones and for language python
        synchronize: {
            fileEvents: vscode.workspace.createFileSystemWatcher('**/*.py') //watches for .py file changes if u create/rename/delete it in workspace
        }
    };

    const client = new LanguageClient(
        "supersanchayintellisense", //id of the language server
        "supersanchayintellisense Language Server", //name of the language server
        serverOptions,
        clientOptions
    ); //creates language client instance

    context.subscriptions.push(client.start());
}

function deactivate() {

}

module.exports = {
    activate,
    deactivate
};