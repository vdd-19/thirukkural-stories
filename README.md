# Thirukkural Stories 📖

A web application that transforms the timeless wisdom of **Thirukkural** into engaging AI-generated stories.

🌐 **Live Website:** https://thirukkural-stories.onrender.com/

## About the Project

Thirukkural Stories is a web-based application designed to make the teachings of Thiruvalluvar more accessible and interesting through storytelling.

The application provides all 1,330 Thirukkural verses with Tamil text, English translations, and explanations. Users can explore the verses and generate AI-powered stories inspired by their moral values.

The goal is to connect ancient Tamil literature with modern technology and make learning Thirukkural more engaging for everyone.

## Features

- **1,330 Thirukkural Verses:** Explore the complete collection of Thirukkural.
- **Tamil and English:** Read verses in Tamil with English translations and explanations.
- **AI Story Generation:** Generate original stories inspired by the moral meaning of a selected Kural.
- **Multiple Story Types:** Generate children's moral stories, friendship stories, love and relationship stories, real-life stories, historical fiction, and fantasy stories.
- **User Registration and Login:** Create an account and securely sign in.
- **Favorite Kurals:** Save your favorite Thirukkural verses.
- **My Library:** Access saved verses and previously saved stories.

## Technologies Used

| Technology | Purpose |
|---|---|
| Python | Backend programming |
| Flask | Web application framework |
| HTML | Webpage structure |
| CSS | Styling and design |
| JavaScript | Frontend interactions |
| SQLite | Initial local database |
| PostgreSQL (Neon) | Production database |
| Google Gemini API | AI-powered story generation |
| Gunicorn | Production application server |
| Render | Web application hosting |
| Git & GitHub | Version control and source code management |

## Project Structure

```text
kural/
│
├── data/
│   └── kurals.json
│
├── database/
│   ├── create_user_tables.py
│   ├── init_db.py
│   └── thirukkural.db
│
├── static/
│   ├── script.js
│   └── style.css
│
├── templates/
│   ├── chapter.html
│   ├── index.html
│   ├── library.html
│   ├── login.html
│   └── register.html
│
├── app.py
├── import_data.py
├── migrate_data.py
├── requirements.txt
├── Procfile
├── .gitignore
└── README.md
```

## Live Deployment

The application is deployed using Render, with Neon PostgreSQL as the production database.

**Live URL:** https://thirukkural-stories.onrender.com/

## Run Locally

### 1. Clone the repository

```bash
git clone https://github.com/vdd-19/thirukkural-stories.git
```

### 2. Navigate to the project folder

```bash
cd thirukkural-stories
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure environment variables

Create a `.env` file in the project root directory.

Add your own credentials:

```env
GEMINI_API_KEY=your_gemini_api_key
FLASK_SECRET_KEY=your_flask_secret_key
DATABASE_URL=your_postgresql_connection_string
```

Never upload your `.env` file or expose your API keys publicly.

### 5. Run the application

```bash
python app.py
```

Open your browser and visit:

```text
http://127.0.0.1:5000
```

## Future Enhancements

- Audio pronunciation of Thirukkural verses.
- Tamil audio narration for generated stories.
- More interactive learning features.

## Author

Developed as a project combining **Tamil literature, web development, and Artificial Intelligence**.

## Acknowledgements

- Thiruvalluvar for the timeless work Thirukkural.
- Google Gemini for AI-powered story generation.
- Open-source technologies and tools used in development.

---

*Bringing the wisdom of Thirukkural to life through technology.*