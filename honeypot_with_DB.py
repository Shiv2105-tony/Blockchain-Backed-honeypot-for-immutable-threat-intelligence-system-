#!/usr/bin/env python3

import socket
import paramiko
import threading
import datetime
import mysql.connector
from mysql.connector import Error

LOG_FILE = "ssh_honeypot.log"

def log_to_mysql(ip, port, username, password, timestamp):
    """Insert SSH attempt into MySQL database"""
    try:
        connection = mysql.connector.connect(
            host='localhost',
            database='honeypot_logs',
            user='honeypot_user',
            password='kali'
        )
        cursor = connection.cursor()
        insert_query = "INSERT INTO ssh_attempts (timestamp, ip, port, username, password) VALUES (%s, %s, %s, %s, %s)"
        cursor.execute(insert_query, (timestamp, ip, port, username, password))
        connection.commit()
        print(f"[MySQL] Log inserted for {ip}:{port}")
    except Error as err:
        print(f"[MySQL] Error: {err}")
    finally:
        if 'connection' in locals() and connection.is_connected():
            cursor.close()
            connection.close()

class HoneyPotSSH(paramiko.ServerInterface):
    def __init__(self, client_addr):
        super().__init__()
        self.client_addr = client_addr  # (ip, port)

    def check_auth_password(self, username: str, password: str) -> int:
        print("check_auth_password called")
        ip, port = self.client_addr
        ts = datetime.datetime.utcnow().isoformat()
        line = f"{ts}, {ip}, {port}, {username}, {password}\n"
        with open(LOG_FILE, "a", encoding="utf-8") as f:
            f.write(line)
        print(f"[{ts}] {ip}:{port} -> user='{username}' pass='{password}'")
        log_to_mysql(ip, port, username, password, ts)
        return paramiko.AUTH_FAILED


def handle_client(client_socket, addr):
    print("handle_client started")
    transport = paramiko.Transport(client_socket)
    server_key = paramiko.RSAKey.generate(2048)
    transport.add_server_key(server_key)
    ssh = HoneyPotSSH(addr)           # pass client address in
    transport.start_server(server=ssh)


def main():
    print("Main function started")
    server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    server_socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    server_socket.bind(('', 2222))
    server_socket.listen(22)

    while True:
        client_socket, addr = server_socket.accept()
        t = threading.Thread(target=handle_client, args=(client_socket, addr), daemon=True)
        t.start()


if __name__ == "__main__":
    main()
