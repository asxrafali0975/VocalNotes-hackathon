import Icon from './Icon.jsx'

export default function LibrarySidebar({
  emptyState = false,
  subjects,
  allTopics,
  filteredTopics,
  query,
  selectedId,
  setSelectedId,
  expanded,
  setExpanded,
  openFolders,
  setOpenFolders,
  addSubject,
  addTopic,
  mobileLibraryOpen,
  recording,
  startRecording,
  stopRecording,
}) {
  return (
    <aside className={`sidebar ${!emptyState && mobileLibraryOpen ? 'mobile-expanded' : ''}`}>
      <a className="brand" href="#" aria-label="VocalNotes home" onClick={(event) => event.preventDefault()}>
        <span className="brand-mark"><Icon name="audio" size={21} /></span>
        <span>vocal<span>notes</span></span>
      </a>

      <button
        className="record-cta"
        onClick={emptyState ? addSubject : recording ? stopRecording : startRecording}
      >
        <Icon name={emptyState ? 'plus' : recording ? 'pause' : 'mic'} size={17} />
        {emptyState ? 'New folder' : recording ? 'Stop recording' : 'New voice note'}
        {!emptyState && <span className="shortcut">⌘ N</span>}
      </button>

      <div className="library-heading">
        <span>YOUR LIBRARY</span>
        <button className="icon-button subtle" onClick={addSubject} aria-label="Add folder" title="Add folder">
          <Icon name="plus" size={16} />
        </button>
      </div>

      <button className="library-root" onClick={() => setOpenFolders((value) => !value)}>
        <Icon name="down" size={14} className={openFolders ? '' : 'rotate-chevron'} />
        <Icon name="folder" size={16} />
        <span>My study notes</span>
        <span className="root-count">{allTopics.length}</span>
      </button>

      {openFolders && (
        <div className="subject-list">
          {subjects.map((subject) => {
            const matches = !emptyState && filteredTopics
              ? filteredTopics.filter((topic) => topic.subjectId === subject.id)
              : subject.topics
            if (!emptyState && filteredTopics && !matches.length) return null

            return (
              <section className="subject-group" key={subject.id}>
                <div className="subject-row">
                  <button
                    className="subject-toggle"
                    onClick={() => setExpanded((current) => ({
                      ...current,
                      [subject.id]: !current[subject.id],
                    }))}
                  >
                    <Icon
                      name="down"
                      size={13}
                      className={expanded[subject.id] ? '' : 'rotate-chevron'}
                    />
                    <span className={`subject-dot ${subject.color}`} />
                    <span>{subject.name}</span>
                  </button>
                  <button
                    className="icon-button subject-add"
                    onClick={() => addTopic(subject)}
                    aria-label={`Add file to ${subject.name}`}
                    title="Add file"
                  >
                    <Icon name="plus" size={14} />
                  </button>
                </div>

                {(expanded[subject.id] || (!emptyState && filteredTopics)) && (
                  <div className="topic-list">
                    {matches.map((topic) => (
                      <button
                        key={topic.id}
                        className={`topic-row ${!emptyState && selectedId === topic.id ? 'selected' : ''}`}
                        onClick={() => setSelectedId(topic.id)}
                      >
                        <Icon name="note" size={15} />
                        <span>{topic.title}</span>
                        {!emptyState && topic.audioKey && <span className="saved-dot" aria-label="Recorded" />}
                      </button>
                    ))}
                    {!emptyState && !filteredTopics && (
                      <button className="add-topic-row" onClick={() => addTopic(subject)}>
                        <Icon name="plus" size={14} /> Add file
                      </button>
                    )}
                  </div>
                )}
              </section>
            )
          })}
          {emptyState && !subjects.length && <p className="no-results">Create a folder to get started.</p>}
          {!emptyState && filteredTopics?.length === 0 && (
            <p className="no-results">No notes match “{query}”</p>
          )}
        </div>
      )}

      <div className="sidebar-bottom">
        <div className="privacy-note"><Icon name="lock" size={14} /> Voice sent to Groq for processing</div>
        <div className="profile">
          <div className="avatar">A</div>
          <div className="profile-copy"><strong>My workspace</strong><span>Personal library</span></div>
          {!emptyState && <button className="icon-button profile-menu" aria-label="Workspace options"><span>···</span></button>}
        </div>
      </div>
    </aside>
  )
}
