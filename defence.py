import http.server
import threading
import psutil
import time
 
KILL_JONATHAN=True
 
# This kinda has to be run locally to do the killing but here's where to put the server.
HOST = "127.0.0.1"
PORT = 80
 
# Allow just one connection at a time via a semaphore.
mySemaphore=threading.BoundedSemaphore(1)
 
 
def animation_frames():
    while True:
        yield "I'm sorry Jonathan, your Sillycat privileges have been revoked."
 
# Given a local port number of a connection request, acquire it's process ID.
#   Iterate over each network connection and return the PID of the one matching all conditions.
def localPort2PID(lport):
    for conn in psutil.net_connections(kind="tcp"):
        if( conn.pid                        # Ensure result has a PID
            and conn.laddr and conn.raddr   # Make sure addresses and ports exist first to avoid errors if not
            and conn.laddr.port==lport      # Check if it has the desired local port
            and conn.raddr.ip==HOST         # For safety, check this is a connection to the sillycats
            and conn.raddr.port==PORT       # Same idea as above
        ):
            return conn.pid                 # Return the PID of the connection that matches all conditions
    return None                             # Return None if the process cannot be found.
 
 
# Given a local port number of a connection request, kill its source terminal window.
def killTerminalWindow(lport,first):
    try:
        # Get the cURL process making the web request.
        thecURL=psutil.Process(localPort2PID(lport))
 
        # Get the newly spawned window that spawned the cURL request
        theTerm=thecURL.parent()
 
        # Get the terminal that spawned the new window, likely the infinite loop
        jonathan=theTerm.parent()
        print(jonathan.parent())
 
        # Kill the processes, children first to avoid orphaned processes
        
        if(not first):
            thecURL.kill()
            theTerm.kill()
        if(KILL_JONATHAN):
            jonathan.kill()
 
        # Note: Killing Jonathan feels like a bad idea but in testing this never seems to be an issue.
        #   In any event jonathan never seems to resolve to anything killable aside from a terminal window.
 
        return True # Return True if the processes have been successfully killed.
 
    # This feels like something could and likely will go wrong here…
    except Exception as error:
        print(error)
        return False
 
 
class myWebServer(http.server.BaseHTTPRequestHandler):
 
    def do_GET(self):
        hostname=self.headers.get("Host","unknown") # Currently unused, just incase I need to verify sillycat.cc for some reason
 
        # Get the port number of the requesting client so that it may be used to locate the requesting process if needed
        requestersPort=self.client_address[1]
 
        # Acquire semaphore if available.  Otherwise, block this request and kill the requesting local process
        if not mySemaphore.acquire(blocking=False):
            killTerminalWindow(requestersPort,False)
            self.send_response(429)
            return
 
        # Return the site if the semaphore has been obtained
        killTerminalWindow(requestersPort,True)
        try:
            self.connection.settimeout(5)
 
            self.send_response(200)
            self.send_header(
                "Content-Type",
                "text/plain; charset=utf-8"
            )
            self.send_header("Cache-Control", "no-cache")
            self.send_header("Connection", "close")
            self.end_headers()
 
            # Stream frames without a Content-Length header.
            for frame in animation_frames():
 
                # ANSI escape codes: clear screen, move cursor home.
                content = "\033[2J\033[H" + frame
 
                self.wfile.write(content.encode("utf-8"))
                self.wfile.flush()
 
                time.sleep(1)
 
        # If any errors occur, log em
        except Exception as error:
            print(error)
 
        # When connection is closed, be it by error or not, disconnect and release the semaphore
        finally:
            self.close_connection=True
            mySemaphore.release()
 
 
 
http.server.ThreadingHTTPServer((HOST,PORT),myWebServer).serve_forever()
 
