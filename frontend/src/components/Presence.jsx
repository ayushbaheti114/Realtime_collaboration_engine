export default function Presence({ users }) {
  return (
    <aside>
      <h2>In this document ({users.length})</h2>
      <ul>{users.map(u =>
        <li key={u.id}><i style={{ background: u.color }} />{u.name}{u.you && ' (you)'}</li>)}</ul>
    </aside>
  )
}
