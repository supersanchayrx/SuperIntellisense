import sys
import json
import os

# On Windows, stdin/stdout must be in binary mode for LSP ai generated code this win api thingy 
if sys.platform == "win32":
    import msvcrt
    msvcrt.setmode(sys.stdin.fileno(), os.O_BINARY)
    msvcrt.setmode(sys.stdout.fileno(), os.O_BINARY)

def read_json():
    #this method is the core parsing method

    contentLen = 0 #this the number of char that the server would be reading 

    while True:
        # line = sys.stdin.readline() #-> mine was wrong 
        line = sys.stdin.buffer.readline().decode("utf-8") #ai generated 
        if line == "\r\n": #this regex would be for end of the header
            break
        #ai generated ---
        if line == "":
            # stdin closed
            return None
        #ai generated done ---
        if line.startswith("Content-Length:"): #this is to grab the number after this message title as 
            contentLen=int(line.split(":")[1].strip())

    if contentLen == 0:
        return None
    
    #content = sys.stdin.read(contentLen) 
    content = sys.stdin.buffer.read(contentLen).decode("utf-8") #ai generated 
    return json.loads(content)

def send_message(message):
    #send the json rpc message with LSP header
    response = json.dumps(message)
    #sys.stdout.write(f"Content-Length: {len(response)}\r\n\r\n{response}")
    #sys.stdout.flush()

    #ai generated ---
    response_bytes = response.encode("utf-8")
    header = f"Content-Length: {len(response_bytes)}\r\n\r\n"
    sys.stdout.buffer.write(header.encode("utf-8"))
    sys.stdout.buffer.write(response_bytes)
    sys.stdout.buffer.flush()
    #ai generated done ---

def handle_initialize(request):

    #print("Language Server Started", file=sys.stderr) #-> was log
    log("Language Server Started") #ai generated 
    #this is the initial method/request the editor makes and inquires the server what all capabilities does it have
    return{
        "jsonrpc" : "2.0",
        "id" : request["id"],
        "result" :{
            "capabilities" : {
                "textDocumentSync" : 1,
                "completionProvider" : {
                    "resolveProvider" : False,
                    "triggerCharacters":["."]
                }
            }
        }
    }

def handle_completion(request):
    #literally what the naem suggests
    keywords = [
        "def", "class", "import", "return", "if", "else",
        "elif", "for", "while", "try", "except", "print"
    ]

    items = [{"label" : kw, "kind" : 14} for kw in keywords]

    return {
        "jsonrpc" : "2.0",
        "id" : request["id"],
        "result" : {
            "isIncomplete" : False,
            "items" : items
        } 
    }
#ai generated ---   
def log(msg):
    # stderr is safe for debug logging (won't interfere with LSP protocol on stdout)
    sys.stderr.write(f"[LSP Server] {msg}\n")
    sys.stderr.flush()
#ai generated done ---

def main():
    while True:
        request = read_json()
        if request is None:
            continue

        method = request.get("method")
        log(f"Received method: {method}") # ai generated 

        if method == "initialize":
            send_message(handle_initialize(request))

        #ai generated ---
        elif method == "initialized":
            # notification, no response needed
            pass
        #ai generated ---

        elif method == "textDocument/completion":
            send_message(handle_completion(request))

        elif method == "shutdown":
            send_message({
                "jsonrpc": "2.0",
                "id": request["id"],
                "result": None
            })
            break

        elif method == "exit":
            break

if __name__ == "__main__":
    main()