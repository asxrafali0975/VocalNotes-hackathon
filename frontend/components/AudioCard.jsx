import Icon from './Icon.jsx'
import formatTime from '../utils/formatTime.js'

const waveformBars = [
  18, 30, 22, 38, 52, 33, 22, 44, 58, 34, 24, 46, 60, 39, 27, 47, 31, 56, 38, 23,
  42, 54, 29, 45, 34, 52, 25, 39, 58, 30, 44, 24, 50, 36, 20, 44, 55, 32, 48, 25,
  39, 54, 30, 45, 20, 37, 52, 29, 43, 24, 35, 51, 30, 42, 23, 48, 34, 54, 25, 40,
]

export default function AudioCard({
  topic,
  audioUrl,
  audioRef,
  playing,
  setPlaying,
  togglePlayback,
  onReplay,
  generating,
  generationSeconds,
  generationTimeoutSeconds,
  generateSummaryAndDiagram,
  recording,
  startRecording,
  stopRecording,
  durationSeconds,
}) {
  return (
    <section className="audio-card">
      <div className="audio-topline">
        <div className="audio-label">
          <span className="audio-symbol"><Icon name="audio" size={16} /></span>
          <span>
            <strong>Your voice</strong>
            <small>
              {generating
                ? 'Creating summary and diagram…'
                : topic.audioKey
                  ? 'Saved on this computer'
                  : 'Record audio for this file'}
            </small>
          </span>
        </div>
        {topic.audioKey && (
          <div className="audio-actions">
            {!generating && (
              <button
                className="text-button"
                onClick={() => generateSummaryAndDiagram(topic.id)}
              >
                <Icon name="sparkle" size={15} />
                {topic.summary ? 'Regenerate' : 'Generate'} summary &amp; diagram
              </button>
            )}
            <button
              className="text-button"
              onClick={recording ? stopRecording : startRecording}
            >
              <Icon name="mic" size={15} /> Re-record
            </button>
          </div>
        )}
      </div>

      {topic.audioKey ? (
        <div className={`audio-player ${audioUrl ? '' : 'audio-empty'}`}>
          <button
            className="play-button"
            onClick={togglePlayback}
            aria-label={playing ? 'Pause recording' : 'Play recording'}
            disabled={!audioUrl}
          >
            <Icon name={playing ? 'pause' : 'play'} size={18} />
          </button>
          <div className="waveform" aria-label="Audio waveform">
            {waveformBars.map((height, index) => (
              <span
                key={index}
                style={{ height: `${height}%` }}
                className={
                  audioUrl && durationSeconds && index / waveformBars.length < 0.18
                    ? 'played'
                    : ''
                }
              />
            ))}
          </div>
          <span className="audio-time">{topic.duration ?? '0:00'}</span>
          <button
            className="repeat-button"
            aria-label="Replay from beginning"
            disabled={!audioUrl}
            onClick={onReplay}
          >
            <Icon name="repeat" size={17} />
          </button>
          <audio
            ref={audioRef}
            src={audioUrl || undefined}
            onPlay={() => setPlaying(true)}
            onPause={() => setPlaying(false)}
            onEnded={() => setPlaying(false)}
          />
        </div>
      ) : (
        <div className="no-recording">
          <span>No recording exists yet.</span>
          <button
            className="record-audio-button"
            onClick={recording ? stopRecording : startRecording}
          >
            <Icon name="mic" size={15} /> Record audio
          </button>
        </div>
      )}

      {generating && (
        <div className="generation-progress" role="status" aria-live="polite">
          <span className="generation-progress-track"><span /></span>
          <span>Groq is processing your voice…</span>
          <span>
            {formatTime(generationSeconds)} elapsed · request timeout in{' '}
            {formatTime(Math.max(0, generationTimeoutSeconds - generationSeconds))}
          </span>
        </div>
      )}
    </section>
  )
}
