import socket
import threading
import os
import sys

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
from utils.protocol import SEPARATOR, BUFFER_SIZE, PORT

# Ganti dengan IP Public AWS kamu nantinya. Untuk test lokal biarkan 127.0.0.1
SERVER_HOST = '127.0.0.1' 

def receive_messages(conn):
    buffer = b""
    while True:
        try:
            while b"\n" not in buffer:
                chunk = conn.recv(BUFFER_SIZE)
                if not chunk: return
                buffer += chunk
            
            header_bytes, buffer = buffer.split(b"\n", 1)
            header = header_bytes.decode('utf-8')
            mode, sender, targets, data_type, filename, file_size_str = header.split(SEPARATOR)
            file_size = int(file_size_str)
            
            bytes_received = len(buffer)
            payload = buffer
            
            while bytes_received < file_size:
                bytes_to_read = min(BUFFER_SIZE, file_size - bytes_received)
                chunk = conn.recv(bytes_to_read)
                payload += chunk
                bytes_received += len(chunk)
            
            buffer = b"" # Sisa byte untuk pesan berikutnya
            
            if data_type == "TEXT":
                print(f"\n[{sender} via {mode}]: {payload.decode('utf-8')}")
            elif data_type == "FILE":
                save_path = os.path.join("downloads", filename)
                with open(save_path, "wb") as f:
                    f.write(payload)
                print(f"\n[+] Berhasil menerima file {filename} dari {sender} (Tersimpan di client/downloads/)")
                
        except Exception as e:
            print("\n[!] Terputus dari server.")
            break

def start_client():
    if not os.path.exists("downloads"): os.makedirs("downloads")
    if not os.path.exists("uploads"): os.makedirs("uploads")

    client = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    try:
        client.connect((SERVER_HOST, PORT))
    except Exception as e:
        print(f"Gagal koneksi ke {SERVER_HOST}:{PORT} -> {e}")
        return

    username = input("Masukkan username kamu: ")
    client.sendall(username.encode('utf-8'))
    
    recv_thread = threading.Thread(target=receive_messages, args=(client,))
    recv_thread.daemon = True
    recv_thread.start()
    
    print("\n=== PANDUAN PENGGUNAAN ===")
    print("Format: MODE | TARGET | TEXT/FILE | ISI_PESAN_ATAU_NAMA_FILE")
    print("Contoh Text Unicast: UNICAST | user2 | TEXT | Halo ini 5 kata")
    print("Contoh Text Multicast: MULTICAST | user2,user3 | TEXT | Halo kalian berdua")
    print("Contoh File Broadcast: BROADCAST | ALL | FILE | gambar.jpg\n")
    
    while True:
        cmd = input("")
        if cmd.lower() == 'exit':
            client.close()
            break
            
        try:
            parts = cmd.split(" | ")
            mode, target, data_type, content = parts[0], parts[1], parts[2], parts[3]
            
            if data_type == "TEXT":
                file_size = len(content.encode('utf-8'))
                header = f"{mode}{SEPARATOR}{username}{SEPARATOR}{target}{SEPARATOR}TEXT{SEPARATOR}none{SEPARATOR}{file_size}\n"
                client.sendall(header.encode('utf-8') + content.encode('utf-8'))
                
            elif data_type == "FILE":
                filepath = os.path.join("uploads", content)
                if not os.path.exists(filepath):
                    print(f"[!] File {content} tidak ditemukan di folder uploads!")
                    continue
                    
                file_size = os.path.getsize(filepath)
                header = f"{mode}{SEPARATOR}{username}{SEPARATOR}{target}{SEPARATOR}FILE{SEPARATOR}{content}{SEPARATOR}{file_size}\n"
                client.sendall(header.encode('utf-8'))
                
                with open(filepath, "rb") as f:
                    while True:
                        bytes_read = f.read(BUFFER_SIZE)
                        if not bytes_read: break
                        client.sendall(bytes_read)
            print("[+] Terkirim.")
        except Exception as e:
            print("[!] Format salah atau koneksi error. Pastikan menggunakan pemisah ' | '")

if __name__ == "__main__":
    start_client()