import sseclient
import requests
import json

def run_mcp_client(server_url):
    print(f"Connecting to SSE server at: {server_url}")
    try:
        session = requests.Session()
        response = session.get(server_url, stream=True)
        response.raise_for_status() # Raise an exception for bad status codes (4xx or 5xx)

        current_event = {"event": "message", "data": ""}
        for line in response.iter_lines(decode_unicode=True):
            if line.startswith("event:"):
                current_event["event"] = line[len("event:"):].strip()
            elif line.startswith("data:"):
                # SSE allows multiple data lines, concatenate with newline
                if current_event["data"]:
                    current_event["data"] += "\n"
                current_event["data"] += line[len("data:"):].strip()
            elif not line.strip(): # Empty line indicates end of event
                if current_event["data"] or current_event["event"] != "message": # Only process if there's data or a custom event type
                    if current_event["event"] == ": ping":
                        pass # Ignore ping events
                    else:
                        print(f"Received event: {current_event['event']}")
                        if current_event["data"]:
                            try:
                                data = json.loads(current_event["data"])
                                print(f"Data: {json.dumps(data, indent=2)}")
                            except json.JSONDecodeError:
                                print(f"Raw Data (not JSON): {current_event['data']}")
                        else:
                            print("No data in event.")
                current_event = {"event": "message", "data": ""} # Reset for next event
            # else: # Ignore other lines like 'id:' or comments ': '

    except requests.exceptions.ConnectionError as e:
        print(f"Connection error: {e}")
    except Exception as e:
        print(f"An unexpected error occurred: {e}")

if __name__ == "__main__":
    config = {
        "mcpServers": {
            "mcp_agent": {
                "url": "http://172.1.0.154:9082/sse",
                "disabled": False,
                "autoApprove": []
            }
        }
    }
    server_url = config["mcpServers"]["mcp_agent"]["url"]
    run_mcp_client(server_url)
