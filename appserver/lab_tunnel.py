import paramiko
import select
import socketserver
import threading
import time
import sys

class ForwardServer(socketserver.ThreadingTCPServer):
    daemon_threads = True
    allow_reuse_address = True

class Handler(socketserver.BaseRequestHandler):
    def handle(self):
        try:
            chan = self.ssh_transport.open_channel(
                "direct-tcpip",
                (self.chain_host, self.chain_port),
                self.request.getpeername(),
            )
        except Exception:
            return

        if chan is None:
            return

        while True:
            r, w, x = select.select([self.request, chan], [], [])
            if self.request in r:
                data = self.request.recv(1024)
                if len(data) == 0:
                    break
                chan.send(data)
            if chan in r:
                data = chan.recv(1024)
                if len(data) == 0:
                    break
                self.request.send(data)

        chan.close()
        self.request.close()

def start_tunnel():
    client = paramiko.SSHClient()
    client.set_missing_host_key_policy(paramiko.AutoAddPolicy())
    print("Connecting to lab server 172.17.100.14:3807...")
    client.connect("172.17.100.14", port=3807, username="cirilo", password="1234")
    print("SSH Tunnel connected successfully!")

    transport = client.get_transport()

    def forward(local_port, remote_host, remote_port):
        class SubHandler(Handler):
            chain_host = remote_host
            chain_port = remote_port
            ssh_transport = transport

        server = ForwardServer(("127.0.0.1", local_port), SubHandler)
        server.serve_forever()

    # Forward 8090 -> Remote Container NGINX (8000)
    t1 = threading.Thread(target=forward, args=(8090, "127.0.0.1", 8000), daemon=True)
    t1.start()

    # Forward 3307 -> Remote Container MySQL (3306)
    t2 = threading.Thread(target=forward, args=(3307, "127.0.0.1", 3306), daemon=True)
    t2.start()

    print("Tunnels active:")
    print(" - Backend/NGINX: http://127.0.0.1:8090/cirilo/")
    print(" - Database: 127.0.0.1:3307")

    while True:
        time.sleep(1)

if __name__ == "__main__":
    start_tunnel()
