from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.responses import Response
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from google import genai
from google.genai import types
from dotenv import load_dotenv
import os
import json
import io
import wave


# Load environment variables
load_dotenv()

my_secret = os.getenv("GEMINI_API_KEY")

if not my_secret:
    raise ValueError("GEMINI_API_KEY is not set in the .env file.")

client = genai.Client(api_key=my_secret)


# Create FastAPI application
app = FastAPI()


# CORS configuration
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Home endpoint
@app.get("/")
def home():
    return {
        "message": "Hello from AI Voice Language Tutor!!"
    }


# Request model for sentence correction
class sentenceRequest(BaseModel):
    sentence: str | None = None
    correctedSentence: str | None = None
    explanation: str | None = None


# Response model
class correctionResponse(BaseModel):
    userSentence: str
    correctedSentence: str
    explanation: str
    score: int


# ---------------------------------------------------------
# CORRECT SENTENCE
# ---------------------------------------------------------

@app.post("/correct")
def correct_sentence(request: sentenceRequest):

    if not request.sentence:
        raise HTTPException(
            status_code=400,
            detail="Sentence is required."
        )

    try:

        response = client.models.generate_content(
            model="gemini-3.6-flash",

            contents=f"""
            You are an English language tutor.

            Analyze this sentence:

            "{request.sentence}"

            Return your response ONLY as valid JSON
            in exactly this format:

            {{
                "userSentence": "{request.sentence}",
                "correctedSentence": "corrected version of the sentence",
                "explanation": "simple explanation of the mistakes",
                "score": 0
            }}

            Rules:
            - Correct grammar, verb tense, prepositions,
              articles, and word usage.
            - Keep the original meaning.
            - If the sentence is already correct,
              say that it is correct.
            - Score the sentence from 0 to 10.
            - Keep the explanation simple.
            - Do NOT use Markdown.
            - Do NOT add ```json.
            """
        )

        result = json.loads(response.text)

        return result

    except Exception as error:

        error_message = str(error).lower()

        if (
            "quota" in error_message
            or "resource_exhausted" in error_message
            or "resource exhausted" in error_message
            or "429" in error_message
            or "rate limit" in error_message
            or "too many requests" in error_message
        ):

            print("Gemini quota exceeded:", error)

            raise HTTPException(
                status_code=429,
                detail=(
                    "The AI service has temporarily reached "
                    "its usage limit. Please try again later."
                )
            )

        print("Gemini API error:", error)

        raise HTTPException(
            status_code=500,
            detail=(
                "The AI service is temporarily unavailable. "
                "Please try again later."
            )
        )


# ---------------------------------------------------------
# ANALYSE AUDIO
# ---------------------------------------------------------

@app.post("/analyse-audio")
def analyse_audio(audio: UploadFile = File(...)):

    audio_bytes = audio.file.read()

    # -----------------------------------------
    # Speech to text
    # -----------------------------------------

    try:

        transcript_response = client.models.generate_content(
            model="gemini-3.6-flash",

            contents=[
                "Transcribe the speech in this audio. Return only the spoken sentence.",

                types.Part.from_bytes(
                    data=audio_bytes,
                    mime_type=audio.content_type
                )
            ]
        )

        transcript = transcript_response.text.strip()

    except Exception as error:

        error_message = str(error).lower()

        if (
            "quota" in error_message
            or "resource_exhausted" in error_message
            or "resource exhausted" in error_message
            or "429" in error_message
            or "rate limit" in error_message
            or "too many requests" in error_message
        ):

            print(
                "Gemini quota exceeded during transcription:",
                error
            )

            raise HTTPException(
                status_code=429,
                detail=(
                    "The AI service has temporarily reached "
                    "its usage limit. The application is working "
                    "correctly, but the Gemini API quota is "
                    "currently exhausted. Please try again later."
                )
            )

        print(
            "Gemini transcription error:",
            error
        )

        raise HTTPException(
            status_code=500,
            detail=(
                "The AI speech analysis service is temporarily "
                "unavailable. Please try again later."
            )
        )

    # -----------------------------------------
    # AI correction
    # -----------------------------------------

    try:

        correction_response = client.models.generate_content(
            model="gemini-3.6-flash",

            contents=f"""
            You are an English language tutor.

            Analyze this sentence:

            "{transcript}"

            Return your response ONLY as valid JSON:

            {{
                "userSentence": "{transcript}",
                "correctedSentence": "corrected version",
                "explanation": "simple explanation",
                "score": 0
            }}

            Rules:

            - Correct grammar, verb tense, prepositions,
              articles, and word usage.

            - Keep the original meaning.

            - If the sentence is already correct,
              say that it is correct.

            - Score from 0 to 10.

            - Keep the explanation simple.

            - Do NOT use Markdown.

            - Do NOT add ```json.
            """
        )

        result = json.loads(
            correction_response.text
        )

    except Exception as error:

        error_message = str(error).lower()

        if (
            "quota" in error_message
            or "resource_exhausted" in error_message
            or "resource exhausted" in error_message
            or "429" in error_message
            or "rate limit" in error_message
            or "too many requests" in error_message
        ):

            print(
                "Gemini quota exceeded during correction:",
                error
            )

            raise HTTPException(
                status_code=429,
                detail=(
                    "The AI service has temporarily reached "
                    "its usage limit. The application is working "
                    "correctly, but the Gemini API quota is "
                    "currently exhausted. Please try again later."
                )
            )

        print(
            "Gemini correction error:",
            error
        )

        raise HTTPException(
            status_code=500,
            detail=(
                "The AI could not complete the English "
                "correction right now. Please try again later."
            )
        )

    return {
        "userSentence": result["userSentence"],
        "correctedSentence": result["correctedSentence"],
        "explanation": result["explanation"],
        "score": result["score"]
    }


# ---------------------------------------------------------
# TEXT TO SPEECH
# ---------------------------------------------------------

@app.post("/speak")
def speak_text(request: sentenceRequest):

    # Make sure the frontend sent the required information
    if not request.correctedSentence:
        raise HTTPException(
            status_code=400,
            detail="Corrected sentence is required."
        )

    explanation = request.explanation or ""

    text = f"""
    Read this English language correction naturally and clearly.

    Corrected sentence:
    {request.correctedSentence}

    Explanation:
    {explanation}
    """

    try:

        response = client.models.generate_content(
            model="gemini-3.1-flash-tts-preview",

            contents=text,

            config=types.GenerateContentConfig(
                response_modalities=["AUDIO"],

                speech_config=types.SpeechConfig(
                    voice_config=types.VoiceConfig(
                        prebuilt_voice_config=types.PrebuiltVoiceConfig(
                            voice_name="Kore"
                        )
                    )
                )
            )
        )

        # Make sure Gemini returned a response
        if not response.candidates:
            raise Exception(
                "Gemini returned no candidates."
            )

        parts = response.candidates[0].content.parts

        # Find the audio part
        audio_data = None

        for part in parts:

            if (
                part.inline_data
                and part.inline_data.data
            ):
                audio_data = part.inline_data.data
                break

        # If no audio was returned
        if audio_data is None:
            raise Exception(
                "Gemini did not return audio data."
            )

        # -----------------------------------------
        # Convert raw PCM audio to WAV
        # -----------------------------------------

        wav_buffer = io.BytesIO()

        with wave.open(
            wav_buffer,
            "wb"
        ) as wav_file:

            wav_file.setnchannels(1)

            wav_file.setsampwidth(2)

            wav_file.setframerate(24000)

            wav_file.writeframes(
                audio_data
            )

        return Response(
            content=wav_buffer.getvalue(),
            media_type="audio/wav"
        )

    except Exception as error:

        error_message = str(error).lower()

        print(
            "Gemini TTS error:",
            error
        )

        if (
            "quota" in error_message
            or "resource_exhausted" in error_message
            or "resource exhausted" in error_message
            or "429" in error_message
            or "rate limit" in error_message
            or "too many requests" in error_message
        ):

            raise HTTPException(
                status_code=429,
                detail=(
                    "The AI speech service has temporarily "
                    "reached its usage limit. Please try again later."
                )
            )

        raise HTTPException(
            status_code=500,
            detail=(
                "The AI speech service could not generate "
                "audio. Please try again."
            )
        )

