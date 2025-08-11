# Concurrent Discussion Forum

A client–server discussion forum application implemented in **Python** using socket programming, featuring a **custom application-layer protocol** and **dual transport protocols**:  
- **UDP** for lightweight operations such as authentication, thread/message management  
- **TCP** for reliable file upload and download  

---

## 📂 Features
- User authentication (existing and new accounts)  
- Thread management: Create (CRT), List (LST), Remove (RMV)  
- Message management: Post (MSG), Delete (DLT), Edit (EDT), Read (RDT)  
- Binary file upload (UPD) and download (DWN) within threads  
- UDP reliability mechanism with retransmission timers  
- State management to prevent simultaneous logins for the same user  
- Sequential single-client server (no concurrency)  

---

## 🛠 Requirements
- **Python 3.11+**  
- Runs on **Linux / macOS** (tested in UNSW VLAB environment)  
- No third-party dependencies; uses Python’s built-in `socket` module  

---

## 📄 Files
- `server.py` – Server implementation  
- `client.py` – Client implementation  
- `credentials.txt` – User credentials file (must be in server’s working directory)  

---

## 🚀 How to Run

### 1️⃣ Start the Server
In one terminal, navigate to the project directory and run:
```bash
python3 server.py <server_port>
