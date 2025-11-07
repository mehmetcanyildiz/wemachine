# Agent Yönetim Sistemi

Windows 7 sanal bilgisayarlar için merkezi yönetim sistemi. Her sanal bilgisayarda çalışan agent'lar sistem kaynaklarını ölçer ve merkezi controller'a gönderir. Controller üzerinden tüm agent'ları görüntüleyebilir ve uzaktan komut gönderebilirsiniz.

## Özellikler

- ✅ **Otomatik Sistem İzleme**: CPU, RAM ve Disk kullanımını otomatik olarak ölçer
- ✅ **Merkezi Yönetim**: Tüm agent'ları tek bir web arayüzünden yönetin
- ✅ **Uzaktan Komut Gönderme**: Agent'lara komut göndererek program açma/kapama, yeniden başlatma gibi işlemler yapabilirsiniz
- ✅ **Gerçek Zamanlı Güncelleme**: Veriler otomatik olarak güncellenir
- ✅ **Tamamen Ücretsiz**: Tüm kütüphaneler açık kaynak ve ücretsiz

## Kurulum

### 1. Python Kurulumu

Her iki uygulama için Python 3.6 veya üzeri gereklidir. Windows 7 için Python 3.8.x önerilir.

[Python İndirme Sayfası](https://www.python.org/downloads/)

### 2. Bağımlılıkları Yükleme

Controller ve Agent bilgisayarlarında ayrı ayrı:

```bash
pip install -r requirements.txt
```

Veya tek tek:

```bash
pip install flask requests psutil
```

## Kullanım

### Controller (Yönetici) Uygulaması

Controller'ı yönetici bilgisayarında çalıştırın:

```bash
cd controller
python controller.py
```

Controller başladıktan sonra web tarayıcınızda şu adresi açın:
```
http://localhost:5000
```

**Önemli**: Controller'ın IP adresini not edin. Agent'lar bu IP'ye bağlanacak.

IP adresinizi öğrenmek için:
- Windows: `ipconfig` komutunu çalıştırın
- IP adresi genellikle `192.168.x.x` formatındadır

### Agent (İstemci) Uygulaması

Her sanal bilgisayarda agent'ı çalıştırın:

```bash
cd agent
python agent.py http://CONTROLLER_IP:5000
```

**Örnek:**
```bash
python agent.py http://192.168.1.100:5000
```

#### Gelişmiş Kullanım

Agent'ı özelleştirmek için:

```bash
python agent.py [CONTROLLER_URL] [AGENT_PORT] [REPORT_INTERVAL]
```

**Parametreler:**
- `CONTROLLER_URL`: Controller'ın tam URL'i (örn: `http://192.168.1.100:5000`)
- `AGENT_PORT`: Agent'ın komut almak için dinleyeceği port (varsayılan: 8888)
- `REPORT_INTERVAL`: Controller'a veri gönderme aralığı saniye cinsinden (varsayılan: 5)

**Örnek:**
```bash
python agent.py http://192.168.1.100:5000 8888 10
```

## Komutlar

Controller web arayüzünden agent'lara şu komutları gönderebilirsiniz:

### Program Başlatma
```
start:notepad.exe
start:calc.exe
start:cmd.exe
```

### Program Kapatma
```
kill:notepad.exe
kill:chrome.exe
```

### Sistem Komutları
```
restart        # Bilgisayarı yeniden başlat (10 saniye sonra)
shutdown       # Bilgisayarı kapat (10 saniye sonra)
```

### Genel Komut Çalıştırma
```
run:dir
run:ipconfig
run:tasklist
```

## Ağ Yapılandırması

### Güvenlik Duvarı Ayarları

Windows 7'de güvenlik duvarı ayarlarını yapılandırmanız gerekebilir:

1. **Controller için** (Port 5000):
   - Windows Güvenlik Duvarı > Gelen Kurallar > Yeni Kural
   - Port > TCP > 5000
   - Bağlantıya izin ver

2. **Agent için** (Port 8888):
   - Windows Güvenlik Duvarı > Gelen Kurallar > Yeni Kural
   - Port > TCP > 8888
   - Bağlantıya izin ver

### Ağ Bağlantısı

- Tüm sanal bilgisayarlar aynı ağda olmalı
- Controller'ın IP adresi agent'lardan erişilebilir olmalı
- Agent'ların IP adresleri controller'dan erişilebilir olmalı

## Sorun Giderme

### Agent Controller'a Bağlanamıyor

1. Controller'ın çalıştığından emin olun
2. IP adresinin doğru olduğunu kontrol edin
3. Güvenlik duvarı ayarlarını kontrol edin
4. Ağ bağlantısını test edin: `ping CONTROLLER_IP`

### Controller Agent'ları Görmüyor

1. Agent'ların çalıştığından emin olun
2. Agent'ların doğru IP adresine bağlandığını kontrol edin
3. Birkaç saniye bekleyin (ilk rapor gönderilene kadar)

### Komutlar Çalışmıyor

1. Agent'ın online olduğundan emin olun
2. Agent'ın IP adresinin doğru olduğunu kontrol edin
3. Güvenlik duvarı ayarlarını kontrol edin
4. Komut formatını kontrol edin

## Dosya Yapısı

```
wemachine/
├── agent/
│   └── agent.py          # Agent (istemci) uygulaması
├── controller/
│   ├── controller.py     # Controller (yönetici) uygulaması
│   └── templates/
│       └── index.html    # Web arayüzü
├── requirements.txt      # Python bağımlılıkları
└── README.md            # Bu dosya
```

## Teknik Detaylar

- **İletişim Protokolü**: HTTP/REST API
- **Veri Formatı**: JSON
- **Raporlama Aralığı**: Varsayılan 5 saniye (ayarlanabilir)
- **Timeout**: 30 saniye içinde veri gelmezse agent offline sayılır

## Lisans

Bu proje tamamen ücretsiz ve açık kaynak kodludur. Tüm kullanılan kütüphaneler açık kaynak lisanslıdır.

## Destek

Sorun yaşarsanız:
1. README.md dosyasındaki sorun giderme bölümüne bakın
2. Python ve kütüphane versiyonlarını kontrol edin
3. Ağ bağlantısını ve güvenlik duvarı ayarlarını kontrol edin

