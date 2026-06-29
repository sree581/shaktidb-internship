# ShaktiDB Internship - IIT Madras Pravartak

## Author
Sreenandana A  
BTech CSE, TKM College of Engineering, Kollam  
IIT Madras Pravartak ShaktiDB Internship 2026

## Repository Contents

### 1. shaktidb_manager.sh
A 200+ line shell script to manage ShaktiDB operations including:
- Start / Stop / Restart ShaktiDB
- Create and drop databases
- Create users
- Backup databases
- Health check and active connections monitor

### 2. student_result_system.py
A 300+ line Python application built on ShaktiDB featuring:
- Department Management (Add, View)
- Student Management (Add, View, Search, Update, Delete)
- Result Management (Add, View, Update)
- Reports (Class Topper, Failed Students, Subject Average)
- Auto grade calculation (O, A+, A, B+, B, C, F)

## Database
- ShaktiDB v17.7.1.1 (PostgreSQL 17.7 fork by IIT Madras Pravartak)
- Running on Ubuntu 22.04

## How to Run

### Start ShaktiDB
```bash
sudo -u postgres /usr/lib/postgresql/17.7.1.1/bin/pg_ctl -D /data/sdb -l /tmp/shakti.log start
```

### Run Shell Script
```bash
chmod +x shaktidb_manager.sh
./shaktidb_manager.sh
```

### Run Python App
```bash
pip3 install psycopg2-binary
python3 student_result_system.py
```

## Weekly Progress
- Week 1: Ubuntu setup, ShaktiDB installation, shell script, Python app

