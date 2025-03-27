# server.py (Run this on Windows 11 - primary laptop)
import socket
import pyautogui
import win32api
import win32con
import struct
import threading
from screeninfo import get_monitors


class MouseServer:
    def __init__(self, host='0.0.0.0', port=12345):
        self.host = host
        self.port = port
        self.server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        self.server_socket.bind((self.host, self.port))
        self.server_socket.listen(1)
        self.primary_screen = self.get_primary_screen_size()
        self.is_mouse_on_primary = True
        self.last_position = (0, 0)

    def get_primary_screen_size(self):
        monitors = get_monitors()
        for m in monitors:
            if m.is_primary:
                return (m.width, m.height)
        return (1920, 1080)  # fallback default

    def monitor_mouse(self):
        while True:
            x, y = pyautogui.position()
            if self.is_mouse_on_primary:
                # Check if mouse has moved to the right edge
                if x >= self.primary_screen[0] - 1:
                    self.is_mouse_on_primary = False
                    self.client_socket.send(struct.pack('!II', x, y))
                    # Hide cursor on primary screen
                    win32api.ShowCursor(False)
            self.last_position = (x, y)

    def start(self):
        print(f"Server listening on {self.host}:{self.port}")
        self.client_socket, addr = self.server_socket.accept()
        print(f"Connected to client at {addr}")

        # Start mouse monitoring in a separate thread
        monitor_thread = threading.Thread(target=self.monitor_mouse)
        monitor_thread.daemon = True
        monitor_thread.start()

        try:
            while True:
                # Receive position updates from client
                data = self.client_socket.recv(8)
                if not data:
                    break
                x, y = struct.unpack('!II', data)
                if x <= 0:  # Mouse moved back to primary screen
                    self.is_mouse_on_primary = True
                    win32api.ShowCursor(True)
                    pyautogui.moveTo(self.primary_screen[0] - 2, y)
        except:
            self.cleanup()

    def cleanup(self):
        win32api.ShowCursor(True)
        self.client_socket.close()
        self.server_socket.close()


if __name__ == '__main__':
    server = MouseServer()
    server.start()