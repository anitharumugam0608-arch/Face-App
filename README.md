# Face-App

Face recognition demo using Flask (backend) + HTML/JS (frontend) + DeepFace.

## Local Run (Windows + Anaconda)

1. Open PowerShell.
2. Activate conda base environment:
	```powershell
	conda activate base
	```
3. Go to project folder:
	```powershell
	cd C:\Users\23030\OneDrive\Desktop\Face-App-Demo\Face-App
	```
4. Install dependencies:
	```powershell
	python -m pip install -r requirements.txt
	```
5. Run app:
	```powershell
	python app.py
	```
6. Open browser:
	```
	http://127.0.0.1:5000
	```

If `python` is not found in PowerShell, use:

```powershell
C:\Users\23030\anaconda3\python.exe app.py
```

## Production Deployment (Render)

This project is prepared for direct deploy on Render.

### Files used for deployment

- `runtime.txt` -> forces compatible Python version (`3.11.9`)
- `Procfile` -> starts Gunicorn with dynamic port
- `requirements.txt` -> pinned dependency versions

### Steps

1. Push this folder to GitHub.
2. In Render, create a **New Web Service** from your repo.
3. Use these settings:
	- Build command: `pip install -r requirements.txt`
	- Start command: `gunicorn -w 1 -b 0.0.0.0:$PORT app:app`
4. Deploy.

### Notes

- Endpoint for health checks: `/health`
- Data in `embeddings.json` is local to the instance filesystem. Many cloud services use ephemeral disks, so data may reset after restart/redeploy.
- For permanent data, move embeddings storage to a database/object storage.