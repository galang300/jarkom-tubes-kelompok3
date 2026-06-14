import socket
import threading
import sys
import os

# Tambahkan path agar bisa import dari utils
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
from utils.protocol import SEPARATOR, BUFFER_SIZE, PORT

HOST = '0.0.0.0'
clients = {}

def handle_client(conn, addr, username):
    print(f"[NEW CONNECTION] {username} connected from {addr}.")
    buffer = b""
    while True:
        try:
            # Baca header sampai ketemu newline (\n)
            while b"\n" not in buffer:
                chunk = conn.recv(BUFFER_SIZE)
                if not chunk: raise ConnectionResetError
                buffer += chunk
            
            header_bytes, buffer = buffer.split(b"\n", 1)
            header = header_bytes.decode('utf-8')
            mode, sender, targets, data_type, filename, file_size_str = header.split(SEPARATOR)
            file_size = int(file_size_str)
            
            # Tentukan target
            target_conns = []
            if mode == "BROADCAST":
                target_conns = [c for u, c in clients.items() if u != sender]
            elif mode in ["MULTICAST", "UNICAST"]:
                target_list = targets.split(",")
                target_conns = [clients[u] for u in target_list if u in clients]

            # Forward Header
            for t_conn in target_conns:
                t_conn.sendall((header + "\n").encode('utf-8'))
            
            # Forward Payload Biner
            bytes_received = len(buffer)
            for t_conn in target_conns:
                t_conn.sendall(buffer)
                
            while bytes_received < file_size:
                bytes_to_read = min(BUFFER_SIZE, file_size - bytes_received)
                chunk = conn.recv(bytes_to_read)
                if not chunk: break
                for t_conn in target_conns:
                    t_conn.sendall(chunk)
                bytes_received += len(chunk)
            
            buffer = b"" # Reset buffer
            print(f"[RELAY] {mode} from {sender} to {targets} ({data_type})")
            
        except Exception as e:
            print(f"[DISCONNECT] {username} disconnected.")
            if username in clients:
                del clients[username]
            conn.close()
            break

def start_server():
    server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    server.bind((HOST, PORT))
    server.listen()
    print(f"[STARTING] Multithread Server is listening on {HOST}:{PORT}")
    
    while True:
        conn, addr = server.accept()
        username = conn.recv(1024).decode('utf-8')
        clients[username] = conn
        thread = threading.Thread(target=handle_client, args=(conn, addr, username))
        thread.start()

if __name__ == "__main__":
    start_server()