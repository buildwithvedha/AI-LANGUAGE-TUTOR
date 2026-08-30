import { useRef, useState } from "react"
import "./App.css"

function App() {
  const [isRecording, setIsRecording] = useState(false)
  const [isAnalyzing, setIsAnalyzing] = useState(false)
  const [isSpeaking, setIsSpeaking] = useState(false)
  const [result, setResult] = useState(null)

  const mediaRecorderRef = useRef(null)
  const audioChunksRef = useRef([])

  const startRecording = async () => {
    try {
      const stream = await navigator.mediaDevices.getUserMedia({
        audio: true
      })

      const mediaRecorder = new MediaRecorder(stream)

      mediaRecorderRef.current = mediaRecorder
      audioChunksRef.current = []

      mediaRecorder.ondataavailable = (event) => {
        if (event.data.size > 0) {
          audioChunksRef.current.push(event.data)
        }
      }

      mediaRecorder.onstop = async () => {
        const audioBlob = new Blob(audioChunksRef.current, {
          type: "audio/webm"
        })

        stream.getTracks().forEach((track) => track.stop())

        await analyseAudio(audioBlob)
      }

      mediaRecorder.start()

      setIsRecording(true)
      setResult(null)

    } catch (error) {
      console.error("Microphone error:", error)
      alert("Please allow microphone access.")
    }
  }

  const stopRecording = () => {
    if (mediaRecorderRef.current) {
      mediaRecorderRef.current.stop()
      setIsRecording(false)
    }
  }

  const analyseAudio = async (audioBlob) => {
    setIsAnalyzing(true)

    const formData = new FormData()

    formData.append(
      "audio",
      audioBlob,
      "recording.webm"
    )

    try {
      const response = await fetch(
        "http://127.0.0.1:8000/analyse-audio",
        {
          method: "POST",
          body: formData
        }
      )

      const data = await response.json()

      console.log("Backend response:", data)

      if (!response.ok) {
        throw new Error(
          data.detail || "Backend error"
        )
      }

      setResult(data)

    } catch (error) {
      console.error("FULL ERROR:", error)
      alert("Error: " + error.message)

    } finally {
      setIsAnalyzing(false)
    }
  }


  const hearCorrection = async () => {
    if (!result) {
      return
    }

    setIsSpeaking(true)

    try {
      const response = await fetch(
        "http://127.0.0.1:8000/speak",
        {
          method: "POST",
          headers: {
            "Content-Type": "application/json"
          },
          body: JSON.stringify({
            correctedSentence: result.correctedSentence,
            explanation: result.explanation
          })
        }
      )

      if (!response.ok) {
        throw new Error("Could not generate speech.")
      }

      const audioBlob = await response.blob()

      const audioUrl = URL.createObjectURL(audioBlob)

      const audio = new Audio(audioUrl)

      audio.onended = () => {
        setIsSpeaking(false)
        URL.revokeObjectURL(audioUrl)
      }

      audio.onerror = () => {
        setIsSpeaking(false)
        URL.revokeObjectURL(audioUrl)
        alert("Could not play the audio.")
      }

      await audio.play()

    } catch (error) {
      console.error("Speech error:", error)

      setIsSpeaking(false)

      alert("Error: " + error.message)
    }
  }

  return (
    <div className="app">

      <header className="header">

        <div className="logo">
          ✦ AI Language Tutor
        </div>

        <div className="level">
          English Practice
        </div>

      </header>

      <main className="main">

        <section className="hero">

          <p className="small-title">
            SPEAK • LEARN • IMPROVE
          </p>

          <h1>
            Practice English
            <br />
            <span>with your voice.</span>
          </h1>

          <p className="subtitle">
            Speak naturally. Get instant corrections,
            simple explanations, and improve every session.
          </p>

        </section>

        <section className="voice-card">

          <div className="mic-circle">

            {isRecording
              ? "🔴"
              : isAnalyzing
                ? "⏳"
                : "🎤"}

          </div>

          <h2>

            {isRecording
              ? "Listening..."
              : isAnalyzing
                ? "Analyzing..."
                : "Ready when you are"}

          </h2>

          <p>

            {isRecording
              ? "Speak your sentence, then press stop."
              : isAnalyzing
                ? "Our AI is checking your English..."
                : "Tap the microphone and say a sentence in English."}

          </p>

          {!isAnalyzing && (

            <button
              className="speak-button"
              onClick={
                isRecording
                  ? stopRecording
                  : startRecording
              }
            >

              {isRecording
                ? "⏹️ Stop Recording"
                : "🎙️ Start Speaking"}

            </button>

          )}

        </section>

        {result && (

          <section className="result-card">

            <div className="result-section">

              <p className="label">
                YOU SAID
              </p>

              <p className="user-sentence">
                {result.userSentence}
              </p>

            </div>

            <div className="result-section">

              <p className="label">
                ✨ AI CORRECTION
              </p>

              <p className="correction">
                {result.correctedSentence}
              </p>

            </div>

            <div className="result-section">

              <p className="label">
                💡 WHY?
              </p>

              <p className="explanation">
                {result.explanation}
              </p>

            </div>

            <div className="score-section">

              <p className="label">
                YOUR SCORE
              </p>

              <div className="score">

                <strong>
                  {result.score}
                </strong>

                <span>
                  / 10
                </span>

              </div>

            </div>

            <button
              className="audio-button"
              onClick={hearCorrection}
              disabled={isSpeaking}
            >

              {isSpeaking
                ? "🔊 Playing..."
                : "🔊 Hear Correction"}

            </button>

          </section>

        )}

      </main>

    </div>
  )
}

export default App