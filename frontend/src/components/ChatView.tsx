import { useEffect, useRef } from 'react'
import type { Message } from '../types'
import { InputBar } from './InputBar'
import { MessageBubble } from './MessageBubble'

interface Props {
  messages: Message[]
  isStreaming: boolean
  toolStatus: string | null
  onSend: (message: string) => void
}

export function ChatView({ messages, isStreaming, toolStatus, onSend }: Props) {
  const bottomRef = useRef<HTMLDivElement>(null)

  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: 'smooth' })
  }, [messages])

  return (
    <div className="flex flex-col h-full">
      <div className="flex-1 overflow-y-auto p-4">
        {messages.length === 0 && (
          <div className="flex items-center justify-center h-full text-zinc-500">
            <div className="text-center">
              <p className="text-lg font-medium mb-2">Research Idea Assistant</p>
              <p className="text-sm">Enter a research topic to start exploring.</p>
            </div>
          </div>
        )}
        {messages.map((msg) => (
          <MessageBubble key={msg.id} message={msg} />
        ))}
        <div ref={bottomRef} />
      </div>
      <InputBar onSend={onSend} disabled={isStreaming} toolStatus={toolStatus} />
    </div>
  )
}
