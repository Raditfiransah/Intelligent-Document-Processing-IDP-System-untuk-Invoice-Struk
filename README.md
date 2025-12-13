# Intelligent-Document-Processing-IDP-System-untuk-Invoice-Struk

## Dataset
- https://github.com/clovaai/cord

```
idp-project/
├── .github/
│   └── workflows/          # Tempat file CI/CD (GitHub Actions)
├── data/                   # Simpan data mentah/training (di-ignore git)
├── docker/                 # Konfigurasi Docker per service
├── models/                 # Tempat taruh file .pt / .onnx
├── notebooks/              # Jupyter notebooks untuk eksperimen
├── src/                    # KODE UTAMA (SOURCE CODE)
│   ├── api/                # Kode FastAPI (Routes, Endpoints)
│   ├── core/               # Config global (Environment variables)
│   ├── db/                 # Koneksi database & Model ORM
│   ├── ml/                 # Logika ML (Inference & Training script)
│   ├── schemas/            # Pydantic Models (Validasi data)
│   ├── worker/             # Celery Task (Background jobs)
│   └── main.py             # Entry point aplikasi
├── tests/                  # Unit testing
├── .env.example            # Contoh variabel environment
├── .gitignore              # List file yang gak boleh naik ke Git
├── docker-compose.yml      # Orkestrasi container
├── Makefile                # Shortcut command (opsional tapi berguna)
└── requirements.txt        # Library Python
```