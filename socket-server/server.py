# server.py
import socket
import os
import datetime

HOST = '127.0.0.1'
PORT = 8000

# 요청 저장 폴더 생성
os.makedirs("request", exist_ok=True)

with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
    s.bind((HOST, PORT))
    s.listen()
    print(f"[*] Listening on {HOST}:{PORT}")

    while True:
        conn, addr = s.accept()
        with conn:
            print(f"[*] Connected by {addr}")
            data = b""
            while True:
                chunk = conn.recv(4096)
                if not chunk:
                    break
                data += chunk

            # ---- 실습 1: 요청 전체를 .bin 파일로 저장 ----
            filename = datetime.datetime.now().strftime("%Y-%m-%d-%H-%M-%S") + ".bin"
            filepath = os.path.join("request", filename)
            with open(filepath, "wb") as f:
                f.write(data)

            print(f"[*] Saved request as {filepath}")

            # 응답 보내기
            conn.sendall(b"HTTP/1.1 200 OK\r\nContent-Type: text/plain\r\n\r\nSaved request")