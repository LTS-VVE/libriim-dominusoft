# LibriIm

An online bookstore for Albania, built with Django and Bootstrap. Customers search the catalog, add books to a cart and order with cash on delivery. Staff manage books, stock and orders from the Django admin, and can add a book by typing only its ISBN: title, authors, publisher, description, year, language and cover are filled in from Google Books.

The site itself is in Albanian. This project was built during a web development internship.

## Features

**For customers**
- Catalog with search by title or author (ignores case and accents, so `femije` finds `Fëmijë`)
- Filters for category, price, year, language, ISBN and stock; sorting by newest, price, title or year; 12 books per page
- Book page with cover, authors, publisher, year, language, ISBN, price, stock and similar books
- Home page with new books and books featured by the shop
- Cart kept in the session, no account needed
- Checkout with server side validation and cash on delivery
- Order confirmation page and email, with an order code such as `LI-2026-0001`
- Customers can cancel their own order with the code and their email, until it ships
- Contact form saved to the database, with a honeypot against spam bots
- Custom 404 and 500 pages

**For staff (`/admin/`)**
- Add a book with only its ISBN, the rest comes from Google Books
- Fetch missing covers for many books at once
- Manage authors, publishers and categories
- Move orders through their statuses: pending, confirmed, shipped, delivered, cancelled. Cancelling puts the books back in stock
- Read and mark contact requests as handled

**Under the hood**
- Stock is taken inside one database transaction with an atomic update, so two customers can never buy the same last copy and stock never goes negative
- Order items keep a copy of the title and price, so old orders never change when a book does
- Prices always come from the database, never from the browser

## Tech stack

| Part | Used |
|---|---|
| Backend | Python 3, Django 5.2 |
| Database | PostgreSQL (SQLite also works for quick local tests) |
| Frontend | HTML5, CSS3, JavaScript, Bootstrap 5.3 |
| Book data | Google Books API |
| Production | Gunicorn and Nginx (configs in `libriim/deploy/`) |

## Project structure

```
libriim/
├── config/        settings, root URLs, WSGI
├── core/          home, about, error pages, shared template tags
├── catalog/       books, authors, publishers, categories, search, Google Books
├── cart/          session cart
├── orders/        checkout, order confirmation, cancelling, stock handling
├── contact/       contact form
├── templates/     all HTML templates (base.html and partials/)
├── static/        CSS and JavaScript
├── deploy/        Nginx, systemd and backup examples
├── manage.py
└── requirements.txt
```

## Running it locally

These steps are for Linux. On another system, install PostgreSQL its own way and run the same Django commands.

### 1. Get the code and install the Python packages

```bash
git clone https://github.com/LTS-VVE/libriim-dominusoft.git
cd libriim-dominusoft/libriim
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

### 2. Create the PostgreSQL database

On Arch Linux:

```bash
sudo pacman -S postgresql
sudo -iu postgres initdb -D /var/lib/postgres/data
sudo systemctl enable --now postgresql
```

Then create a user and a database (on Debian or Ubuntu, start from `sudo apt install postgresql`):

```bash
sudo -iu postgres createuser -P libriim_user        # asks for a password
sudo -iu postgres createdb -O libriim_user libriim_db
sudo -iu postgres psql -c "ALTER USER libriim_user CREATEDB;"   # needed to run the tests
```

### 3. Create the `.env` file

Copy the example and fill in your values. The file goes in `libriim/`, next to `manage.py`.

```bash
cp .env.example .env
```

| Variable | What it is |
|---|---|
| `SECRET_KEY` | Django's secret key. Generate one with `python3 -c "from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())"` |
| `DEBUG` | `1` while developing, `0` in production |
| `ALLOWED_HOSTS` | Comma separated, e.g. `127.0.0.1,localhost` |
| `DB_NAME`, `DB_USER`, `DB_PASSWORD`, `DB_HOST`, `DB_PORT` | The PostgreSQL database from step 2 |
| `GOOGLE_BOOKS_API_KEY` | Optional. Without it Google Books still works, with lower limits |
| `EMAIL_HOST`, `EMAIL_PORT`, `EMAIL_HOST_USER`, `EMAIL_HOST_PASSWORD` | Optional. Without them, emails are printed in the terminal |
| `HTTPS` | `1` once the site runs behind HTTPS |

Never commit `.env`. It is already in `.gitignore`.

### 4. Set up the database and start the server

```bash
python3 manage.py makemigrations
python3 manage.py migrate
python3 manage.py createsuperuser
python3 manage.py seed          # optional: adds about 20 real books from Google Books
python3 manage.py runserver
```

Open http://127.0.0.1:8000 for the shop and http://127.0.0.1:8000/admin for the admin.

## Adding books

In the admin, go to **Librat > Add**, type the ISBN, pick a category, set the price and stock, and save. Leave the title and authors empty and they are filled in from Google Books, together with the publisher, description, year, language and cover. Anything you type yourself is kept.

If Google does not know the ISBN, which happens with many Albanian editions, fill in the fields by hand and upload the cover yourself.

To fetch covers for books that have an ISBN but no cover:

```bash
python3 manage.py fetch_covers          # only books without a cover
python3 manage.py fetch_covers --all    # replace all covers
```

The same thing is available in the admin book list as the action **"Merr kopertinat nga Google Books"**.

## Tests

```bash
python3 manage.py test
```

The tests cover search and filters, the cart, checkout, stock and cancelling, the contact form and that every page opens. Django creates a separate test database and deletes it afterwards, which is why the database user needs `CREATEDB`.

## URLs

| Page | URL |
|---|---|
| Home | `/` |
| About | `/rreth-nesh/` |
| Books | `/librat/` |
| Book detail | `/librat/<slug>/` |
| Categories | `/kategorite/` |
| Cart | `/shporta/` |
| Checkout | `/porosia/` |
| Order confirmation | `/porosia/<code>/sukses/` |
| Cancel an order | `/porosia/anulo/` |
| Contact | `/kontakt/` |
| Admin | `/admin/` |

## Deploying

`libriim/deploy/` has example files for a Linux server:

- `nginx.conf`: serves static and media files and limits request rates on the checkout, contact and admin login forms
- `libriim.service`: runs the site with Gunicorn under systemd
- `backup.sh`: daily backup of the database and covers, kept for 14 days. It still backs up SQLite and needs a `pg_dump` line for PostgreSQL

Before going live, set `DEBUG=0`, a real `ALLOWED_HOSTS`, run `python3 manage.py collectstatic`, and set `HTTPS=1` once the certificate works.

## Documentation

- `Project_Requirements.md`: audience, user journey, data model and business rules
- `Sitemap.pdf` and `Wireframe.pdf`: the pages and how they connect

## Note:

> [!CAUTION]
> The following code is important for the .env file. Never commit it in public. Never modify the .gitignore to remove the .env or It's extensions!
```python
SECRET_KEY=change-me
DEBUG=1
ALLOWED_HOSTS=127.0.0.1,localhost
CSRF_TRUSTED_ORIGINS=

DB_NAME=libriim_db
DB_USER=libriim_user
DB_PASSWORD=change-me
DB_HOST=localhost
DB_PORT=5432

# Optional
GOOGLE_BOOKS_API_KEY=
EMAIL_HOST=
EMAIL_PORT=587
EMAIL_HOST_USER=
EMAIL_HOST_PASSWORD=
SITE_URL=http://127.0.0.1:8000
HTTPS=0
```

## Author

Daniel Agalliu, full stack developer intern.
