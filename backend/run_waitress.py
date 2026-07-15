"""LAN-facing entry point. Run with the venv active:
    python run_waitress.py
Binds to 0.0.0.0:8000 so other machines on the same network can reach the API.
Not for use outside the organization's internal network (see the SRS's
no-third-party-cloud-services constraint)."""

from waitress import serve

from tims_backend.wsgi import application

if __name__ == "__main__":
    serve(application, host="0.0.0.0", port=8000)
