'use client'

import { useParams } from 'next/navigation'
import GameInterface from '@/components/GameInterface'

export default function GamePage() {
  const params = useParams()
  const sessionId = params.sessionId as string

  if (!sessionId) {
    return (
      <div className="min-h-screen bg-background-deep flex items-center justify-center">
        <div className="text-center text-text-primary">
          <h1 className="text-2xl font-bold mb-4">Game Not Found</h1>
          <p>Invalid session ID</p>
        </div>
      </div>
    )
  }

  return <GameInterface sessionId={sessionId} onReset={() => window.location.href = '/'} />
}
