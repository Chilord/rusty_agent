from dotenv import load_dotenv
import os, socket

load_dotenv()
ALLOWED_IPS = [os.getenv("IP"), os.getenv("IP2")]

def check_key(key):
    real_key = os.getenv("KEY")
    if key == real_key:
        return True
    return False

def get_ip_address():
    return socket.gethostbyname(socket.gethostname())

def check_ip():
    ip_addr = get_ip_address()
    if ip_addr in ALLOWED_IPS:
        return True
    return False

def verify(key):
    if check_key(key) and check_ip():
        return True
    return False
if __name__ == "__main__":
    print(get_ip_address())
    print(os.getenv("KEY"))
    print(os.getenv("IP"))
    print(os.getenv("IP2"))