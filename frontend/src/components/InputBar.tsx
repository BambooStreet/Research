import { useState } from 'react'
import { uploadPaper } from '../api/client'

interface Props {
  onSend: (message: string) => void
  disabled: boolean
  toolStatus: string | null
}

export function InputBar({ onSend, disabled, toolStatus }: Props) {
  const [input, setInput] = useState('')

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault()
    const trimmed = input.trim()
    if (!trimmed || disabled) return
    onSend(trimmed)
    setInput('')
  }

  const handleUpload = async (e: React.ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0]
    if (!file) return
    try {
      const result = await uploadPaper(file)
      onSend(`[Uploaded paper: "${result.title}" (ID: ${result.paper_id})]`)
    } catch (err) {
      alert(err instanceof Error ? err.message : 'Upload failed')
    }
    e.target.value = ''
  }

  return (
    <div className="border-t border-zinc-700 p-4">
      {toolStatus && (
        <div className="mb-2 text-sm text-amber-400 animate-pulse">
          {toolStatus}
        </div>
      )}
      <form onSubmit={handleSubmit} className="flex gap-2">
        <label className="flex items-center cursor-pointer px-3 py-2 bg-zinc-700 hover:bg-zinc-600 rounded-lg text-sm text-zinc-300">
          Upload
          <input
            type="file"
            accept=".pdf,.txt"
            onChange={handleUpload}
            className="hidden"
          />
        </label>
        <input
          type="text"
          value={input}
          onChange={(e) => setInput(e.target.value)}
          placeholder="Enter a research topic or message..."
          disabled={disabled}
          className="flex-1 bg-zinc-800 border border-zinc-600 rounded-lg px-4 py-2 text-zinc-100 placeholder-zinc-500 focus:outline-none focus:border-blue-500 disabled:opacity-50"
        />
        <button
          type="submit"
          disabled={disabled || !input.trim()}
          className="px-4 py-2 bg-blue-600 hover:bg-blue-500 disabled:bg-zinc-700 disabled:text-zinc-500 rounded-lg font-medium transition-colors"
        >
          Send
        </button>
      </form>
    </div>
  )
}
