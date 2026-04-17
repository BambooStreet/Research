import type { Session } from '../types'

interface Props {
  sessions: Session[]
  activeSessionId: string | null
  onSelect: (id: string) => void
  onCreate: () => void
  onDelete: (id: string) => void
}

export function SessionSidebar({
  sessions,
  activeSessionId,
  onSelect,
  onCreate,
  onDelete,
}: Props) {
  return (
    <div className="w-64 bg-zinc-900 border-r border-zinc-700 flex flex-col h-full">
      <div className="p-3 border-b border-zinc-700">
        <button
          onClick={onCreate}
          className="w-full px-3 py-2 bg-blue-600 hover:bg-blue-500 rounded-lg text-sm font-medium transition-colors"
        >
          + New Session
        </button>
      </div>
      <div className="flex-1 overflow-y-auto">
        {sessions.map((session) => (
          <div
            key={session.id}
            onClick={() => onSelect(session.id)}
            className={`flex items-center justify-between px-3 py-2 cursor-pointer border-b border-zinc-800 hover:bg-zinc-800 ${
              session.id === activeSessionId ? 'bg-zinc-800 border-l-2 border-l-blue-500' : ''
            }`}
          >
            <div className="min-w-0 flex-1">
              <p className="text-sm text-zinc-200 truncate">
                {session.title || 'Untitled'}
              </p>
              <p className="text-xs text-zinc-500 capitalize">{session.current_stage}</p>
            </div>
            <button
              onClick={(e) => {
                e.stopPropagation()
                onDelete(session.id)
              }}
              className="ml-2 text-zinc-600 hover:text-red-400 text-xs"
            >
              x
            </button>
          </div>
        ))}
      </div>
    </div>
  )
}
