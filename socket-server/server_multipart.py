import socket
import os
import datetime

HOST = '127.0.0.1'
PORT = 8000

os.makedirs("request", exist_ok=True)
os.makedirs("images", exist_ok=True)

with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
    s.bind((HOST, PORT))
    s.listen()
    print(f"[*] Listening on {HOST}:{PORT}")

    while True:
        conn, addr = s.accept()
        with conn:
            print(f"[*] Connected by {addr}")

            # 1) 먼저 헤더 부분 읽기 (헤더 끝은 \r\n\r\n)
            headers = b""
            while b"\r\n\r\n" not in headers:
                headers += conn.recv(1)

            # 2) Content-Length 파싱
            header_text = headers.decode(errors="ignore")
            content_length = 0
            for line in header_text.split("\r\n"):
                if line.lower().startswith("content-length:"):
                    content_length = int(line.split(":")[1].strip())

            # 3) 본문 읽기
            body = b""
            while len(body) < content_length:
                body += conn.recv(4096)

            data = headers + body

            # ---- 실습 1: 요청 전체 저장 ----
            filename = datetime.datetime.now().strftime("%Y-%m-%d-%H-%M-%S") + ".bin"
            filepath = os.path.join("request", filename)
            with open(filepath, "wb") as f:
                f.write(data)
            print(f"[*] Saved request as {filepath}")

            # ---- 실습 2: 이미지 추출 ----
            if b"Content-Type: image" in data:
                # boundary 추출
                boundary = None
                for line in header_text.split("\r\n"):
                    if "boundary=" in line:
                        boundary = "--" + line.split("boundary=")[1]
                        break

                if boundary:
                    parts = data.split(boundary.encode())
                    for part in parts:
                        if b"Content-Type: image" in part and b"\r\n\r\n" in part:
                            headers, img = part.split(b"\r\n\r\n", 1)
                            img = img.strip(b"\r\n--")
                            imgname = datetime.datetime.now().strftime("%Y-%m-%d-%H-%M-%S") + ".png"
                            imgpath = os.path.join("images", imgname)
                            with open(imgpath, "wb") as f:
                                f.write(img)
                            print(f"[*] Saved image as {imgpath}")

            # ---- 응답 ----
            conn.sendall(
                b"HTTP/1.1 200 OK\r\nContent-Type: text/plain\r\n\r\nSaved request + image"
            )