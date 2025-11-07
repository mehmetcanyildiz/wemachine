#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Agent (İstemci) Uygulaması
Her sanal bilgisayarda çalışacak, sistem kaynaklarını ölçüp controller'a gönderen uygulama.
"""

import time
import json
import socket
import requests
import psutil
import threading
from datetime import datetime
from http.server import HTTPServer, BaseHTTPRequestHandler
import subprocess
import os

class AgentHandler(BaseHTTPRequestHandler):
    """HTTP isteklerini işleyen sınıf (komut almak için)"""
    
    def do_POST(self):
        """Controller'dan gelen komutları işle"""
        content_length = int(self.headers['Content-Length'])
        post_data = self.rfile.read(content_length)
        
        try:
            command_data = json.loads(post_data.decode('utf-8'))
            command = command_data.get('command', '')
            result = self.execute_command(command)
            
            response = {
                'status': 'success',
                'result': result,
                'timestamp': datetime.now().isoformat()
            }
        except Exception as e:
            response = {
                'status': 'error',
                'error': str(e),
                'timestamp': datetime.now().isoformat()
            }
        
        self.send_response(200)
        self.send_header('Content-type', 'application/json')
        self.send_header('Access-Control-Allow-Origin', '*')
        self.end_headers()
        self.wfile.write(json.dumps(response).encode('utf-8'))
    
    def do_GET(self):
        """Durum sorgusu için GET isteği"""
        self.send_response(200)
        self.send_header('Content-type', 'application/json')
        self.send_header('Access-Control-Allow-Origin', '*')
        self.end_headers()
        
        response = {
            'status': 'online',
            'hostname': socket.gethostname(),
            'timestamp': datetime.now().isoformat()
        }
        self.wfile.write(json.dumps(response).encode('utf-8'))
    
    def log_message(self, format, *args):
        """Log mesajlarını bastır (isteğe bağlı)"""
        pass
    
    def execute_command(self, command):
        """Uzaktan komutları çalıştır"""
        if command.startswith('start:'):
            # Program başlat: start:notepad.exe
            program = command[6:].strip()
            try:
                subprocess.Popen(program, shell=True)
                return f"Program başlatıldı: {program}"
            except Exception as e:
                return f"Hata: {str(e)}"
        
        elif command.startswith('kill:'):
            # Program kapat: kill:notepad.exe
            program = command[5:].strip()
            try:
                if os.name == 'nt':  # Windows
                    subprocess.run(['taskkill', '/F', '/IM', program], 
                                 capture_output=True, text=True)
                return f"Program kapatıldı: {program}"
            except Exception as e:
                return f"Hata: {str(e)}"
        
        elif command == 'shutdown':
            # Bilgisayarı kapat
            try:
                if os.name == 'nt':  # Windows
                    subprocess.run(['shutdown', '/s', '/t', '10'], 
                                 capture_output=True, text=True)
                return "Bilgisayar 10 saniye içinde kapatılacak"
            except Exception as e:
                return f"Hata: {str(e)}"
        
        elif command == 'restart':
            # Bilgisayarı yeniden başlat
            try:
                if os.name == 'nt':  # Windows
                    subprocess.run(['shutdown', '/r', '/t', '10'], 
                                 capture_output=True, text=True)
                return "Bilgisayar 10 saniye içinde yeniden başlatılacak"
            except Exception as e:
                return f"Hata: {str(e)}"
        
        elif command.startswith('run:'):
            # Genel komut çalıştır: run:dir
            cmd = command[4:].strip()
            try:
                result = subprocess.run(cmd, shell=True, capture_output=True, 
                                      text=True, timeout=30)
                return {
                    'stdout': result.stdout,
                    'stderr': result.stderr,
                    'returncode': result.returncode
                }
            except Exception as e:
                return f"Hata: {str(e)}"
        
        else:
            return f"Bilinmeyen komut: {command}"


class Agent:
    """Ana Agent sınıfı"""
    
    def __init__(self, controller_url='http://localhost:5000', agent_port=8888, 
                 report_interval=5):
        """
        Args:
            controller_url: Controller'ın URL'i
            agent_port: Agent'ın dinleyeceği port (komut almak için)
            report_interval: Controller'a veri gönderme aralığı (saniye)
        """
        self.controller_url = controller_url.rstrip('/')
        self.agent_port = agent_port
        self.report_interval = report_interval
        self.hostname = socket.gethostname()
        self.ip_address = self.get_local_ip()
        self.running = False
        self.server = None
        
    def get_local_ip(self):
        """Yerel IP adresini al"""
        try:
            s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
            s.connect(("8.8.8.8", 80))
            ip = s.getsockname()[0]
            s.close()
            return ip
        except:
            return "127.0.0.1"
    
    def get_system_stats(self):
        """CPU ve RAM kullanımını ölç"""
        try:
            cpu_percent = psutil.cpu_percent(interval=1)
            memory = psutil.virtual_memory()
            disk = psutil.disk_usage('/')
            
            stats = {
                'hostname': self.hostname,
                'ip_address': self.ip_address,
                'cpu_percent': cpu_percent,
                'memory_percent': memory.percent,
                'memory_total_mb': memory.total / (1024 * 1024),
                'memory_used_mb': memory.used / (1024 * 1024),
                'memory_available_mb': memory.available / (1024 * 1024),
                'disk_percent': disk.percent,
                'disk_total_gb': disk.total / (1024 * 1024 * 1024),
                'disk_used_gb': disk.used / (1024 * 1024 * 1024),
                'timestamp': datetime.now().isoformat()
            }
            return stats
        except Exception as e:
            print(f"Sistem istatistikleri alınırken hata: {e}")
            return None
    
    def send_stats_to_controller(self):
        """Sistem istatistiklerini controller'a gönder"""
        stats = self.get_system_stats()
        if not stats:
            return
        
        try:
            response = requests.post(
                f"{self.controller_url}/api/agent/report",
                json=stats,
                timeout=5
            )
            if response.status_code == 200:
                print(f"[{datetime.now().strftime('%H:%M:%S')}] Veriler controller'a gönderildi")
            else:
                print(f"[{datetime.now().strftime('%H:%M:%S')}] Controller yanıt vermedi: {response.status_code}")
        except requests.exceptions.RequestException as e:
            print(f"[{datetime.now().strftime('%H:%M:%S')}] Controller'a bağlanılamadı: {e}")
    
    def start_command_server(self):
        """Komut almak için HTTP sunucusunu başlat"""
        def run_server():
            server_address = ('', self.agent_port)
            self.server = HTTPServer(server_address, AgentHandler)
            print(f"Komut sunucusu {self.agent_port} portunda başlatıldı")
            self.server.serve_forever()
        
        server_thread = threading.Thread(target=run_server, daemon=True)
        server_thread.start()
    
    def start_reporting(self):
        """Controller'a düzenli olarak veri göndermeyi başlat"""
        self.running = True
        print(f"Agent başlatıldı - Controller: {self.controller_url}")
        print(f"Hostname: {self.hostname}, IP: {self.ip_address}")
        print(f"Raporlama aralığı: {self.report_interval} saniye")
        
        while self.running:
            self.send_stats_to_controller()
            time.sleep(self.report_interval)
    
    def run(self):
        """Agent'ı çalıştır"""
        # Komut sunucusunu başlat
        self.start_command_server()
        
        # Raporlama döngüsünü başlat
        try:
            self.start_reporting()
        except KeyboardInterrupt:
            print("\nAgent durduruluyor...")
            self.running = False
            if self.server:
                self.server.shutdown()


if __name__ == '__main__':
    import sys
    
    # Varsayılan ayarlar
    controller_url = 'http://localhost:5000'
    agent_port = 8888
    report_interval = 5
    
    # Komut satırı argümanlarını kontrol et
    if len(sys.argv) > 1:
        controller_url = sys.argv[1]
    if len(sys.argv) > 2:
        agent_port = int(sys.argv[2])
    if len(sys.argv) > 3:
        report_interval = int(sys.argv[3])
    
    print("=" * 50)
    print("Agent (İstemci) Uygulaması")
    print("=" * 50)
    print(f"Kullanım: python agent.py [controller_url] [agent_port] [report_interval]")
    print(f"Örnek: python agent.py http://192.168.1.100:5000 8888 5")
    print("=" * 50)
    print()
    
    agent = Agent(
        controller_url=controller_url,
        agent_port=agent_port,
        report_interval=report_interval
    )
    agent.run()

