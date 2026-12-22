import { useState } from 'react'
import { useCollaboration } from '../hooks/useCollaboration'
import Presence from '../components/Presence'
export default function Workspace({ room, name, onLeave }) {
  const { host, status, save, users } = useCollaboration(room, name)
  const [copied, setCopied] = useState(false)
  const online = status === 'connected'
  return (
    <div className="work">
      <header>
        <button className="quiet" onClick={onLeave}>Leave</button>
        <code>{room}</code>
        <button className="quiet" onClick={() => navigator.clipboard.writeText(room).then(() => setCopied(true))}>
          {copied ? 'Copied' : 'Copy room ID'}
        </button>
        <span className={online ? 'ok' : 'warn'}>{online ? 'Connected' : 'Reconnecting…'}</span>
        <span>{online ? save : 'Offline edits are kept in this tab'}</span>
      </header>
      <section className="page" ref={host} />
      <Presence users={users} />
    </div>
  )
}
