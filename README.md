# Student Registration System

A simple **Flask** web application to manage student records with **MongoDB** as the backend database. Users can **add, view, update, and delete** student details.

---

## Features

* List all students on the home page
* Add a new student
* Update existing student details
* Delete a student with confirmation
* Simple and responsive UI using Bootstrap

---

## Tech Stack

* **Backend:** Python, Flask
* **Database:** MongoDB (via Flask-PyMongo)
* **Frontend:** HTML, Jinja2 templates, Bootstrap 5
* **Environment Variables:** Managed via `.env` file

---

## Setup Instructions

### 1. Clone the repository

```bash
git clone <your-repo-url>
cd <repo-folder>
```

### 2. Create and activate a virtual environment

```bash
python -m venv venv
# Activate venv
# Windows:
venv\Scripts\activate
# Linux / Mac:
source venv/bin/activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

**`requirements.txt` example:**

```
Flask
Flask-PyMongo
python-dotenv
bson
```

### 4. Configure environment variables

Create a `.env` file in the project root:

```
MONGO_URI=<your-mongodb-connection-string>
SECRET_KEY=<your-secret-key>
```

### 5. Run the application

```bash
python app.py
```

Open your browser at: [http://localhost:8000](http://localhost:8000)

---

## Project Structure

```
project/
│
├── templates/
│   ├── base.html
│   ├── index.html
│   ├── add_student.html
│   ├── update_student.html
│
├── app.py
├── requirements.txt
└── .env
```

---

## Screenshots

**Home Page**
Lists all students with Edit/Delete buttons.
- <img width="1902" height="607" alt="image" src="https://github.com/user-attachments/assets/a58a6a6d-4978-4769-8074-232e4d31e69d" />


**Add Student**
Form to add a new student.
- <img width="1897" height="801" alt="image" src="https://github.com/user-attachments/assets/d65d25c3-ebb5-410a-adb1-e130ad7c5878" />


**Update Student**
Form pre-filled with student details.
- <img width="1905" height="897" alt="image" src="https://github.com/user-attachments/assets/04febf01-879f-431f-ab07-abcfb993acf1" />



---

## Notes

* Make sure MongoDB is running and accessible via the URI in `.env`
* Delete action includes a confirmation page to prevent accidental deletion
* Uses `ObjectId` from `bson` to work with MongoDB document IDs
* If you use MongoDB Atlas on macOS, install dependencies again (`pip install -r requirements.txt`). This project now uses `certifi` CA bundle explicitly to avoid common TLS certificate verification failures with `pymongo`.

---

## License

MIT License

---




---

## CI/CD Pipeline (GitHub Actions)

File: `.github/workflows/ci-cd.yml`. It runs on every push to `main`:
Checkout → Install → Test → Build → Push to ECR → Deploy to EC2 → Verify `/health` → Email.
A failed stage stops the later stages; the email is still sent.

### Prerequisites
- ECR repository `flask-practice` in `ap-south-1`
- EC2 (Amazon Linux 2023) with Docker, `ec2-user` in the `docker` group, and an instance role with `AmazonEC2ContainerRegistryReadOnly`
- IAM user for the pipeline with `AmazonEC2ContainerRegistryPowerUser` (scope it to this repository in real projects)
- MongoDB (for example Atlas) reachable from the EC2 instance
- Security group: port 5000 for the web app; port 22 for SSH

### GitHub secrets
| Secret | Value |
|---|---|
| `AWS_ACCESS_KEY_ID`, `AWS_SECRET_ACCESS_KEY` | Pipeline IAM user keys |
| `EC2_HOST`, `EC2_USER`, `EC2_SSH_KEY` | Public IP, `ec2-user`, private key contents |
| `MONGO_URI`, `SECRET_KEY` | Application settings |
| `MONGO_URI_TEST` | Separate test database ending in `/test_student_db` (tests delete its data). The app always uses TLS, so use Atlas |
| `SMTP_USERNAME`, `SMTP_PASSWORD`, `EMAIL_TO` | Gmail address, app password, recipient |

### Deploy method
SSH, because it is simple to set up and debug. GitHub-hosted runners have changing IP addresses, so port 22 is open to `0.0.0.0/0` with key-only login. This is a trade-off for a learning setup; SSM would remove the need to open port 22.

### Manual deployment (if the pipeline is unavailable)
On the EC2 instance, with `app.env` holding `MONGO_URI` and `SECRET_KEY`:
```bash
REGISTRY=<account-id>.dkr.ecr.ap-south-1.amazonaws.com
IMAGE=$REGISTRY/flask-practice:<commit-sha>
aws ecr get-login-password --region ap-south-1 | docker login --username AWS --password-stdin $REGISTRY
docker pull $IMAGE
docker rm -f flask-app
docker run -d --name flask-app --restart unless-stopped --env-file app.env -p 5000:5000 $IMAGE
curl http://localhost:5000/health
```
