package main

import (
	"bufio"
	"encoding/json"
	"fmt"
	"io"
	"os"
	"strconv"
	"strings"
)

type Request struct {
	JsonRPC string `json:"jsonrpc"`
	ID      int    `json:"id"`
	Method  string `json:"method"`
}

var reader *bufio.Reader

func readJSON() *Request {
	contentLen := 0

	for {
		line, err := reader.ReadString('\n')
		if err != nil {
			return nil
		}
		line = strings.TrimSpace(line)
		if line == "" {
			break
		}
		if strings.HasPrefix(line, "Content-Length:") {
			numStr := strings.TrimSpace(strings.Split(line, ":")[1])
			contentLen, _ = strconv.Atoi(numStr)
		}
	}

	if contentLen == 0 {
		return nil
	}

	body := make([]byte, contentLen)
	_, err := io.ReadFull(reader, body)
	if err != nil {
		return nil
	}

	var req Request
	json.Unmarshal(body, &req)
	return &req
}

func sendMessage(msg any) {
	body, _ := json.Marshal(msg)
	header := fmt.Sprintf("Content-Length: %d\r\n\r\n", len(body))
	os.Stdout.Write([]byte(header))
	os.Stdout.Write(body)
}

func handleInitialize(req *Request) map[string]any {
	log("Language Server Started")
	return map[string]any{
		"jsonrpc": "2.0",
		"id":      req.ID,
		"result": map[string]any{
			"capabilities": map[string]any{
				"textDocumentSync": 1,
				"completionProvider": map[string]any{
					"resolveProvider":   false,
					"triggerCharacters": []string{"."},
				},
			},
		},
	}
}

func handleCompletion(req *Request) map[string]any {
	keywords := []string{
		"def", "class", "import", "return", "if", "else",
		"elif", "for", "while", "try", "except", "print",
		"supersanchay", "supermanRx", "batman", "robin",
	}

	items := make([]map[string]any, 0)
	for _, kw := range keywords {
		items = append(items, map[string]any{
			"label": kw,
			"kind":  14,
		})
	}

	return map[string]any{
		"jsonrpc": "2.0",
		"id":      req.ID,
		"result": map[string]any{
			"isIncomplete": false,
			"items":        items,
		},
	}
}

func log(msg string) {
	fmt.Fprintf(os.Stderr, "[LSP Server] %s\n", msg)
}

func main() {
	reader = bufio.NewReader(os.Stdin)

	for {
		req := readJSON()
		if req == nil {
			continue
		}

		log("Received method: " + req.Method)

		switch req.Method {
		case "initialize":
			sendMessage(handleInitialize(req))

		case "initialized":

		case "textDocument/completion":
			sendMessage(handleCompletion(req))

		case "shutdown":
			sendMessage(map[string]any{
				"jsonrpc": "2.0",
				"id":      req.ID,
				"result":  nil,
			})
			return

		case "exit":
			return
		}
	}
}
