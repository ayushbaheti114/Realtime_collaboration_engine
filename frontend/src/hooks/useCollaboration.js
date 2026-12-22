import { useEffect, useRef, useState } from 'react'
import * as Y from 'yjs'
import { WebsocketProvider } from 'y-websocket'
import { QuillBinding } from 'y-quill'
import Quill from 'quill'
import QuillCursors from 'quill-cursors'

Quill.register('modules/cursors', QuillCursors)
const COLORS = ['#c2185b', '#00796b', '#5e35b1', '#e65100', '#1565c0', '#558b2f']

export function useCollaboration(room, name) {
  const host = useRef(null)
  const [status, setStatus] = useState('connecting')
  const [save, setSave] = useState('Saved')
  const [users, setUsers] = useState([])

  useEffect(() => {
    const mount = document.createElement('div')
    host.current.replaceChildren(mount)
    const quill = new Quill(mount, {
      theme: 'snow',
      placeholder: 'Start writing…',
      modules: { cursors: true, history: { userOnly: true },
        toolbar: [[{ header: [1, 2, false] }], ['bold', 'italic', 'underline'], [{ list: 'ordered' }, { list: 'bullet' }]] }
    })
    const doc = new Y.Doc()
    const scheme = location.protocol === 'https:' ? 'wss' : 'ws'
    // disableBc: tabs must sync through the server, not the browser's BroadcastChannel
    const provider = new WebsocketProvider(`${scheme}://${location.host}/ws`, room, doc, { disableBc: true })
    provider.awareness.setLocalStateField('user', { name, color: COLORS[doc.clientID % COLORS.length] })
    const binding = new QuillBinding(doc.getText('quill'), quill, provider.awareness)

    provider.messageHandlers[100] = () => setSave('Saved')
    doc.on('update', (_, origin) => { if (origin !== provider) setSave('Saving…') })
    provider.on('status', e => {
      setStatus(e.status)
      // bump our presence clock so peers accept us again after a reconnect
      if (e.status === 'connected') provider.awareness.setLocalState(provider.awareness.getLocalState())
    })
    const presence = () => setUsers([...provider.awareness.getStates()]
      .filter(([, s]) => s.user).map(([id, s]) => ({ id, ...s.user, you: id === doc.clientID })))
    provider.awareness.on('change', presence)
    presence()

    return () => { binding.destroy(); provider.destroy(); doc.destroy() }
  }, [room, name])

  return { host, status, save, users }
}
