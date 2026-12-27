# g4f-gateway-abill-v7

Gateway API sederhana berbasis **Python**, **Flask**, dan **g4f (GPT4Free)** untuk mengakses layanan chat AI melalui REST API dengan format permintaan yang menyerupai OpenAI Chat Completions API.

Proyek ini mendukung konfigurasi melalui environment variable dan dapat dijalankan secara lokal maupun menggunakan Docker.

## Fitur

- REST API berbasis Flask.
- Integrasi dengan g4f.
- Endpoint `POST /v1/chat/completions` untuk percakapan AI.
- Endpoint `GET /health` untuk pemeriksaan status aplikasi.
- Dukungan percakapan multi-turn melalui array `messages`.
- Konfigurasi melalui file `.env`.
- Dukungan Docker.
- Mudah diintegrasikan dengan aplikasi Python, JavaScript, dan klien HTTP lainnya.

## Struktur Proyek

```text
g4f-gateway-abill-v7/
├── app.py
├── requirements.txt
├── .env.example
├── .gitignore
├── .dockerignore
├── Dockerfile
└── README.md
```

| File | Keterangan |
| --- | --- |
| `app.py` | Aplikasi utama Flask dan implementasi endpoint API. |
| `requirements.txt` | Daftar dependensi Python. |
| `.env.example` | Contoh konfigurasi environment variable. |
| `.gitignore` | Daftar file yang tidak disertakan dalam Git. |
| `.dockerignore` | Daftar file yang dikecualikan dari konteks build Docker. |
| `Dockerfile` | Instruksi untuk membangun Docker image. |
| `README.md` | Dokumentasi instalasi dan penggunaan API. |

## Persyaratan

Untuk menjalankan aplikasi secara lokal:

- Python 3.10 atau lebih baru (disarankan Python 3.11).
- pip.
- Git.
- Koneksi internet untuk mengakses provider AI.

Untuk menjalankan aplikasi menggunakan Docker:

- Docker Engine atau Docker Desktop.

## Instalasi Lokal

### 1. Clone repository

```bash
git clone https://github.com/mailtiktok12345678901-blip/g4f-gateway-abill-v7.git
cd g4f-gateway-abill-v7
```

### 2. Buat virtual environment

**Linux / macOS:**

```bash
python3 -m venv .venv
source .venv/bin/activate
```

**Windows PowerShell:**

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
```

### 3. Instal dependensi

```bash
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

### 4. Siapkan konfigurasi environment

**Linux / macOS:**

```bash
cp .env.example .env
```

**Windows PowerShell:**

```powershell
Copy-Item .env.example .env
```

Buka file `.env`, kemudian sesuaikan nilai konfigurasi yang tersedia sesuai kebutuhan.

Gunakan `.env.example` sebagai acuan nama variabel yang didukung aplikasi. Jangan menyimpan kredensial atau informasi sensitif di dalam repository publik.

### 5. Jalankan aplikasi

```bash
python app.py
```

Periksa alamat dan port yang ditampilkan pada terminal.

Untuk menjalankan server pengembangan Flask secara eksplisit pada port `5000`:

```bash
python -m flask --app app run --host 127.0.0.1 --port 5000
```

Contoh dalam dokumentasi ini menggunakan base URL berikut:

```text
http://localhost:5000
```

Jika aplikasi menggunakan port yang berbeda, sesuaikan URL pada setiap contoh permintaan.

## Menjalankan dengan Docker

### 1. Siapkan file `.env`

```bash
cp .env.example .env
```

Sesuaikan konfigurasi sebelum menjalankan container.

### 2. Build Docker image

```bash
docker build -t g4f-gateway-abill-v7:latest .
```

### 3. Jalankan container

Contoh berikut menggunakan port `5000` di dalam container. Pastikan aplikasi mendengarkan pada alamat `0.0.0.0` dan port yang sesuai dengan konfigurasi aplikasi.

```bash
docker run -d \
  --name g4f-gateway-abill-v7 \
  --restart unless-stopped \
  --env-file .env \
  -p 127.0.0.1:5000:5000 \
  g4f-gateway-abill-v7:latest
```

Jika port internal aplikasi berbeda, ubah bagian terakhir pemetaan port. Sebagai contoh, gunakan `-p 127.0.0.1:5000:8080` apabila aplikasi di dalam container berjalan pada port `8080`.

### 4. Periksa status container

```bash
docker ps
```

### 5. Lihat log aplikasi

```bash
docker logs -f g4f-gateway-abill-v7
```

### 6. Uji endpoint health

```bash
curl http://localhost:5000/health
```

### Perintah Docker lainnya

Menghentikan container:

```bash
docker stop g4f-gateway-abill-v7
```

Menjalankan kembali container:

```bash
docker start g4f-gateway-abill-v7
```

Memulai ulang container:

```bash
docker restart g4f-gateway-abill-v7
```

Menghapus container:

```bash
docker rm -f g4f-gateway-abill-v7
```

## Dokumentasi API

### Base URL

```text
http://localhost:5000
```

### Daftar Endpoint

| Method | Endpoint | Fungsi |
| --- | --- | --- |
| `GET` | `/health` | Memeriksa status aplikasi. |
| `POST` | `/v1/chat/completions` | Mengirim percakapan dan mendapatkan respons AI. |

## 1. Health Check

Memeriksa apakah gateway dapat menerima permintaan HTTP.

### Request

```http
GET /health HTTP/1.1
Host: localhost:5000
```

### Contoh cURL

```bash
curl -i http://localhost:5000/health
```

### Contoh respons

```json
{
  "status": "ok"
}
```

Respons HTTP `200 OK` menunjukkan bahwa endpoint dapat diakses.

Health check tidak selalu menjamin bahwa seluruh provider AI sedang tersedia atau bahwa setiap model dapat digunakan.

## 2. Chat Completions

Mengirim pesan kepada model AI melalui gateway.

### Request

```http
POST /v1/chat/completions HTTP/1.1
Host: localhost:5000
Content-Type: application/json
```

### Request body

```json
{
  "model": "gpt-4o-mini",
  "messages": [
    {
      "role": "system",
      "content": "Kamu adalah asisten AI yang membantu dan menjawab dalam bahasa Indonesia."
    },
    {
      "role": "user",
      "content": "Jelaskan apa itu REST API secara singkat."
    }
  ]
}
```

### Parameter

| Parameter | Tipe | Keterangan |
| --- | --- | --- |
| `model` | `string` | Nama model yang ingin digunakan. Ketersediaannya bergantung pada g4f dan provider. |
| `messages` | `array` | Daftar pesan dalam percakapan. |
| `messages[].role` | `string` | Peran pengirim pesan, seperti `system`, `user`, atau `assistant`. |
| `messages[].content` | `string` | Isi pesan. |

Nilai `gpt-4o-mini` digunakan sebagai contoh. Gunakan nama model yang tersedia pada versi g4f dan provider yang digunakan.

### Contoh cURL

```bash
curl -X POST http://localhost:5000/v1/chat/completions \
  -H "Content-Type: application/json" \
  -d '{
    "model": "gpt-4o-mini",
    "messages": [
      {
        "role": "user",
        "content": "Halo! Apa kabar?"
      }
    ]
  }'
```

### Contoh respons

Berikut ilustrasi respons dengan format Chat Completions:

```json
{
  "id": "chatcmpl-123456789",
  "object": "chat.completion",
  "created": 1735689600,
  "model": "gpt-4o-mini",
  "choices": [
    {
      "index": 0,
      "message": {
        "role": "assistant",
        "content": "Halo! Kabar saya baik. Ada yang bisa saya bantu?"
      },
      "finish_reason": "stop"
    }
  ]
}
```

Isi respons, metadata, dan field tambahan dapat berbeda sesuai implementasi gateway, versi g4f, model, dan provider.

## Contoh Percakapan Multi-Turn

Untuk mempertahankan konteks percakapan, sertakan riwayat pesan sebelumnya pada array `messages`.

```bash
curl -X POST http://localhost:5000/v1/chat/completions \
  -H "Content-Type: application/json" \
  -d '{
    "model": "gpt-4o-mini",
    "messages": [
      {
        "role": "system",
        "content": "Jawab dengan singkat dalam bahasa Indonesia."
      },
      {
        "role": "user",
        "content": "Apa ibu kota Jepang?"
      },
      {
        "role": "assistant",
        "content": "Ibu kota Jepang adalah Tokyo."
      },
      {
        "role": "user",
        "content": "Apa saja tempat wisata populer di sana?"
      }
    ]
  }'
```

Aplikasi klien sebaiknya mengelola riwayat percakapan sendiri dan mengirimkan konteks yang diperlukan pada setiap permintaan.

## Contoh Integrasi

### Python

Instal library `requests` untuk aplikasi klien:

```bash
python -m pip install requests
```

Contoh kode:

```python
import requests

url = "http://localhost:5000/v1/chat/completions"

payload = {
    "model": "gpt-4o-mini",
    "messages": [
        {
            "role": "system",
            "content": "Kamu adalah asisten AI yang ramah.",
        },
        {
            "role": "user",
            "content": "Buatkan contoh program Hello World dalam Python.",
        },
    ],
}

try:
    response = requests.post(
        url,
        json=payload,
        timeout=(10, 120),
    )
    response.raise_for_status()

    data = response.json()
    print(data["choices"][0]["message"]["content"])

except requests.exceptions.Timeout:
    print("Permintaan melebihi batas waktu.")

except requests.exceptions.RequestException as error:
    print(f"Permintaan gagal: {error}")

except (KeyError, IndexError, TypeError, ValueError) as error:
    print(f"Format respons tidak sesuai: {error}")
```

### JavaScript (Node.js 18+)

```javascript
async function chat() {
  const url = "http://localhost:5000/v1/chat/completions";

  const payload = {
    model: "gpt-4o-mini",
    messages: [
      {
        role: "user",
        content: "Jelaskan cara kerja Flask secara singkat."
      }
    ]
  };

  try {
    const response = await fetch(url, {
      method: "POST",
      headers: {
        "Content-Type": "application/json"
      },
      body: JSON.stringify(payload),
      signal: AbortSignal.timeout(120000)
    });

    if (!response.ok) {
      throw new Error(`HTTP ${response.status}: ${await response.text()}`);
    }

    const data = await response.json();
    const content = data.choices?.[0]?.message?.content;

    if (typeof content !== "string") {
      throw new Error("Format respons tidak sesuai.");
    }

    console.log(content);
  } catch (error) {
    console.error("Permintaan gagal:", error.message);
  }
}

chat();
```

### Windows PowerShell

```powershell
$body = @{
    model = "gpt-4o-mini"
    messages = @(
        @{
            role = "user"
            content = "Jelaskan apa itu Docker."
        }
    )
} | ConvertTo-Json -Depth 10

$response = Invoke-RestMethod `
    -Uri "http://localhost:5000/v1/chat/completions" `
    -Method Post `
    -ContentType "application/json; charset=utf-8" `
    -Body ([System.Text.Encoding]::UTF8.GetBytes($body)) `
    -TimeoutSec 120

$response.choices[0].message.content
```

## Konfigurasi Environment

Konfigurasi aplikasi disediakan melalui file `.env.example`.

Untuk melihat konfigurasi yang tersedia:

**Linux / macOS:**

```bash
cat .env.example
```

**Windows PowerShell:**

```powershell
Get-Content .env.example
```

Praktik konfigurasi yang disarankan:

- Gunakan `.env` untuk konfigurasi lokal.
- Gunakan environment variable atau secret manager saat deployment.
- Jangan memasukkan kredensial asli ke dalam `.env.example`.
- Pastikan `.env` tidak ikut di-commit ke Git.
- Pastikan `.env` tidak disalin ke dalam Docker image.
- Restart aplikasi setelah mengubah konfigurasi.
- Jika menggunakan Docker dengan `--env-file`, buat ulang container agar perubahan konfigurasi diterapkan.

## Penanganan Error

Berikut beberapa status HTTP yang dapat digunakan untuk membantu diagnosis masalah. Status aktual bergantung pada implementasi aplikasi dan infrastruktur deployment.

| Status HTTP | Keterangan | Tindakan |
| --- | --- | --- |
| `200 OK` | Permintaan berhasil. | Periksa isi respons. |
| `400 Bad Request` | Format permintaan tidak valid. | Periksa JSON, `messages`, dan `model`. |
| `401 Unauthorized` | Autentikasi diperlukan atau tidak valid. | Periksa konfigurasi autentikasi jika diaktifkan. |
| `404 Not Found` | Endpoint tidak ditemukan. | Periksa URL endpoint. |
| `405 Method Not Allowed` | HTTP method tidak sesuai. | Gunakan `GET` atau `POST` sesuai endpoint. |
| `415 Unsupported Media Type` | Tipe konten tidak didukung. | Gunakan `Content-Type: application/json`. |
| `429 Too Many Requests` | Batas permintaan tercapai. | Kurangi frekuensi permintaan. |
| `500 Internal Server Error` | Terjadi kesalahan internal. | Periksa log aplikasi. |
| `502 Bad Gateway` | Layanan upstream bermasalah. | Periksa ketersediaan provider. |
| `503 Service Unavailable` | Layanan sementara tidak tersedia. | Coba kembali setelah beberapa saat. |
| `504 Gateway Timeout` | Waktu tunggu layanan upstream habis. | Periksa koneksi dan konfigurasi timeout. |

## Troubleshooting

### ModuleNotFoundError

Pastikan virtual environment sudah aktif dan semua dependensi telah terinstal.

```bash
python -m pip install -r requirements.txt
```

Periksa konsistensi dependensi:

```bash
python -m pip check
```

### Port sudah digunakan

Gunakan port lain ketika menjalankan Flask:

```bash
python -m flask --app app run --host 127.0.0.1 --port 8080
```

Kemudian akses:

```text
http://localhost:8080/health
```

### Provider atau model tidak tersedia

Ketersediaan model dan provider g4f dapat berubah sewaktu-waktu.

Langkah pemeriksaan:

1. Pastikan koneksi internet berfungsi.
2. Periksa log aplikasi.
3. Pastikan nama model didukung oleh versi g4f yang digunakan.
4. Periksa apakah provider memerlukan konfigurasi atau autentikasi tambahan.
5. Gunakan provider atau model lain yang didukung dan tersedia.
6. Periksa kompatibilitas sebelum memperbarui dependensi.

Untuk melihat versi g4f yang terinstal:

```bash
python -m pip show g4f
```

### Container berhenti setelah dijalankan

Periksa status seluruh container:

```bash
docker ps -a
```

Periksa log:

```bash
docker logs --tail 100 g4f-gateway-abill-v7
```

Pastikan dependensi berhasil diinstal, konfigurasi environment benar, dan tidak ada konflik port.

### Container berjalan tetapi API tidak dapat diakses

Pastikan:

- Aplikasi di dalam container mendengarkan pada `0.0.0.0`.
- Port internal container sesuai dengan port aplikasi.
- Port host sesuai dengan URL yang digunakan.
- Firewall tidak memblokir koneksi.
- Aplikasi berhasil menyelesaikan proses startup.

Periksa pemetaan port:

```bash
docker port g4f-gateway-abill-v7
```

### Permintaan membutuhkan waktu lama

Waktu respons bergantung pada provider, model, panjang percakapan, dan kondisi jaringan.

Gunakan timeout yang wajar pada aplikasi klien dan hindari pengiriman ulang permintaan secara berlebihan.

## Deployment Produksi

Server pengembangan bawaan Flask tidak disarankan untuk lingkungan produksi.

Untuk deployment pada Linux, salah satu pilihan adalah menggunakan Gunicorn sebagai WSGI server.

Instal Gunicorn:

```bash
python -m pip install gunicorn
```

Jika objek Flask bernama `app` di dalam `app.py`, jalankan:

```bash
gunicorn \
  --bind 127.0.0.1:5000 \
  --workers 2 \
  --threads 4 \
  --timeout 120 \
  --access-logfile - \
  --error-logfile - \
  app:app
```

Sesuaikan jumlah worker, thread, dan timeout berdasarkan kapasitas server serta karakteristik permintaan.

Untuk deployment publik, disarankan menggunakan arsitektur berikut:

```text
Client
  |
  | HTTPS
  v
Reverse Proxy (Nginx / Caddy)
  |
  | Authentication & Rate Limiting
  v
Flask / Gunicorn
  |
  v
g4f
  |
  v
AI Provider
```

## Keamanan dan Privasi

Sebelum membuka gateway ke internet, pastikan langkah-langkah berikut telah diterapkan:

- Aktifkan autentikasi pada gateway atau reverse proxy.
- Gunakan HTTPS untuk koneksi publik.
- Terapkan rate limiting dan batas ukuran request.
- Nonaktifkan mode debug Flask pada lingkungan produksi.
- Batasi akses jaringan sesuai kebutuhan.
- Hindari pencatatan API key, cookie, token, dan isi percakapan sensitif.
- Gunakan secret manager untuk menyimpan kredensial produksi.
- Perbarui dan audit dependensi secara berkala.
- Gunakan hanya provider yang aksesnya diizinkan untuk akun dan lingkungan Anda.

**Jangan menganggap gateway sudah memiliki autentikasi hanya karena menggunakan endpoint yang menyerupai OpenAI API.** Verifikasi implementasi autentikasi sebelum mengekspos layanan ke jaringan publik.

Pesan yang dikirim melalui gateway dapat diteruskan kepada layanan pihak ketiga. Jangan mengirimkan informasi pribadi, kata sandi, dokumen rahasia, atau data sensitif tanpa memahami kebijakan privasi provider yang digunakan.

## Batasan

- Proyek ini bukan layanan resmi OpenAI.
- Format API menyerupai OpenAI Chat Completions API, tetapi kompatibilitas penuh tidak dijamin.
- Dukungan model bergantung pada versi g4f dan provider yang tersedia.
- Ketersediaan layanan, kualitas respons, dan waktu pemrosesan dapat berubah.
- Fitur seperti streaming, function calling, tool calling, multimodal, dan token usage tidak diasumsikan tersedia kecuali telah diimplementasikan pada `app.py`.
- Beberapa provider mungkin memerlukan kredensial, konfigurasi tambahan, atau persetujuan terhadap ketentuan layanan mereka.
- Tidak terdapat jaminan uptime atau SLA dari provider pihak ketiga melalui proyek ini.

## Referensi

- [Python](https://www.python.org/)
- [Flask Documentation](https://flask.palletsprojects.com/)
- [g4f / GPT4Free](https://github.com/xtekky/gpt4free)
- [Docker Documentation](https://docs.docker.com/)
- [Gunicorn Documentation](https://docs.gunicorn.org/)

## Kontribusi

Kontribusi berupa perbaikan bug, dokumentasi, serta peningkatan kompatibilitas dipersilakan.

1. Fork repository ini.
2. Buat branch baru.

   ```bash
   git switch -c feature/improve-gateway
   ```

3. Lakukan perubahan dan uji endpoint terkait.
4. Commit perubahan.

   ```bash
   git add .
   git commit -m "Improve gateway functionality"
   ```

5. Push branch ke repository fork.

   ```bash
   git push origin feature/improve-gateway
   ```

6. Buat Pull Request.

Pastikan tidak ada file `.env`, kredensial, atau data sensitif yang ikut disertakan dalam commit.

## Lisensi

Repository ini belum menyertakan file `LICENSE`. Publikasi kode di GitHub tidak otomatis memberikan izin untuk menyalin, memodifikasi, atau mendistribusikan ulang kode di luar hak yang diberikan oleh ketentuan GitHub.

Dependensi pihak ketiga tetap tunduk pada lisensi masing-masing.

## Disclaimer

Proyek ini dibuat untuk pembelajaran, eksperimen, dan pengembangan integrasi API AI. Proyek ini tidak berafiliasi secara resmi dengan OpenAI maupun provider AI lainnya.

Pengguna bertanggung jawab untuk memastikan penggunaan gateway sesuai dengan hukum yang berlaku, ketentuan layanan provider, lisensi dependensi, serta kebijakan privasi yang relevan.

---

**Repository:** [mailtiktok12345678901-blip/g4f-gateway-abill-v7](https://github.com/mailtiktok12345678901-blip/g4f-gateway-abill-v7)

---
<p align="center"><a href="[https://purplegpt.org](https://purplegpt.org)"><img src="[https://purplegpt.org/static/logo.png](https://purplegpt.org/static/logo.png)" alt="PurpleGPT" width="24" height="24" /></a><br/><sub>Built with <a href="[https://purplegpt.org](https://purplegpt.org)"><b>PurpleGPT</b></a></sub></p>
