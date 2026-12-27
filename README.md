# Lumara

Game MMORPG 2D playable: Character Creation, Novice Lv.1-10 tutorial desa, pindah ke Kota Lumeria, Quest Perubahan Job, shop/item mall/gacha terpisah, pet, equipment, kostum, achievement, dan title.

## Jalankan di GitHub Codespaces

1. Buka repo ini di GitHub.
2. Klik **Code > Codespaces > Create codespace on main**.
3. Codespace otomatis menjalankan server di port 8000.
4. Buka tab **Ports**, klik ikon globe pada port 8000.
5. Bila perlu, ubah visibilitas port menjadi **Public** agar bisa dibuka online.

## Jalankan lokal

```bash
python3 -m http.server 8000
```

Lalu buka `http://localhost:8000`.

## Database Online & Asset

Server `server.py` menjalankan game, SQLite database, API, dan asset dalam satu port 8000.

- Health: `/api/health`
- Database Item: `/api/database/items`
- Database Pet: `/api/database/pets`
- Database Buff: `/api/database/buffs`
- Database Debuff: `/api/database/debuffs`
- Database Monster: `/api/database/monsters`
- Database Job: `/api/database/jobs`
- Database Title: `/api/database/titles`
- Asset manifest: `/api/assets`
- Player save: `POST /api/players`, `POST /api/players/<id>/save`

Folder asset dipisah: `assets/characters`, `assets/npcs`, `assets/monsters`, `assets/pets`, `assets/mounts`, `assets/items`, `assets/ui`, `assets/environment`.
