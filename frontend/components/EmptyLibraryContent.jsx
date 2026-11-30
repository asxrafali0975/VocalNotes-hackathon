import Icon from './Icon.jsx'

export default function EmptyLibraryContent({ subjects, addSubject, addTopic }) {
  return (
    <div className="content-scroll">
      <div className="content-wrap empty-library">
        <div className="eyebrow"><span className="eyebrow-dot" /> YOUR PERSONAL STUDY SPACE</div>
        <h1>Make learning <span>sound like you.</span></h1>
        <p className="welcome-copy">
          {subjects.length
            ? 'This folder has no files yet. Add a file from the library to record your first note.'
            : 'Create a folder, then add files for the recordings you want to keep.'}
        </p>
        {subjects.length ? (
          <button className="record-cta empty-library-action" onClick={() => addTopic(subjects[0])}>
            <Icon name="plus" size={16} /> Add a file
          </button>
        ) : (
          <button className="record-cta empty-library-action" onClick={addSubject}>
            <Icon name="plus" size={16} /> Create a folder
          </button>
        )}
        </div>
    </div>
  )
}
