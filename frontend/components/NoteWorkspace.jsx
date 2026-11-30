import Icon from './Icon.jsx'
import AudioCard from './AudioCard.jsx'
import StudyMaterialCards from './StudyMaterialCards.jsx'

export default function NoteWorkspace({
  topic,
  completedNotes,
  totalMinutes,
  setMobileLibraryOpen,
  query,
  setQuery,
  audioProps,
}) {
  return (
    <main className="main-panel">
      <header className="topbar">
        <button
          className="icon-button mobile-nav-toggle"
          aria-label="Toggle notes library"
          onClick={() => setMobileLibraryOpen((open) => !open)}
        >
          <Icon name="menu" size={18} />
        </button>
        <div className="breadcrumbs">
          <span>{topic.subjectName}</span>
          <Icon name="chevron" size={14} />
          <strong>{topic.title}</strong>
        </div>
        <div className="topbar-actions">
          <label className="search-box">
            <Icon name="search" size={16} />
            <input
              value={query}
              onChange={(event) => setQuery(event.target.value)}
              placeholder="Search your notes..."
            />
            <kbd>⌘ K</kbd>
          </label>
          <div className="avatar top-avatar">A</div>
        </div>
      </header>

      <div className="content-scroll">
        <div className="content-wrap">
          <section className="welcome-row">
            <div>
              <div className="eyebrow"><span className="eyebrow-dot" /> YOUR PERSONAL STUDY SPACE</div>
              <h1>Make learning <span>sound like you.</span></h1>
              <p className="welcome-copy">Capture what you learn. Come back to it whenever you need.</p>
            </div>
            <div className="streak-card">
              <div className="streak-icon">✳</div>
              <div><strong>{completedNotes} notes captured</strong><span>A little progress adds up.</span></div>
            </div>
          </section>

          <section className="stats-row" aria-label="Study overview">
            <div className="stat-item">
              <span className="stat-icon mint"><Icon name="note" size={16} /></span>
              <span><strong>{completedNotes}</strong><small>notes in your library</small></span>
            </div>
            <div className="stat-item">
              <span className="stat-icon lilac"><Icon name="clock" size={16} /></span>
              <span><strong>{totalMinutes} min</strong><small>of your voice, saved</small></span>
            </div>
            <div className="stat-privacy"><Icon name="lock" size={14} /> Voice sent to Groq</div>
          </section>

          <div className="section-rule" />

          <section className="note-heading">
            <div>
              <div className="note-kicker">
                <span className={`subject-dot ${topic.subjectColor}`} />
                {' '}{topic.subjectName}<span className="slash">/</span>{topic.updated}
              </div>
              <h2>{topic.title}</h2>
              <p className="note-subtitle">
                {topic.audioKey
                  ? 'Your voice recording and generated notes are saved in this folder.'
                  : 'Record your voice to create a summary and diagram.'}
              </p>
            </div>
          </section>

          <AudioCard topic={topic} {...audioProps} />
          <StudyMaterialCards topic={topic} generating={audioProps.generating} />

          <footer className="page-footer">
            <span>Made for the way you learn.</span>
            <span><Icon name="lock" size={13} /> Audio sent to Groq for processing</span>
          </footer>
        </div>
      </div>
    </main>
  )
}
