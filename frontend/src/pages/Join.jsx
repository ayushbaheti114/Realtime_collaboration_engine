import { useState } from 'react'
import { createRoom, checkRoom } from '../services/api'
export default function Join({ onJoin }) {
  const [name, setName] = useState('')
  const [room, setRoom] = useState(location.hash.slice(1))
  const [error, setError] = useState('')
  async function enter(create) {
    if (!name.trim()) return setError('Enter your name first.')
    try {
      const id = create ? await createRoom() : room.trim().toLowerCase()
      if (!create) await checkRoom(id)
      location.hash = id
      onJoin({ name: name.trim().slice(0, 30), room: id })
    } catch (e) { setError(e.message) }
  }
  return (
    <main className="join">
      <h1>Write together, keep every word.</h1>
      <label>Your name<input value={name} onChange={e => setName(e.target.value)} /></label>
      <button onClick={() => enter(true)}>Create document</button>
      <label>Room ID<input value={room} onChange={e => setRoom(e.target.value)} /></label>
      <button className="quiet" onClick={() => enter(false)}>Join document</button>
      {error && <p role="alert">{error}</p>}
    </main>
  )
}
