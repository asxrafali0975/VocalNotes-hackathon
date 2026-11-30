async function request(path, method = 'GET', body) {
  const options = { method, headers: {} }
  if (body !== undefined) {
    options.headers['Content-Type'] = 'application/json'
    options.body = JSON.stringify(body)
  }

  const response = await fetch(`/api${path}`, options)
  const result = await response.json().catch(() => null)
  if (!response.ok) {
    throw new Error(result?.detail || `Request failed (${response.status}).`)
  }
  return result
}

export function createHttpApi() {
  return {
    get_library: () => request('/library'),
    create_folder: (name) => request('/folders', 'POST', { name }),
    create_note: (folderId, name) => request(
      `/folders/${encodeURIComponent(folderId)}/notes`,
      'POST',
      { name },
    ),
    save_recording: (noteId, data, mimeType, seconds) => request(
      `/notes/${encodeURIComponent(noteId)}/recording`,
      'POST',
      { data, mime_type: mimeType, seconds },
    ),
    load_recording: (noteId) => request(
      `/notes/${encodeURIComponent(noteId)}/recording`,
    ),
    update_note: (noteId, textNotes) => request(
      `/notes/${encodeURIComponent(noteId)}`,
      'PUT',
      { text_notes: textNotes },
    ),
    generate_study_material: (noteId) => request(
      `/notes/${encodeURIComponent(noteId)}/study-material`,
      'POST',
    ),
  }
}
