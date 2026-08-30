from fastapi import FastAPI, UploadFile, File,HTTPException
from fastapi.responses import Response
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from google import genai
from google.genai import types
from dotenv import load_dotenv
import os
import json
import io
import wave


load_dotenv()

my_secret = os.getenv("GEMINI_API_KEY")

client = genai.Client(api_key=my_secret)




app = FastAPI()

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


@app.get("/")
def home():
    return {
        "message": "Hello from AI Voice Language Tutor!!"
    }


class sentenceRequest(BaseModel):
    sentence: str

class correctionResponse(BaseModel):
    userSentence: str
    correctedSentence: str
    explanation: str
    score: int


@app.post("/correct")
def correct_sentence(request: sentenceRequest):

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
                detail="The AI service has temporarily reached its usage limit. Please try again later."
            )

        print("Gemini API error:", error)

        raise HTTPException(
            status_code=500,
            detail="The AI service is temporarily unavailable. Please try again later."
        )

    result = json.loads(response.text)

    return result

@app.post("/analyse-audio")
def analyse_audio(audio: UploadFile = File(...)):

    audio_bytes = audio.file.read()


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

            print("Gemini quota exceeded during transcription:", error)

            raise HTTPException(
                status_code=429,
                detail=(
                    "The AI service has temporarily reached its usage limit. "
                    "The application is working correctly, but the Gemini API "
                    "quota is currently exhausted. Please try again later."
                )
            )


        print("Gemini transcription error:", error)

        raise HTTPException(
            status_code=500,
            detail=(
                "The AI speech analysis service is temporarily unavailable. "
                "Please try again later."
            )
        )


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

        result = json.loads(correction_response.text)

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

            print("Gemini quota exceeded during correction:", error)

            raise HTTPException(
                status_code=429,
                detail=(
                    "The AI service has temporarily reached its usage limit. "
                    "The application is working correctly, but the Gemini API "
                    "quota is currently exhausted. Please try again later."
                )
            )

        print("Gemini correction error:", error)

        raise HTTPException(
            status_code=500,
            detail=(
                "The AI could not complete the English correction right now. "
                "Please try again later."
            )
        )



    return {
        "userSentence": result["userSentence"],
        "correctedSentence": result["correctedSentence"],
        "explanation": result["explanation"],
        "score": result["score"]
    }
@app.post("/speak")
def speak_text(request: sentenceRequest):

    # Speak both the corrected sentence and the explanation
    text = f"{request.correctedSentence}. {request.explanation}"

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
            print("Gemini TTS quota exceeded:", error)

            raise HTTPException(
                status_code=429,
                detail="The AI speech service has temporarily reached its usage limit. Please try again later."
            )

        print("Gemini TTS error:", error)

        raise HTTPException(
            status_code=500,
            detail="The AI speech service is temporarily unavailable. Please try again later."
        )

    audio_data = (
        response
        .candidates[0]
        .content
        .parts[0]
        .inline_data
        .data
    )

    wav_buffer = io.BytesIO()

    with wave.open(wav_buffer, "wb") as wav_file:
        wav_file.setnchannels(1)
        wav_file.setsampwidth(2)
        wav_file.setframerate(24000)
        wav_file.writeframes(audio_data)

    return Response(
        content=wav_buffer.getvalue(),
        media_type="audio/wav"
    )