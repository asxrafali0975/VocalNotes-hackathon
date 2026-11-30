import Icon from './Icon.jsx'
import formatTime from '../utils/formatTime.js'

export default function RecordingBar({ topic, seconds, paused, onPause, onStop }) {
  return (
    <div className="recording-bar" role="status">
      <span className="recording-pulse" />
      <div className="recording-copy">
        <strong>{paused ? 'Recording paused' : 'Recording your explanation'}</strong>
        <span>
          {topic.title} · {paused ? 'Take your time' : 'Speak naturally, you can pause anytime'}
        </span>
      </div>
      <span className="recording-timer">{formatTime(seconds)}</span>
      <button className="record-control" onClick={onPause}>
        <Icon name={paused ? 'play' : 'pause'} size={16} /> {paused ? 'Resume' : 'Pause'}
      </button>
      <button className="record-stop" onClick={onStop}>Save note</button>
    </div>
  )
}
