1. Update System & Install Dependencies

sudo apt update && sudo apt upgrade -y
sudo apt install python3 python3-pip python3-venv nginx -y

2. Set Up Your FastAPI Project

Create project directory
mkdir /var/www/myapp && cd /var/www/myapp

# Create and activate virtual environment
python3 -m venv venv
source venv/bin/activate

# Install FastAPI, Uvicorn, and Gunicorn
pip install fastapi uvicorn gunicorn

If you have a requirements.txt:
pip install -r requirements.txt

============= main.py =====================
from fastapi import FastAPI

app = FastAPI()

@app.get("/")
def root():
    return {"message": "Hello from FastAPI!"}
=============================================

3. Test the App Runs
uvicorn main:app --host 0.0.0.0 --port 8000
# Visit http://your-server-ip:8000 to verify

4. Create a Systemd Service (for auto-start)
sudo nano /etc/systemd/system/myapp.service

Paste the following:
[Unit]
Description=FastAPI App
After=network.target

[Service]
User=www-data
Group=www-data
WorkingDirectory=/var/www/myapp
Environment="PATH=/var/www/myapp/venv/bin"
ExecStart=/var/www/myapp/venv/bin/gunicorn \
    -w 4 \
    -k uvicorn.workers.UvicornWorker \
    main:app \
    --bind unix:/var/www/myapp/myapp.sock \
    --access-logfile /var/log/myapp/access.log \
    --error-logfile /var/log/myapp/error.log

[Install]
WantedBy=multi-user.target


# Create log directory and set permissions
sudo mkdir -p /var/log/myapp
sudo chown www-data:www-data /var/log/myapp

# Set correct ownership on project
sudo chown -R www-data:www-data /var/www/myapp

# Enable and start the service
sudo systemctl daemon-reload
sudo systemctl enable myapp
sudo systemctl start myapp

# Verify it's running
sudo systemctl status myapp

Update Nginx Config

sudo nano /etc/nginx/sites-available/myapp

server {
    listen 80;
    server_name your-domain.com;

    client_max_body_size 20M;

    location / {
        proxy_pass http://unix:/var/www/myapp/myapp.sock;
        proxy_http_version 1.1;
        proxy_set_header Upgrade $http_upgrade;
        proxy_set_header Connection 'upgrade';
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
        proxy_cache_bypass $http_upgrade;
    }
}

Find Your VM's IP
hostname -I

sudo ln -s /etc/nginx/sites-available/myapp /etc/nginx/sites-enabled/

# Remove the default site
sudo rm /etc/nginx/sites-enabled/default

sudo nginx -t
sudo systemctl reload nginx



