#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Controller (Yönetici) Uygulaması
Tüm agent'ları yöneten, verileri görüntüleyen ve komut gönderen merkezi uygulama.
"""

from flask import Flask, render_template, jsonify, request
from datetime import datetime, timedelta
import threading
import time
import requests
import json

app = Flask(__name__)

# Agent verilerini saklamak için basit bir veri yapısı
agents_data = {}
agents_lock = threading.Lock()

# Agent'ların timeout süresi (saniye) - bu süre içinde veri gelmezse offline sayılır
AGENT_TIMEOUT = 30


def cleanup_offline_agents():
    """Offline agent'ları temizle"""
    while True:
        time.sleep(10)
        current_time = datetime.now()
        
        with agents_lock:
            offline_agents = []
            for hostname, data in agents_data.items():
                last_seen = datetime.fromisoformat(data['last_seen'])
                if (current_time - last_seen).total_seconds() > AGENT_TIMEOUT:
                    offline_agents.append(hostname)
            
            for hostname in offline_agents:
                del agents_data[hostname]
                print(f"Agent offline: {hostname}")


@app.route('/')
def index():
    """Ana sayfa"""
    return render_template('index.html')


@app.route('/api/agents')
def get_agents():
    """Tüm agent'ların listesini döndür"""
    with agents_lock:
        # Offline kontrolü
        current_time = datetime.now()
        agents_list = []
        
        for hostname, data in agents_data.items():
            last_seen = datetime.fromisoformat(data['last_seen'])
            is_online = (current_time - last_seen).total_seconds() <= AGENT_TIMEOUT
            
            agent_info = {
                'hostname': hostname,
                'ip_address': data.get('ip_address', 'N/A'),
                'cpu_percent': data.get('cpu_percent', 0),
                'memory_percent': data.get('memory_percent', 0),
                'memory_used_mb': data.get('memory_used_mb', 0),
                'memory_total_mb': data.get('memory_total_mb', 0),
                'disk_percent': data.get('disk_percent', 0),
                'disk_used_gb': data.get('disk_used_gb', 0),
                'disk_total_gb': data.get('disk_total_gb', 0),
                'last_seen': data['last_seen'],
                'is_online': is_online,
                'agent_port': data.get('agent_port', 8888)
            }
            agents_list.append(agent_info)
        
        # Son görülme zamanına göre sırala
        agents_list.sort(key=lambda x: x['last_seen'], reverse=True)
        
        return jsonify({
            'agents': agents_list,
            'count': len(agents_list)
        })


@app.route('/api/agent/report', methods=['POST'])
def receive_agent_report():
    """Agent'lardan gelen raporları al"""
    try:
        data = request.json
        
        hostname = data.get('hostname')
        if not hostname:
            return jsonify({'error': 'hostname gerekli'}), 400
        
        # Agent portunu belirle (varsayılan 8888)
        agent_port = data.get('agent_port', 8888)
        ip_address = data.get('ip_address', 'N/A')
        
        with agents_lock:
            agents_data[hostname] = {
                **data,
                'last_seen': datetime.now().isoformat(),
                'agent_port': agent_port,
                'ip_address': ip_address
            }
        
        return jsonify({'status': 'ok'}), 200
    
    except Exception as e:
        print(f"Rapor alınırken hata: {e}")
        return jsonify({'error': str(e)}), 500


@app.route('/api/agent/<hostname>/command', methods=['POST'])
def send_command(hostname):
    """Belirli bir agent'a komut gönder"""
    try:
        command_data = request.json
        command = command_data.get('command', '')
        
        if not command:
            return jsonify({'error': 'Komut gerekli'}), 400
        
        # Agent bilgilerini al
        with agents_lock:
            if hostname not in agents_data:
                return jsonify({'error': 'Agent bulunamadı'}), 404
            
            agent_info = agents_data[hostname]
            ip_address = agent_info.get('ip_address', 'N/A')
            agent_port = agent_info.get('agent_port', 8888)
        
        # Agent'a komut gönder
        try:
            agent_url = f"http://{ip_address}:{agent_port}"
            response = requests.post(
                agent_url,
                json={'command': command},
                timeout=10
            )
            
            if response.status_code == 200:
                result = response.json()
                return jsonify({
                    'status': 'success',
                    'result': result
                }), 200
            else:
                return jsonify({
                    'status': 'error',
                    'error': f'Agent yanıt vermedi: {response.status_code}'
                }), 500
        
        except requests.exceptions.RequestException as e:
            return jsonify({
                'status': 'error',
                'error': f'Agent\'a bağlanılamadı: {str(e)}'
            }), 500
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/api/agent/<hostname>')
def get_agent_details(hostname):
    """Belirli bir agent'ın detaylı bilgilerini döndür"""
    with agents_lock:
        if hostname not in agents_data:
            return jsonify({'error': 'Agent bulunamadı'}), 404
        
        data = agents_data[hostname]
        last_seen = datetime.fromisoformat(data['last_seen'])
        current_time = datetime.now()
        is_online = (current_time - last_seen).total_seconds() <= AGENT_TIMEOUT
        
        return jsonify({
            **data,
            'is_online': is_online
        })


if __name__ == '__main__':
    # Offline agent temizleme thread'ini başlat
    cleanup_thread = threading.Thread(target=cleanup_offline_agents, daemon=True)
    cleanup_thread.start()
    
    print("=" * 50)
    print("Controller (Yönetici) Uygulaması")
    print("=" * 50)
    print("Web arayüzü: http://localhost:5000")
    print("API endpoint: http://localhost:5000/api/agents")
    print("=" * 50)
    print()
    
    # Flask uygulamasını başlat
    app.run(host='0.0.0.0', port=5000, debug=True)

