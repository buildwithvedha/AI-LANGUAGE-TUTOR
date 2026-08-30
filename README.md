# 🎓 AI Language Tutor

An AI-powered language learning application that helps users practice and improve their English through speech. The application records the user's voice, converts speech into text, analyzes the sentence using AI, provides corrections and explanations, and generates a spoken response.

## ✨ Features

* 🎙️ Voice recording directly from the browser
* 📝 Speech-to-text processing
* 🤖 AI-powered English sentence analysis
* ✅ Grammar and sentence corrections
* 💡 Explanations and improvement suggestions
* 🔊 AI-generated voice response
* 🎨 Clean and interactive React interface
* ⚡ FastAPI backend for processing requests

## 🛠️ Technologies Used

### Frontend

* React
* Vite
* JavaScript
* CSS
* MediaRecorder API

### Backend

* Python
* FastAPI
* Uvicorn
* Pydantic

### AI

* Google Gemini API

---

# 📁 Project Structure

```text
ai-language-tutor/
│
├── frontend/
│   ├── src/
│   │   ├── App.jsx
│   │   ├── App.css
│   │   └── ...
│   ├── package.json
│   └── vite.config.js
│
├── backend/
│   ├── main.py
│   ├── requirements.txt
│   └── .env
│
├── .gitignore
└── README.md
```

---

# 🚀 Installation & Setup

Follow **all the steps below in order** to run the project locally.

## 1. Prerequisites

Make sure the following are installed on your computer:

* Python 3.10 or higher
* Node.js 18 or higher
* npm
* Git
* A Gemini API key

Check the installations:

```bash
python --version
node --version
npm --version
git --version
```

---

## 2. Clone the Repository

Open a terminal and run:

```bash
git clone https://github.com/buildwithvedha/AI-LANGUAGE-TUTOR
```

Then enter the project folder:

```bash
cd AI-LANGUAGE-TUTOR
```

---

## 3. Backend Setup

Open a terminal inside the project folder and run:

```bash
cd backend
```

Create a Python virtual environment:

### Windows

```bash
python -m venv venv
venv\Scripts\activate
```

### macOS / Linux

```bash
python3 -m venv venv
source venv/bin/activate
```

Install the required Python packages:

```bash
pip install -r requirements.txt
```

---

## 4. Configure the Gemini API Key

Inside the `backend` folder, create a file named:

```text
.env
```

Add your Gemini API key:

```env
GEMINI_API_KEY=your_api_key_here
```

Replace `your_api_key_here` with your actual Gemini API key.

**Important:** Never upload your `.env` file or API key to GitHub.

Make sure your `.gitignore` contains:

```text
.env
venv/
__pycache__/
node_modules/
```

---

## 5. Start the Backend

While inside the `backend` folder and with the virtual environment activated, run:

```bash
uvicorn main:app --reload
```

The FastAPI backend will start at:

```text
http://127.0.0.1:8000
```

You can check the FastAPI documentation at:

```text
http://127.0.0.1:8000/docs
```

Keep this terminal running.

---

## 6. Frontend Setup

Open a **new terminal**.

Go back to the project folder:

```bash
cd AI-LANGUAGE-TUTOR
```

Enter the frontend folder:

```bash
cd frontend
```

Install the required npm packages:

```bash
npm install
```

Start the React development server:

```bash
npm run dev
```

The frontend will usually be available at:

```text
http://localhost:5173
```

Open this address in your browser.

---

# ▶️ Running the Complete Application

You need **two terminals** running at the same time.

### Terminal 1 — Backend

```bash
cd AI-LANGUAGE-TUTOR/backend
venv\Scripts\activate
uvicorn main:app --reload
```

### Terminal 2 — Frontend

```bash
cd AI-LANGUAGE-TUTOR/frontend
npm run dev
```

Then open:

```text
http://localhost:5173
```

Allow microphone access when the browser asks for permission.

---

# 🔄 How the Application Works

```text
User speaks
     ↓
React records audio
     ↓
Audio sent to FastAPI
     ↓
Speech converted to text
     ↓
Text sent to Gemini AI
     ↓
AI analyzes the sentence
     ↓
Correction + explanation generated
     ↓
Response sent back to React
     ↓
User sees/listens to feedback
```

---

# 🧪 How to Test

1. Start the backend.
2. Start the frontend.
3. Open the application in your browser.
4. Allow microphone permission.
5. Click the recording button.
6. Speak an English sentence.
7. Stop the recording.
8. Wait for the analysis.
9. Review the AI-generated correction and feedback.
10. Listen to the generated response if voice output is available.

### Example

**User says:**

```text
I am go to college yesterday.
```

**AI Tutor response:**

```text
Corrected sentence:

I went to college yesterday.

Explanation:

"Yesterday" refers to the past, so "went" is the correct past-tense form.
```

---

# 🔌 Backend API

The frontend communicates with the FastAPI backend through HTTP requests.

Main audio analysis endpoint:

```text
POST /analyse-audio
```

The endpoint receives the recorded audio, processes it, sends the relevant text to the AI service, and returns the analysis to the frontend.

---

# ⚠️ Troubleshooting

### CORS Error

If the browser shows a CORS error, make sure the FastAPI backend allows the frontend origin:

```text
http://localhost:5173
```

Also make sure the backend is running.

---

### Gemini API Error

If the AI response is not generated:

* Check that the `.env` file exists.
* Check that the API key is correct.
* Make sure the API key is loaded by the backend.
* Check whether the Gemini API has reached its usage limit or quota.

---

### Microphone Not Working

Make sure:

* Your browser has microphone permission.
* You are using a supported browser.
* No other application is blocking the microphone.
* You reload the page after granting permission.

---

### Backend Not Starting

Make sure the virtual environment is activated:

```bash
venv\Scripts\activate
```

Then install the dependencies again:

```bash
pip install -r requirements.txt
```

Start the server:

```bash
uvicorn main:app --reload
```

---

# 📌 Limitations

* AI responses depend on the availability and limits of the Gemini API.
* Speech recognition accuracy can vary depending on pronunciation and background noise.
* An internet connection is required for AI-powered features.
* AI-generated corrections may occasionally require human verification.
* Microphone permission is required for voice input.

---

# 🔮 Future Improvements

* 📊 User progress tracking
* 🎯 Personalized learning plans
* 🗣️ Pronunciation scoring
* 💬 Real-time AI conversations
* 📚 Vocabulary recommendations
* 📈 English proficiency levels
* 🏆 Gamification and achievements
* 👤 User authentication
* 💾 Practice history
* 🌍 Support for multiple languages
* 📱 Better mobile responsiveness

---

# 🤖 AI Assistance

AI tools were used during the development of this project for learning, generating code, debugging errors, troubleshooting, understanding technical concepts, and improving the user interface.

The project was developed as a learning project to understand how React, FastAPI, speech processing, and generative AI can be combined to build an AI-powered application.

---

# 📚 Learning Outcomes

Through this project, I gained practical exposure to:

* React development
* React state management
* Browser audio recording
* MediaRecorder API
* FastAPI
* REST API development
* Frontend-backend communication
* CORS configuration
* Environment variables
* Gemini API integration
* AI-powered text analysis
* Error handling
* Building an end-to-end AI application

---

# 👨‍💻 Author

Vedhachandhana

AI Language Tutor — A learning project exploring speech processing, generative AI, React, and FastAPI.

---

# 📄 License

This project is created for educational and learning purposes.
  
