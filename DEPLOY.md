# Publishing the store app

The app is a normal Python web app with one SQLite database file, so it needs a host that can **run Python all the time and keep a
disk that survives restarts**. (Static-site hosts such as Cloudflare Pages, Netlify or GitHub Pages cannot run it.)

> Prices and free-tier rules below change often - check each provider's page before you sign up.

| | A. PythonAnywhere (free start) | B. Small server (VPS) + Docker (recommended for real use) |
|---|---|---|
| Cost | free account; paid plan needed for your own domain | roughly US$4-6 per month |
| Address | `yourname.pythonanywhere.com` | your own domain, a free DuckDNS name, or a free `sslip.io` name |
| HTTPS | included | automatic (Caddy) |
| Effort | about 15 minutes, no command-line server admin | about 30 minutes, a few commands |
| Watch out for | free apps must be re-extended every few months; limited CPU; one app | you maintain the server (updates, backups) |

Not suitable for real records: any free plan **without a persistent disk** (many "free web service" tiers wipe files on restart or redeploy).
Paid plans of Render, Railway or Fly.io work if you attach a persistent disk/volume at `/data` and run the Docker image.

---------------------------------------------------------------------------------------------------

## A. PythonAnywhere (free)

1. Create a free **Beginner** account at pythonanywhere.com. Your site will be `https://USERNAME.pythonanywhere.com`.
2. **Files** tab: upload `Store-Ledger-Pro-python.zip` to your home folder.
3. **Consoles** > **Bash**:
   ```bash
   unzip Store-Ledger-Pro-python.zip
   cd store_ledger_py
   mkvirtualenv store --python=python3.12      # use the newest Python 3.x offered if 3.12 is missing
   pip install -r requirements.txt
   mkdir -p ~/store_data
   ```
4. **Web** tab > **Add a new web app** > **Manual configuration** > Python 3.12. Then set:
   * Source code: `/home/USERNAME/store_ledger_py`
   * Virtualenv: `/home/USERNAME/.virtualenvs/store`
   * Static files: URL `/static/` -> `/home/USERNAME/store_ledger_py/store_ledger/static`
   * Turn on **Force HTTPS**.
5. Click the **WSGI configuration file** link, delete everything in it and paste (replace USERNAME):
   ```python
   import os, sys
   project = '/home/USERNAME/store_ledger_py'
   if project not in sys.path:
       sys.path.insert(0, project)
   os.environ['STORE_INSTANCE'] = '/home/USERNAME/store_data'
   os.environ['STORE_TIMEZONE'] = 'Asia/Kolkata'
   os.environ['STORE_JOURNAL_MODE'] = 'DELETE'     # required: the disk there is a network drive
   os.environ['COOKIE_SECURE'] = '1'
   from store_ledger.app import create_app
   application = create_app()
   ```
6. Press **Reload**, open your site and create the owner account.
7. **Tasks** tab > add a daily task for backups:
   `STORE_INSTANCE=/home/USERNAME/store_data /home/USERNAME/.virtualenvs/store/bin/python /home/USERNAME/store_ledger_py/tools/backup_db.py`
8. Free accounts ask you to press the **extend** button on the Web tab every few months (they email a reminder). Using your own
   domain requires a paid plan - or move to option B.

## B. A small server with Docker (recommended)

1. Create a server: Ubuntu 24.04, 1 GB RAM is enough (Hetzner, DigitalOcean, Lightsail, Vultr ...). Add your SSH key.
2. Choose how people will reach it (you can change this later without losing data):
   * your own domain: add an **A record** `store.yourdomain.com` -> the server's IP address;
   * free for now: a **DuckDNS** subdomain (`yourname.duckdns.org`) pointed at the IP, or the zero-signup name
     `203-0-113-10.sslip.io` (your IP with dashes) - fine for a start, but they are free public services, so move to your own domain when you can.
3. On the server:
   ```bash
   curl -fsSL https://get.docker.com | sh
   ufw allow OpenSSH && ufw allow 80 && ufw allow 443 && ufw --force enable
   ```
4. From your computer: `scp Store-Ledger-Pro-python.zip root@SERVER_IP:/root/` then on the server:
   ```bash
   apt-get install -y unzip && unzip Store-Ledger-Pro-python.zip && cd store_ledger_py
   cp .env.example .env && nano .env          # set SITE_ADDRESS=... and STORE_TIMEZONE=...
   docker compose -f docker-compose.prod.yml up -d --build
   ```
5. Open `https://YOUR-ADDRESS` (the certificate is requested automatically, it can take a minute) and create the owner account.
6. Daily backup (`crontab -e`):
   ```
   15 2 * * * cd /root/store_ledger_py && docker compose -f docker-compose.prod.yml exec -T store python tools/backup_db.py --to /data/backups
   ```
   Copy `/data/backups` somewhere else regularly (another computer, cloud drive) or turn on your provider's server snapshots.
7. Update later: upload a new zip over the folder (keep `.env`) and run the `docker compose ... up -d --build` line again. Data is in the `store-data` volume and is kept.
8. When you buy a domain: add its A record, change `SITE_ADDRESS` in `.env`, run `docker compose -f docker-compose.prod.yml up -d`.
   Your data does not move (it lives on the server); everyone just signs in again on the new address.

## Before you open it to staff

* Move your old data in: old app **More > Create backup**, then new app **More > Restore backup** (or `python tools/import_backup.py FILE`).
* Pick a strong owner password - anyone with it can see all sales and customer phone numbers.
* Set the right `STORE_TIMEZONE` (it decides when a business day starts and what times receipts show).
* Add to the phone's home screen from the browser menu so it opens like an app.
* Do a test sale, print a test receipt and download a test backup.
* Keep the old Replit app running until you have used the new one for a few days.
