import socket
import sys
import os

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
from utils.protocol import SEPARATOR, BUFFER_SIZE, PORT

HOST = '0.0.0.0'

def start_single_server():
    server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    server.bind((HOST, int(PORT)+1)) # Gunakan port 5051 agar tidak bentrok
    server.listen(1)
    print(f"[STARTING] Single Thread Server is listening on {HOST}:{int(PORT)+1}")
    
    while True:
        conn, addr = server.accept()
        print(f"[CONNECTION] {addr} connected.")
        # Logic single thread disederhanakan untuk demo responsi (menerima dan merespon langsung)
        # Dalam implementasi nyata, ini akan memblokir client lain.
        data = conn.recv(1024)
        if data:
            print(f"Received data size: {len(data)} bytes")
            conn.sendall(b"ACK dari Single Thread Server\n")
        conn.close()

if __name__ == "__main__":
    start_single_server()