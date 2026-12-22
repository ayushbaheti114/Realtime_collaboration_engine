import { useState } from 'react'
import Join from './pages/Join'
import Workspace from './pages/Workspace'
export default function App() {
  const [session, setSession] = useState(null)
  return session
    ? <Workspace {...session} onLeave={() => setSession(null)} />
    : <Join onJoin={setSession} />
}
