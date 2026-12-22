export async function createRoom() {
  const r = await fetch('/api/rooms', { method: 'POST' })
  if (!r.ok) throw new Error('Could not create a document. Is the backend running?')
  return (await r.json()).room_id
}
export async function checkRoom(id) {
  const r = await fetch(`/api/rooms/${encodeURIComponent(id)}`)
  if (r.status === 404) throw new Error('No document has that room ID. Check it and try again.')
  if (!r.ok) throw new Error('Could not reach the server. Is the backend running?')
}
