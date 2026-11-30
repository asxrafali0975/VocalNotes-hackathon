import { useEffect, useMemo, useRef, useState } from 'react'
import EmptyLibraryContent from '../components/EmptyLibraryContent.jsx'
import LibrarySidebar from '../components/LibrarySidebar.jsx'
import NoteWorkspace from '../components/NoteWorkspace.jsx'
import RecordingBar from '../components/RecordingBar.jsx'

const generationTimeoutSeconds = 90

function LandingPage() {
  const [subjects, setSubjects] = useState([])
  const [libraryLoaded, setLibraryLoaded] = useState(false)
  const [selectedId, setSelectedId] = useState('')
  const [expanded, setExpanded] = useState({})
  const [query, setQuery] = useState('')
  const [recording, setRecording] = useState(false)
  const [paused, setPaused] = useState(false)
  const [seconds, setSeconds] = useState(0)
  const [generating, setGenerating] = useState(false)
  const [generationSeconds, setGenerationSeconds] = useState(0)
  const [notice, setNotice] = useState('')
  const [audioResource, setAudioResource] = useState(null)
  const [audioRevision, setAudioRevision] = useState(0)
  const [playing, setPlaying] = useState(false)
  const [mobileLibraryOpen, setMobileLibraryOpen] = useState(false)
  const [openFolders, setOpenFolders] = useState(true)
  const recorderRef = useRef(null)
  const streamRef = useRef(null)
  const chunksRef = useRef([])
  const audioRef = useRef(null)
  const topicTargetRef = useRef(null)
  const recordedSecondsRef = useRef(0)

  useEffect(() => {
    let active = true
    async function loadLibrary() {
      try {
        const library = await window.pywebview.api.get_library()
        if (!active) return
        setSubjects(library.folders)
        setExpanded(Object.fromEntries(library.folders.map((folder) => [folder.id, true])))
        const firstNote = library.folders.flatMap((folder) => folder.topics)[0]
        if (firstNote) setSelectedId(firstNote.id)
        setLibraryLoaded(true)
      } catch (error) {
        console.error('Could not load the VocalNotes library.', error)
        if (active) {
          setLibraryLoaded(true)
          setNotice(error.message || 'Could not load your library.')
        }
      }
    }
    if (window.pywebview?.api) {
      loadLibrary()
    } else {
      window.addEventListener('pywebviewready', loadLibrary, { once: true })
    }
    return () => {
      active = false
      window.removeEventListener('pywebviewready', loadLibrary)
    }
  }, [])

  const allTopics = useMemo(() => subjects.flatMap((subject) =>
    subject.topics.map((topic) => ({
      ...topic,
      subjectId: subject.id,
      subjectName: subject.name,
      subjectColor: subject.color,
    })),
  ), [subjects])
  const selectedTopic = allTopics.find((topic) => topic.id === selectedId) ?? allTopics[0]
  const audioUrl = selectedTopic?.audioKey
    && audioResource?.id === selectedTopic.id
    && audioResource.revision === audioRevision
    ? audioResource.url
    : ''

  const filteredTopics = useMemo(() => {
    const normalized = query.trim().toLowerCase()
    if (!normalized) return null
    return allTopics.filter((topic) =>
      `${topic.title} ${topic.subjectName} ${(topic.summary ?? []).join(' ')}`.toLowerCase().includes(normalized),
    )
  }, [allTopics, query])
  const completedNotes = allTopics.filter((topic) => topic.audioKey).length
  const totalMinutes = allTopics.reduce(
    (total, topic) => total + Number((topic.duration ?? '0:00').split(':')[0]),
    0,
  )

  useEffect(() => {
    audioRef.current?.pause()
    if (audioRef.current) audioRef.current.currentTime = 0
    if (!selectedTopic?.audioKey) return undefined

    let active = true
    let url = ''
    window.pywebview.api.load_recording(selectedTopic.id)
      .then((recordingData) => {
        if (active && recordingData?.data) {
          const binary = window.atob(recordingData.data)
          const bytes = Uint8Array.from(binary, (character) => character.charCodeAt(0))
          url = URL.createObjectURL(new Blob([bytes], { type: recordingData.mime_type }))
          setAudioResource({ id: selectedTopic.id, url, revision: audioRevision })
        }
      })
      .catch((error) => {
        console.error('Could not load this recording.', error)
        if (active) setNotice('This recording could not be opened.')
      })
    return () => {
      active = false
      if (url) URL.revokeObjectURL(url)
    }
  }, [selectedId, selectedTopic?.id, selectedTopic?.audioKey, audioRevision])

  useEffect(() => {
    if (!recording || paused) return undefined
    const interval = window.setInterval(() => {
      recordedSecondsRef.current += 1
      setSeconds(recordedSecondsRef.current)
    }, 1000)
    return () => window.clearInterval(interval)
  }, [recording, paused])

  useEffect(() => {
    if (!generating) return undefined
    const interval = window.setInterval(() => {
      setGenerationSeconds((elapsed) => elapsed + 1)
    }, 1000)
    return () => window.clearInterval(interval)
  }, [generating])

  useEffect(() => {
    if (!notice) return undefined
    const timeout = window.setTimeout(() => setNotice(''), 3500)
    return () => window.clearTimeout(timeout)
  }, [notice])

  function updateTopic(topicId, update) {
    setSubjects((current) => current.map((subject) => ({
      ...subject,
      topics: subject.topics.map((topic) => topic.id === topicId ? { ...topic, ...update } : topic),
    })))
  }

  async function generateSummaryAndDiagram(noteId) {
    setGenerationSeconds(0)
    setGenerating(true)
    try {
      const updatedTopic = await window.pywebview.api.generate_study_material(noteId)
      updateTopic(noteId, updatedTopic)
      setNotice('Summary and diagram saved with your voice note.')
    } catch (error) {
      console.error('Could not generate a summary and diagram from this recording.', error)
      setNotice(error.message || 'Could not generate the summary and diagram. Check your Groq setup and connection.')
    } finally {
      setGenerating(false)
    }
  }

  function addSubject() {
    const name = window.prompt('Name your folder')
    if (!name?.trim()) return
    window.pywebview.api.create_folder(name)
      .then((folder) => {
        setSubjects((current) => [...current, { ...folder, topics: [] }])
        setExpanded((current) => ({ ...current, [folder.id]: true }))
        setNotice(`${folder.name} added to your library`)
      })
      .catch((error) => {
        console.error('Could not create this folder.', error)
        setNotice(error.message || 'Could not create this folder.')
      })
  }

  function addTopic(subject) {
    const title = window.prompt(`Add a file to ${subject.name}`)
    if (!title?.trim()) return
    window.pywebview.api.create_note(subject.id, title)
      .then((topic) => {
        setSubjects((current) => current.map((item) =>
          item.id === subject.id ? { ...item, topics: [...item.topics, topic] } : item,
        ))
        setSelectedId(topic.id)
        setExpanded((current) => ({ ...current, [subject.id]: true }))
        setNotice(`${topic.title} is ready for a voice note`)
      })
      .catch((error) => {
        console.error('Could not create this file.', error)
        setNotice(error.message || 'Could not create this file.')
      })
  }

  async function startRecording() {
    if (!selectedTopic) {
      setNotice('Add a file before recording your first note.')
      return
    }
    if (!navigator.mediaDevices?.getUserMedia || !window.MediaRecorder) {
      setNotice('Audio recording is not supported in this browser.')
      return
    }
    try {
      const stream = await navigator.mediaDevices.getUserMedia({ audio: true })
      const recorder = new MediaRecorder(stream)
      streamRef.current = stream
      recorderRef.current = recorder
      topicTargetRef.current = selectedTopic
      chunksRef.current = []
      recorder.ondataavailable = (event) => {
        if (event.data.size) chunksRef.current.push(event.data)
      }
      recorder.onstop = async () => {
        const target = topicTargetRef.current
        const blob = new Blob(chunksRef.current, { type: recorder.mimeType || 'audio/webm' })
        stream.getTracks().forEach((track) => track.stop())
        streamRef.current = null
        recorderRef.current = null
        setRecording(false)
        setPaused(false)
        if (!target || !blob.size) {
          setNotice('No audio was captured. Try recording again.')
          return
        }
        try {
          const dataUrl = await new Promise((resolve, reject) => {
            const reader = new FileReader()
            reader.onload = () => resolve(reader.result)
            reader.onerror = () => reject(reader.error)
            reader.readAsDataURL(blob)
          })
          const encodedAudio = dataUrl.split(',', 2)[1]
          const savedTopic = await window.pywebview.api.save_recording(
            target.id,
            encodedAudio,
            blob.type || 'audio/webm',
            recordedSecondsRef.current,
          )
          updateTopic(target.id, savedTopic)
          setAudioRevision((revision) => revision + 1)
          setSelectedId(target.id)
          setNotice('Voice note saved. Creating your summary and diagram…')
          await generateSummaryAndDiagram(target.id)
        } catch (error) {
          console.error('Could not save this recording.', error)
          setNotice(error.message || 'The recording could not be saved. Check available device storage.')
        }
      }
      recorder.start()
      setSeconds(0)
      recordedSecondsRef.current = 0
      setPaused(false)
      setRecording(true)
    } catch (error) {
      console.error('Could not start microphone recording.', error)
      setNotice(error.name === 'NotAllowedError'
        ? 'Microphone access was denied. Allow access in your browser settings to record.'
        : 'Could not start the microphone. Check that it is connected and try again.')
    }
  }

  function stopRecording() {
    if (recorderRef.current && recorderRef.current.state !== 'inactive') recorderRef.current.stop()
  }

  function togglePause() {
    const recorder = recorderRef.current
    if (!recorder) return
    if (paused) {
      recorder.resume()
      setPaused(false)
    } else {
      recorder.pause()
      setPaused(true)
    }
  }

  function togglePlayback() {
    if (!audioRef.current) {
      setNotice('Record a voice note here to listen back to it.')
      return
    }
    if (playing) {
      audioRef.current.pause()
      setPlaying(false)
    } else {
      audioRef.current.play().catch((error) => {
        console.error('Could not play this recording.', error)
        setNotice('This recording could not be played.')
      })
    }
  }

  function replayRecording() {
    if (!audioRef.current) return
    audioRef.current.currentTime = 0
    audioRef.current.play().catch((error) => {
      console.error('Could not replay this recording.', error)
      setNotice('This recording could not be played.')
    })
  }

  if (!libraryLoaded) {
    return <div className="app-shell empty-library" role="status">Loading your local library…</div>
  }

  const sidebarProps = {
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
  }

  if (!selectedTopic) {
    return (
      <div className="app-shell">
        <LibrarySidebar {...sidebarProps} emptyState />
        <main className="main-panel">
          <header className="topbar"><div className="breadcrumbs"><span>My study notes</span></div></header>
          <EmptyLibraryContent subjects={subjects} addSubject={addSubject} addTopic={addTopic} />
        </main>
        {notice && <div className="toast-message" role="status">{notice}</div>}
      </div>
    )
  }

  const durationParts = (selectedTopic.duration ?? '0:00').split(':').map(Number)
  const durationSeconds = durationParts[0] * 60 + durationParts[1]
  const audioProps = {
    audioUrl,
    audioRef,
    playing,
    setPlaying,
    togglePlayback,
    onReplay: replayRecording,
    generating,
    generationSeconds,
    generationTimeoutSeconds,
    generateSummaryAndDiagram,
    recording,
    startRecording,
    stopRecording,
    durationSeconds,
  }

  return (
    <div className="app-shell">
      <LibrarySidebar
        {...sidebarProps}
        mobileLibraryOpen={mobileLibraryOpen}
        recording={recording}
        startRecording={startRecording}
        stopRecording={stopRecording}
      />
      <NoteWorkspace
        topic={selectedTopic}
        completedNotes={completedNotes}
        totalMinutes={totalMinutes}
        setMobileLibraryOpen={setMobileLibraryOpen}
        query={query}
        setQuery={setQuery}
        audioProps={audioProps}
      />
      {recording && (
        <RecordingBar
          topic={selectedTopic}
          seconds={seconds}
          paused={paused}
          onPause={togglePause}
          onStop={stopRecording}
        />
      )}
      {notice && <div className="toast-message" role="status">{notice}</div>}
    </div>
  )
}

export default LandingPage
