// Real Yjs + y-websocket clients (as in the browser) against a running backend.
import * as Y from 'yjs'
import { WebsocketProvider } from 'y-websocket'
import WebSocket from 'ws'
import assert from 'node:assert'
const { room_id } = await (await fetch('http://localhost:8000/api/rooms', { method: 'POST' })).json()
const peers = [0, 1, 2].map(() => {
  const doc = new Y.Doc()
  const p = new WebsocketProvider('ws://localhost:8000/ws', room_id, doc, { WebSocketPolyfill: WebSocket, disableBc: true })
  return { doc, p, text: doc.getText('quill') }
})
let acks = 0
peers.forEach(c => { c.p.messageHandlers[100] = () => acks++ })
const wait = () => new Promise(r => setTimeout(r, 800))
await wait()
peers.forEach((c, i) => c.text.insert(0, `[${i}]`))
await wait()
peers[2].p.disconnect()
peers[2].text.insert(0, '[offline]')
peers[0].text.insert(0, '[online]')
await wait()
peers[2].p.connect()
await wait()
const texts = peers.map(c => c.text.toString())
assert.equal(new Set(texts).size, 1)
for (const s of ['[0]', '[1]', '[2]', '[offline]', '[online]']) assert(texts[0].includes(s))
assert(acks > 0)
console.log('PASS: 3 Yjs clients converged:', texts[0])
peers.forEach(c => c.p.destroy())
process.exit(0)
